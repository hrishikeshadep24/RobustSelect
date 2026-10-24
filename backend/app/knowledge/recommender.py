"""Phase 5: Prior Recommendation Engine & Nested Leave-One-Dataset-Out Evaluation.

Implements:
1. P_global: Average robustness score over all training KB datasets.
2. P_sim: Similarity-weighted average over k=3 nearest KB datasets (weights = softmax(-distance)).
3. P_blend: lambda * P_sim + (1 - lambda) * P_global, where lambda is chosen by
   INNER leave-one-dataset-out CV on the training fold (strictly nested).
4. Full evaluation: Spearman rho, Kendall tau, Top-1 hit rate, Top-2 hit rate.
5. Baselines: Random (exact expectation), P_global, P_sim, P_blend, Oracle.
6. Paired Wilcoxon signed-rank tests with Holm adjustment and rule-generated verdict.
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
from .builder import KB_DATASETS, MODELS, PERTURBATIONS, verify_knowledge_base_isolation

logger = get_logger(__name__)

META_FEATURES = [
    "n_samples",
    "n_features",
    "numeric_ratio",
    "imbalance_ratio",
    "missing_pct_overall",
    "mean_abs_skewness",
    "mean_kurtosis",
    "mean_abs_pairwise_corr",
    "difficulty_proxy",
]

LOG1P_FEATURES = ["n_samples", "n_features", "imbalance_ratio", "mean_kurtosis"]


def _softmax(x: np.ndarray, tau: float = 0.25) -> np.ndarray:
    """Computes softmax with temperature tau."""
    x_arr = np.asarray(x, dtype=float)
    logits = x_arr / max(1e-4, tau)
    shift = logits - np.max(logits)
    exp_logits = np.exp(shift)
    return exp_logits / np.sum(exp_logits)


class PriorRecommendationEngine:
    """Recommends model rankings and prior distributions based on historical robustness knowledge."""

    def __init__(self, df_kb: pd.DataFrame, df_raw_meta: pd.DataFrame, tau: float = 0.25):
        """
        Args:
            df_kb: Knowledge base DataFrame (conditions x models).
            df_raw_meta: Raw meta-features DataFrame indexed by dataset name.
            tau: Softmax temperature parameter for prior probability distributions.
        """
        verify_knowledge_base_isolation(df_kb["dataset"].unique())
        verify_knowledge_base_isolation(df_raw_meta.index)

        self.df_kb = df_kb
        self.df_raw_meta = df_raw_meta
        self.tau = tau

        # Dataset-level mean robustness score and degradation per (dataset, perturbation, model)
        if "degradation" not in df_kb.columns:
            if "rel_drop" in df_kb.columns:
                df_kb["degradation"] = df_kb["rel_drop"]
            elif "robustness_score" in df_kb.columns:
                df_kb["degradation"] = 1.0 - df_kb["robustness_score"]
            else:
                df_kb["degradation"] = 0.0

        if "robustness_score" not in df_kb.columns:
            df_kb["robustness_score"] = 1.0 - df_kb["degradation"]

        score_col = "robustness_score"

        self.df_ds_stats = df_kb.groupby(["dataset", "perturbation", "model"], as_index=False).agg({
            score_col: "mean",
            "degradation": "mean",
        })

        # Fit meta-feature standardizer on KB datasets
        self._fit_meta_scaler(df_raw_meta)

    def _fit_meta_scaler(self, df_meta: pd.DataFrame) -> None:
        """Fit means and stds for standardized meta-features on KB datasets only."""
        transformed = {}
        for col in META_FEATURES:
            vals = df_meta[col].copy()
            if col in LOG1P_FEATURES:
                if col == "mean_kurtosis":
                    vals = vals.apply(lambda v: np.log1p(v) if pd.notna(v) and v > -1.0 else np.nan)
                else:
                    vals = vals.apply(lambda v: np.log1p(max(0.0, v)) if pd.notna(v) else np.nan)
            transformed[col] = vals

        df_trans = pd.DataFrame(transformed, index=df_meta.index)
        self.meta_means = df_trans.mean(skipna=True)
        self.meta_stds = df_trans.std(skipna=True).replace({0.0: 1.0})
        self.df_std_kb = (df_trans - self.meta_means) / self.meta_stds

    def transform_query_metafeatures(self, query_meta: dict[str, float]) -> pd.Series:
        """Transforms and standardizes a single dataset's meta-features using the KB scaler."""
        transformed = {}
        for col in META_FEATURES:
            val = query_meta.get(col)
            if val is None or pd.isna(val):
                transformed[col] = np.nan
            else:
                val_float = float(val)
                if col in LOG1P_FEATURES:
                    if col == "mean_kurtosis":
                        val_float = float(np.log1p(val_float)) if val_float > -1.0 else np.nan
                    else:
                        val_float = float(np.log1p(max(0.0, val_float)))

                if np.isnan(val_float):
                    transformed[col] = np.nan
                else:
                    mean = self.meta_means[col]
                    std = self.meta_stds[col]
                    transformed[col] = (val_float - mean) / std
        return pd.Series(transformed)

    def compute_distances_to_kb(self, query_std: pd.Series) -> list[dict[str, Any]]:
        """
        Computes rescaled Euclidean distance to all KB datasets:
        sqrt(sum((q_i - kb_i)^2)) * sqrt(total_features / available_features).
        """
        total_feats = len(META_FEATURES)  # 9
        distances = []

        for ds_name, row in self.df_std_kb.iterrows():
            valid_mask = query_std.notna() & row.notna()
            k_avail = int(valid_mask.sum())
            if k_avail == 0:
                dist = 999.0
            else:
                diff = query_std[valid_mask] - row[valid_mask]
                raw_dist = float(np.sqrt(np.sum(diff ** 2)))
                rescale_factor = float(np.sqrt(total_feats / k_avail))
                dist = raw_dist * rescale_factor

            distances.append({
                "dataset": ds_name,
                "distance": round(dist, 4),
                "k_available": k_avail,
            })

        distances.sort(key=lambda x: x["distance"])
        return distances

    def get_global_prior(self, perturbation: str) -> dict[str, float]:
        """P_global: softmax(mean robustness score / tau) across all KB datasets."""
        sub = self.df_ds_stats[self.df_ds_stats["perturbation"] == perturbation]
        mean_scores = sub.groupby("model")["robustness_score"].mean().to_dict()
        scores = np.array([mean_scores.get(m, 0.5) for m in MODELS])
        probs = _softmax(scores, tau=self.tau)
        return {m: round(float(p), 4) for m, p in zip(MODELS, probs)}

    def get_similarity_prior(
        self,
        query_distances: list[dict[str, Any]],
        perturbation: str,
        k: int = 3,
    ) -> dict[str, Any]:
        """
        P_sim: weighted average over k=3 nearest KB datasets (weights = softmax(-distance)).
        Prior distribution = softmax(weighted score / tau).
        """
        sub = self.df_ds_stats[self.df_ds_stats["perturbation"] == perturbation]
        valid_datasets = set(sub["dataset"].unique())

        eligible_neighbors = [d for d in query_distances if d["dataset"] in valid_datasets][:k]
        if not eligible_neighbors:
            p_glob = self.get_global_prior(perturbation)
            return {"prior": p_glob, "neighbors": [], "neighbor_weights": {}}

        dists = np.array([d["distance"] for d in eligible_neighbors])
        # weights = softmax(-distance)
        weights = _softmax(-dists, tau=1.0)
        neighbor_weight_map = {n["dataset"]: round(float(w), 4) for n, w in zip(eligible_neighbors, weights)}

        model_scores = {m: 0.0 for m in MODELS}
        for (neighbor, weight) in zip(eligible_neighbors, weights):
            d_name = neighbor["dataset"]
            d_sub = sub[sub["dataset"] == d_name].set_index("model")["robustness_score"].to_dict()
            for m in MODELS:
                model_scores[m] += weight * float(d_sub.get(m, 0.5))

        scores_arr = np.array([model_scores[m] for m in MODELS])
        probs = _softmax(scores_arr, tau=self.tau)
        prior_sim = {m: round(float(p), 4) for m, p in zip(MODELS, probs)}

        return {
            "prior": prior_sim,
            "weighted_scores": {m: round(float(model_scores[m]), 6) for m in MODELS},
            "neighbors": eligible_neighbors,
            "neighbor_weights": neighbor_weight_map,
        }

    def recommend(
        self,
        query_meta: dict[str, float],
        perturbation: str,
        lmbda: float = 0.5,
        k_neighbors: int = 3,
    ) -> dict[str, Any]:
        """
        Builds P_global, P_sim, and P_blend: lambda * P_sim + (1 - lambda) * P_global.
        Rank 1 = highest probability in the prior distribution.
        """
        query_std = self.transform_query_metafeatures(query_meta)
        distances = self.compute_distances_to_kb(query_std)

        p_global = self.get_global_prior(perturbation)
        sim_res = self.get_similarity_prior(distances, perturbation, k=k_neighbors)
        p_sim = sim_res["prior"]

        # Blended prior distribution: lambda * P_sim + (1 - lambda) * P_global
        if float(lmbda) == 0.0:
            p_blend = dict(p_global)
        elif float(lmbda) == 1.0:
            p_blend = dict(p_sim)
        else:
            p_blend = {}
            for m in MODELS:
                p_blend[m] = float(lmbda * p_sim[m] + (1.0 - lmbda) * p_global[m])
            # Re-normalize to sum to 1
            blend_sum = sum(p_blend.values())
            p_blend = {m: round(p_blend[m] / blend_sum, 4) for m in MODELS}

        # Ranking from highest probability to lowest probability
        sorted_models = sorted(p_blend.keys(), key=lambda m: p_blend[m], reverse=True)
        model_ranks = {m: rank + 1 for rank, m in enumerate(sorted_models)}

        return {
            "perturbation": perturbation,
            "lambda": lmbda,
            "nearest_neighbors": distances[:k_neighbors],
            "neighbor_weights": sim_res["neighbor_weights"],
            "P_global": p_global,
            "P_sim": p_sim,
            "P_blend": p_blend,
            "recommended_ranking": sorted_models,
            "model_ranks": model_ranks,
            "prior_weights": p_blend,
        }


