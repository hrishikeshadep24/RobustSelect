"""Phase 5: Unseen Datasets Preparation (adult and letter).

STRICT ISOLATION PROTOCOL:
- Saves stratified 60/20/20 splits for seeds [42, 123, 456, 789, 1001] to results/phase5/unseen_splits/.
- Test labels and test features are NEVER read or touched for any computation in Phase 5.
- Meta-features computed exclusively from TRAIN (60%) + VAL (20%) rows.
- Difficulty proxy computed exclusively on TRAIN split via 5-fold cross-validation.
- Computes distances to KB, weights = softmax(-distance), OOD guard,
  P_global, P_sim, P_blend (with chosen lambda from KB-wide LODO),
  confidence label with reasons, evidence table, and programmatic explanations.
"""
from __future__ import annotations

import json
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

from ..core.config import settings
from ..core.logging_config import get_logger
from ..services.dataset_loader import load_dataset
from ..services.splits import generate_stratified_splits
from .builder import KB_DATASETS, MODELS, PERTURBATIONS, UNSEEN_DATASETS
from .recommender import PriorRecommendationEngine, _softmax

logger = get_logger(__name__)

SEEDS = [42, 123, 456, 789, 1001]


def compute_kb_max_loo_nn_distance(engine: PriorRecommendationEngine) -> float:
    """Computes the maximum leave-one-out nearest-neighbor distance among the 8 KB datasets."""
    kb_names = list(engine.df_std_kb.index)
    loo_nn_dists = []
    for d_name in kb_names:
        row = engine.df_std_kb.loc[d_name]
        dists = []
        for other in kb_names:
            if other == d_name:
                continue
            other_row = engine.df_std_kb.loc[other]
            valid_mask = row.notna() & other_row.notna()
            k_avail = int(valid_mask.sum())
            if k_avail > 0:
                raw_d = float(np.sqrt(np.sum((row[valid_mask] - other_row[valid_mask]) ** 2)))
                rescaled_d = raw_d * float(np.sqrt(9.0 / k_avail))
                dists.append(rescaled_d)
        if dists:
            loo_nn_dists.append(min(dists))

    max_dist = float(max(loo_nn_dists)) if loo_nn_dists else 5.0
    return round(max_dist, 4)


def create_unseen_splits(
    output_dir: Path | None = None,
) -> dict[str, dict[int, dict[str, Any]]]:
    """
    Creates stratified 60/20/20 splits for adult and letter across seeds [42, 123, 456, 789, 1001]
    and saves split index files to results/phase5/unseen_splits/.
    Test split indices are persisted for future Phase 6/7 evaluations but NEVER read or used in Phase 5.
    """
    out_dir = output_dir or (settings.results_dir / "phase5" / "unseen_splits")
    out_dir.mkdir(parents=True, exist_ok=True)

    splits_meta = {}
    for ds_name in UNSEEN_DATASETS:
        loaded = load_dataset(ds_name)
        if loaded is None:
            raise FileNotFoundError(f"Failed to load unseen dataset {ds_name}")

        df = loaded["df"]
        target_col = loaded["target_col"]
        y = df[target_col]

        splits_meta[ds_name] = {}
        for s in SEEDS:
            train_idx, val_idx, test_idx = generate_stratified_splits(y, seed=s)
            split_dict = {
                "dataset": ds_name,
                "seed": s,
                "train_indices": train_idx.tolist(),
                "val_indices": val_idx.tolist(),
                "test_indices": test_idx.tolist(),
                "counts": {
                    "train": len(train_idx),
                    "val": len(val_idx),
                    "test": len(test_idx),
                    "total": len(df),
                },
            }
            split_file = out_dir / f"{ds_name}_seed_{s}.json"
            with open(split_file, "w", encoding="utf-8") as f:
                json.dump(split_dict, f, indent=2)

            splits_meta[ds_name][s] = split_dict

    logger.info(f"Unseen splits created for {UNSEEN_DATASETS} across {len(SEEDS)} seeds in {out_dir}")
    return splits_meta


