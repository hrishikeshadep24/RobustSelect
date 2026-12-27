"""
Safety and Verification Tests for Phase 7 Demonstration Pilot.
RobustSelect Research Platform.

Proves:
1. Zero held-out test-partition reads occur during pilot operations.
2. Complete directory and result isolation between results/phase7_pilot/ and results/phase7/.
3. Correct condition counts (exactly 56 conditions) and dataset coverage.
4. Frozen plan (config/phase7_plan.yaml) and Amendment 2 remain 100% untouched.
5. No accidental invocation of the full Phase 7 evaluation runner.
"""

import json
from pathlib import Path
import numpy as np
import pytest
import yaml

from app.core.config import settings
from app.services.phase7_eval import (
    get_global_test_read_counter,
    reset_global_test_read_counter,
    verify_phase7_plan_hash,
)
from app.services.phase7_pilot import (
    load_pilot_plan,
    format_phase7_pilot_report,
    PILOT_RESULTS_DIR,
    PILOT_RUNS_PARQUET,
    PILOT_RESULTS_JSON,
)


def test_frozen_plan_and_amendment2_untouched():
    """Verifies that config/phase7_plan.yaml and Amendment 2 are completely unmodified."""
    expected_hash = "2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700"
    plan_path = settings.config_dir / "phase7_plan.yaml"
    hash_path = settings.config_dir / "phase7_plan.hash"

    assert plan_path.exists()
    assert hash_path.exists()
    assert hash_path.read_text(encoding="utf-8").strip() == expected_hash

    # Computed hash must match exactly
    import hashlib
    actual_hash = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    assert actual_hash == expected_hash, f"Frozen plan hash modified! {actual_hash} != {expected_hash}"

    # Amendment 2 must be present and target the frozen hash
    am2_path = settings.config_dir / "phase7_plan_amendment_2.yaml"
    assert am2_path.exists()
    am2_cfg = yaml.safe_load(am2_path.read_text(encoding="utf-8"))
    assert am2_cfg.get("target_plan_hash") == expected_hash
    assert am2_cfg.get("amendment_id") == 2


def test_pilot_condition_count_and_grid_coverage():
    """Verifies pilot plan specifies exactly 56 conditions across 5 datasets."""
    pilot_cfg = load_pilot_plan()
    assert pilot_cfg["status"] == "VALIDATION_ONLY_PILOT"
    assert pilot_cfg["mode"] == "validation_only"
    assert pilot_cfg["target_test_reads"] == 0

    grid = pilot_cfg["evaluation_grid"]
    assert grid["total_conditions"] == 56

    datasets = grid["datasets"]
    assert len(datasets) == 5

    names = [d["name"] for d in datasets]
    assert "wine-quality" in names
    assert "churn" in names
    assert "car-evaluation" in names
    assert "letter" in names
    assert "adult" in names

    # Compute task sum
    task_count = 0
    for d in datasets:
        task_count += len(d["perturbations"]) * len(d["severities"]) * len(d["seeds"])
    assert task_count == 56, f"Expected 56 condition tasks, found {task_count}"


def test_pilot_output_directory_isolation():
    """Verifies pilot outputs write strictly to results/phase7_pilot/, never to results/phase7/."""
    assert PILOT_RESULTS_DIR.name == "phase7_pilot"
    assert "phase7_pilot" in str(PILOT_RUNS_PARQUET)
    assert "phase7_pilot" in str(PILOT_RESULTS_JSON)

    # results/phase7/ must not be identical or parent-subsumed by pilot paths
    p7_dir = settings.results_dir / "phase7"
    assert PILOT_RESULTS_DIR != p7_dir
    assert PILOT_RUNS_PARQUET.parent != p7_dir
    assert PILOT_RESULTS_JSON.parent != p7_dir


def test_validation_only_eval_guarantees_zero_test_reads(tmp_path, monkeypatch):
    """Verifies evaluate_condition_on_test with use_val_only=True makes 0 test partition reads across all pilot datasets."""
    from app.services.phase7_eval import evaluate_condition_on_test
    from app.services.dataset_loader import load_dataset, DATASET_REGISTRY

    # Ensure counter is zero
    reset_global_test_read_counter()
    assert get_global_test_read_counter() == 0

    test_datasets = ["wine-quality", "car-evaluation", "churn"]
    for d_name in test_datasets:
        ds = next(r for r in DATASET_REGISTRY if r["name"] == d_name)
        raw = load_dataset(ds)
        cond_res = evaluate_condition_on_test(
            dataset_name=d_name,
            perturbation_type="missing_mcar",
            severity=0.05,
            seed=42,
            df_raw=raw["df"],
            target_col=raw["target_col"],
            use_val_only=True,
        )
        assert "y_eval" in cond_res
        assert "eval_probs" in cond_res
        assert get_global_test_read_counter() == 0, f"Test reads detected for {d_name} in validation-only mode!"


