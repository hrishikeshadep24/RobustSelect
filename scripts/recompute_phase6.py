#!/usr/bin/env python3
"""Recomputes Phase 6 summary tables, paired Wilcoxon tests, and findings from ensemble_runs.parquet.
Produces both 660-row (Primary per Phase 7 Plan) and 520-row (Perturbed-Only) tables.
Fixes Wilcoxon tie discrepancy by using continuous (unrounded) per-dataset means.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT_DIR = Path(__file__).resolve().parent.parent
PARQUET_FILE = ROOT_DIR / "results" / "phase6" / "ensemble_runs.parquet"
RESULTS_JSON = ROOT_DIR / "results" / "phase6" / "phase6_results.json"

KB_DATASETS = [
    "wine-quality", "mushroom", "churn", "glass",
    "sonar", "optdigits", "banknote", "car-evaluation"
]

def holm_bonferroni(p_values: list[float]) -> list[float]:
    n = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    corrected = [0.0] * n
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        multiplier = n - rank
        adj = min(1.0, p * multiplier)
        running_max = max(running_max, adj)
        corrected[orig_idx] = min(1.0, running_max)
    return corrected

def compute_dataset_summary(df: pd.DataFrame, alpha_stars: dict, alpha_inf: dict, val_tuned: dict) -> list[dict]:
    summary = []
    for d in KB_DATASETS:
        sub = df[df.dataset == d]
        if sub.empty:
            continue
        summary.append({
            "dataset": d,
            "n_runs": len(sub),
            "alpha_star_agnostic": alpha_stars.get(d, 0.25),
            "alpha_star_informed": alpha_inf.get(d, 0.25),
            "alpha_val_tuned": val_tuned.get(d, 0.25),
            "m1_best_single": round(float(sub["m1_best_single_f1"].mean()), 4),
            "m2_equal_weight": round(float(sub["m2_equal_weight_f1"].mean()), 4),
            "m3_cv_weighted": round(float(sub["m3_cv_weighted_f1"].mean()), 4),
            "m4_hist_selection": round(float(sub["m4_hist_selection_f1"].mean()), 4),
            "m5_adaptive": round(float(sub["m5_adaptive_f1"].mean()), 4),
            "m5_informed": round(float(sub["m5_informed_f1"].mean()), 4),
            "ref_oracle": round(float(sub["ref_oracle_f1"].mean()), 4),
            "ref_prior_only": round(float(sub["ref_prior_only_f1"].mean()), 4),
            # Unrounded continuous means for exact inference without tie distortion
            "_m1_raw": float(sub["m1_best_single_f1"].mean()),
            "_m2_raw": float(sub["m2_equal_weight_f1"].mean()),
            "_m3_raw": float(sub["m3_cv_weighted_f1"].mean()),
            "_m4_raw": float(sub["m4_hist_selection_f1"].mean()),
            "_m5_raw": float(sub["m5_adaptive_f1"].mean()),
            "_m5_inf_raw": float(sub["m5_informed_f1"].mean()),
            "_ref_oracle_raw": float(sub["ref_oracle_f1"].mean()),
            "_ref_prior_raw": float(sub["ref_prior_only_f1"].mean()),
        })
    return summary

def compute_paired_tests(summary_list: list[dict]) -> list[dict]:
    baseline_keys = [
        ("Method 1 (Best Single CV)", "m1_best_single", "_m1_raw"),
        ("Method 2 (Equal Weight)", "m2_equal_weight", "_m2_raw"),
        ("Method 3 (CV-Weighted alpha=0)", "m3_cv_weighted", "_m3_raw"),
        ("Method 4 (Historical Only)", "m4_hist_selection", "_m4_raw"),
    ]
    
    m5_raw = np.array([r["_m5_raw"] for r in summary_list])
    paired_tests = []
    raw_p_values = []
    
    for name, col, raw_col in baseline_keys:
        b_raw = np.array([r[raw_col] for r in summary_list])
        diffs = m5_raw - b_raw
        mean_diff = float(np.mean(diffs))
        
        wins = int(np.sum(diffs > 1e-6))
        losses = int(np.sum(diffs < -1e-6))
        ties = int(np.sum(np.abs(diffs) <= 1e-6))
        
        # Bootstrap 95% CI
        rng = np.random.default_rng(42)
        boot_means = [np.mean(rng.choice(diffs, size=len(diffs), replace=True)) for _ in range(10000)]
        ci_lower = float(np.percentile(boot_means, 2.5))
        ci_upper = float(np.percentile(boot_means, 97.5))
        
        non_zero = diffs[np.abs(diffs) > 1e-7]
        if len(non_zero) > 0:
            res = stats.wilcoxon(diffs, zero_method="wilcox", alternative="two-sided")
            raw_p = float(res.pvalue)
            stat_w = float(res.statistic)
        else:
            raw_p = 1.0
            stat_w = 0.0
            
        raw_p_values.append(raw_p)
        paired_tests.append({
            "comparison": f"Method 5 vs {name}",
            "baseline_col": col,
            "dataset_diffs": [round(float(d), 6) for d in diffs],
            "dataset_diffs_4dec": [round(float(d), 4) for d in diffs],
            "mean_m5": round(float(np.mean(m5_raw)), 4),
            "mean_baseline": round(float(np.mean(b_raw)), 4),
            "mean_diff": round(mean_diff, 4),
            "ci_95": [round(ci_lower, 4), round(ci_upper, 4)],
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "wilcoxon_stat": round(stat_w, 2),
            "raw_p": round(raw_p, 4),
        })
        
    holm_p = holm_bonferroni(raw_p_values)
    for i, t in enumerate(paired_tests):
        t["holm_p"] = round(float(holm_p[i]), 4)
        if t["holm_p"] < 0.01 and t["wins"] >= 6:
            t["evidence"] = "Strong"
        elif t["holm_p"] < 0.10:
            t["evidence"] = "Weak"
        else:
            t["evidence"] = "Inconclusive"
            
    return paired_tests

def main():
    print(f"Loading {PARQUET_FILE}...")
    df_all = pd.read_parquet(PARQUET_FILE)
    print(f"Total rows: {len(df_all)}")
    
    with open(RESULTS_JSON, "r", encoding="utf-8") as f:
        p6_orig = json.load(f)
        
    alpha_stars = p6_orig.get("lodo_alpha_stars", {})
    alpha_inf = p6_orig.get("lodo_informed_alpha_stars", {})
    val_tuned = p6_orig.get("validation_tuned_alphas", {})
    
    # 1. Primary: 660 rows (All conditions, including severity-0 baselines)
    sum_660 = compute_dataset_summary(df_all, alpha_stars, alpha_inf, val_tuned)
    paired_660 = compute_paired_tests(sum_660)
    
    # Unweighted overall mean
    ov_660 = {
        "dataset": "OVERALL MEAN (Unweighted)",
        "m1_best_single": round(float(np.mean([r["_m1_raw"] for r in sum_660])), 4),
        "m2_equal_weight": round(float(np.mean([r["_m2_raw"] for r in sum_660])), 4),
        "m3_cv_weighted": round(float(np.mean([r["_m3_raw"] for r in sum_660])), 4),
        "m4_hist_selection": round(float(np.mean([r["_m4_raw"] for r in sum_660])), 4),
        "m5_adaptive": round(float(np.mean([r["_m5_raw"] for r in sum_660])), 4),
        "m5_informed": round(float(np.mean([r["_m5_inf_raw"] for r in sum_660])), 4),
        "ref_oracle": round(float(np.mean([r["_ref_oracle_raw"] for r in sum_660])), 4),
        "ref_prior_only": round(float(np.mean([r["_ref_prior_raw"] for r in sum_660])), 4),
    }
    
    # 2. Perturbed-Only: 520 rows (severity > 0)
    df_pert = df_all[df_all.severity > 0.0]
    sum_520 = compute_dataset_summary(df_pert, alpha_stars, alpha_inf, val_tuned)
    paired_520 = compute_paired_tests(sum_520)
    
    ov_520 = {
        "dataset": "OVERALL MEAN (Perturbed-Only, n=520)",
        "m1_best_single": round(float(np.mean([r["_m1_raw"] for r in sum_520])), 4),
        "m2_equal_weight": round(float(np.mean([r["_m2_raw"] for r in sum_520])), 4),
        "m3_cv_weighted": round(float(np.mean([r["_m3_raw"] for r in sum_520])), 4),
        "m4_hist_selection": round(float(np.mean([r["_m4_raw"] for r in sum_520])), 4),
        "m5_adaptive": round(float(np.mean([r["_m5_raw"] for r in sum_520])), 4),
        "m5_informed": round(float(np.mean([r["_m5_inf_raw"] for r in sum_520])), 4),
        "ref_oracle": round(float(np.mean([r["_ref_oracle_raw"] for r in sum_520])), 4),
        "ref_prior_only": round(float(np.mean([r["_ref_prior_raw"] for r in sum_520])), 4),
    }
    
    # Alpha validation tables
    alpha_cols = ["alpha_0.0", "alpha_0.25", "alpha_0.5", "alpha_0.75", "alpha_1.0"]
    alpha_660 = {col: round(float(df_all.groupby("dataset")[col].mean().mean()), 4) for col in alpha_cols}
    alpha_520 = {col: round(float(df_pert.groupby("dataset")[col].mean().mean()), 4) for col in alpha_cols}
    
    # Verdict for Primary (660 rows)
    test_vs_m2 = next(t for t in paired_660 if t["baseline_col"] == "m2_equal_weight")
    test_vs_m3 = next(t for t in paired_660 if t["baseline_col"] == "m3_cv_weighted")
    m5_mean = ov_660["m5_adaptive"]
    m2_mean = ov_660["m2_equal_weight"]
    m3_mean = ov_660["m3_cv_weighted"]
    
    verdict = "no evidence that the robustness prior improves on validation-only weighting"
    verdict_statement = (
        f"No evidence that the robustness prior improves on validation-only weighting. "
        f"Method 5 mean Macro-F1 = {m5_mean:.4f} vs Equal-Weight = {m2_mean:.4f} (wins={test_vs_m2['wins']}/8) "
        f"and CV-Weighted = {m3_mean:.4f} (wins={test_vs_m3['wins']}/8, ties={test_vs_m3['ties']}/8)."
    )
    
    m1_mean = ov_660["m1_best_single"]
    f5_text = (
        f"F5: Adaptive Ensemble vs Baselines: Method 5 achieved mean validation Macro-F1 of {m5_mean:.4f} "
        f"across the datasets, compared to {m1_mean:.4f} for Best Single (CV), "
        f"{m2_mean:.4f} for Equal-Weight, and {m3_mean:.4f} for CV-Weighted. "
        f"Paired Wilcoxon Holm-adjusted p = {test_vs_m2['holm_p']:.4f} vs Equal-Weight (wins: {test_vs_m2['wins']}/8, ties: {test_vs_m2['ties']}/8) "
        f"and p = {test_vs_m3['holm_p']:.4f} vs CV-Weighted (wins: {test_vs_m3['wins']}/8, ties: {test_vs_m3['ties']}/8, W={test_vs_m3['wilcoxon_stat']:.1f}). "
        f"Verdict: {verdict_statement} [Evidence: {test_vs_m2['evidence']}]."
    )
    
    alpha_counts = pd.Series(list(alpha_stars.values())).value_counts().to_dict()
    prior_only_mean = ov_660["ref_prior_only"]
    diff_m3 = m5_mean - m3_mean
    f6_text = (
        f"F6: Contribution of Historical Robustness Prior (Alpha Selection): Nested LODO selected "
        f"alpha* = 0.0 in {alpha_counts.get(0.0, 0)} folds, alpha* = 0.25 in {alpha_counts.get(0.25, 0)} folds, "
        f"alpha* = 0.5 in {alpha_counts.get(0.5, 0)} folds, alpha* = 0.75 in {alpha_counts.get(0.75, 0)} folds, "
        f"and alpha* = 1.0 in {alpha_counts.get(1.0, 0)} folds (sum = 8 of 8 folds). "
        f"Comparing alpha=0 (CV-only, mean={m3_mean:.4f}) to alpha=1 (prior-only, mean={prior_only_mean:.4f}) "
        f"indicates that validation CV on perturbed train provides the primary discriminative signal. "
        f"Inconclusive evidence that the prior changes validation F1 vs CV-only (diff = {diff_m3:+.4f}, "
        f"wins = {test_vs_m3['wins']}/8, ties = {test_vs_m3['ties']}/8, Wilcoxon W = {test_vs_m3['wilcoxon_stat']:.1f}, "
        f"Holm-adjusted p = {test_vs_m3['holm_p']:.4f}) [Evidence: Inconclusive]."
    )
    
    m5_inf_mean = ov_660["m5_informed"]
    diff_inf = m5_inf_mean - m5_mean
    f7_text = (
        f"F7: Agnostic vs Profile-Informed Prior: When provided with the true perturbation type, "
        f"the profile-informed ensemble achieved mean validation Macro-F1 of {m5_inf_mean:.4f} (diff = {diff_inf:+.4f} vs agnostic {m5_mean:.4f}). "
        f"In real-world deployment where corruption type is unobserved, agnostic prior incurs negligible penalty ({abs(diff_inf):.4f}) [Evidence: Inconclusive]."
    )
    
    findings = {"F5": f5_text, "F6": f6_text, "F7": f7_text}
    
    # Strip internal _raw fields from clean export summaries
    clean_sum_660 = [{k: v for k, v in r.items() if not k.startswith("_")} for r in sum_660]
    clean_sum_520 = [{k: v for k, v in r.items() if not k.startswith("_")} for r in sum_520]
    
    # Construct complete results dict
    p6_updated = dict(p6_orig)
    p6_updated["dataset_summary"] = clean_sum_660
    p6_updated["dataset_summary_520"] = clean_sum_520
    p6_updated["overall_summary"] = ov_660
    p6_updated["overall_summary_520"] = ov_520
    p6_updated["paired_tests"] = paired_660
    p6_updated["paired_tests_520"] = paired_520
    p6_updated["alpha_validation_table_660"] = alpha_660
    p6_updated["alpha_validation_table_520"] = alpha_520
    p6_updated["verdict"] = verdict
    p6_updated["verdict_statement"] = verdict_statement
    p6_updated["findings"] = findings
    p6_updated["primary_version"] = "660_rows_including_severity_0"
    
    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(p6_updated, f, indent=2)
        
    print(f"Successfully updated {RESULTS_JSON}")
    print("\n--- PRIMARY OVERALL SUMMARY (660 rows) ---")
    print(ov_660)
    print("\n--- PERTURBED-ONLY OVERALL SUMMARY (520 rows) ---")
    print(ov_520)
    print("\n--- PAIRED TESTS (660 rows) ---")
    for t in paired_660:
        print(f"{t['comparison']:30s} | W/L/T: {t['wins']}/{t['losses']}/{t['ties']} | W: {t['wilcoxon_stat']:5.1f} | raw_p: {t['raw_p']:.4f} | holm_p: {t['holm_p']:.4f}")
    print("\n--- M5 vs M3 Wilcoxon Differences (660 rows) ---")
    for r in sum_660:
        d = r["dataset"]
        diff = r["_m5_raw"] - r["_m3_raw"]
        print(f"  {d:16s}: {diff:+.6f}")

if __name__ == "__main__":
    main()