def compute_unseen_metafeatures(
    dataset_name: str,
    seed: int = 42,
) -> dict[str, Any]:
    """
    Computes meta-features strictly on TRAIN (60%) + VAL (20%) rows.
    Difficulty proxy is evaluated by 5-fold CV strictly on TRAIN rows.
    The TEST set (20%) is completely excluded.
    """
    if dataset_name not in UNSEEN_DATASETS:
        raise ValueError(f"Dataset {dataset_name} is not in UNSEEN_DATASETS {UNSEEN_DATASETS}")

    loaded = load_dataset(dataset_name)
    if loaded is None:
        raise FileNotFoundError(f"Failed to load unseen dataset {dataset_name}")

    df = loaded["df"]
    target_col = loaded["target_col"]
    X = df.drop(columns=[target_col])
    y = df[target_col]

    train_idx, val_idx, test_idx = generate_stratified_splits(y, seed=seed)

    # Strictly Train + Val only
    train_val_idx = np.concatenate([train_idx, val_idx])
    X_train_val = X.iloc[train_val_idx].reset_index(drop=True)
    y_train_val = y.iloc[train_val_idx].reset_index(drop=True)

    n_samples = len(X_train_val)
    n_features = len(X_train_val.columns)

    numeric_cols = [c for c in X_train_val.columns if pd.api.types.is_numeric_dtype(X_train_val[c])]
    categorical_cols = [c for c in X_train_val.columns if c not in numeric_cols]
    numeric_ratio = float(len(numeric_cols) / n_features) if n_features > 0 else 0.0

    val_counts = y_train_val.value_counts()
    imbalance_ratio = float(val_counts.max() / max(1, val_counts.min()))
    missing_pct = float(X_train_val.isna().sum().sum() / (n_samples * n_features)) if (n_samples * n_features) > 0 else 0.0

    if len(numeric_cols) > 0:
        X_num = X_train_val[numeric_cols].apply(pd.to_numeric, errors="coerce")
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

    # Difficulty proxy: evaluated strictly on the TRAIN partition (60% split) via 5-fold CV
    X_train = X.iloc[train_idx].reset_index(drop=True)
    y_train = y.iloc[train_idx].reset_index(drop=True)

    # Subsample train for proxy if very large
    if len(X_train) > 2000:
        sub_sample_idx = np.random.RandomState(seed).choice(len(X_train), size=2000, replace=False)
        X_tr_sub = X_train.iloc[sub_sample_idx]
        y_tr_sub = y_train.iloc[sub_sample_idx]
    else:
        X_tr_sub = X_train
        y_tr_sub = y_train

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
        X_proc = preproc.fit_transform(X_tr_sub)
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        lr_f1 = float(np.mean(cross_val_score(LogisticRegression(max_iter=300, random_state=seed), X_proc, y_tr_sub, cv=cv, scoring="f1_macro")))
        dt_f1 = float(np.mean(cross_val_score(DecisionTreeClassifier(max_depth=10, random_state=seed), X_proc, y_tr_sub, cv=cv, scoring="f1_macro")))
        diff_proxy = float((lr_f1 + dt_f1) / 2.0)
    except Exception as e:
        logger.warning(f"Proxy evaluation failed for {dataset_name}: {e}; using 0.70")
        diff_proxy = 0.70

    return {
        "dataset": dataset_name,
        "n_samples": int(n_samples),
        "n_features": int(n_features),
        "numeric_ratio": round(numeric_ratio, 4),
        "imbalance_ratio": round(imbalance_ratio, 4),
        "missing_pct_overall": round(missing_pct, 4),
        "mean_abs_skewness": None if np.isnan(mean_skew) else round(mean_skew, 4),
        "mean_kurtosis": None if np.isnan(mean_kurt) else round(mean_kurt, 4),
        "mean_abs_pairwise_corr": None if np.isnan(mean_corr) else round(mean_corr, 4),
        "difficulty_proxy": round(diff_proxy, 4),
        "split_evaluated": "TRAIN (60%) + VAL (20%) rows only",
        "difficulty_proxy_evaluated_on": "TRAIN (60%) split only via 5-fold CV",
        "test_set_touched": False,
        "methodology_limitation": "Unseen meta-features computed on Train+Val only (80%); KB meta-features were computed on full data in Phase 1.",
    }


