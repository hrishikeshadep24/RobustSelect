"""Unit tests for Phase 3 perturbation engine (Step 1).

Tests strictly verify:
1. Exact changed count = round(severity * eligible).
2. Pure seeded reproducibility: same seed gives identical output & identical hash.
3. Seed derivation is deterministic and independent of model.
4. Validation and test splits are 100% untouched.
5. Label noise is train-only, and EVERY flipped label is strictly a different class.
6. Numeric-only guard skips noise and outliers with status 'N/A' on non-numeric datasets.
7. Change log records: type, severity, seed, counts changed, indices hash, before/after stats.
"""
import numpy as np
import pandas as pd
import pytest

from app.perturb.engine import (
    derive_perturbation_seed,
    compute_dataset_hash,
    perturb_missing_mcar,
    perturb_feature_noise,
    perturb_outliers,
    perturb_label_noise,
    apply_perturbation,
)
from app.services.splits import generate_stratified_splits


@pytest.fixture
def sample_dataset_and_split():
    """Generates synthetic dataset with both numeric and categorical columns."""
    np.random.seed(42)
    n = 200
    df = pd.DataFrame({
        "num1": np.random.randn(n),
        "num2": np.random.randn(n) * 3 + 2,
        "cat1": np.random.choice(["cat_A", "cat_B", "cat_C"], size=n),
        "target": np.random.choice(["class_0", "class_1", "class_2"], size=n),
    })
    tr, va, te = generate_stratified_splits(df["target"], seed=42)
    return df, tr, va, te


@pytest.fixture
def categorical_only_dataset():
    """Generates synthetic dataset with 0 numeric features."""
    np.random.seed(42)
    n = 100
    df = pd.DataFrame({
        "cat1": np.random.choice(["red", "blue"], size=n),
        "cat2": np.random.choice(["circle", "square", "triangle"], size=n),
        "target": np.random.choice(["yes", "no"], size=n),
    })
    tr, va, te = generate_stratified_splits(df["target"], seed=42)
    return df, tr, va, te


# ── 1. Deterministic Seed Derivation ──────────────────────────────────────────
def test_seed_derivation_deterministic_and_model_independent():
    s1 = derive_perturbation_seed(42, "wine-quality", "missing_mcar", 0.1)
    s2 = derive_perturbation_seed(42, "wine-quality", "missing_mcar", 0.1)
    s_diff_sev = derive_perturbation_seed(42, "wine-quality", "missing_mcar", 0.2)
    s_diff_pert = derive_perturbation_seed(42, "wine-quality", "feature_noise", 0.1)
    s_diff_ds = derive_perturbation_seed(42, "churn", "missing_mcar", 0.1)

    assert s1 == s2, "Seed must be identical for identical parameters"
    assert s1 != s_diff_sev, "Seed must differ when severity changes"
    assert s1 != s_diff_pert, "Seed must differ when perturbation changes"
    assert s1 != s_diff_ds, "Seed must differ when dataset changes"
    assert isinstance(s1, int) and s1 >= 0


# ── 2. Missing MCAR: Exact Count & Purity ─────────────────────────────────────
@pytest.mark.parametrize("severity", [0.05, 0.10, 0.20, 0.30])
def test_missing_mcar_exact_count(sample_dataset_and_split, severity):
    df, tr, va, te = sample_dataset_and_split
    total_eligible = len(tr) * 3  # num1, num2, cat1
    expected_count = int(round(severity * total_eligible))

    perturbed_df, log = perturb_missing_mcar(df, tr, "target", severity, seed=123)

    assert log["counts_changed"] == expected_count
    assert log["eligible_count"] == total_eligible
    assert log["type"] == "missing_mcar"
    assert "indices_hash" in log and log["indices_hash"] != "none"
    assert "before_after_stats" in log

    # Check exact count of NaNs in train split features
    train_feats = perturbed_df.iloc[tr][["num1", "num2", "cat1"]]
    actual_nans = int(train_feats.isna().sum().sum())
    assert actual_nans == expected_count

    # Validation and test splits must remain completely clean
    assert perturbed_df.iloc[va].equals(df.iloc[va]), "Validation set was modified!"
    assert perturbed_df.iloc[te].equals(df.iloc[te]), "Test set was modified!"
    assert perturbed_df["target"].equals(df["target"]), "Target column was modified!"