def _run_inner_lodo_lambda_selection(
    train_ds_list: list[str],
    df_kb: pd.DataFrame,
    df_raw_meta: pd.DataFrame,
    k_neighbors: int = 3,
    lambdas: list[float] | None = None,
) -> float:
    """
    INNER leave-one-dataset-out CV on the 7 training datasets only (strictly nested).
    Selects lambda in {0.0, 0.25, 0.5, 0.75, 1.0} maximizing average Spearman rho.
    The outer held-out dataset never influences lambda.
    """
    candidate_lambdas = lambdas or [0.0, 0.25, 0.5, 0.75, 1.0]
    lambda_scores = {lam: [] for lam in candidate_lambdas}

    for inner_holdout in train_ds_list:
        inner_train_ds = [d for d in train_ds_list if d != inner_holdout]
        inner_kb = df_kb[df_kb["dataset"].isin(inner_train_ds)]
        inner_meta = df_raw_meta.loc[inner_train_ds]
        inner_engine = PriorRecommendationEngine(inner_kb, inner_meta)

        query_meta = df_raw_meta.loc[inner_holdout].to_dict()

        for p in PERTURBATIONS:
            actual_sub = df_kb[(df_kb["dataset"] == inner_holdout) & (df_kb["perturbation"] == p)]
            if actual_sub.empty:
                continue

            actual_scores = actual_sub.groupby("model")["robustness_score"].mean().to_dict()
            actual_ranks = stats.rankdata([-actual_scores[m] for m in MODELS], method="average")

            for lam in candidate_lambdas:
                rec = inner_engine.recommend(query_meta, p, lmbda=lam, k_neighbors=k_neighbors)
                pred_ranks = stats.rankdata([-rec["P_blend"][m] for m in MODELS], method="average")
                rho, _ = stats.spearmanr(pred_ranks, actual_ranks)
                if not np.isnan(rho):
                    lambda_scores[lam].append(float(rho))

    # Average Spearman rho per candidate lambda
    mean_lambda_rhos = {lam: float(np.mean(lambda_scores[lam])) if lambda_scores[lam] else 0.0 for lam in candidate_lambdas}
    best_lam = max(mean_lambda_rhos.keys(), key=lambda lam: mean_lambda_rhos[lam])
    return float(best_lam)