def prepare_unseen_datasets(
    engine: PriorRecommendationEngine,
    lodo_best_lambda: float = 0.25,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """
    Computes TRAIN+VAL meta-features, nearest KB neighbors, weights = softmax(-distance),
    OOD guard, P_global, P_sim, P_blend, confidence labels, and evidence tables for adult & letter.
    Persists to results/phase5/unseen_priors.json.
    """
    out_dir = output_dir or (settings.results_dir / "phase5")
    out_dir.mkdir(parents=True, exist_ok=True)

    # First, create and persist unseen splits
    create_unseen_splits(out_dir / "unseen_splits")

    # Compute max LOO NN distance among KB datasets
    max_loo_dist = compute_kb_max_loo_nn_distance(engine)

    results = {}
    for ds_name in UNSEEN_DATASETS:
        meta = compute_unseen_metafeatures(ds_name, seed=42)
        query_std = engine.transform_query_metafeatures(meta)
        all_dists = engine.compute_distances_to_kb(query_std)
        top3_neighbors = all_dists[:3]

        nn_dists = np.array([n["distance"] for n in top3_neighbors])
        nn_weights = _softmax(-nn_dists, tau=1.0)
        top3_with_weights = [
            {
                "dataset": n["dataset"],
                "distance": n["distance"],
                "weight": round(float(w), 4),
                "k_available": n["k_available"],
            }
            for n, w in zip(top3_neighbors, nn_weights)
        ]

        # OOD guard check
        min_dist = top3_neighbors[0]["distance"]
        if min_dist > max_loo_dist:
            ood_flag = "Low similarity: historical knowledge may be misleading"
            is_ood = True
        else:
            ood_flag = "In-distribution (within KB max LOO neighbor distance)"
            is_ood = False

        # Applicable perturbations
        # adult: numeric + categorical -> all 4
        # letter: numeric -> all 4
        applicable_perts = PERTURBATIONS.copy()

        pert_recommendations = {}
        for p in applicable_perts:
            rec = engine.recommend(meta, p, lmbda=lodo_best_lambda, k_neighbors=3)

            # Dynamic confidence reason computed from:
            # 1. Neighbor agreement (top model across the k=3 neighbors)
            # 2. Distance vs typical (distance to nearest neighbor vs typical/max KB LOO distance)
            # 3. LODO verdict (absence of evidence that similarity outperforms global prior)
            kb_ds_stats_p = engine.df_ds_stats[engine.df_ds_stats["perturbation"] == p].set_index(["dataset", "model"])["robustness_score"].to_dict()
            neighbor_top_models = []
            for n_info in top3_with_weights:
                d_n = n_info["dataset"]
                n_scores = {m: kb_ds_stats_p.get((d_n, m), 0.0) for m in MODELS}
                neighbor_top_models.append(max(n_scores.keys(), key=lambda m: n_scores[m]))

            top_model_sim = rec["P_sim"]
            top_model_sim = max(rec["P_sim"].keys(), key=lambda m: rec["P_sim"][m])
            top_model_glob = max(rec["P_global"].keys(), key=lambda m: rec["P_global"][m])

            agree_count = neighbor_top_models.count(top_model_sim)
            agreement_pct = round((agree_count / len(top3_with_weights)) * 100, 1)

            if is_ood:
                dist_str = f"Distance to nearest neighbor ({min_dist:.2f}) exceeds typical KB LOO distance ({max_loo_dist:.2f}) indicating an out-of-distribution dataset."
            else:
                dist_str = f"Distance to nearest neighbor ({min_dist:.2f}) is within typical KB neighbor radius ({max_loo_dist:.2f})."

            conf_label = "Low"
            neighbor_desc = ", ".join([f"{n_info['dataset']} ({m_top})" for n_info, m_top in zip(top3_with_weights, neighbor_top_models)])
            conf_reason = (
                f"Confidence capped at Low: Nested LODO finds no evidence that similarity improves on a global prior. "
                f"{dist_str} Nearest neighbors exhibit {agreement_pct}% consensus on top robust model '{top_model_sim}' "
                f"(neighbors: {neighbor_desc}), while global prior top model is '{top_model_glob}'."
            )

            # Evidence table: which neighbor contributed which robustness scores
            kb_ds_stats = kb_ds_stats_p

            evidence_table = []
            for m in MODELS:
                row_ev = {"model": m}
                for n_info in top3_with_weights:
                    d_n = n_info["dataset"]
                    score_val = kb_ds_stats.get((d_n, m), None)
                    row_ev[f"{d_n}_score"] = round(float(score_val), 4) if score_val is not None else "N/A"
                row_ev["P_global_weight"] = rec["P_global"][m]
                row_ev["P_sim_weight"] = rec["P_sim"][m]
                row_ev["P_blend_weight"] = rec["P_blend"][m]
                evidence_table.append(row_ev)

            # Programmatic explanation per model
            explanations = {}
            for m in MODELS:
                score_glob = rec["P_global"][m]
                score_sim = rec["P_sim"][m]
                score_blend = rec["P_blend"][m]
                rk = rec["model_ranks"][m]
                explanations[m] = (
                    f"Model '{m}' ranked #{rk} under {p} (prior weight = {score_blend:.4f}). "
                    f"Global robustness probability = {score_glob:.4f}; "
                    f"Similarity-weighted probability from neighbors ({', '.join([n['dataset'] for n in top3_with_weights])}) = {score_sim:.4f}."
                )

            pert_recommendations[p] = {
                "top_recommended_model": rec["recommended_ranking"][0],
                "recommended_ranking": rec["recommended_ranking"],
                "model_ranks": rec["model_ranks"],
                "P_global": rec["P_global"],
                "P_sim": rec["P_sim"],
                "P_blend": rec["P_blend"],
                "prior_weights": rec["prior_weights"],
                "confidence_label": conf_label,
                "confidence_reason": conf_reason,
                "evidence_table": evidence_table,
                "model_explanations": explanations,
            }

        results[ds_name] = {
            "dataset": ds_name,
            "meta_features": meta,
            "applicable_perturbations": applicable_perts,
            "nearest_kb_neighbors": top3_with_weights,
            "ood_guard": {
                "is_ood": is_ood,
                "ood_flag": ood_flag,
                "min_neighbor_distance": min_dist,
                "kb_max_loo_distance": max_loo_dist,
            },
            "chosen_lambda": lodo_best_lambda,
            "perturbation_recommendations": pert_recommendations,
        }

    priors_json_path = out_dir / "unseen_priors.json"
    with open(priors_json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    logger.info(f"Unseen priors generated and saved to {priors_json_path}")
    return results