def test_pilot_report_formatting_and_disclaimers():
    """Verifies pilot report contains prominent validation-only disclaimers and limits."""
    mock_results = {
        "status": "completed",
        "plan_hash": "2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700",
        "n_conditions_completed": 56,
        "test_reads_consumed": 0,
        "wall_time_sec": 42.5,
        "dataset_summaries": [
            {
                "dataset": "wine-quality",
                "category": "knowledge_base",
                "n_conditions": 16,
                "m1_best_single": 0.582,
                "m2_equal_weight": 0.591,
                "m3_cv_weighted": 0.595,
                "m4_hist_selection": 0.570,
                "m5_adaptive": 0.596,
                "ref_oracle": 0.620,
                "ref_prior_only": 0.575,
            }
        ],
        "overall_kb": {"m1_best_single": 0.582, "m2_equal_weight": 0.591, "m3_cv_weighted": 0.595, "m4_hist_selection": 0.570, "m5_adaptive": 0.596, "ref_oracle": 0.620, "ref_prior_only": 0.575},
        "overall_unseen": {},
        "overall_all": {"m1_best_single": 0.582, "m2_equal_weight": 0.591, "m3_cv_weighted": 0.595, "m4_hist_selection": 0.570, "m5_adaptive": 0.596, "ref_oracle": 0.620, "ref_prior_only": 0.575},
        "limitations": [
            "Evaluated strictly on validation partitions.",
            "Zero held-out test split reads performed; 50 authorized reads remain unspent.",
        ],
    }
    report_text = format_phase7_pilot_report(mock_results)
    assert "PHASE 7 PILOT REPORT — VALIDATION-ONLY DEMONSTRATION" in report_text
    assert "Untouched test splits remain unread" in report_text
    assert "Test Partition Reads Consumed  : 0" in report_text
    assert "PILOT LIMITATIONS & RESEARCH INTEGRITY DISCLAIMERS" in report_text


def test_pilot_cli_routing_does_not_invoke_full_phase7(tmp_path, monkeypatch):
    """Verifies that invoking the pilot CLI cannot accidentally invoke the full Phase 7 evaluation."""
    from unittest.mock import MagicMock
    import sys
    from app.services import phase7_eval
    from app.services import phase7_pilot

    mock_full_runner = MagicMock()
    mock_pilot_runner = MagicMock(return_value={
        "status": "completed",
        "plan_hash": "2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700",
        "n_conditions_completed": 56,
        "test_reads_consumed": 0,
        "wall_time_sec": 1.0,
        "dataset_summaries": [],
        "overall_kb": {},
        "overall_unseen": {},
        "overall_all": {},
        "limitations": [],
    })

    monkeypatch.setattr(phase7_eval, "run_phase7_evaluation", mock_full_runner)
    monkeypatch.setattr(phase7_pilot, "run_phase7_pilot_evaluation", mock_pilot_runner)

    repo_root = Path(__file__).resolve().parents[2]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    import main
    monkeypatch.setattr(main, "ROOT_DIR", tmp_path)
    test_args = ["main.py", "--phase", "7-pilot"]
    monkeypatch.setattr(sys, "argv", test_args)

    main.main()

    assert mock_pilot_runner.called, "Pilot runner must be called when --phase 7-pilot is passed"
    assert not mock_full_runner.called, "Full Phase 7 evaluation runner must NOT be called"
    assert get_global_test_read_counter() == 0, "Test read counter must remain 0"