def run_nested_lodo_evaluation(
    df_kb: pd.DataFrame,
    df_raw_meta: pd.DataFrame,
    k_neighbors: int = 3,
) -> dict[str, Any]:
    """
    Nested Leave-One-Dataset-Out (LODO) Evaluation:
    - 8 outer folds (one KB dataset held out per fold).
    - Inner LODO on remaining 7 datasets selects best lambda.
    - Evaluates: Spearman rho, Kendall tau, Top-1 hit rate, Top-2 hit rate.
    - Baselines: Random (exact expectation), P_global, P_sim, P_blend, Oracle.
    - Paired Wilcoxon signed-rank tests across the 8 folds with Holm-adjusted p-values.
    - Rule-generated verdict: 'similarity helps' ONLY if P_sim or P_blend beats P_global
      on mean Spearman AND wins >= 6 of 8 folds. Otherwise 'no evidence that similarity improves on a global prior'.
    """
    verify_knowledge_base_isolation(df_kb["dataset"].unique())
    verify_knowledge_base_isolation(df_raw_meta.index)

    kb_datasets = sorted(df_raw_meta.index.tolist())
    priors_list = ["P_global", "P_sim", "P_blend"]

    # Storage per outer fold
    fold_records = []
    # Per-perturbation metric accumulators
    pert_metrics: dict[str, dict[str, list[float]]] = {
        p: {
            f"{pr}_{metric}": []
            for pr in priors_list
            for metric in ["spearman", "kendall", "top1", "top2"]
        }
        for p in PERTURBATIONS
    }

    # Also track fold-level mean Spearman rho across perturbations for paired tests
    fold_spearmans: dict[str, list[float]] = {pr: [] for pr in priors_list}

    for outer_ds in kb_datasets:
        train_ds_list = [d for d in kb_datasets if d != outer_ds]

        # Inner LODO on the 7 training datasets chooses lambda (strictly nested)
        inner_best_lambda = _run_inner_lodo_lambda_selection(train_ds_list, df_kb, df_raw_meta, k_neighbors=k_neighbors)

        # Train outer engine on 7 datasets
        outer_kb = df_kb[df_kb["dataset"].isin(train_ds_list)]
        outer_meta = df_raw_meta.loc[train_ds_list]
        outer_engine = PriorRecommendationEngine(outer_kb, outer_meta)

        query_meta = df_raw_meta.loc[outer_ds].to_dict()

        fold_pert_rhos = {pr: [] for pr in priors_list}
        fold_details = {
            "outer_dataset": outer_ds,
            "train_datasets": train_ds_list,
            "inner_best_lambda": inner_best_lambda,
            "perturbations": {},
        }

        for p in PERTURBATIONS:
            actual_sub = df_kb[(df_kb["dataset"] == outer_ds) & (df_kb["perturbation"] == p)]
            if actual_sub.empty:
                continue

            actual_scores = actual_sub.groupby("model")["robustness_score"].mean().to_dict()
            # actual ranks: rank 1 = highest robustness score
            actual_ranks = stats.rankdata([-actual_scores[m] for m in MODELS], method="average")
            actual_top1_model = MODELS[int(np.argmin(actual_ranks))]

            rec_global = outer_engine.recommend(query_meta, p, lmbda=0.0, k_neighbors=k_neighbors)
            rec_sim = outer_engine.recommend(query_meta, p, lmbda=1.0, k_neighbors=k_neighbors)
            rec_blend = outer_engine.recommend(query_meta, p, lmbda=inner_best_lambda, k_neighbors=k_neighbors)

            eval_dict = {"actual_top1": actual_top1_model}

            for pr_name, rec in [("P_global", rec_global), ("P_sim", rec_sim), ("P_blend", rec_blend)]:
                pred_ranks = stats.rankdata([-rec["P_blend"][m] for m in MODELS], method="average")
                sp_rho, _ = stats.spearmanr(pred_ranks, actual_ranks)
                kd_tau, _ = stats.kendalltau(pred_ranks, actual_ranks)

                pred_top1 = rec["recommended_ranking"][0]
                pred_top2 = rec["recommended_ranking"][:2]

                top1_hit = 1.0 if actual_top1_model == pred_top1 else 0.0
                top2_hit = 1.0 if actual_top1_model in pred_top2 else 0.0

                pert_metrics[p][f"{pr_name}_spearman"].append(float(sp_rho))
                pert_metrics[p][f"{pr_name}_kendall"].append(float(kd_tau))
                pert_metrics[p][f"{pr_name}_top1"].append(top1_hit)
                pert_metrics[p][f"{pr_name}_top2"].append(top2_hit)

                fold_pert_rhos[pr_name].append(float(sp_rho))
                eval_dict[pr_name] = {
                    "spearman": round(float(sp_rho), 4),
                    "kendall": round(float(kd_tau), 4),
                    "top1_hit": bool(top1_hit),
                    "top2_hit": bool(top2_hit),
                    "pred_ranking": rec["recommended_ranking"],
                }

            fold_details["perturbations"][p] = eval_dict

        for pr_name in priors_list:
            fold_mean_rho = float(np.mean(fold_pert_rhos[pr_name])) if fold_pert_rhos[pr_name] else 0.0
            fold_spearmans[pr_name].append(fold_mean_rho)
            fold_details[f"{pr_name}_mean_spearman"] = round(fold_mean_rho, 4)

        fold_records.append(fold_details)

    # Compute overall baseline comparison table
    def _overall_avg(metric_suffix: str) -> dict[str, float]:
        res = {}
        for pr_name in priors_list:
            all_vals = []
            for p in PERTURBATIONS:
                all_vals.extend(pert_metrics[p][f"{pr_name}_{metric_suffix}"])
            res[pr_name] = round(float(np.mean(all_vals)), 4) if all_vals else 0.0
        return res

    overall_spearman = _overall_avg("spearman")
    overall_kendall = _overall_avg("kendall")
    overall_top1 = _overall_avg("top1")
    overall_top2 = _overall_avg("top2")

    comparison_table = [
        {
            "method": "Random Guessing (Exact Expectation)",
            "spearman_rho": 0.0000,
            "kendall_tau": 0.0000,
            "top1_hit_rate": 0.1667,
            "top2_hit_rate": 0.3333,
        },
        {
            "method": "P_global (Dataset-Agnostic Baseline)",
            "spearman_rho": overall_spearman["P_global"],
            "kendall_tau": overall_kendall["P_global"],
            "top1_hit_rate": overall_top1["P_global"],
            "top2_hit_rate": overall_top2["P_global"],
        },
        {
            "method": "P_sim (k=3 Similarity-Weighted)",
            "spearman_rho": overall_spearman["P_sim"],
            "kendall_tau": overall_kendall["P_sim"],
            "top1_hit_rate": overall_top1["P_sim"],
            "top2_hit_rate": overall_top2["P_sim"],
        },
        {
            "method": "P_blend (Nested LODO λ Selection)",
            "spearman_rho": overall_spearman["P_blend"],
            "kendall_tau": overall_kendall["P_blend"],
            "top1_hit_rate": overall_top1["P_blend"],
            "top2_hit_rate": overall_top2["P_blend"],
        },
        {
            "method": "Oracle Upper Bound (Actual Ranking)",
            "spearman_rho": 1.0000,
            "kendall_tau": 1.0000,
            "top1_hit_rate": 1.0000,
            "top2_hit_rate": 1.0000,
        },
    ]

    # Paired comparisons across the 8 folds (Wilcoxon signed-rank + Holm adjustment)
    sp_glob = np.array(fold_spearmans["P_global"])
    sp_sim = np.array(fold_spearmans["P_sim"])
    sp_blend = np.array(fold_spearmans["P_blend"])

    diff_sim = sp_sim - sp_glob
    diff_blend = sp_blend - sp_glob

    # Number of fold wins over P_global (strictly diff > 0; ties are NOT wins)
    sim_wins = int(np.sum(diff_sim > 0.0))
    sim_ties = int(np.sum(diff_sim == 0.0))
    sim_losses = int(np.sum(diff_sim < 0.0))

    blend_wins = int(np.sum(diff_blend > 0.0))
    blend_ties = int(np.sum(diff_blend == 0.0))
    blend_losses = int(np.sum(diff_blend < 0.0))

    # Wilcoxon paired tests (zero_method='wilcox' ranks non-zero absolute differences)
    def _safe_wilcoxon(diff: np.ndarray) -> tuple[float, float]:
        non_zeros = diff[diff != 0.0]
        if len(non_zeros) == 0:
            return 0.0, 1.0
        try:
            res = stats.wilcoxon(non_zeros, zero_method="wilcox")
            return float(res.statistic), float(res.pvalue)
        except Exception:
            return 0.0, 1.0

    w_stat_sim, w_p_sim = _safe_wilcoxon(diff_sim)
    w_stat_blend, w_p_blend = _safe_wilcoxon(diff_blend)

    # Holm-Bonferroni adjustment across 2 tests
    raw_p_list = [w_p_sim, w_p_blend]
    sorted_idx = np.argsort(raw_p_list)
    p_holm = [0.0, 0.0]
    p_holm[sorted_idx[0]] = min(1.0, raw_p_list[sorted_idx[0]] * 2)
    p_holm[sorted_idx[1]] = min(1.0, max(p_holm[sorted_idx[0]], raw_p_list[sorted_idx[1]] * 1))

    paired_tests = [
        {
            "comparison": "P_sim vs P_global",
            "folds_won": f"{sim_wins}/8 (losses: {sim_losses}, ties: {sim_ties})",
            "mean_difference": round(float(np.mean(diff_sim)), 4),
            "paired_differences": [round(float(d), 4) for d in diff_sim],
            "wilcoxon_stat": round(w_stat_sim, 2),
            "tie_handling": "zero_method='wilcox' (discards zero differences and ranks remaining |diff|)",
            "raw_p": round(w_p_sim, 4),
            "holm_p": round(p_holm[0], 4),
        },
        {
            "comparison": "P_blend vs P_global",
            "folds_won": f"{blend_wins}/8 (losses: {blend_losses}, ties: {blend_ties})",
            "mean_difference": round(float(np.mean(diff_blend)), 4),
            "paired_differences": [round(float(d), 4) for d in diff_blend],
            "wilcoxon_stat": round(w_stat_blend, 2),
            "tie_handling": "zero_method='wilcox' (discards zero differences and ranks remaining |diff|)",
            "raw_p": round(w_p_blend, 4),
            "holm_p": round(p_holm[1], 4),
        },
    ]

    # Rule-generated verdict:
    # "similarity helps" ONLY if P_sim or P_blend beats P_global on mean Spearman AND wins >= 6 of 8 folds.
    # Otherwise: "no evidence that similarity improves on a global prior".
    sim_beats = (overall_spearman["P_sim"] > overall_spearman["P_global"]) and (sim_wins >= 6)
    blend_beats = (overall_spearman["P_blend"] > overall_spearman["P_global"]) and (blend_wins >= 6)

    if sim_beats or blend_beats:
        verdict = (
            f"Similarity helps: "
            f"{'P_sim' if sim_beats else 'P_blend'} significantly outperforms the dataset-agnostic global prior "
            f"(mean Spearman rho: {overall_spearman['P_sim'] if sim_beats else overall_spearman['P_blend']:+.4f} vs {overall_spearman['P_global']:+.4f}, "
            f"wins {sim_wins if sim_beats else blend_wins}/8 folds)."
        )
        verdict_status = "similarity_helps"
    else:
        verdict = (
            f"No evidence that similarity improves on a global prior (absence of evidence). "
            f"P_global achieved mean Spearman rho = {overall_spearman['P_global']:+.4f} (wins vs P_sim: {sim_losses}/8, vs P_blend: {blend_losses}/8). "
            f"Neither P_sim (rho = {overall_spearman['P_sim']:+.4f}, {sim_wins}/8 wins) nor P_blend (rho = {overall_spearman['P_blend']:+.4f}, {blend_wins}/8 wins) "
            f"met the pre-registered decision rule (mean Spearman superiority AND >= 6/8 fold wins; ties are not wins). "
            f"Note: n = 8 outer folds is low statistical power (Wilcoxon p_Holm = {p_holm[0]:.4f} for P_sim, {p_holm[1]:.4f} for P_blend)."
        )
        verdict_status = "no_evidence_similarity_improves"

    # Per-perturbation breakdown table
    pert_breakdown = {}
    for p in PERTURBATIONS:
        pert_breakdown[p] = {
            "P_global": {
                "spearman": round(float(np.mean(pert_metrics[p]["P_global_spearman"])), 4),
                "kendall": round(float(np.mean(pert_metrics[p]["P_global_kendall"])), 4),
                "top1_hit": round(float(np.mean(pert_metrics[p]["P_global_top1"])), 4),
                "top2_hit": round(float(np.mean(pert_metrics[p]["P_global_top2"])), 4),
            },
            "P_sim": {
                "spearman": round(float(np.mean(pert_metrics[p]["P_sim_spearman"])), 4),
                "kendall": round(float(np.mean(pert_metrics[p]["P_sim_kendall"])), 4),
                "top1_hit": round(float(np.mean(pert_metrics[p]["P_sim_top1"])), 4),
                "top2_hit": round(float(np.mean(pert_metrics[p]["P_sim_top2"])), 4),
            },
            "P_blend": {
                "spearman": round(float(np.mean(pert_metrics[p]["P_blend_spearman"])), 4),
                "kendall": round(float(np.mean(pert_metrics[p]["P_blend_kendall"])), 4),
                "top1_hit": round(float(np.mean(pert_metrics[p]["P_blend_top1"])), 4),
                "top2_hit": round(float(np.mean(pert_metrics[p]["P_blend_top2"])), 4),
            },
        }

    return {
        "comparison_table": comparison_table,
        "paired_tests": paired_tests,
        "verdict": verdict,
        "verdict_status": verdict_status,
        "per_perturbation": pert_breakdown,
        "outer_folds": fold_records,
        "overall_metrics": {
            "spearman": overall_spearman,
            "kendall": overall_kendall,
            "top1_hit_rate": overall_top1,
            "top2_hit_rate": overall_top2,
        },
    }
