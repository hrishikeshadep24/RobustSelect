"""Tests for Step 2: Stratified 60/20/20 train/val/test splits and zero-leakage storage."""
import numpy as np
import pandas as pd
import pytest
from app.services.splits import (
    generate_stratified_splits,
    save_split,
    load_split,
    ensure_splits_for_dataset,
    DEFAULT_SEEDS,
)


def test_splits_no_overlap_and_full_coverage():
    """Verify that train, val, and test indices are strictly disjoint and cover all rows."""
    n_samples = 500
    y = np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3])

    tr, va, te = generate_stratified_splits(y, seed=42)

    # 1. Check lengths (60/20/20 of 500 = 300, 100, 100)
    assert len(tr) == 300, f"Expected 300 train rows, got {len(tr)}"
    assert len(va) == 100, f"Expected 100 val rows, got {len(va)}"
    assert len(te) == 100, f"Expected 100 test rows, got {len(te)}"

    # 2. Check pairwise disjointness
    assert len(set(tr) & set(va)) == 0, "Train and Val overlap detected!"
    assert len(set(tr) & set(te)) == 0, "Train and Test overlap detected!"
    assert len(set(va) & set(te)) == 0, "Val and Test overlap detected!"

    # 3. Check union covers all indices
    all_indices = set(tr) | set(va) | set(te)
    assert all_indices == set(range(n_samples)), "Union of splits does not equal sample space!"


def test_stratification_preserves_class_distribution():
    """Verify that class ratios across train, val, and test closely match the parent dataset."""
    n_samples = 1000
    # Imbalanced 80/20 split
    y = np.array([0] * 800 + [1] * 200)

    tr, va, te = generate_stratified_splits(y, seed=123)

    p_orig = np.mean(y == 1)
    p_train = np.mean(y[tr] == 1)
    p_val = np.mean(y[va] == 1)
    p_test = np.mean(y[te] == 1)

    assert np.isclose(p_train, p_orig, atol=0.02), f"Train class ratio {p_train} differs from orig {p_orig}"
    assert np.isclose(p_val, p_orig, atol=0.02), f"Val class ratio {p_val} differs from orig {p_orig}"
    assert np.isclose(p_test, p_orig, atol=0.02), f"Test class ratio {p_test} differs from orig {p_orig}"


def test_save_and_load_split_persistence(tmp_path):
    """Verify that split serialization and deserialization preserves exact indices."""
    tr = np.array([0, 2, 4, 6])
    va = np.array([1, 5])
    te = np.array([3, 7])

    save_split("test_ds", 42, tr, va, te, splits_dir=tmp_path)
    loaded = load_split("test_ds", 42, splits_dir=tmp_path)

    assert loaded["dataset"] == "test_ds"
    assert loaded["seed"] == 42
    assert loaded["train_indices"] == [0, 2, 4, 6]
    assert loaded["val_indices"] == [1, 5]
    assert loaded["test_indices"] == [3, 7]


def test_seeds_produce_distinct_reproducible_splits():
    """Verify different seeds produce different permutations, but same seed is 100% deterministic."""
    y = np.random.choice([0, 1, 2], size=300)

    # Determinism
    tr1, va1, te1 = generate_stratified_splits(y, seed=42)
    tr2, va2, te2 = generate_stratified_splits(y, seed=42)
    assert np.array_equal(tr1, tr2)
    assert np.array_equal(va1, va2)
    assert np.array_equal(te1, te2)

    # Variation across seeds
    tr_other, _, _ = generate_stratified_splits(y, seed=123)
    assert not np.array_equal(tr1, tr_other), "Different seeds should produce different splits"
