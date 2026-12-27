# Empirical Results Summary (Code-Generated)

> [!NOTE]
> This document is generated directly from output artifacts by `scripts/generate_results_summary.py`.
> Every figure and table cites its exact relative file path.

## 1. Clean Baseline Benchmark (Phase 2)
**Source Artifact**: [`results/phase2/clean_f1.parquet`](../results/phase2/clean_f1.parquet)
## 2. Cross-Dataset Stress Profiles & Meta-Features (Phase 4)
**Source Artifacts**:
- Profiles: [`results/phase4/profiles.json`](../results/phase4/profiles.json)
- Mantel Test & Distance: [`results/phase4/similarity.json`](../results/phase4/similarity.json)

### Mantel Matrix Permutation Test
- **Observed Spearman r**: `-0.2117`
- **Two-Tailed Permutation p**: `0.4239` (10,000 permutations)
- **Decision**: Fail to reject null (p > 0.10). Tabular meta-features show no statistically significant correlation with algorithm perturbation response distance.

## 3. Prior Recommendation Engine & Nested LODO Benchmark (Phase 5)
**Source Artifact**: [`results/phase5/lodo_evaluation.json`](../results/phase5/lodo_evaluation.json)

### LODO Outer-Fold Performance Comparison (8 Validation Datasets)

| Prior Method | Mean Spearman ρ | Kendall τ | Top-1 Hit Rate | Top-2 Hit Rate |
| --- | --- | --- | --- | --- |
| Random Guessing (Exact Expectation) | 0.0000 | 0.0000 | 16.7% | 33.3% |
| P_global (Dataset-Agnostic Baseline) | 0.1306 | 0.0881 | 14.3% | 35.7% |
| P_sim (k=3 Similarity-Weighted) | 0.1884 | 0.1398 | 28.6% | 35.7% |
| P_blend (Nested LODO λ Selection) | 0.1898 | 0.1262 | 21.4% | 39.3% |
| Oracle Upper Bound (Actual Ranking) | 1.0000 | 1.0000 | 100.0% | 100.0% |

### Pre-Registered Non-Parametric Paired Tests
| Comparison | Folds Won | Mean Diff | Wilcoxon W | Raw p | Holm p |
| --- | --- | --- | --- | --- | --- |
| P_sim vs P_global | 5/8 (losses: 3, ties: 0) | +0.0423 | 13.0 | 0.5469 | 0.7500 |
| P_blend vs P_global | 5/8 (losses: 2, ties: 1) | +0.0482 | 8.0 | 0.3750 | 0.7500 |

> **Verdict**: No evidence that similarity improves on a global prior (absence of evidence). P_global achieved mean Spearman rho = +0.1306 (wins vs P_sim: 3/8, vs P_blend: 2/8). Neither P_sim (rho = +0.1884, 5/8 wins) nor P_blend (rho = +0.1898, 5/8 wins) met the pre-registered decision rule (mean Spearman superiority AND >= 6/8 fold wins; ties are not wins). Note: n = 8 outer folds is low statistical power (Wilcoxon p_Holm = 0.7500 for P_sim, 0.7500 for P_blend).

## 4. Adaptive Hybrid Ensemble Benchmarking (Phase 6)
**Source Artifact**: [`results/phase6/phase6_results.json`](../results/phase6/phase6_results.json)

### Primary Evaluation: Validation Macro-F1 across All 660 Conditions
*(Primary grid named in Phase 7 Plan: 520 perturbed + 140 baseline runs)*

| Dataset | M1 (Best CV) | M2 (Equal) | M3 (CV-Only) | M4 (Hist Prior) | M5 (Adaptive) |
| --- | --- | --- | --- | --- | --- |
| wine-quality | 0.2962 | 0.2927 | 0.2998 | 0.3009 | 0.2986 |
| mushroom | 0.9997 | 0.9989 | 0.9996 | 0.9925 | 0.9995 |
| churn | 0.8705 | 0.8232 | 0.8715 | 0.8756 | 0.8639 |
| glass | 0.5987 | 0.6026 | 0.6084 | 0.6129 | 0.6084 |
| sonar | 0.7031 | 0.7902 | 0.7882 | 0.8026 | 0.7889 |
| optdigits | 0.9748 | 0.9771 | 0.9796 | 0.9723 | 0.9797 |
| banknote | 0.9910 | 0.9918 | 0.9932 | 0.9855 | 0.9930 |
| car-evaluation | 0.8844 | 0.9417 | 0.9529 | 0.8405 | 0.9447 |
| **Overall Unweighted Mean** | **0.7898** | **0.8023** | **0.8117** | **0.7978** | **0.8096** |

### Alpha Grid Comparison
- **660-row primary grid**: `alpha_0.0: 0.8117`, `alpha_0.25: 0.8121`, `alpha_0.50: 0.8119`, `alpha_0.75: 0.8116`, `alpha_1.0: 0.8089`
- **520-row perturbed grid**: `alpha_0.0: 0.8088`, `alpha_0.25: 0.8086`, `alpha_0.50: 0.8082`, `alpha_0.75: 0.8062`, `alpha_1.0: 0.8033`

### Wilcoxon Signed-Rank Paired Tests (n = 8 Datasets, Continuous Rank)
| Comparison | Mean Diff | W Stat | Tie Handling | Exact Raw p | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Method 5 vs Method 1 (Best Single CV) | +0.0198 | 6.0 | Continuous unrounded | 0.1094 | 0.3281 | Inconclusive |
| Method 5 vs Method 2 (Equal Weight) | +0.0073 | 3.0 | Continuous unrounded | 0.0391 | 0.1562 | Inconclusive |
| Method 5 vs Method 3 (CV-Weighted alpha=0) | -0.0021 | 5.0 | zero_method='wilcox' (glass=0.0 discarded, ranks 1-7 assigned; optdigits=+0.000045, sonar=+0.000661 positive sum W=5.0) | 0.1562 | 0.3281 | Inconclusive |
| Method 5 vs Method 4 (Historical Only) | +0.0117 | 16.0 | Continuous unrounded | 0.8438 | 0.8438 | Inconclusive |

## 5. Phase 7 Held-Out Test Evaluation & Governance
**Plan File**: `config/phase7_plan.yaml`
**Recorded Plan Hash**: `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700`

**Source Artifact**: [`results/phase7/phase7_results.json`](../results/phase7/phase7_results.json)

- **Status**: `completed` (50/50 test split reads logged)
- **KB Main Test Macro-F1 (520 conditions)**: M1=`0.7887`, M2=`0.7966`, M3=`0.8100`, M4=`0.7919`, M5=`0.8098`, Oracle=`0.8268`
- **Held-Out Severities 15% & 25% (280 conditions)**: M3=`0.8003`, M5=`0.8002`, Oracle=`0.8156`
- **Verdict**: No evidence that the historical robustness prior improves on validation-only CV weighting on held-out test data. Method 5 achieved mean test Macro-F1 of 0.8098 vs 0.8100 for CV-weighted (diff = -0.0002, wins = 3/8, ties = 2/8, Holm p = 1.0000).

> [!NOTE]
> Earlier interrupted partial evaluations (e.g., `quarantine_run2`) remain sealed in `results/phase7/quarantine*` with SHA-256 checksums for provenance, while the finalized 950-condition evaluation ran under ratified Amendment 3 (`config/phase7_plan_amendment_3.yaml`).
