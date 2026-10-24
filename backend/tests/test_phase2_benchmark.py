"""Tests for Phase 2: Baseline Benchmark execution, metrics, aggregation math, and reproducibility."""
import numpy as np
import pandas as pd
import pytest
from app.services.phase2_benchmark import (
    evaluate_single_run,
    compute_aggregations,
)
from app.services.splits import generate_stratified_splits


@pytest.fixture
def sample_dataset_and_split():
    """Generates synthetic dataset and stratified split for reproducible testing."""
    np.random.seed(42)
    n = 100
    df = pd.DataFrame({
        "num1": np.random.randn(n),
        "num2": np.random.randn(n) * 2 + 1,
        "cat1": np.random.choice(["low", "med", "high"], size=n),
        "target": np.random.choice([0, 1], size=n, p=[0.6, 0.4]),
    })
    tr, va, te = generate_stratified_splits(df["target"], seed=42)
    split_info = {
        "train_indices": tr.tolist(),
        "val_indices": va.tolist(),
        "test_indices": te.tolist(),
    }
    return df, split_info


def test_single_run_reproducibility(sample_dataset_and_split):
    """Verify that running the exact same seed gives identical metrics."""
    df, split_info = sample_dataset_and_split

    run1 = evaluate_single_run("toy", "Logistic Regression", 42, df, "target", split_info)
    run2 = evaluate_single_run("toy", "Logistic Regression", 42, df, "target", split_info)

    assert run1["val_f1_macro"] == run2["val_f1_macro"]
    assert run1["val_accuracy"] == run2["val_accuracy"]
    assert run1["test_reference"] is True
    assert run1["test_f1_macro"] == run2["test_f1_macro"]


def test_test_set_isolation_and_reference_tag(sample_dataset_and_split):
    """Verify that test scores are marked as reference only and not mixed into validation scores."""
    df, split_info = sample_dataset_and_split

    run = evaluate_single_run("toy", "Decision Tree", 42, df, "target", split_info)

    assert "test_reference" in run
    assert run["test_reference"] is True
    # Validation metrics are distinct from test metrics
    assert "val_f1_macro" in run
    assert "test_f1_macro" in run


def test_aggregation_math():
    """Verify mean, std, 95% CI, ranks, and best model identification."""
    data = [
        {"dataset": "d1", "model": "M1", "seed": 42, "val_f1_macro": 0.80, "val_accuracy": 0.80, "val_precision_macro": 0.80, "val_recall_macro": 0.80, "train_time_sec": 0.1, "predict_time_sec": 0.01, "test_f1_macro": 0.78, "test_accuracy": 0.78},
        {"dataset": "d1", "model": "M1", "seed": 123, "val_f1_macro": 0.84, "val_accuracy": 0.84, "val_precision_macro": 0.84, "val_recall_macro": 0.84, "train_time_sec": 0.1, "predict_time_sec": 0.01, "test_f1_macro": 0.80, "test_accuracy": 0.80},
        {"dataset": "d1", "model": "M2", "seed": 42, "val_f1_macro": 0.90, "val_accuracy": 0.90, "val_precision_macro": 0.90, "val_recall_macro": 0.90, "train_time_sec": 0.2, "predict_time_sec": 0.02, "test_f1_macro": 0.88, "test_accuracy": 0.88},
        {"dataset": "d1", "model": "M2", "seed": 123, "val_f1_macro": 0.92, "val_accuracy": 0.92, "val_precision_macro": 0.92, "val_recall_macro": 0.92, "train_time_sec": 0.2, "predict_time_sec": 0.02, "test_f1_macro": 0.90, "test_accuracy": 0.90},
    ]
    df = pd.DataFrame(data)
    agg = compute_aggregations(df, persist=False)

    rec_m1 = next(r for r in agg["records"] if r["model"] == "M1")
    rec_m2 = next(r for r in agg["records"] if r["model"] == "M2")

    # M1 mean = (0.80 + 0.84) / 2 = 0.82
    assert np.isclose(rec_m1["mean_val_f1"], 0.82)
    # M2 mean = (0.90 + 0.92) / 2 = 0.91
    assert np.isclose(rec_m2["mean_val_f1"], 0.91)

    # Ranking for d1: M2 should be rank 1, M1 rank 2
    d1_summary = agg["dataset_summaries"][0]
    assert d1_summary["best_model"] == "M2"
    assert d1_summary["worst_model"] == "M1"
    assert np.isclose(d1_summary["spread"], 0.09)  # 0.91 - 0.82 = 0.09


def test_average_ranks_sum_and_fractional_wins_on_baseline():
    """Verify that mean ranks sum to n_models*(n_models+1)/2 and wins sum to n_datasets with ties."""
    from app.services.phase2_benchmark import load_baseline_results, compute_aggregations
    df = load_baseline_results()
    assert not df.empty, "baseline.parquet must exist and contain runs"

    agg = compute_aggregations(df, persist=False)
    n_models = len(agg["model_summaries"])
    n_datasets = len(agg["dataset_summaries"])

    # 1. Total wins must equal n_datasets (fractional split on ties)
    total_wins = sum(m["win_count"] for m in agg["model_summaries"])
    assert np.isclose(total_wins, n_datasets, atol=1e-3), f"Total wins {total_wins} != {n_datasets}"
    assert np.isclose(agg["total_wins"], n_datasets), f"Reported total wins {agg['total_wins']} != {n_datasets}"

    # 2. Mean ranks across all models must sum to n_models*(n_models+1)/2 (21 for 6 models)
    expected_sum = n_models * (n_models + 1) / 2.0
    sum_mean_ranks = sum(m["mean_rank"] for m in agg["model_summaries"])
    assert np.isclose(sum_mean_ranks, expected_sum, atol=1e-3), f"Sum of mean ranks {sum_mean_ranks} != {expected_sum}"

    # 3. For every individual dataset, ranks must sum to n_models*(n_models+1)/2
    for ds in agg["dataset_summaries"]:
        ds_ranks_sum = sum(ds["model_ranks"].values())
        assert np.isclose(ds_ranks_sum, expected_sum), f"Dataset {ds['dataset']} ranks sum {ds_ranks_sum} != {expected_sum}"

