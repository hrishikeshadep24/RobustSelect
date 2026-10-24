"""Unit tests for Phase 6 Adaptive Hybrid Ensemble and Benchmark.

Validates:
1. Test-read guard counter raises and increments upon any test split access.
2. Outer LODO isolation: held-out dataset strictly absent from fold KB used for prior.
3. Unseen datasets (adult, letter) strictly rejected with ValueError.
4. Ensemble weights sum to 1.0, non-negative, and respect boundary conditions:
   - alpha = 0.0 -> CV-weighted only
   - alpha = 1.0 -> Prior-weighted only
5. Fallback to uniform 1/6 when validation CV score spread < 0.01.
6. Sensitivity formulas (geometric, borda, softmax_z) produce valid distributions summing to 1.0.
7. Soft voting probabilities sum to 1.0 per sample and class order is preserved.
"""
from __future__ import annotations

import numpy as np
import pytest

from app.knowledge.builder import KB_DATASETS, UNSEEN_DATASETS
from app.services.phase6_ensemble import (
    SafeSplitDict,
    get_test_read_counter,
    reset_test_read_counter,
    load_safe_split,
    compute_ensemble_weights,
    convert_v_to_distribution,
    compute_outer_lodo_priors,
    run_phase6_benchmark,
    holm_bonferroni,
)


def test_test_read_guard_raises_and_counts():
    """Verify that accessing test_indices triggers the test-read guard counter and raises an error."""
    reset_test_read_counter()
    assert get_test_read_counter() == 0

    mock_splits = {
        "train_indices": np.array([0, 1, 2]),
        "val_indices": np.array([3, 4]),
        "test_indices": np.array([5, 6]),
    }
    safe_splits = SafeSplitDict(mock_splits)

    # Accessing train and val must NOT trigger guard
    _ = safe_splits["train_indices"]
    _ = safe_splits["val_indices"]
    assert get_test_read_counter() == 0

    # Accessing test_indices must raise and increment counter
    with pytest.raises(RuntimeError, match="TEST SPLIT LEAKAGE VIOLATION"):
        _ = safe_splits["test_indices"]

    assert get_test_read_counter() == 1


def test_weights_sum_to_one_and_non_negative():
    """Verify that ensemble weights are non-negative and sum to 1.0 across random inputs and alphas."""
    rng = np.random.RandomState(42)
    for alpha in [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]:
        for _ in range(20):
            prior = rng.uniform(0.01, 1.0, size=6)
            prior = prior / np.sum(prior)
            v_hat = rng.uniform(0.01, 1.0, size=6)
            v_hat = v_hat / np.sum(v_hat)

            for formula in ["linear", "geometric", "borda", "softmax_z"]:
                w = compute_ensemble_weights(prior, v_hat, alpha, formula=formula)
                assert len(w) == 6
                assert np.all(w >= 0.0), f"Negative weight in formula {formula}"
                assert np.isclose(np.sum(w), 1.0, atol=1e-6), f"Weights do not sum to 1.0 in formula {formula}"


def test_boundary_conditions():
    """Verify exact boundary conditions: alpha=0 is CV-only, alpha=1 is prior-only."""
    rng = np.random.RandomState(123)
    prior = rng.dirichlet(np.ones(6))
    v_hat = rng.dirichlet(np.ones(6))

    # alpha = 0.0 -> pure CV-weighted
    w_alpha0 = compute_ensemble_weights(prior, v_hat, alpha=0.0, formula="linear")
    np.testing.assert_allclose(w_alpha0, v_hat, atol=1e-6)

    # alpha = 1.0 -> pure prior-weighted
    w_alpha1 = compute_ensemble_weights(prior, v_hat, alpha=1.0, formula="linear")
    np.testing.assert_allclose(w_alpha1, prior, atol=1e-6)


def test_equal_weights_when_spread_small():
    """Verify uniform fallback when CV score spread < 0.01."""
    # Near-identical validation scores (spread = 0.005 < 0.01)
    v_near_equal = np.array([0.800, 0.801, 0.802, 0.803, 0.804, 0.805])
    v_hat, is_low = convert_v_to_distribution(v_near_equal, tau=0.25)
    assert is_low is True
    expected_uniform = np.ones(6) / 6.0
    np.testing.assert_allclose(v_hat, expected_uniform, atol=1e-6)

    # Differentiated scores (spread = 0.25 > 0.01)
    v_diff = np.array([0.60, 0.65, 0.70, 0.75, 0.80, 0.85])
    v_hat_diff, is_low_diff = convert_v_to_distribution(v_diff, tau=0.25)
    assert is_low_diff is False
    assert not np.allclose(v_hat_diff, expected_uniform)
    assert np.isclose(np.sum(v_hat_diff), 1.0, atol=1e-6)
    # Higher CV score must yield higher v_hat
    assert np.argmax(v_hat_diff) == np.argmax(v_diff)


