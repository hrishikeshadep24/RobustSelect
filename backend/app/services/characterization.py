"""Dataset characterization: pure descriptive statistics, no model training for most.
The difficulty proxy (LR + DT 5-fold CV) is clearly labeled and used only for selection.
"""
from __future__ import annotations

import warnings
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from ..core.logging_config import get_logger

logger = get_logger(__name__)

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


def characterize_dataset(df: pd.DataFrame, target_col: str, name: str = "") -> dict[str, Any]:
    """Compute all characteristics on the FULL dataset before any split."""
    y = df[target_col]
    X = df.drop(columns=[target_col])

    numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = X.select_dtypes(exclude=[np.number]).columns.tolist()

    n_samples, n_features = X.shape
    n_numeric = len(numeric_cols)
    n_categorical = len(categorical_cols)
    numeric_ratio = n_numeric / n_features if n_features > 0 else 0.0

    # Classes
    class_counts = y.value_counts()
    n_classes = len(class_counts)
    class_distribution = class_counts.to_dict()
    imbalance_ratio = float(class_counts.iloc[0] / class_counts.iloc[-1])
    # Normalized class entropy (Shannon entropy / log(n_classes))
    probs = (class_counts / len(y)).values
    entropy = -np.sum(probs * np.log(probs + 1e-10))
    max_entropy = np.log(n_classes) if n_classes > 1 else 1.0
    normalized_class_entropy = float(entropy / max_entropy)

    # Missingness
    total_cells = n_samples * n_features
    missing_total = X.isnull().sum().sum()
    missing_pct_overall = float(missing_total / total_cells) if total_cells > 0 else 0.0
    per_feature_missing = X.isnull().mean()
    missing_pct_max = float(per_feature_missing.max()) if len(per_feature_missing) > 0 else 0.0
    has_natural_missing = missing_pct_overall > 0

    # Constant and duplicate rows
    n_constant_features = int((X.nunique() <= 1).sum())
    n_duplicate_rows = int(df.duplicated().sum())

    # Numeric aggregate statistics
    if n_numeric > 0:
        Xnum = X[numeric_cols].apply(pd.to_numeric, errors="coerce")
        col_means = Xnum.mean()
        col_stds = Xnum.std()
        mean_of_means = float(col_means.mean())
        mean_of_stds = float(col_stds.mean())
        # Skewness and kurtosis
        col_skew = Xnum.apply(lambda c: float(stats.skew(c.dropna())))
        col_kurt = Xnum.apply(lambda c: float(stats.kurtosis(c.dropna())))
        mean_abs_skewness = float(col_skew.abs().mean())
        mean_kurtosis = float(col_kurt.mean())
        # Correlation (pairwise, upper triangle)
        if n_numeric > 1:
            corr_matrix = Xnum.corr().abs()
            upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
            mean_abs_corr = float(upper.stack().mean())
            max_corr = float(upper.stack().max())
        else:
            mean_abs_corr = 0.0
            max_corr = 0.0
    else:
        mean_of_means = 0.0
        mean_of_stds = 0.0
        mean_abs_skewness = 0.0
        mean_kurtosis = 0.0
        mean_abs_corr = 0.0
        max_corr = 0.0

    char = {
        "name": name,
        # Size
        "n_samples": n_samples,
        "n_features": n_features,
        "n_numeric": n_numeric,
        "n_categorical": n_categorical,
        "numeric_ratio": round(numeric_ratio, 4),
        # Class structure
        "n_classes": n_classes,
        "class_distribution": {str(k): int(v) for k, v in class_distribution.items()},
        "imbalance_ratio": round(imbalance_ratio, 4),
        "normalized_class_entropy": round(normalized_class_entropy, 4),
        # Missingness
        "missing_pct_overall": round(missing_pct_overall, 4),
        "missing_pct_max_feature": round(missing_pct_max, 4),
        "has_natural_missing": has_natural_missing,
        "n_constant_features": n_constant_features,
        "n_duplicate_rows": n_duplicate_rows,
        # Statistics
        "mean_of_means": round(mean_of_means, 4),
        "mean_of_stds": round(mean_of_stds, 4),
        "mean_abs_skewness": round(mean_abs_skewness, 4),
        "mean_kurtosis": round(mean_kurtosis, 4),
        "mean_abs_pairwise_corr": round(mean_abs_corr, 4),
        "max_pairwise_corr": round(max_corr, 4),
        # Difficulty proxy (filled separately)
        "difficulty_proxy_lr_f1": None,
        "difficulty_proxy_dt_f1": None,
        "difficulty_proxy_computed": False,
    }
    return char


def compute_difficulty_proxy(df: pd.DataFrame, target_col: str,
                              subsample: int = 2000, seed: int = 42) -> dict:
    """
    DIFFICULTY PROXY ONLY — used for dataset selection, not final benchmark.
    5-fold CV macro-F1 of LR and DT (depth 5) on small fixed subsample.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.pipeline import Pipeline
    from sklearn.impute import SimpleImputer

    y = df[target_col]
    X = df.drop(columns=[target_col])

    # Simple encoding for proxy
    X_enc = X.copy()
    for col in X_enc.select_dtypes(exclude=[np.number]).columns:
        le = LabelEncoder()
        X_enc[col] = le.fit_transform(X_enc[col].astype(str).fillna("__missing__"))

    X_enc = X_enc.values.astype(float)
    y_enc = LabelEncoder().fit_transform(y.astype(str))

    # Subsample
    n = len(X_enc)
    if n > subsample:
        rng = np.random.RandomState(seed)
        idx = rng.choice(n, subsample, replace=False)
        X_enc = X_enc[idx]
        y_enc = y_enc[idx]

    # Build pipelines
    lr_pipe = Pipeline([
        ("imp", SimpleImputer(strategy="median")),
        ("sc", StandardScaler()),
        ("clf", LogisticRegression(max_iter=500, random_state=seed)),
    ])
    dt_pipe = Pipeline([
        ("imp", SimpleImputer(strategy="median")),
        ("clf", DecisionTreeClassifier(max_depth=5, random_state=seed)),
    ])

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lr_scores = cross_val_score(lr_pipe, X_enc, y_enc, cv=5,
                                    scoring="f1_macro", n_jobs=1)
        dt_scores = cross_val_score(dt_pipe, X_enc, y_enc, cv=5,
                                    scoring="f1_macro", n_jobs=1)

    return {
        "difficulty_proxy_lr_f1": round(float(lr_scores.mean()), 4),
        "difficulty_proxy_dt_f1": round(float(dt_scores.mean()), 4),
        "difficulty_proxy_computed": True,
        "difficulty_proxy_note": "5-fold CV macro-F1 on 2000-row subsample. For selection only, not final benchmark.",
    }
