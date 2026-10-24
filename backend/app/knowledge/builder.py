"""Phase 5: Knowledge Base Builder with Strict Isolation Enforcement.

Aggregates historical robustness observations from Phase 2 (clean baseline)
and Phase 3 (controlled perturbations) over the 8 Knowledge Base datasets only.
Unseen datasets (adult, letter) are strictly forbidden from entering this table.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from ..core.config import settings
from ..core.logging_config import get_logger

logger = get_logger(__name__)

KB_DATASETS = [
    "wine-quality",
    "mushroom",
    "churn",
    "glass",
    "sonar",
    "optdigits",
    "banknote",
    "car-evaluation",
]

UNSEEN_DATASETS = ["adult", "letter"]

MODELS = [
    "Logistic Regression",
    "KNN",
    "Decision Tree",
    "Random Forest",
    "SVM (RBF)",
    "XGBoost",
]

PERTURBATIONS = [
    "missing_mcar",
    "feature_noise",
    "outlier",
    "label_noise",
]


HELDOUT_SEVERITIES = {0.15, 0.25}


def verify_knowledge_base_isolation(dataset_names: list[str] | set[str] | pd.Series | pd.Index) -> None:
    """Hard allow-list guard: ensures only allowed KB datasets enter the Knowledge Base."""
    ds_set = set(dataset_names)
    unseen_violation = ds_set & set(UNSEEN_DATASETS)
    if unseen_violation:
        raise ValueError(
            f"ISOLATION VIOLATION: Unseen datasets {unseen_violation} found in Knowledge Base! "
            f"Unseen datasets must NEVER enter the Knowledge Base."
        )

    disallowed = ds_set - set(KB_DATASETS)
    if disallowed:
        raise ValueError(
            f"ISOLATION VIOLATION: Unknown or disallowed datasets {disallowed} found! "
            f"Only the 8 approved KB datasets are allowed: {KB_DATASETS}"
        )


def verify_no_heldout_severities(severities: list[float] | set[float] | pd.Series | np.ndarray) -> None:
    """Hard guard: ensures held-out generalization severities (0.15, 0.25) are absent."""
    sev_set = {round(float(s), 2) for s in severities}
    violation = sev_set & HELDOUT_SEVERITIES
    if violation:
        raise ValueError(
            f"ISOLATION VIOLATION: Held-out severities {violation} found in Knowledge Base! "
            f"Held-out severities are reserved for Phase 7 generalization testing."
        )


def build_knowledge_base(
    phase3_parquet: Path | None = None,
    phase2_parquet: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """
    Builds the structured Phase 5 Knowledge Base:
    - Verifies isolation: only the 8 KB datasets allowed; zero unseen datasets.
    - Verifies no held-out severities (0.15, 0.25) enter the Knowledge Base.
    - Seed-aggregates over 5 seeds: clean F1, perturbed F1 mean, abs drop, rel drop, std_f1, n_seeds, robustness score.
    - Attaches dataset meta-features (preserving NaNs for undefined features on categorical datasets).
    - Computes within-condition model rank.
    - Persists to results/phase5/knowledge_base.parquet and results/phase5/summary.json.
    """
    p3_path = phase3_parquet or (settings.results_dir / "phase3" / "robustness.parquet")
    p2_path = phase2_parquet or (settings.results_dir / "phase2" / "baseline.parquet")
    out_dir = output_dir or (settings.results_dir / "phase5")
    out_dir.mkdir(parents=True, exist_ok=True)

    if not p3_path.exists():
        raise FileNotFoundError(f"Phase 3 robustness results not found at {p3_path}")

    df_p3 = pd.read_parquet(p3_path)
    verify_knowledge_base_isolation(df_p3["dataset"].unique())
    verify_no_heldout_severities(df_p3["severity"].unique())

    # Load dataset characteristics to attach meta-features with NaNs preserved
    from ..services.phase4_analysis import compute_metafeatures_table
    df_raw_meta, _, _ = compute_metafeatures_table()

    # Filter out mushroom & car-evaluation for feature_noise and outlier if present
    # (Categorical datasets have 0 numeric features)
    df_p3_clean = df_p3[~(
        df_p3["dataset"].isin(["mushroom", "car-evaluation"]) &
        df_p3["perturbation"].isin(["feature_noise", "outlier"])
    )].copy()

    # Precompute per-(dataset, perturbation) mean degradation across all severities & seeds per model
    # to compute min-max normalized robustness score: (0 = most robust, 1 = least robust), score = 1 - normalized
    dp_model_mean = df_p3_clean.groupby(["dataset", "perturbation", "model"])["rel_drop"].mean()
    dp_min_max = {}
    for (d, p), sub_s in dp_model_mean.groupby(level=["dataset", "perturbation"]):
        min_v = float(sub_s.min())
        max_v = float(sub_s.max())
        rng = (max_v - min_v) if max_v > min_v else 1.0
        dp_min_max[(d, p)] = (min_v, rng)

    records = []
    # Group by (dataset, perturbation, severity) condition
    for (d, p, s), sub_cond in df_p3_clean.groupby(["dataset", "perturbation", "severity"]):
        meta_row = df_raw_meta.loc[d].to_dict()
        min_v, rng = dp_min_max[(d, p)]

        model_stats = []
        for m, sub_m in sub_cond.groupby("model"):
            clean_f1 = float(sub_m["clean_f1"].mean())
            pert_f1 = float(sub_m["perturbed_f1"].mean())
            abs_drop = float(sub_m["abs_drop"].mean())
            rel_drop = float(sub_m["rel_drop"].mean())
            std_f1 = float(sub_m["perturbed_f1"].std()) if len(sub_m) > 1 else 0.0
            n_seeds = int(len(sub_m["seed"].unique()))
            # Robustness score: min-max normalize mean degradation across the 6 models
            # (0 = most robust, 1 = least robust), score = 1 - normalized
            m_mean_deg = float(dp_model_mean.loc[(d, p, m)])
            norm_deg = (m_mean_deg - min_v) / rng
            robustness_score = round(float(1.0 - norm_deg), 6)

            model_stats.append({
                "model": m,
                "clean_f1": round(clean_f1, 4),
                "perturbed_f1": round(pert_f1, 4),
                "abs_drop": round(abs_drop, 4),
                "rel_drop": round(rel_drop, 6),
                "std_f1": round(std_f1, 4),
                "n_seeds": n_seeds,
                "robustness_score": robustness_score,
            })

        # Rank models within condition: rank 1 = lowest rel_drop = highest robustness_score
        rel_drops = [item["rel_drop"] for item in model_stats]
        ranks = stats.rankdata(rel_drops, method="average")

        # Check spread of mean degradation across the 6 models for this (dataset, perturbation)
        # low_spread is True if (max - min) of mean relative drop < 0.01 absolute
        is_low_spread = bool(rng < 0.01)

        for item, r in zip(model_stats, ranks):
            row = {
                "dataset": d,
                "perturbation": p,
                "severity": float(s),
                "model": item["model"],
                "clean_f1": item["clean_f1"],
                "perturbed_f1": item["perturbed_f1"],
                "abs_drop": item["abs_drop"],
                "rel_drop": item["rel_drop"],
                "std_f1": item["std_f1"],
                "n_seeds": item["n_seeds"],
                "robustness_score": item["robustness_score"],
                "rank": round(float(r), 2),
                "low_spread": is_low_spread,
                # Meta-features with NaNs preserved
                "n_samples": meta_row["n_samples"],
                "n_features": meta_row["n_features"],
                "numeric_ratio": meta_row["numeric_ratio"],
                "imbalance_ratio": meta_row["imbalance_ratio"],
                "missing_pct_overall": meta_row["missing_pct_overall"],
                "mean_abs_skewness": meta_row["mean_abs_skewness"],
                "mean_kurtosis": meta_row["mean_kurtosis"],
                "mean_abs_pairwise_corr": meta_row["mean_abs_pairwise_corr"],
                "difficulty_proxy": meta_row["difficulty_proxy"],
            }
            records.append(row)

    df_kb = pd.DataFrame(records)

    # Compute condition counts
    datasets_included = sorted(df_kb["dataset"].unique().tolist())
    severities_included = sorted(df_kb["severity"].unique().tolist())
    n_conditions = len(df_kb.groupby(["dataset", "perturbation", "severity"]))
    n_rows = len(df_kb)

    # Save to parquet and json
    kb_parquet_path = out_dir / "knowledge_base.parquet"
    df_kb.to_parquet(kb_parquet_path, index=False)

    summary_data = {
        "n_rows": n_rows,
        "n_conditions": n_conditions,
        "n_datasets": len(datasets_included),
        "datasets": datasets_included,
        "severities": severities_included,
        "models": MODELS,
        "perturbations": PERTURBATIONS,
        "isolation_verified": True,
        "heldout_severities_verified": True,
        "source_p3": str(p3_path),
    }

    summary_json_path = out_dir / "summary.json"
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2)

    logger.info(f"Knowledge Base built: {n_rows} rows across {n_conditions} conditions in {kb_parquet_path}")

    return {
        "df_kb": df_kb,
        "summary": summary_data,
        "kb_parquet_path": kb_parquet_path,
        "summary_json_path": summary_json_path,
    }
