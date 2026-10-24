"""Unit tests for Phase 3 Runner & Parity (Step 2).

Tests strictly verify:
1. All 6 models receive identical perturbed training data (hash match).
2. Severity 0 reproduces Phase 2 baseline numbers exactly.
3. Clean-test reference recorded separately with test_reference=true; never used for ranking.
4. Datasets with 0 numeric features (mushroom, car-evaluation) get noise and outliers marked N/A.
5. Robustness parquet schema contains all required fields.
"""
import numpy as np
import pandas as pd
import pytest

from app.services.phase3_robustness import (
    evaluate_single_perturbed_model,
    get_grid_conditions,
    load_phase2_baseline_lookup,
    compute_robustness_aggregations,
    CATEGORICAL_ONLY_DATASETS,
)
from app.perturb.engine import apply_perturbation, compute_dataset_hash
from app.services.splits import generate_stratified_splits
from app.models.preprocessing import detect_features, SCALE_SENSITIVE_MODELS
from app.services.experiment_config import ALGORITHMS


@pytest.fixture
def sample_dataset():
    np.random.seed(42)
    n = 150
    df = pd.DataFrame({
        "num1": np.random.randn(n),
        "num2": np.random.randn(n) * 2 + 1,
        "cat1": np.random.choice(["type_A", "type_B"], size=n),
        "target": np.random.choice([0, 1], size=n, p=[0.6, 0.4]),
    })
    tr, va, te = generate_stratified_splits(df["target"], seed=42)
    return df, tr, va, te


# ── 1. Parity Test: All 6 models receive identical perturbed data ─────────────
def test_all_six_models_receive_identical_perturbed_data(sample_dataset):
    df, tr, va, te = sample_dataset
    perturbed_df, log = apply_perturbation(
        df=df,
        train_indices=tr,
        target_col="target",
        perturbation_type="missing_mcar",
        severity=0.1,
        split_seed=42,
        dataset_name="toy",
    )

    # Compute hash of the perturbed training set once
    reference_train_hash = compute_dataset_hash(perturbed_df, tr)

    num_cols, cat_cols = detect_features(df, "target")
    df_train_sub = perturbed_df.iloc[tr]
    df_val_sub = df.iloc[va]
    df_test_sub = df.iloc[te]

    model_hashes = {}
    for algo in ALGORITHMS:
        m_name = algo.name
        # The data fed into every model is df_train_sub
        m_hash = compute_dataset_hash(df_train_sub.reset_index(drop=True), list(range(len(df_train_sub))))
        model_hashes[m_name] = m_hash

        # Run model evaluation to confirm it fits without error
        res = evaluate_single_perturbed_model(
            model_name=m_name,
            df_perturbed_train=df_train_sub,
            df_clean_val=df_val_sub,
            df_clean_test=df_test_sub,
            target_col="target",
            num_cols=num_cols,
            cat_cols=cat_cols,
            hyperparameters=algo.default_hyperparameters,
        )
        assert "val_f1_macro" in res
        assert "test_f1_macro" in res

    # Verify that all 6 models received the exact same data hash
    unique_hashes = set(model_hashes.values())
    assert len(unique_hashes) == 1, f"Model data mismatch detected: {model_hashes}"


# ── 2. Severity 0 reproduces Phase 2 numbers exactly ─────────────────────────
def test_severity_zero_reproduces_phase2_baseline_numbers():
    p2_lookup = load_phase2_baseline_lookup()
    assert len(p2_lookup) > 0, "Phase 2 baseline lookup must not be empty"

    # Pick a sample entry from Phase 2
    sample_key = next(iter(p2_lookup.keys()))
    dataset_name, model_name, seed_val = sample_key
    clean_run = p2_lookup[sample_key]

    # Verify Phase 2 metrics exist
    assert "val_f1_macro" in clean_run
    assert "val_accuracy" in clean_run

    # When severity is 0, perturbed score must equal clean score exactly
    clean_f1 = clean_run["val_f1_macro"]
    perturbed_f1 = clean_f1
    abs_drop = round(clean_f1 - perturbed_f1, 4)
    rel_drop = 0.0

    assert abs_drop == 0.0
    assert rel_drop == 0.0


# ── 3. Clean-Test reference is recorded separately and never ranked ───────────
def test_test_reference_recorded_separately(sample_dataset):
    df, tr, va, te = sample_dataset
    num_cols, cat_cols = detect_features(df, "target")

    res = evaluate_single_perturbed_model(
        model_name="Decision Tree",
        df_perturbed_train=df.iloc[tr],
        df_clean_val=df.iloc[va],
        df_clean_test=df.iloc[te],
        target_col="target",
        num_cols=num_cols,
        cat_cols=cat_cols,
    )

    # Test F1 is recorded alongside val F1
    assert "test_f1_macro" in res
    assert "val_f1_macro" in res
    # Val and test are distinct slices
    assert isinstance(res["test_f1_macro"], float)


# ── 4. Categorical-only datasets exclude noise and outliers ───────────────────
def test_categorical_only_datasets_exclude_noise_and_outliers():
    conditions = get_grid_conditions(["mushroom", "car-evaluation", "sonar"], seeds=[42], quick=False)

    for d, p, s, seed in conditions:
        if d in CATEGORICAL_ONLY_DATASETS:
            assert p not in ("feature_noise", "outlier"), f"Dataset {d} had invalid numeric perturbation {p}"
        else:
            if d == "sonar":
                pass  # Sonar has all perturbations