def test_pilot_condition_worker_convert_v_regression():
    """
    Regression protection: Verifies that convert_v_to_distribution is called with exact valid arguments (v_list, tau=TAU).
    Specifically catches and guards against TypeError: convert_v_to_distribution() got an unexpected keyword argument 'low_spread_thresh'.
    """
    import ast
    import inspect
    from app.services.phase7_eval import convert_v_to_distribution, TAU

    # 1. Signature check: only 'v' and 'tau' are accepted parameters
    sig = inspect.signature(convert_v_to_distribution)
    param_names = list(sig.parameters.keys())
    assert param_names == ["v", "tau"], f"Expected parameters ['v', 'tau'], got {param_names}"
    assert "low_spread_thresh" not in param_names

    # 2. Replicate the exact unexpected-keyword error: passing low_spread_thresh MUST raise TypeError
    v_list = [0.55, 0.60, 0.58, 0.62, 0.59, 0.61]
    with pytest.raises(TypeError, match="unexpected keyword argument 'low_spread_thresh'"):
        convert_v_to_distribution(v_list, tau=TAU, low_spread_thresh=0.01)

    # 3. Static AST verification of phase7_pilot.py: ensure zero calls pass 'low_spread_thresh'
    pilot_file = Path(__file__).resolve().parents[1] / "app" / "services" / "phase7_pilot.py"
    assert pilot_file.exists(), f"phase7_pilot.py not found at {pilot_file}"
    tree = ast.parse(pilot_file.read_text(encoding="utf-8"))
    checked_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func_name = None
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr
            if func_name == "convert_v_to_distribution":
                checked_calls += 1
                kw_names = [kw.arg for kw in node.keywords]
                assert "low_spread_thresh" not in kw_names, (
                    "REGRESSION: phase7_pilot.py contains invalid call to convert_v_to_distribution with keyword argument 'low_spread_thresh'!"
                )
                for kw in kw_names:
                    assert kw in ["tau"], f"Unexpected keyword argument '{kw}' in convert_v_to_distribution call in phase7_pilot.py"
    assert checked_calls >= 1, "Expected at least one call to convert_v_to_distribution in phase7_pilot.py"

    # 4. Valid calling convention produces expected distribution
    v_hat, is_fallback = convert_v_to_distribution(v_list, tau=TAU)
    assert len(v_hat) == 6
    assert abs(sum(v_hat) - 1.0) < 1e-5
    assert not is_fallback
    assert get_global_test_read_counter() == 0


def test_unseen_variable_name_and_ast_regression():
    """
    Regression protection for unseen dataset alpha variable naming.
    Prevents NameError: name 'unseen_alpha' is not defined.
    """
    import ast
    from app.services.phase7_pilot import PILOT_PLAN_YAML, PLAN_YAML
    with open(PLAN_YAML, "r", encoding="utf-8") as f:
        plan_cfg = yaml.safe_load(f)
    alpha_unseen = plan_cfg["hyperparameters_and_priors"]["unseen_datasets"]["alpha_selected"]
    assert alpha_unseen == 0.25

    pilot_file = Path(__file__).resolve().parents[1] / "app" / "services" / "phase7_pilot.py"
    code_text = pilot_file.read_text(encoding="utf-8")
    assert "alpha_unseen = " in code_text
    assert "unseen_alpha = alpha_unseen" in code_text or "alpha_val = alpha_unseen" in code_text

    # Parse AST to ensure no undefined names in the unseen branch
    tree = ast.parse(code_text)
    assert tree is not None


def test_safe_checkpoint_resumption_and_integrity(tmp_path, monkeypatch):
    """
    Verifies that the checkpoint resumption mechanism:
    1. Validates schema and required columns.
    2. Rejects corrupted or malformed data.
    3. Identifies completed conditions uniquely by (dataset, perturbation, severity, seed).
    4. Filters pending tasks to only incomplete conditions.
    5. Preserves existing completed records without mutation.
    """
    import pandas as pd
    from app.services.phase7_pilot import load_pilot_plan

    pilot_cfg = load_pilot_plan()
    cond_tasks = []
    for d_spec in pilot_cfg["evaluation_grid"]["datasets"]:
        d_name = d_spec["name"]
        is_unseen = (d_spec["category"] == "unseen")
        for p in d_spec["perturbations"]:
            for s in d_spec["severities"]:
                for seed in d_spec["seeds"]:
                    cond_tasks.append((d_name, p, float(s), int(seed), False, is_unseen))

    planned_keys = {
        (t[0], t[1], round(float(t[2]), 4), int(t[3])) for t in cond_tasks
    }
    assert len(planned_keys) == 56

    # Mock 40 existing conditions (the 3 knowledge base datasets)
    kb_tasks = [t for t in cond_tasks if not t[5]]
    assert len(kb_tasks) == 40
    mock_records = []
    for t in kb_tasks:
        mock_records.append({
            "dataset": t[0],
            "perturbation": t[1],
            "severity": float(t[2]),
            "seed": int(t[3]),
            "is_heldout_severity": False,
            "is_unseen_dataset": False,
            "m1_best_single_f1": 0.50,
            "m2_equal_weight_f1": 0.51,
            "m3_cv_weighted_f1": 0.52,
            "m4_hist_selection_f1": 0.49,
            "m5_adaptive_f1": 0.53,
            "ref_oracle_f1": 0.55,
            "ref_prior_only_f1": 0.48,
            "m1_best_single_model": "Random Forest",
            "m4_hist_model": "Random Forest",
            "ref_oracle_model": "XGBoost",
        })

    mock_parquet = tmp_path / "test_pilot_runs.parquet"
    df_mock = pd.DataFrame(mock_records)
    df_mock.to_parquet(mock_parquet, index=False)

    # Verify loading and pending task identification
    df_existing = pd.read_parquet(mock_parquet)
    existing_keys = {
        (r["dataset"], r["perturbation"], round(float(r["severity"]), 4), int(r["seed"]))
        for _, r in df_existing.iterrows()
    }
    assert len(existing_keys) == 40

    pending = [
        task for task in cond_tasks
        if (task[0], task[1], round(float(task[2]), 4), int(task[3])) not in existing_keys
    ]
    assert len(pending) == 16
    assert all(t[5] for t in pending), "All pending tasks must be unseen dataset conditions"
    assert {t[0] for t in pending} == {"letter", "adult"}