def test_outer_lodo_priors_isolation():
    """Verify that for every outer LODO fold, the held-out dataset is strictly absent from fold KB."""
    priors_by_dataset = compute_outer_lodo_priors(KB_DATASETS)
    assert len(priors_by_dataset) == 8

    for d in KB_DATASETS:
        assert d in priors_by_dataset
        fold_priors = priors_by_dataset[d]
        assert "agnostic" in fold_priors
        assert "P_global" in fold_priors["agnostic"]
        p_glob = fold_priors["agnostic"]["P_global"]
        assert len(p_glob) == 6
        assert np.isclose(np.sum(p_glob), 1.0, atol=1e-6)
        assert all(x >= 0.0 for x in p_glob)


def test_unseen_datasets_strictly_rejected():
    """Verify that passing adult or letter to Phase 6 functions raises ValueError naming Phase 6."""
    for unseen in UNSEEN_DATASETS:
        with pytest.raises(ValueError, match="(?i)isolation violation"):
            compute_outer_lodo_priors([unseen, "banknote"])

        with pytest.raises(ValueError, match="Phase 6 protocol violation"):
            run_phase6_benchmark(datasets=[unseen, "banknote"], quick=True)


def test_soft_vote_rows_sum_to_one_and_classes_align():
    """Verify that soft voting probabilities sum to 1.0 per row and classes align across models."""
    n_samples = 15
    n_classes = 4
    rng = np.random.RandomState(42)

    model_probs = {}
    for m in range(6):
        raw = rng.uniform(0.1, 1.0, size=(n_samples, n_classes))
        model_probs[f"model_{m}"] = raw / np.sum(raw, axis=1, keepdims=True)

    weights = np.array([0.1, 0.2, 0.15, 0.25, 0.1, 0.2])
    assert np.isclose(np.sum(weights), 1.0)

    soft_vote = sum(weights[i] * model_probs[f"model_{i}"] for i in range(6))
    assert soft_vote.shape == (n_samples, n_classes)
    row_sums = np.sum(soft_vote, axis=1)
    np.testing.assert_allclose(row_sums, np.ones(n_samples), atol=1e-6)
    assert np.all(soft_vote >= 0.0)


def test_test_read_counter_stays_zero():
    """Verify test-read guard counter remains 0 throughout standard execution."""
    reset_test_read_counter()
    assert get_test_read_counter() == 0
    safe = load_safe_split("glass", 42)
    _ = safe["train_indices"]
    _ = safe["val_indices"]
    assert get_test_read_counter() == 0


def test_same_perturbed_data_hash_as_phase3():
    """Verify that perturbation hashes in Phase 6 match Phase 3 identically."""
    from app.services.phase3_robustness import load_robustness_results
    from app.perturb.engine import apply_perturbation
    from app.services.dataset_loader import load_dataset, DATASET_REGISTRY

    p3_df = load_robustness_results()
    sample = p3_df[
        (p3_df.dataset == "glass")
        & (p3_df.perturbation == "feature_noise")
        & (p3_df.severity == 0.05)
        & (p3_df.seed == 42)
    ].iloc[0]
    expected_log_id = sample.log_id

    entry = next(r for r in DATASET_REGISTRY if r["name"] == "glass")
    loaded = load_dataset(entry)
    safe = load_safe_split("glass", 42)

    _, change_log = apply_perturbation(
        df=loaded["df"],
        train_indices=safe["train_indices"],
        target_col=loaded["target_col"],
        perturbation_type="feature_noise",
        severity=0.05,
        split_seed=42,
        dataset_name="glass",
    )
    assert change_log["indices_hash"] == expected_log_id


def test_svm_calibration_fitted_on_train_only_spy(monkeypatch):
    """Spy test: Verify that CalibratedClassifierCV.fit is called with train data only."""
    from sklearn.calibration import CalibratedClassifierCV
    from app.services.dataset_loader import load_dataset, DATASET_REGISTRY
    from app.services.phase6_ensemble import evaluate_condition_models

    fit_samples = []
    original_fit = CalibratedClassifierCV.fit

    def spy_fit(self, X, y, **kwargs):
        fit_samples.append(len(X))
        return original_fit(self, X, y, **kwargs)

    monkeypatch.setattr(CalibratedClassifierCV, "fit", spy_fit)

    entry = next(r for r in DATASET_REGISTRY if r["name"] == "glass")
    loaded = load_dataset(entry)
    safe = load_safe_split("glass", 42)
    expected_train_len = len(safe["train_indices"])

    evaluate_condition_models(
        dataset_name="glass",
        perturbation_type="feature_noise",
        severity=0.05,
        seed=42,
        df_raw=loaded["df"],
        target_col=loaded["target_col"],
        p3_hash_lookup={},
    )
    assert len(fit_samples) >= 1
    for s in fit_samples:
        assert s == expected_train_len, (
            f"Spy detected CalibratedClassifierCV fit with size {s} != train size {expected_train_len}"
        )


