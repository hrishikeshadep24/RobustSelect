"""Dataset splitting protocol: Stratified 60/20/20 train/val/test across fixed seeds.

Saves indices to results/phase2/splits/ so that all downstream experimental phases
(Phases 2-7) reuse identical splits for zero leakage and perfect reproducibility.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

DEFAULT_SEEDS = [42, 123, 456, 789, 1001]
DEFAULT_RATIOS = {"train": 0.60, "val": 0.20, "test": 0.20}


def generate_stratified_splits(
    y: pd.Series | np.ndarray,
    train_ratio: float = 0.60,
    val_ratio: float = 0.20,
    test_ratio: float = 0.20,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generates strictly stratified train, val, test indices.

    Ratios must sum to 1.0.
    1. First split separates Train (60%) and Temp (40%).
    2. Second split divides Temp equally into Val (20%) and Test (20%).
    """
    total_ratio = train_ratio + val_ratio + test_ratio
    if not np.isclose(total_ratio, 1.0):
        raise ValueError(f"Split ratios must sum to 1.0, got {total_ratio}")

    n_samples = len(y)
    indices = np.arange(n_samples)
    y_arr = np.asarray(y)

    # Convert y to string/int categories to handle mixed or float target labels cleanly
    y_cat = pd.Series(y_arr).astype(str).values

    # Check if any class has fewer than 2 instances (for small datasets like glass)
    class_counts = pd.Series(y_cat).value_counts()
    min_count = class_counts.min()

    # If min class count < 2 (stratification impossible), fallback to non-stratified seeded split
    stratify_1 = y_cat if min_count >= 2 else None

    # Step 1: Split into Train (train_ratio) and Temp (val_ratio + test_ratio)
    temp_ratio = val_ratio + test_ratio
    train_idx, temp_idx = train_test_split(
        indices,
        test_size=temp_ratio,
        random_state=seed,
        stratify=stratify_1,
        shuffle=True,
    )

    # Step 2: Split Temp into Val and Test
    # In temp, fraction that should be test is test_ratio / (val_ratio + test_ratio) = 0.50
    test_share_of_temp = test_ratio / temp_ratio
    y_temp = y_cat[temp_idx]
    temp_counts = pd.Series(y_temp).value_counts()
    stratify_2 = y_temp if temp_counts.min() >= 2 else None

    val_sub_idx, test_sub_idx = train_test_split(
        np.arange(len(temp_idx)),
        test_size=test_share_of_temp,
        random_state=seed,
        stratify=stratify_2,
        shuffle=True,
    )

    val_idx = temp_idx[val_sub_idx]
    test_idx = temp_idx[test_sub_idx]

    return np.sort(train_idx), np.sort(val_idx), np.sort(test_idx)


def get_splits_dir() -> Path:
    """Returns the persistent directory for Phase 2 splits."""
    from app.core.config import settings
    d = settings.results_dir / "phase2" / "splits"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_split_filepath(dataset_name: str, seed: int, splits_dir: Path | None = None) -> Path:
    """Returns the exact path for a dataset split file."""
    d = splits_dir or get_splits_dir()
    return d / f"{dataset_name}_seed_{seed}.json"


def save_split(
    dataset_name: str,
    seed: int,
    train_indices: np.ndarray | list[int],
    val_indices: np.ndarray | list[int],
    test_indices: np.ndarray | list[int],
    splits_dir: Path | None = None,
) -> Path:
    """Saves split indices as JSON for reproducibility."""
    fpath = get_split_filepath(dataset_name, seed, splits_dir)
    data = {
        "dataset": dataset_name,
        "seed": seed,
        "ratios": DEFAULT_RATIOS,
        "n_samples": int(len(train_indices) + len(val_indices) + len(test_indices)),
        "n_train": int(len(train_indices)),
        "n_val": int(len(val_indices)),
        "n_test": int(len(test_indices)),
        "train_indices": [int(x) for x in train_indices],
        "val_indices": [int(x) for x in val_indices],
        "test_indices": [int(x) for x in test_indices],
    }
    fpath.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return fpath


def load_split(dataset_name: str, seed: int, splits_dir: Path | None = None) -> dict[str, Any]:
    """Loads split indices from persistent storage."""
    fpath = get_split_filepath(dataset_name, seed, splits_dir)
    if not fpath.exists():
        raise FileNotFoundError(f"Split file not found: {fpath}")
    return json.loads(fpath.read_text(encoding="utf-8"))


def ensure_splits_for_dataset(
    dataset_name: str,
    y: pd.Series | np.ndarray,
    seeds: list[int] | None = None,
    splits_dir: Path | None = None,
) -> dict[int, dict[str, list[int]]]:
    """Ensures splits exist for all specified seeds, creating them if missing."""
    target_seeds = seeds or DEFAULT_SEEDS
    splits_by_seed = {}

    for s in target_seeds:
        fpath = get_split_filepath(dataset_name, s, splits_dir)
        if fpath.exists():
            splits_by_seed[s] = load_split(dataset_name, s, splits_dir)
        else:
            tr_idx, va_idx, te_idx = generate_stratified_splits(y, seed=s)
            save_split(dataset_name, s, tr_idx, va_idx, te_idx, splits_dir)
            splits_by_seed[s] = load_split(dataset_name, s, splits_dir)

    return splits_by_seed
