"""Controlled perturbation engine for Phase 3 robustness benchmark.

Rules enforced:
1. Pure seeded functions returning (perturbed_df, change_log). No in-place modification.
2. RNG seed derived deterministically from (split_seed, dataset_name, perturbation_type, severity).
3. Independent of model.
4. Exact changed count = round(severity * eligible_cells).
5. Perturb TRAIN split only (pollution_mode='train'). Val and test splits stay untouched.
6. Numeric guards: noise and outliers skip datasets with 0 numeric features with status='N/A'.
7. Label noise flips training target labels strictly to a different class.
8. Change log records: type, severity, seed, counts changed, indices hash, before/after stats.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any
import numpy as np
import pandas as pd

from app.models.preprocessing import detect_features


def derive_perturbation_seed(
    split_seed: int,
    dataset_name: str,
    perturbation_type: str,
    severity: float,
) -> int:
    """Derives a deterministic 32-bit unsigned integer seed independent of any model."""
    raw = f"{split_seed}:{dataset_name}:{perturbation_type}:{severity:.4f}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    # 32-bit uint compatible with np.random
    return int(digest[:8], 16)


def compute_indices_hash(indices_list: list[Any]) -> str:
    """Computes SHA256 hex digest of sorted indices/coordinates."""
    serialized = json.dumps(sorted(str(x) for x in indices_list))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


def compute_dataset_hash(df: pd.DataFrame, indices: list[int] | np.ndarray) -> str:
    """Computes SHA256 hash of a dataframe slice for verifying model input parity."""
    sub = df.iloc[indices]
    # Serialize to deterministic JSON string of records
    serialized = json.dumps(sub.to_dict(orient="split"), sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


def perturb_missing_mcar(
    df: pd.DataFrame,
    train_indices: list[int] | np.ndarray,
    target_col: str,
    severity: float,
    seed: int,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Injects Missing Completely At Random (MCAR) into training feature cells.
    
    Exact count = round(severity * eligible_cells).
    Eligible cells = len(train_indices) * n_features (all columns except target).
    Validation/test sets remain completely clean.
    """
    df_out = df.copy()
    feature_cols = [c for c in df.columns if c != target_col]
    n_train = len(train_indices)
    n_feat = len(feature_cols)
    total_eligible = n_train * n_feat

    if severity <= 0.0 or total_eligible == 0:
        return df_out, {
            "type": "missing_mcar",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": total_eligible,
            "indices_hash": "none",
            "before_after_stats": {"n_nans_before": int(df.iloc[train_indices][feature_cols].isna().sum().sum()),
                                   "n_nans_after": int(df.iloc[train_indices][feature_cols].isna().sum().sum())},
            "status": "applied",
        }

    n_change = int(round(severity * total_eligible))
    rng = np.random.default_rng(seed)

    # Pick exactly n_change 1D cell indices without replacement
    chosen_flat = rng.choice(total_eligible, size=n_change, replace=False)
    
    # Map flat indices to (row_in_train, col_idx)
    row_sub_idx = chosen_flat // n_feat
    col_sub_idx = chosen_flat % n_feat

    changed_coords = []
    # Collect coordinates for fast assignment and hashing
    coords_by_col: dict[str, list[int]] = {col: [] for col in feature_cols}
    for r_idx, c_idx in zip(row_sub_idx, col_sub_idx):
        actual_row = train_indices[r_idx]
        col_name = feature_cols[c_idx]
        coords_by_col[col_name].append(actual_row)
        changed_coords.append((actual_row, col_name))

    # Pre-stats
    train_slice_before = df.iloc[train_indices][feature_cols]
    nans_before = int(train_slice_before.isna().sum().sum())

    # Apply NaNs column by column, handling nullable types properly
    for col_name, row_list in coords_by_col.items():
        if not row_list:
            continue
        # Ensure column can hold NaN (convert integer dtype to float if needed)
        if pd.api.types.is_integer_dtype(df_out[col_name]):
            df_out[col_name] = df_out[col_name].astype(float)
        elif pd.api.types.is_bool_dtype(df_out[col_name]):
            df_out[col_name] = df_out[col_name].astype(object)
        
        df_out.loc[row_list, col_name] = np.nan

    train_slice_after = df_out.iloc[train_indices][feature_cols]
    nans_after = int(train_slice_after.isna().sum().sum())

    change_log = {
        "type": "missing_mcar",
        "severity": severity,
        "seed": seed,
        "counts_changed": n_change,
        "eligible_count": total_eligible,
        "indices_hash": compute_indices_hash(changed_coords),
        "before_after_stats": {
            "n_nans_before": nans_before,
            "n_nans_after": nans_after,
            "actual_missing_fraction": round(n_change / total_eligible, 4) if total_eligible > 0 else 0.0,
        },
        "status": "applied",
    }
    return df_out, change_log


