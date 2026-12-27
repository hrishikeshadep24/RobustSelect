"""RobustSelect Amendment 4: Statistical Analysis Engine.

Processes results/external_benchmark/data/external_benchmark_runs.parquet.
Computes:
1. Dataset-level aggregations and grand means across N=8 KB datasets.
2. Corruption-wise and severity-wise performance breakdowns.
3. Omnibus Friedman rank test across competing methods (Demšar, 2006).
4. Post-hoc paired Wilcoxon signed-rank tests with Holm-Bonferroni correction.
5. 2,000-resample bootstrap 95% confidence intervals and rank-biserial effect sizes.
6. Exports tables and statistical results to results/external_benchmark/analysis/.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, wilcoxon

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
DATA_PARQUET = BENCHMARK_DIR / "data" / "external_benchmark_runs.parquet"
ANALYSIS_DIR = BENCHMARK_DIR / "analysis"

METHODS = [
    "m1_best_single_f1",
    "m2_equal_weight_f1",
    "m3_cv_weighted_f1",
    "m4_hist_selection_f1",
    "m5_adaptive_f1",
    "knora_e_f1",
    "knora_u_f1",
    "caruana_f1",
]

METHOD_LABELS = {
    "m1_best_single_f1": "M1 Best Single",
    "m2_equal_weight_f1": "M2 Equal Weight",
    "m3_cv_weighted_f1": "M3 CV-Weighted",
    "m4_hist_selection_f1": "M4 Historical (Li et al. insp.)",
    "m5_adaptive_f1": "M5 RobustSelect Hybrid",
    "knora_e_f1": "KNORA-E (Ko et al. 2008)",
    "knora_u_f1": "KNORA-U (Ko et al. 2008)",
    "caruana_f1": "Caruana Greedy (ICML 2004)",
    "ref_oracle_f1": "Ref: Oracle Upper Bound",
    "ref_prior_only_f1": "Ref: Prior-Only",
}

ALL_METHODS = METHODS + ["ref_oracle_f1", "ref_prior_only_f1"]


def compute_bootstrap_ci(
    diffs: np.ndarray, n_boot: int = 2000, ci: float = 0.95, seed: int = 42
) -> tuple[float, float]:
    """Computes non-parametric bootstrap confidence interval for the mean difference."""
    rng = np.random.RandomState(seed)
    n = len(diffs)
    boot_means = np.empty(n_boot)
    for i in range(n_boot):
        sample = rng.choice(diffs, size=n, replace=True)
        boot_means[i] = np.mean(sample)
    lower = float(np.percentile(boot_means, (1.0 - ci) / 2.0 * 100))
    upper = float(np.percentile(boot_means, (1.0 + ci) / 2.0 * 100))
    return round(lower, 4), round(upper, 4)


def run_analysis() -> dict[str, Any]:
    """Executes complete statistical analysis pipeline."""
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_PARQUET.exists():
        raise FileNotFoundError(f"Missing benchmark data: {DATA_PARQUET}")

    df = pd.read_parquet(DATA_PARQUET)
    assert len(df) == 520, f"Expected 520 runs, got {len(df)}"

    # 1. Dataset-level aggregation (Demšar standard)
    kb_datasets = df["dataset"].unique().tolist()
    ds_rows = []
    for d in kb_datasets:
        sub = df[df["dataset"] == d]
        row = {"dataset": d, "n_runs": len(sub)}
        for m in ALL_METHODS:
            row[m] = float(sub[m].mean())
        ds_rows.append(row)

    df_ds = pd.DataFrame(ds_rows)
    df_ds.to_csv(ANALYSIS_DIR / "dataset_summary.csv", index=False)

    # Dataset-weighted Grand Mean (average of dataset means)
    grand_means = {m: float(df_ds[m].mean()) for m in ALL_METHODS}

    # Condition-weighted Mean
    cond_means = {m: float(df[m].mean()) for m in ALL_METHODS}

    # 2. Performance by Corruption Type
    perts = df["perturbation"].unique().tolist()
    pert_rows = []
    for p in perts:
        sub_p = df[df["perturbation"] == p]
        row = {"perturbation": p, "n_runs": len(sub_p)}
        for m in ALL_METHODS:
            row[m] = float(sub_p[m].mean())
        pert_rows.append(row)
    df_pert = pd.DataFrame(pert_rows)
    df_pert.to_csv(ANALYSIS_DIR / "corruption_summary.csv", index=False)

    # 3. Performance by Severity
    sevs = sorted(df["severity"].unique().tolist())
    sev_rows = []
    for s in sevs:
        sub_s = df[df["severity"] == s]
        row = {"severity": float(s), "n_runs": len(sub_s)}
        for m in ALL_METHODS:
            row[m] = float(sub_s[m].mean())
        sev_rows.append(row)
    df_sev = pd.DataFrame(sev_rows)
    df_sev.to_csv(ANALYSIS_DIR / "severity_summary.csv", index=False)

    # 4. Statistical Tests (N=8 Datasets)
    # 4.1 Omnibus Friedman Test across 8 competing methods (exclude Oracle/Prior)
    method_arrays = [df_ds[m].values for m in METHODS]
    f_stat, f_pval = friedmanchisquare(*method_arrays)

    # 4.2 Paired Wilcoxon Signed-Rank Tests (M5 vs all competitors, M3 vs external competitors)
    paired_comparisons = [
        ("M5 vs KNORA-E", "m5_adaptive_f1", "knora_e_f1"),
        ("M5 vs KNORA-U", "m5_adaptive_f1", "knora_u_f1"),
        ("M5 vs Caruana Greedy", "m5_adaptive_f1", "caruana_f1"),
        ("M5 vs M2 Equal", "m5_adaptive_f1", "m2_equal_weight_f1"),
        ("M5 vs M3 CV-Wt", "m5_adaptive_f1", "m3_cv_weighted_f1"),
        ("M5 vs M1 Best Single", "m5_adaptive_f1", "m1_best_single_f1"),
        ("M5 vs M4 Historical", "m5_adaptive_f1", "m4_hist_selection_f1"),
        ("M3 vs KNORA-E", "m3_cv_weighted_f1", "knora_e_f1"),
        ("M3 vs KNORA-U", "m3_cv_weighted_f1", "knora_u_f1"),
        ("M3 vs Caruana Greedy", "m3_cv_weighted_f1", "caruana_f1"),
    ]

    paired_results = []
    raw_p_values = []

    for name, m_a, m_b in paired_comparisons:
        vec_a = df_ds[m_a].values
        vec_b = df_ds[m_b].values
        diffs = vec_a - vec_b
        mean_diff = float(np.mean(diffs))

        wins = int(np.sum(diffs > 1e-6))
        losses = int(np.sum(diffs < -1e-6))
        ties = int(np.sum(np.abs(diffs) <= 1e-6))

        # Wilcoxon signed-rank test
        non_zero_diffs = diffs[np.abs(diffs) > 1e-6]
        if len(non_zero_diffs) == 0:
            w_stat, p_val = float(len(diffs) * (len(diffs) + 1) / 4), 1.0
        else:
            try:
                res_w = wilcoxon(vec_a, vec_b, alternative="two-sided")
                w_stat, p_val = float(res_w.statistic), float(res_w.pvalue)
            except Exception:
                w_stat, p_val = 0.0, 1.0

        ci_low, ci_high = compute_bootstrap_ci(diffs)

        # Rank-biserial correlation effect size
        n_pairs = len(vec_a)
        total_rank_sum = n_pairs * (n_pairs + 1) / 2
        rank_biserial = float(1.0 - (2.0 * w_stat / total_rank_sum)) if total_rank_sum > 0 else 0.0

        paired_results.append({
            "comparison": name,
            "method_a": m_a,
            "method_b": m_b,
            "mean_diff": round(mean_diff, 4),
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "wilcoxon_w": round(w_stat, 2),
            "raw_p": round(p_val, 6),
            "ci_95": [ci_low, ci_high],
            "rank_biserial": round(rank_biserial, 4),
        })
        raw_p_values.append(p_val)

    # Holm-Bonferroni correction across the primary M5 comparisons (first 7 pairs)
    m5_indices = list(range(7))
    m5_p_vals = [raw_p_values[i] for i in m5_indices]
    sorted_order = np.argsort(m5_p_vals)
    m_tests = len(m5_indices)

    holm_p_vals = [1.0] * m_tests
    for rank_idx, orig_idx in enumerate(sorted_order):
        multiplier = m_tests - rank_idx
        adjusted = min(1.0, m5_p_vals[orig_idx] * multiplier)
        holm_p_vals[orig_idx] = adjusted

    # Ensure monotonicity
    for k in range(1, m_tests):
        idx_prev = sorted_order[k - 1]
        idx_cur = sorted_order[k]
        if holm_p_vals[idx_cur] < holm_p_vals[idx_prev]:
            holm_p_vals[idx_cur] = holm_p_vals[idx_prev]

    for i, idx_orig in enumerate(m5_indices):
        paired_results[idx_orig]["holm_p"] = round(holm_p_vals[i], 4)

    # Also Holm-correct M3 comparisons (indices 7, 8, 9)
    m3_indices = [7, 8, 9]
    m3_p_vals = [raw_p_values[i] for i in m3_indices]
    sorted_m3 = np.argsort(m3_p_vals)
    for rank_idx, orig_idx in enumerate(sorted_m3):
        mult = 3 - rank_idx
        adj = min(1.0, m3_p_vals[orig_idx] * mult)
        paired_results[m3_indices[orig_idx]]["holm_p"] = round(adj, 4)

    results_payload = {
        "dataset_rows": ds_rows,
        "grand_means": grand_means,
        "condition_means": cond_means,
        "friedman_omnibus": {
            "statistic": round(float(f_stat), 4),
            "p_value": float(f_pval),
            "df": len(METHODS) - 1,
            "significant_at_05": bool(f_pval < 0.05),
        },
        "paired_tests": paired_results,
    }

    with open(ANALYSIS_DIR / "statistical_tests.json", "w", encoding="utf-8") as f:
        json.dump(results_payload, f, indent=2)

    print("=== STATISTICAL ANALYSIS COMPLETE ===")
    print(f"Friedman Omnibus Q = {f_stat:.4f}, p = {f_pval:.6e}")
    print("\nDataset Grand Means:")
    for m in ALL_METHODS:
        print(f"  {METHOD_LABELS[m]:32s}: {grand_means[m]:.4f}")

    return results_payload


if __name__ == "__main__":
    run_analysis()
