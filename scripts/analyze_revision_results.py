"""Analyze all revision experiments (Part 1 + Part 2) and emit structured JSON/CSV summaries
for the revised manuscript and Reviewer Response Letter.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial.distance import pdist, squareform
from statsmodels.stats.multitest import multipletests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.core.config import settings
from app.knowledge.builder import KB_DATASETS, MODELS, PERTURBATIONS
from app.services.phase6_ensemble import holm_bonferroni

REV_DIR = settings.results_dir / "revision_experiments"
ANALYSIS_DIR = REV_DIR / "analysis"
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)


def bootstrap_ci(diffs: np.ndarray, n_boot: int = 2000, seed: int = 42) -> tuple[float, float]:
    if len(diffs) == 0:
        return 0.0, 0.0
    rng = np.random.default_rng(seed)
    boots = [float(np.mean(rng.choice(diffs, size=len(diffs), replace=True))) for _ in range(n_boot)]
    return round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4)


def rank_biserial_kerby(diffs: np.ndarray) -> tuple[float, float, float]:
    """Computes Wilcoxon W (min sum), exact/normal two-sided p, and Kerby r_rb excluding zeros."""
    nz = diffs[np.abs(diffs) > 1e-12]
    if len(nz) == 0:
        return 0.0, 1.0, 0.0
    res = stats.wilcoxon(nz, zero_method="wilcox", alternative="two-sided")
    w_stat = float(res.statistic)
    p_val = float(res.pvalue)
    n_nz = len(nz)
    total_r = n_nz * (n_nz + 1) / 2.0
    # Signed rank sums
    ranks = stats.rankdata(np.abs(nz))
    w_plus = float(np.sum(ranks[nz > 0]))
    w_minus = float(np.sum(ranks[nz < 0]))
    r_rb = (w_plus - w_minus) / total_r
    return round(w_stat, 2), round(p_val, 6), round(r_rb, 4)


def tost_equivalence(diffs: np.ndarray, delta: float = 0.005) -> dict[str, Any]:
    """Two One-Sided Tests (TOST) for paired equivalence within [-delta, +delta].
    Uses both paired t-test TOST and Wilcoxon signed-rank TOST.
    """
    n = len(diffs)
    mean_d = float(np.mean(diffs))
    sd_d = float(np.std(diffs, ddof=1)) if n > 1 else 0.0
    se_d = sd_d / math.sqrt(n) if n > 0 else 0.0
    if se_d > 1e-12:
        t_low = (mean_d - (-delta)) / se_d
        t_high = (delta - mean_d) / se_d
        p_t_low = float(1.0 - stats.t.cdf(t_low, df=n - 1))
        p_t_high = float(1.0 - stats.t.cdf(t_high, df=n - 1))
        p_tost_t = max(p_t_low, p_t_high)
    else:
        p_tost_t = 0.0 if abs(mean_d) < delta else 1.0

    # Non-parametric Wilcoxon TOST
    try:
        _, p_w1 = stats.wilcoxon(diffs + delta, alternative="greater")
        _, p_w2 = stats.wilcoxon(diffs - delta, alternative="less")
        p_tost_w = max(float(p_w1), float(p_w2))
    except Exception:
        p_tost_w = p_tost_t

    return {
        "delta": delta,
        "mean_diff": round(mean_d, 6),
        "p_tost_paired_t": round(p_tost_t, 6),
        "p_tost_wilcoxon": round(p_tost_w, 6),
        "equivalent_at_05_t": p_tost_t < 0.05,
        "equivalent_at_05_w": p_tost_w < 0.05,
    }


def summarize_dataset_suite(df: pd.DataFrame, strategies: list[str], label: str) -> dict[str, Any]:
    datasets = sorted(df["dataset"].unique().tolist())
    ds_rows = []
    for d in datasets:
        sub = df[df["dataset"] == d]
        row: dict[str, Any] = {"dataset": d, "n_conditions": len(sub)}
        for s in strategies:
            for m in ["f1", "acc", "prec", "rec"]:
                col = f"{s}_{m}"
                if col in sub.columns:
                    row[col] = float(sub[col].mean())
        ds_rows.append(row)

    df_ds = pd.DataFrame(ds_rows)
    grand_ds_weighted = {
        col: round(float(df_ds[col].mean()), 4)
        for col in df_ds.columns if col not in ("dataset", "n_conditions")
    }
    grand_cond_weighted = {
        f"{s}_f1": round(float(df[f"{s}_f1"].mean()), 4)
        for s in strategies if f"{s}_f1" in df.columns
    }
    # Across-seed SD on dataset-weighted mean
    seed_sds = {}
    for s in strategies:
        col = f"{s}_f1"
        if col in df.columns:
            seed_means = df.groupby(["seed", "dataset"])[col].mean().groupby("seed").mean()
            seed_sds[s] = round(float(seed_means.std(ddof=1)), 4) if len(seed_means) > 1 else 0.0

    # By perturbation
    pert_breakdown = {}
    for p, sub_p in df.groupby("perturbation"):
        pert_breakdown[p] = {
            "n": len(sub_p),
            **{f"{s}_f1": round(float(sub_p[f"{s}_f1"].mean()), 4) for s in strategies if f"{s}_f1" in sub_p.columns}
        }

    return {
        "label": label,
        "n_datasets": len(datasets),
        "n_conditions": len(df),
        "dataset_table": df_ds.round(4).to_dict(orient="records"),
        "grand_dataset_weighted": grand_ds_weighted,
        "grand_condition_weighted": grand_cond_weighted,
        "seed_sds": seed_sds,
        "perturbation_breakdown": pert_breakdown,
        "df_ds": df_ds,
    }


def run_pairwise_battery(df_ds: pd.DataFrame, anchor: str, comparators: list[str]) -> dict[str, Any]:
    cols = [f"{anchor}_f1"] + [f"{c}_f1" for c in comparators if f"{c}_f1" in df_ds.columns]
    mat = df_ds[cols].values
    q_stat, p_friedman = stats.friedmanchisquare(*[mat[:, i] for i in range(mat.shape[1])])

    raw_ps = []
    rows = []
    anchor_vals = df_ds[f"{anchor}_f1"].values
    for c in comparators:
        col = f"{c}_f1"
        if col not in df_ds.columns:
            continue
        comp_vals = df_ds[col].values
        diffs = anchor_vals - comp_vals
        wins = int(np.sum(diffs > 1e-4))
        losses = int(np.sum(diffs < -1e-4))
        ties = int(len(diffs) - wins - losses)
        w_stat, p_val, r_rb = rank_biserial_kerby(diffs)
        ci_lo, ci_hi = bootstrap_ci(diffs)
        raw_ps.append(p_val)
        rows.append({
            "comparison": f"{anchor} vs {c}",
            "diff": round(float(np.mean(diffs)), 4),
            "ci_95": [ci_lo, ci_hi],
            "w_l_t": f"{wins}/{losses}/{ties}",
            "wilcoxon_w": w_stat,
            "raw_p": round(p_val, 4),
            "r_rb": r_rb,
        })

    adj_ps = holm_bonferroni(raw_ps)
    for r, ap in zip(rows, adj_ps):
        r["holm_p"] = round(float(ap), 4)

    return {
        "n_datasets": len(df_ds),
        "friedman_q": round(float(q_stat), 4),
        "friedman_df": len(cols) - 1,
        "friedman_p": round(float(p_friedman), 6),
        "comparisons": rows,
    }


def main() -> None:
    df_kb = pd.read_parquet(REV_DIR / "kb_main_revision.parquet")
    df_stress = pd.read_parquet(REV_DIR / "kb_stress_revision.parquet")

    strategies = [
        "ref_oracle",
        "m3_cv_weighted", "m5_adaptive",
        "caruana_cleanval", "knora_e_cleanval", "knora_u_cleanval",
        "caruana_corruptval", "knora_e_corruptval", "knora_u_corruptval",
        "caruana_oof", "knora_e_oof", "knora_u_oof",
        "top2_cv_uniform", "top3_cv_uniform", "linear_cv", "raw_cv",
        "always_xgb", "always_rf", "always_svm", "always_dt", "always_knn", "always_lr",
        "ref_prior_only", "m2_equal_weight", "m4_hist_selection", "m1_best_single",
    ]

    kb_summary = summarize_dataset_suite(df_kb, strategies, "KB Main (N=8)")

    # Pairwise tests from M3 and M5
    kb_m5_battery = run_pairwise_battery(
        kb_summary["df_ds"], "m5_adaptive",
        ["m2_equal_weight", "m1_best_single", "m4_hist_selection", "always_xgb", "always_rf",
         "caruana_cleanval", "caruana_corruptval", "caruana_oof",
         "knora_e_cleanval", "knora_e_corruptval", "knora_e_oof", "m3_cv_weighted"]
    )
    kb_m3_battery = run_pairwise_battery(
        kb_summary["df_ds"], "m3_cv_weighted",
        ["m2_equal_weight", "m1_best_single", "m4_hist_selection", "always_xgb", "always_rf",
         "top2_cv_uniform", "linear_cv",
         "caruana_cleanval", "caruana_corruptval", "caruana_oof",
         "knora_e_cleanval", "knora_e_corruptval", "knora_e_oof", "m5_adaptive"]
    )

    # TOST equivalence tests on KB
    tost_kb = {}
    for a, b in [("m5_adaptive", "m3_cv_weighted"), ("m3_cv_weighted", "caruana_cleanval"), ("m5_adaptive", "caruana_cleanval")]:
        diffs = kb_summary["df_ds"][f"{a}_f1"].values - kb_summary["df_ds"][f"{b}_f1"].values
        tost_kb[f"{a}_vs_{b}"] = {
            "delta_0.005": tost_equivalence(diffs, delta=0.005),
            "delta_0.010": tost_equivalence(diffs, delta=0.010),
        }

    # Sensitivity tables (dataset-weighted over 8 KB datasets)
    sens = {"tau": [], "alpha": [], "spread_thresh": [], "k_cv": []}
    for tau_v in [0.05, 0.10, 0.25, 0.50, 1.0, 2.0]:
        m3_m = float(df_kb.groupby("dataset")[f"sens_tau_{tau_v}_m3_f1"].mean().mean())
        m5_m = float(df_kb.groupby("dataset")[f"sens_tau_{tau_v}_m5_f1"].mean().mean())
        sens["tau"].append({"tau": tau_v, "m3_f1": round(m3_m, 4), "m5_f1": round(m5_m, 4)})
    for a_v in [0.0, 0.10, 0.25, 0.50, 0.75, 1.0]:
        m_a = float(df_kb.groupby("dataset")[f"sens_alpha_{a_v}_f1"].mean().mean())
        sens["alpha"].append({"alpha": a_v, "f1": round(m_a, 4)})
    for thr_v in [0.0, 0.005, 0.01, 0.02, 0.05]:
        m3_t = float(df_kb.groupby("dataset")[f"sens_thr_{thr_v}_m3_f1"].mean().mean())
        m5_t = float(df_kb.groupby("dataset")[f"sens_thr_{thr_v}_m5_f1"].mean().mean())
        sens["spread_thresh"].append({"threshold": thr_v, "m3_f1": round(m3_t, 4), "m5_f1": round(m5_t, 4)})
    df_fold_sub = df_kb[df_kb["fold_2_m3_f1"].notna()]
    for k_v in [2, 3, 5, 10]:
        m1_k = float(df_fold_sub.groupby("dataset")[f"fold_{k_v}_m1_f1"].mean().mean())
        m3_k = float(df_fold_sub.groupby("dataset")[f"fold_{k_v}_m3_f1"].mean().mean())
        m5_k = float(df_fold_sub.groupby("dataset")[f"fold_{k_v}_m5_f1"].mean().mean())
        sens["k_cv"].append({"k_cv": k_v, "n_conditions": len(df_fold_sub), "m1_f1": round(m1_k, 4), "m3_f1": round(m3_k, 4), "m5_f1": round(m5_k, 4)})

    # Stress-test breakdown
    stress_summary = {}
    for st_type, sub_s in df_stress.groupby(["perturbation", "severity"]):
        key = f"{st_type[0]}_{st_type[1]}"
        ds_means = sub_s.groupby("dataset")[[f"{s}_f1" for s in strategies if f"{s}_f1" in sub_s.columns]].mean().mean()
        stress_summary[key] = {k: round(float(v), 4) for k, v in ds_means.items()}

    out = {
        "kb_main": {k: v for k, v in kb_summary.items() if k != "df_ds"},
        "kb_m5_battery": kb_m5_battery,
        "kb_m3_battery": kb_m3_battery,
        "tost_kb": tost_kb,
        "sensitivities": sens,
        "stress_summary": stress_summary,
    }

    # Check if unseen_12_revision.parquet exists yet
    unseen_path = REV_DIR / "unseen_12_revision.parquet"
    if unseen_path.exists():
        df_unseen_all = pd.read_parquet(unseen_path)
        df_unseen = df_unseen_all[df_unseen_all["severity"] > 0.0].copy()
        unseen_summary = summarize_dataset_suite(df_unseen, strategies, "Unseen Transfer (N=12)")
        unseen_m3_battery = run_pairwise_battery(
            unseen_summary["df_ds"], "m3_cv_weighted",
            ["m2_equal_weight", "m1_best_single", "m4_hist_selection", "always_xgb", "always_rf",
             "caruana_cleanval", "caruana_corruptval", "caruana_oof", "knora_e_oof", "m5_adaptive"]
        )
        # Combined N=20
        df_comb = pd.concat([df_kb[df_unseen.columns.intersection(df_kb.columns)], df_unseen[df_unseen.columns.intersection(df_kb.columns)]], ignore_index=True)
        comb_summary = summarize_dataset_suite(df_comb, strategies, "Combined All (N=20)")
        comb_m3_battery = run_pairwise_battery(
            comb_summary["df_ds"], "m3_cv_weighted",
            ["m2_equal_weight", "m1_best_single", "m4_hist_selection", "always_xgb", "always_rf",
             "top2_cv_uniform", "linear_cv",
             "caruana_cleanval", "caruana_corruptval", "caruana_oof",
             "knora_e_cleanval", "knora_e_corruptval", "knora_e_oof", "m5_adaptive"]
        )
        tost_20 = {}
        for a, b in [("m5_adaptive", "m3_cv_weighted"), ("m3_cv_weighted", "caruana_cleanval"), ("m5_adaptive", "caruana_cleanval")]:
            diffs = comb_summary["df_ds"][f"{a}_f1"].values - comb_summary["df_ds"][f"{b}_f1"].values
            tost_20[f"{a}_vs_{b}"] = {
                "delta_0.005": tost_equivalence(diffs, delta=0.005),
                "delta_0.010": tost_equivalence(diffs, delta=0.010),
            }
        out["unseen_12"] = {k: v for k, v in unseen_summary.items() if k != "df_ds"}
        out["unseen_m3_battery"] = unseen_m3_battery
        out["combined_20"] = {k: v for k, v in comb_summary.items() if k != "df_ds"}
        out["combined_m3_battery"] = comb_m3_battery
        out["tost_20"] = tost_20

        # Meta-feature correlation test at N=20!
        chars = json.loads((settings.processed_data_dir / "dataset_characteristics.json").read_text(encoding="utf-8"))
        # Clean baseline F1 for KB comes from phase3/robustness.parquet; for unseen_12 comes from df_unseen_all[severity==0]
        df_p3 = pd.read_parquet(settings.results_dir / "phase3" / "robustness.parquet")
        deg_records = []
        model_alias = {
            "Logistic Regression": "always_lr", "KNN": "always_knn", "Decision Tree": "always_dt",
            "Random Forest": "always_rf", "SVM (RBF)": "always_svm", "XGBoost": "always_xgb",
        }
        # KB clean vs perturbed from phase3
        for (d, p, m), sub_p3 in df_p3.groupby(["dataset", "perturbation", "model"]):
            deg_records.append({"dataset": d, "perturbation": p, "model": m, "rel_drop": float(sub_p3["rel_drop"].mean())})
        # Unseen clean vs perturbed from unseen_12_revision
        df_u_clean = df_unseen_all[df_unseen_all["severity"] == 0.0]
        for d in df_unseen["dataset"].unique():
            sub_c = df_u_clean[df_u_clean["dataset"] == d]
            sub_p = df_unseen[df_unseen["dataset"] == d]
            for m, alias in model_alias.items():
                clean_f1 = float(sub_c[f"{alias}_f1"].mean())
                for pert in PERTURBATIONS:
                    p_f1 = float(sub_p[sub_p["perturbation"] == pert][f"{alias}_f1"].mean())
                    rel_d = (clean_f1 - p_f1) / clean_f1 if clean_f1 >= 0.05 else 0.0
                    deg_records.append({"dataset": d, "perturbation": pert, "model": m, "rel_drop": rel_d})
        df_deg20 = pd.DataFrame(deg_records)
        meta_feats = ["n_samples", "n_features", "numeric_ratio", "imbalance_ratio",
                      "missing_pct_overall", "mean_abs_skewness", "mean_kurtosis",
                      "mean_abs_pairwise_corr", "difficulty_proxy"]
        corr_rows = []
        for m in MODELS:
            for p in PERTURBATIONS:
                sub = df_deg20[(df_deg20["model"] == m) & (df_deg20["perturbation"] == p)]
                ds_l = sub["dataset"].tolist()
                y_v = sub["rel_drop"].values
                for feat in meta_feats:
                    x_v = []
                    valid_y = []
                    for ds_name, yv in zip(ds_l, y_v):
                        c_info = chars[ds_name]
                        if feat == "difficulty_proxy":
                            val = (c_info["difficulty_proxy_lr_f1"] + c_info["difficulty_proxy_dt_f1"]) / 2.0
                        elif c_info.get("n_numeric", 1) == 0 and feat in ("mean_abs_skewness", "mean_kurtosis", "mean_abs_pairwise_corr"):
                            val = np.nan
                        else:
                            val = float(c_info.get(feat, np.nan))
                        if not np.isnan(val):
                            x_v.append(val)
                            valid_y.append(yv)
                    if len(x_v) >= 5 and np.std(x_v) > 1e-12 and np.std(valid_y) > 1e-12:
                        rho, pv = stats.spearmanr(x_v, valid_y)
                        corr_rows.append({"model": m, "perturbation": p, "meta_feature": feat, "n": len(x_v), "rho": float(rho), "p": float(pv)})
        df_c20 = pd.DataFrame(corr_rows)
        df_c20["p_adj"] = multipletests(df_c20["p"].values, method="fdr_bh")[1]
        out["meta_feature_n20"] = {
            "n_tests": len(df_c20),
            "n_sig_fdr_05": int((df_c20["p_adj"] < 0.05).sum()),
            "min_p_adj": round(float(df_c20["p_adj"].min()), 4),
            "top5": df_c20.sort_values("p_adj").head(5).round(4).to_dict(orient="records"),
        }

    (ANALYSIS_DIR / "revision_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Saved revision_summary.json cleanly.")


if __name__ == "__main__":
    main()
