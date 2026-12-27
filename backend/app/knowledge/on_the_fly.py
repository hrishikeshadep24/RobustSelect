"""Phase 5: On-The-Fly Model Prior Recommendation for arbitrary CSV datasets."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from ..core.logging_config import get_logger
from .builder import PERTURBATIONS, MODELS
from .recommender import PriorRecommendationEngine

logger = get_logger(__name__)


def compute_csv_metafeatures(
    csv_path: Path | str,
    target_col: str,
    max_proxy_rows: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Extracts meta-features from an arbitrary CSV file on the fly."""
    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(f"CSV file not found: {p}")

    from app.api.v1.endpoints.user_datasets import load_dataframe_from_path
    df, _, _ = load_dataframe_from_path(p)
    if target_col not in df.columns:
        raise ValueError(f"Target column '{target_col}' not found in CSV columns: {list(df.columns)}")

    X = df.drop(columns=[target_col])
    y = df[target_col]

    n_samples = len(df)
    n_features = len(X.columns)

    numeric_cols = [c for c in X.columns if pd.api.types.is_numeric_dtype(X[c])]
    categorical_cols = [c for c in X.columns if c not in numeric_cols]
    numeric_ratio = float(len(numeric_cols) / n_features) if n_features > 0 else 0.0

    val_counts = y.value_counts()
    imbalance_ratio = float(val_counts.max() / max(1, val_counts.min()))
    missing_pct = float(X.isna().sum().sum() / (n_samples * n_features)) if (n_samples * n_features) > 0 else 0.0

    if len(numeric_cols) > 0:
        X_num = X[numeric_cols].apply(pd.to_numeric, errors="coerce")
        imputer = SimpleImputer(strategy="median")
        X_num_imp = imputer.fit_transform(X_num)

        skews = [float(abs(stats.skew(X_num_imp[:, j]))) for j in range(X_num_imp.shape[1])]
        kurts = [float(stats.kurtosis(X_num_imp[:, j])) for j in range(X_num_imp.shape[1])]
        mean_skew = float(np.mean(skews))
        mean_kurt = float(np.mean(kurts))

        if len(numeric_cols) > 1:
            corr_mat = np.corrcoef(X_num_imp, rowvar=False)
            np.fill_diagonal(corr_mat, 0.0)
            corr_mat = np.nan_to_num(corr_mat, nan=0.0)
            triu_idx = np.triu_indices_from(corr_mat, k=1)
            mean_corr = float(np.mean(np.abs(corr_mat[triu_idx]))) if len(triu_idx[0]) > 0 else 0.0
        else:
            mean_corr = 0.0
    else:
        mean_skew = np.nan
        mean_kurt = np.nan
        mean_corr = np.nan

    # Difficulty proxy on subsample if large
    if n_samples > max_proxy_rows:
        sub_idx = np.random.RandomState(seed).choice(n_samples, size=max_proxy_rows, replace=False)
        X_sub = X.iloc[sub_idx]
        y_sub = y.iloc[sub_idx]
    else:
        X_sub = X
        y_sub = y

    transformers = []
    if numeric_cols:
        transformers.append(("num", Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]), numeric_cols))
    if categorical_cols:
        transformers.append(("cat", Pipeline([
            ("imp", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), categorical_cols))

    preproc = ColumnTransformer(transformers=transformers)
    try:
        X_proc = preproc.fit_transform(X_sub)
        cv = StratifiedKFold(n_splits=min(5, max(2, val_counts.min())), shuffle=True, random_state=seed)
        lr_scores = cross_val_score(LogisticRegression(max_iter=300, random_state=seed), X_proc, y_sub, cv=cv, scoring="f1_macro")
        dt_scores = cross_val_score(DecisionTreeClassifier(max_depth=10, random_state=seed), X_proc, y_sub, cv=cv, scoring="f1_macro")
        diff_proxy = float((np.mean(lr_scores) + np.mean(dt_scores)) / 2.0)
    except Exception as e:
        logger.warning(f"Error computing difficulty proxy on CSV: {e}; using 0.5")
        diff_proxy = 0.5

    return {
        "dataset": p.stem,
        "csv_path": str(p),
        "target_col": target_col,
        "n_samples": int(n_samples),
        "n_features": int(n_features),
        "numeric_ratio": round(numeric_ratio, 4),
        "imbalance_ratio": round(imbalance_ratio, 4),
        "missing_pct_overall": round(missing_pct, 4),
        "mean_abs_skewness": None if np.isnan(mean_skew) else round(mean_skew, 4),
        "mean_kurtosis": None if np.isnan(mean_kurt) else round(mean_kurt, 4),
        "mean_abs_pairwise_corr": None if np.isnan(mean_corr) else round(mean_corr, 4),
        "difficulty_proxy": round(diff_proxy, 4),
    }


def recommend_for_csv(
    engine: PriorRecommendationEngine,
    csv_path: Path | str,
    target_col: str,
    perturbation: str | None = None,
    lmbda: float = 0.5,
) -> dict[str, Any]:
    """Generates prior model recommendations, nearest KB neighbors, OOD flag, and confidence for an arbitrary CSV."""
    from .unseen_prep import compute_kb_max_loo_nn_distance
    meta = compute_csv_metafeatures(csv_path, target_col)
    perts = [perturbation] if perturbation else PERTURBATIONS

    max_loo_dist = compute_kb_max_loo_nn_distance(engine)
    query_std = engine.transform_query_metafeatures(meta)
    distances = engine.compute_distances_to_kb(query_std)
    nearest_3 = distances[:3]
    min_dist = nearest_3[0]["distance"]
    is_ood = min_dist > max_loo_dist

    ood_flag = (
        f"OUT-OF-DISTRIBUTION (nearest neighbor dist {min_dist:.2f} > KB max LOO {max_loo_dist:.2f}; historical knowledge may be misleading)"
        if is_ood
        else f"IN-DISTRIBUTION (nearest neighbor dist {min_dist:.2f} <= KB max LOO {max_loo_dist:.2f})"
    )

    recs = {}
    for p in perts:
        rec = engine.recommend(meta, p, lmbda=lmbda, k_neighbors=3)

        # Dynamic confidence reason
        kb_ds_stats_p = engine.df_ds_stats[engine.df_ds_stats["perturbation"] == p].set_index(["dataset", "model"])["robustness_score"].to_dict()
        top_model_sim = rec["recommended_ranking"][0]
        neighbor_top_models = []
        for n_info in nearest_3:
            d_n = n_info["dataset"]
            n_scores = {m: kb_ds_stats_p.get((d_n, m), 0.0) for m in MODELS}
            if n_scores:
                neighbor_top_models.append(max(n_scores.keys(), key=lambda m: n_scores[m]))

        agree_count = neighbor_top_models.count(top_model_sim)
        agreement_pct = round((agree_count / max(1, len(neighbor_top_models))) * 100, 1)

        conf_label = "Low"
        conf_reason = (
            f"Confidence capped at Low: Nested LODO finds no evidence that similarity improves on a global prior. "
            f"{'OOD dataset.' if is_ood else 'In-distribution.'} Nearest neighbors show {agreement_pct}% consensus on '{top_model_sim}'."
        )

        rec["confidence_label"] = conf_label
        rec["confidence_reason"] = conf_reason
        recs[p] = rec

    return {
        "meta_features": meta,
        "nearest_kb_neighbors": nearest_3,
        "is_ood": is_ood,
        "ood_flag": ood_flag,
        "recommendations": recs,
    }