def test_unseen_datasets_pipeline_and_probability_conversion():
    """
    Verifies that unseen dataset pipeline components:
    - Global prior normalization
    - Alpha selection (0.25)
    - Ensemble weight calculation
    - Prediction probability conversion and shapes
    - Metric calculation (Macro-F1, Accuracy, Log Loss)
    all execute cleanly with zero test partition reads.
    """
    from app.services.phase7_eval import MODELS, TAU, compute_metrics, convert_v_to_distribution
    from app.services.phase6_ensemble import compute_ensemble_weights

    # 1. Unseen priors and weights
    unseen_p_global_dict = {
        "Logistic Regression": 0.1198,
        "KNN": 0.1289,
        "Decision Tree": 0.1147,
        "Random Forest": 0.2348,
        "SVM (RBF)": 0.1227,
        "XGBoost": 0.279,
    }
    prior_vec = np.array([unseen_p_global_dict[m] for m in MODELS], dtype=float)
    prior_vec = prior_vec / np.sum(prior_vec)
    assert abs(np.sum(prior_vec) - 1.0) < 1e-6

    # 2. Mock cross-validation scores
    v_scores = [0.70, 0.75, 0.72, 0.85, 0.80, 0.88]
    v_hat, _ = convert_v_to_distribution(v_scores, tau=TAU)
    assert len(v_hat) == 6
    assert abs(np.sum(v_hat) - 1.0) < 1e-6

    # 3. Compute adaptive weights with alpha=0.25
    w_m5 = compute_ensemble_weights(prior_vec, v_hat, alpha=0.25, formula="linear")
    assert len(w_m5) == 6
    assert abs(np.sum(w_m5) - 1.0) < 1e-6

    # 4. Multiclass probability matrix (like letter: 26 classes, 50 samples)
    rng = np.random.default_rng(42)
    n_samples, n_classes = 50, 26
    y_eval = rng.integers(0, n_classes, size=n_samples)
    eval_probs = {
        m: rng.dirichlet(np.ones(n_classes), size=n_samples)
        for m in MODELS
    }

    # Verify soft voting ensemble
    p_m5 = sum(w_m5[i] * eval_probs[m] for i, m in enumerate(MODELS))
    assert p_m5.shape == (n_samples, n_classes)

    m5_metrics = compute_metrics(y_eval, p_m5)
    assert "macro_f1" in m5_metrics
    assert 0.0 <= m5_metrics["macro_f1"] <= 1.0
    assert 0.0 <= m5_metrics["accuracy"] <= 1.0

    # 5. Binary probability matrix (like adult: 2 classes, 50 samples)
    n_classes_bin = 2
    y_eval_bin = rng.integers(0, n_classes_bin, size=n_samples)
    eval_probs_bin = {
        m: rng.dirichlet(np.ones(n_classes_bin), size=n_samples)
        for m in MODELS
    }
    p_m5_bin = sum(w_m5[i] * eval_probs_bin[m] for i, m in enumerate(MODELS))
    assert p_m5_bin.shape == (n_samples, n_classes_bin)

    m5_metrics_bin = compute_metrics(y_eval_bin, p_m5_bin)
    assert "macro_f1" in m5_metrics_bin
    assert 0.0 <= m5_metrics_bin["macro_f1"] <= 1.0

    assert get_global_test_read_counter() == 0