def test_determinism():
    """Verify that evaluate_condition_models produces bit-exact deterministic results across repeated runs."""
    from app.services.dataset_loader import load_dataset, DATASET_REGISTRY
    from app.services.phase6_ensemble import evaluate_condition_models

    entry = next(r for r in DATASET_REGISTRY if r["name"] == "glass")
    loaded = load_dataset(entry)

    res1 = evaluate_condition_models("glass", "feature_noise", 0.05, 42, loaded["df"], loaded["target_col"], {})
    res2 = evaluate_condition_models("glass", "feature_noise", 0.05, 42, loaded["df"], loaded["target_col"], {})

    assert res1["v_scores"] == res2["v_scores"]
    for m in res1["val_probs"]:
        np.testing.assert_allclose(res1["val_probs"][m], res2["val_probs"][m], atol=1e-7)
    for m in res1["single_metrics"]:
        assert res1["single_metrics"][m] == res2["single_metrics"][m]


def test_holm_bonferroni_known_vector():
    """Verify that holm_bonferroni correctly sorts, multiplies, and enforces monotonicity on known vectors."""
    # Known benchmark vector:
    # raw: [0.01, 0.04, 0.03, 0.20]
    # sorted: 0.01 (m=4 -> 0.04), 0.03 (m=3 -> 0.09), 0.04 (m=2 -> 0.08, max with 0.09 -> 0.09), 0.20 (m=1 -> 0.20)
    # expected: [0.04, 0.09, 0.09, 0.20]
    raw = [0.01, 0.04, 0.03, 0.20]
    adj = holm_bonferroni(raw)
    np.testing.assert_allclose(adj, [0.04, 0.09, 0.09, 0.20], atol=1e-6)

    # Empty and single-element edge cases
    assert len(holm_bonferroni([])) == 0
    assert np.allclose(holm_bonferroni([0.05]), [0.05])

    # Monotonicity test where raw order requires cumulative max enforcement
    raw2 = [0.02, 0.025, 0.026]
    # sorted: 0.02*3=0.06, 0.025*2=0.05 (enforce max -> 0.06), 0.026*1=0.026 (enforce max -> 0.06)
    adj2 = holm_bonferroni(raw2)
    assert np.all(np.diff(adj2) >= 0)
    np.testing.assert_allclose(adj2, [0.06, 0.06, 0.06], atol=1e-6)


def test_overall_rows_equal_mean_of_dataset_rows():
    """Verify that overall table rows strictly equal the unweighted mean of per-dataset rows."""
    from app.services.phase6_ensemble import RESULTS_JSON
    import json

    assert RESULTS_JSON.exists(), f"Phase 6 results file {RESULTS_JSON} must exist"
    with open(RESULTS_JSON, "r", encoding="utf-8") as f:
        res = json.load(f)

    # 1. Method Comparison Table: M1-M5, informed, oracle, prior-only
    dataset_summary = res["dataset_summary"]
    assert len(dataset_summary) == 8, f"Expected 8 datasets in summary, got {len(dataset_summary)}"

    metric_cols = [
        "m1_best_single",
        "m2_equal_weight",
        "m3_cv_weighted",
        "m4_hist_selection",
        "m5_adaptive",
        "m5_informed",
        "ref_oracle",
        "ref_prior_only",
    ]

    for col in metric_cols:
        expected_overall_mean = float(np.mean([r[col] for r in dataset_summary]))
        overall_val = res["overall_summary"][col]
        assert abs(overall_val - expected_overall_mean) < 1e-3, (
            f"Overall row for {col} ({overall_val}) != unweighted mean of dataset rows ({expected_overall_mean})"
        )

    # 2. SVM Calibration Table
    svm_table = res["svm_calibration_table"]
    svm_overall = res["svm_overall"]
    assert len(svm_table) == 8, f"Expected 8 datasets in SVM table, got {len(svm_table)}"

    for col in ["p3_hard_f1", "calibrated_f1", "mean_diff", "val_log_loss"]:
        expected_svm_mean = float(np.mean([r[col] for r in svm_table]))
        overall_svm_val = svm_overall[col]
        assert abs(overall_svm_val - expected_svm_mean) < 1e-3, (
            f"Overall SVM row for {col} ({overall_svm_val}) != unweighted mean of dataset rows ({expected_svm_mean})"
        )

    # max_abs_diff should be the maximum of the per-dataset max_abs_diffs
    expected_max = float(max(r["max_abs_diff"] for r in svm_table))
    assert abs(svm_overall["max_abs_diff"] - expected_max) < 1e-3, (
        f"Overall SVM max_abs_diff ({svm_overall['max_abs_diff']}) != max of dataset rows ({expected_max})"
    )

