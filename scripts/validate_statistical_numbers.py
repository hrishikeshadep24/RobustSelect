import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_parquet("results/phase7/test_runs.parquet")

# 1. Set 1: KB Main Grid (520 conditions)
main_df = df[~df["is_heldout_severity"] & ~df["is_unseen_dataset"]]
print(f"Main Grid Conditions: {len(main_df)}")

# Dataset-level aggregation (unit of analysis = dataset, N=8)
ds_agg = main_df.groupby("dataset")[
    ["m1_best_single_f1", "m2_equal_weight_f1", "m3_cv_weighted_f1", 
     "m4_hist_selection_f1", "m5_adaptive_f1", "ref_oracle_f1", "ref_prior_only_f1"]
].mean()

print("\n--- Dataset-Level Means (Main Grid, N=8) ---")
print(ds_agg.round(6))

overall_means = ds_agg.mean()
print("\n--- Overall Method Means across 8 KB Datasets ---")
print(overall_means.round(6))

# Friedman Test
methods = ["m1_best_single_f1", "m2_equal_weight_f1", "m3_cv_weighted_f1", "m4_hist_selection_f1", "m5_adaptive_f1"]
stat_f, p_f = stats.friedmanchisquare(*[ds_agg[m] for m in methods])
print(f"\nFriedman Omnibus Test (5 methods, N=8): stat = {stat_f:.6f}, p = {p_f:.6e}")

# Paired Wilcoxon signed-rank tests against M5
comparisons = [
    ("m5_adaptive_f1", "m1_best_single_f1", "M5 vs M1 (Single)"),
    ("m5_adaptive_f1", "m2_equal_weight_f1", "M5 vs M2 (Equal)"),
    ("m5_adaptive_f1", "m3_cv_weighted_f1", "M5 vs M3 (CV-Wt)"),
    ("m5_adaptive_f1", "m4_hist_selection_f1", "M5 vs M4 (Hist)"),
]

wilcoxon_results = []
for m5_col, comp_col, label in comparisons:
    diff = ds_agg[m5_col] - ds_agg[comp_col]
    mean_diff = diff.mean()
    # Wilcoxon two-sided
    w_res = stats.wilcoxon(ds_agg[m5_col], ds_agg[comp_col], alternative="two-sided")
    wilcoxon_results.append({
        "label": label,
        "mean_diff": mean_diff,
        "stat": w_res.statistic,
        "p_raw": w_res.pvalue,
        "wins": int((diff > 0).sum()),
        "losses": int((diff < 0).sum()),
        "ties": int((diff == 0).sum()),
    })

# Holm-Bonferroni correction
wilcoxon_results.sort(key=lambda x: x["p_raw"])
m = len(wilcoxon_results)
for i, r in enumerate(wilcoxon_results):
    k = m - i
    r["p_holm"] = min(1.0, r["p_raw"] * k)

print("\n--- Paired Wilcoxon Signed-Rank Tests (N=8) ---")
for r in wilcoxon_results:
    print(f"{r['label']:<20}: Mean Diff = {r['mean_diff']:+.6f}, Wins={r['wins']}, Losses={r['losses']}, Ties={r['ties']}, Stat={r['stat']}, Raw p = {r['p_raw']:.5f}, Holm p = {r['p_holm']:.5f}")

# 2. Held-out Severities (280 conditions)
held_df = df[df["is_heldout_severity"] & ~df["is_unseen_dataset"]]
held_agg = held_df.groupby("dataset")[["m3_cv_weighted_f1", "m5_adaptive_f1"]].mean()
held_diff = (held_agg["m5_adaptive_f1"] - held_agg["m3_cv_weighted_f1"]).mean()
print(f"\nHeld-out Severities (N=8, 280 conds): M5 Mean = {held_agg['m5_adaptive_f1'].mean():.6f}, M3 Mean = {held_agg['m3_cv_weighted_f1'].mean():.6f}, Diff = {held_diff:+.6f}")

# 3. Unseen Transfer Datasets (150 conditions)
unseen_df = df[df["is_unseen_dataset"]]
unseen_agg = unseen_df.groupby("dataset")[["m1_best_single_f1", "m2_equal_weight_f1", "m3_cv_weighted_f1", "m4_hist_selection_f1", "m5_adaptive_f1"]].mean()
print(f"\nUnseen Datasets (N=2, 150 conds):")
print(unseen_agg.round(6))