def perturb_feature_noise(
    df: pd.DataFrame,
    train_indices: list[int] | np.ndarray,
    target_col: str,
    severity: float,
    seed: int,
    noise_sigma: float = 1.0,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Injects Gaussian noise N(0, (noise_sigma * std_j)^2) into numeric feature cells.
    
    Numeric-only guard: if 0 numeric features, returns df untouched with status='N/A'.
    Exact count = round(severity * eligible_numeric_cells).
    Validation/test sets remain completely clean.
    """
    df_out = df.copy()
    numeric_cols, _ = detect_features(df, target_col)
    n_train = len(train_indices)
    n_num = len(numeric_cols)
    total_eligible = n_train * n_num

    if n_num == 0:
        return df_out, {
            "type": "feature_noise",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": 0,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "N/A",
            "reason": "zero_numeric_features",
        }

    if severity <= 0.0 or total_eligible == 0:
        return df_out, {
            "type": "feature_noise",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": total_eligible,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "applied",
        }

    n_change = int(round(severity * total_eligible))
    rng = np.random.default_rng(seed)

    # Pick exactly n_change 1D cell indices without replacement
    chosen_flat = rng.choice(total_eligible, size=n_change, replace=False)
    row_sub_idx = chosen_flat // n_num
    col_sub_idx = chosen_flat % n_num

    # Compute training std per numeric column
    train_num_before = df.iloc[train_indices][numeric_cols].astype(float)
    col_stds = train_num_before.std(axis=0).to_dict()

    # Pre-stats
    mean_before = float(train_num_before.values.mean())
    std_before = float(train_num_before.values.std())

    changed_coords = []
    # Ensure numeric columns are float in df_out
    for col in numeric_cols:
        if not pd.api.types.is_float_dtype(df_out[col]):
            df_out[col] = df_out[col].astype(float)

    # Group additions by column for vectorization
    col_cells: dict[str, list[int]] = {col: [] for col in numeric_cols}
    for r_idx, c_idx in zip(row_sub_idx, col_sub_idx):
        actual_row = train_indices[r_idx]
        col_name = numeric_cols[c_idx]
        col_cells[col_name].append(actual_row)
        changed_coords.append((actual_row, col_name))

    for col_name, row_list in col_cells.items():
        if not row_list:
            continue
        c_std = col_stds.get(col_name, 1.0)
        if np.isnan(c_std) or c_std == 0:
            c_std = 1.0
        # Sample Gaussian noise
        noise = rng.normal(loc=0.0, scale=noise_sigma * c_std, size=len(row_list))
        current_vals = df_out.loc[row_list, col_name].values
        df_out.loc[row_list, col_name] = current_vals + noise

    train_num_after = df_out.iloc[train_indices][numeric_cols].astype(float)
    mean_after = float(train_num_after.values.mean())
    std_after = float(train_num_after.values.std())

    change_log = {
        "type": "feature_noise",
        "severity": severity,
        "seed": seed,
        "counts_changed": n_change,
        "eligible_count": total_eligible,
        "indices_hash": compute_indices_hash(changed_coords),
        "before_after_stats": {
            "mean_before": round(mean_before, 4),
            "mean_after": round(mean_after, 4),
            "std_before": round(std_before, 4),
            "std_after": round(std_after, 4),
            "noise_sigma": noise_sigma,
        },
        "status": "applied",
    }
    return df_out, change_log


def perturb_outliers(
    df: pd.DataFrame,
    train_indices: list[int] | np.ndarray,
    target_col: str,
    severity: float,
    seed: int,
    outlier_k: float = 5.0,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Injects extreme outliers into numeric cells: mean_j +/- outlier_k * std_j.
    
    Numeric-only guard: if 0 numeric features, returns df untouched with status='N/A'.
    Exact count = round(severity * eligible_numeric_cells).
    Sign +/- is chosen randomly with equal probability.
    Validation/test sets remain completely clean.
    """
    df_out = df.copy()
    numeric_cols, _ = detect_features(df, target_col)
    n_train = len(train_indices)
    n_num = len(numeric_cols)
    total_eligible = n_train * n_num

    if n_num == 0:
        return df_out, {
            "type": "outlier",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": 0,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "N/A",
            "reason": "zero_numeric_features",
        }

    if severity <= 0.0 or total_eligible == 0:
        return df_out, {
            "type": "outlier",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": total_eligible,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "applied",
        }

    n_change = int(round(severity * total_eligible))
    rng = np.random.default_rng(seed)

    # Pick exactly n_change 1D cell indices without replacement
    chosen_flat = rng.choice(total_eligible, size=n_change, replace=False)
    row_sub_idx = chosen_flat // n_num
    col_sub_idx = chosen_flat % n_num

    train_num_before = df.iloc[train_indices][numeric_cols].astype(float)
    col_means = train_num_before.mean(axis=0).to_dict()
    col_stds = train_num_before.std(axis=0).to_dict()

    min_before = float(train_num_before.values.min())
    max_before = float(train_num_before.values.max())

    changed_coords = []
    # Ensure float in df_out
    for col in numeric_cols:
        if not pd.api.types.is_float_dtype(df_out[col]):
            df_out[col] = df_out[col].astype(float)

    col_cells: dict[str, list[int]] = {col: [] for col in numeric_cols}
    for r_idx, c_idx in zip(row_sub_idx, col_sub_idx):
        actual_row = train_indices[r_idx]
        col_name = numeric_cols[c_idx]
        col_cells[col_name].append(actual_row)
        changed_coords.append((actual_row, col_name))

    for col_name, row_list in col_cells.items():
        if not row_list:
            continue
        c_mean = col_means.get(col_name, 0.0)
        c_std = col_stds.get(col_name, 1.0)
        if np.isnan(c_std) or c_std == 0:
            c_std = 1.0
        
        # Sample random signs: -1 or +1
        signs = rng.choice([-1.0, 1.0], size=len(row_list))
        outlier_vals = c_mean + signs * (outlier_k * c_std)
        df_out.loc[row_list, col_name] = outlier_vals

    train_num_after = df_out.iloc[train_indices][numeric_cols].astype(float)
    min_after = float(train_num_after.values.min())
    max_after = float(train_num_after.values.max())

    change_log = {
        "type": "outlier",
        "severity": severity,
        "seed": seed,
        "counts_changed": n_change,
        "eligible_count": total_eligible,
        "indices_hash": compute_indices_hash(changed_coords),
        "before_after_stats": {
            "min_before": round(min_before, 4),
            "max_before": round(max_before, 4),
            "min_after": round(min_after, 4),
            "max_after": round(max_after, 4),
            "outlier_k": outlier_k,
        },
        "status": "applied",
    }
    return df_out, change_log


def perturb_label_noise(
    df: pd.DataFrame,
    train_indices: list[int] | np.ndarray,
    target_col: str,
    severity: float,
    seed: int,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Flips a fraction of training target labels uniformly to a DIFFERENT class.
    
    Guarantees:
    - Train labels only; validation and test labels are 100% clean.
    - Flipped labels ALWAYS flip to a different class (never to the true class).
    - Exact count = round(severity * len(train_indices)).
    - Features remain completely untouched.
    """
    df_out = df.copy()
    n_train = len(train_indices)
    total_eligible = n_train

    if severity <= 0.0 or total_eligible == 0:
        return df_out, {
            "type": "label_noise",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": total_eligible,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "applied",
        }

    n_change = int(round(severity * total_eligible))
    rng = np.random.default_rng(seed)

    # Pick exactly n_change train row indices without replacement
    chosen_sub_idx = rng.choice(n_train, size=n_change, replace=False)
    actual_rows = [train_indices[i] for i in chosen_sub_idx]

    train_labels = df.iloc[train_indices][target_col]
    unique_classes = np.array(train_labels.unique())

    if len(unique_classes) < 2:
        # Cannot flip if there is only 1 class in training data
        return df_out, {
            "type": "label_noise",
            "severity": severity,
            "seed": seed,
            "counts_changed": 0,
            "eligible_count": total_eligible,
            "indices_hash": "none",
            "before_after_stats": {},
            "status": "N/A",
            "reason": "single_class_target",
        }

    dist_before = {str(k): int(v) for k, v in train_labels.value_counts().items()}

    # For each selected row, flip to a different random class
    for r in actual_rows:
        current_y = df_out.loc[r, target_col]
        # Valid alternatives: all classes except current_y
        alt_classes = [c for c in unique_classes if c != current_y]
        new_y = rng.choice(alt_classes)
        df_out.loc[r, target_col] = new_y

    dist_after = {str(k): int(v) for k, v in df_out.iloc[train_indices][target_col].value_counts().items()}

    change_log = {
        "type": "label_noise",
        "severity": severity,
        "seed": seed,
        "counts_changed": n_change,
        "eligible_count": total_eligible,
        "indices_hash": compute_indices_hash(actual_rows),
        "before_after_stats": {
            "class_distribution_before": dist_before,
            "class_distribution_after": dist_after,
            "n_classes": len(unique_classes),
        },
        "status": "applied",
    }
    return df_out, change_log


def apply_perturbation(
    df: pd.DataFrame,
    train_indices: list[int] | np.ndarray,
    target_col: str,
    perturbation_type: str,
    severity: float,
    split_seed: int,
    dataset_name: str,
    noise_sigma: float = 1.0,
    outlier_k: float = 5.0,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Master dispatcher that derives deterministic seed and executes perturbation."""
    if severity == 0.0:
        return df.copy(), {
            "type": perturbation_type,
            "severity": 0.0,
            "seed": split_seed,
            "counts_changed": 0,
            "eligible_count": 0,
            "indices_hash": "severity_0_clean",
            "before_after_stats": {},
            "status": "clean_baseline",
        }

    seed = derive_perturbation_seed(split_seed, dataset_name, perturbation_type, severity)

    if perturbation_type == "missing_mcar":
        return perturb_missing_mcar(df, train_indices, target_col, severity, seed)
    elif perturbation_type == "feature_noise":
        return perturb_feature_noise(df, train_indices, target_col, severity, seed, noise_sigma=noise_sigma)
    elif perturbation_type == "outlier":
        return perturb_outliers(df, train_indices, target_col, severity, seed, outlier_k=outlier_k)
    elif perturbation_type == "label_noise":
        return perturb_label_noise(df, train_indices, target_col, severity, seed)
    else:
        raise ValueError(f"Unknown perturbation type: {perturbation_type}")