# ── 3. Feature Noise: Exact Count, Numeric Guard, Val Untouched ───────────────
@pytest.mark.parametrize("severity", [0.05, 0.10, 0.20, 0.30])
def test_feature_noise_exact_count(sample_dataset_and_split, severity):
    df, tr, va, te = sample_dataset_and_split
    total_eligible = len(tr) * 2  # num1, num2 only
    expected_count = int(round(severity * total_eligible))

    perturbed_df, log = perturb_feature_noise(df, tr, "target", severity, seed=456, noise_sigma=1.0)

    assert log["counts_changed"] == expected_count
    assert log["eligible_count"] == total_eligible
    assert log["status"] == "applied"
    assert "before_after_stats" in log

    # Categorical and target columns untouched in train
    assert perturbed_df.iloc[tr]["cat1"].equals(df.iloc[tr]["cat1"]), "Categorical column was perturbed by noise!"
    assert perturbed_df.iloc[tr]["target"].equals(df.iloc[tr]["target"]), "Target column was perturbed by noise!"

    # Validation and test splits untouched
    assert perturbed_df.iloc[va].equals(df.iloc[va]), "Validation set was modified!"
    assert perturbed_df.iloc[te].equals(df.iloc[te]), "Test set was modified!"


def test_feature_noise_numeric_only_guard(categorical_only_dataset):
    df, tr, va, te = categorical_only_dataset
    perturbed_df, log = perturb_feature_noise(df, tr, "target", severity=0.2, seed=789)

    assert log["status"] == "N/A"
    assert log["counts_changed"] == 0
    assert log["reason"] == "zero_numeric_features"
    assert perturbed_df.equals(df), "DataFrame should be completely untouched when 0 numeric features"


# ── 4. Outliers: Exact Count, Numeric Guard, Val Untouched ────────────────────
@pytest.mark.parametrize("severity", [0.05, 0.10, 0.20, 0.30])
def test_outliers_exact_count(sample_dataset_and_split, severity):
    df, tr, va, te = sample_dataset_and_split
    total_eligible = len(tr) * 2  # num1, num2
    expected_count = int(round(severity * total_eligible))

    perturbed_df, log = perturb_outliers(df, tr, "target", severity, seed=999, outlier_k=5.0)

    assert log["counts_changed"] == expected_count
    assert log["eligible_count"] == total_eligible
    assert log["status"] == "applied"

    # Val & test untouched
    assert perturbed_df.iloc[va].equals(df.iloc[va]), "Validation set was modified!"
    assert perturbed_df.iloc[te].equals(df.iloc[te]), "Test set was modified!"


def test_outliers_numeric_only_guard(categorical_only_dataset):
    df, tr, va, te = categorical_only_dataset
    perturbed_df, log = perturb_outliers(df, tr, "target", severity=0.2, seed=789)

    assert log["status"] == "N/A"
    assert log["counts_changed"] == 0
    assert perturbed_df.equals(df)


# ── 5. Label Noise: Train-Only & Always Different Class ───────────────────────
@pytest.mark.parametrize("severity", [0.05, 0.10, 0.20])
def test_label_noise_exact_count_and_different_class(sample_dataset_and_split, severity):
    df, tr, va, te = sample_dataset_and_split
    total_eligible = len(tr)
    expected_count = int(round(severity * total_eligible))

    perturbed_df, log = perturb_label_noise(df, tr, "target", severity, seed=321)

    assert log["counts_changed"] == expected_count
    assert log["eligible_count"] == total_eligible

    # Inspect all changed labels in training set
    old_labels = df.iloc[tr]["target"].values
    new_labels = perturbed_df.iloc[tr]["target"].values
    changed_mask = (old_labels != new_labels)

    # Every single changed label MUST be strictly different from original
    assert changed_mask.sum() == expected_count
    for old_y, new_y in zip(old_labels[changed_mask], new_labels[changed_mask]):
        assert old_y != new_y, f"Flipped label {new_y} matches original {old_y}!"

    # Features must be 100% untouched
    for feat in ["num1", "num2", "cat1"]:
        assert perturbed_df[feat].equals(df[feat]), f"Feature {feat} was modified by label noise!"

    # Val and test labels must be 100% untouched
    assert perturbed_df.iloc[va]["target"].equals(df.iloc[va]["target"]), "Validation labels were modified!"
    assert perturbed_df.iloc[te]["target"].equals(df.iloc[te]["target"]), "Test labels were modified!"


# ── 6. Deterministic Output: Same Seed gives Identical Hash ───────────────────
def test_same_seed_gives_identical_output(sample_dataset_and_split):
    df, tr, _, _ = sample_dataset_and_split

    df1, log1 = apply_perturbation(df, tr, "target", "missing_mcar", 0.1, split_seed=42, dataset_name="toy")
    df2, log2 = apply_perturbation(df, tr, "target", "missing_mcar", 0.1, split_seed=42, dataset_name="toy")

    assert log1["indices_hash"] == log2["indices_hash"]
    assert compute_dataset_hash(df1, tr) == compute_dataset_hash(df2, tr)
    assert df1.equals(df2)


# ── 7. Severity 0.0 Passthrough ───────────────────────────────────────────────
def test_severity_zero_passthrough(sample_dataset_and_split):
    df, tr, va, te = sample_dataset_and_split
    df_clean, log = apply_perturbation(df, tr, "target", "feature_noise", 0.0, split_seed=42, dataset_name="toy")

    assert log["counts_changed"] == 0
    assert log["status"] == "clean_baseline"
    assert df_clean.equals(df)
