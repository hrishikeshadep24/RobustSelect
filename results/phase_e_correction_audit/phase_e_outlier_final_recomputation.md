# Phase E Correction Audit: Authoritative Outlier Recomputations

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_outlier_final_recomputation.md`  
**Date:** October 31, 2026  
**Audit Purpose:** Provide mathematically definitive, explicitly partitioned dataset-level recomputations for outlier perturbations.

---

## 1. Executive Summary

This document replaces all prior provisional outlier calculations with exact, partitioned, dataset-level recomputations. 

### Core Audit Results:
1. Under **Population A (Primary Set 1 KB Main Grid, $N=6$ numeric datasets)**, the paired mean difference between M5 and M3 is **$-0.001254$** (paired $t(5) = -0.8163, p = 0.4514$; Wilcoxon signed-rank $W = 10.00, p = 1.0000$; 95% bootstrap CI $[-0.0043, +0.0006]$).
2. Under **Population B (All KB Outlier Runs Main+Heldout, $N=6$ numeric datasets)**, the paired mean difference is **$-0.001810$** (paired $t(5) = -1.0761, p = 0.3310$; Wilcoxon $W = 5.00, p = 0.3750$; 95% bootstrap CI $[-0.0052, +0.0001]$).
3. Under **Population C (Set 3 Unseen Datasets, $n=2$ datasets)**, the paired mean difference is **$+0.000103$** (descriptive only: `adult` $+0.000120$, `letter` $+0.000085$).
4. Under **Population D (Combined All Datasets with Outlier Data, $N=8$ datasets)**, the paired mean difference is **$-0.001332$** (paired $t(7) = -1.0485, p = 0.3293$; Wilcoxon $W = 14.00, p = 0.6875$; 95% bootstrap CI $[-0.0039, +0.0001]$).
5. Across **every single population definition**, the difference between M5 and M3 under outlier noise is **NOT statistically significant ($p \ge 0.33$)**, and all 95% bootstrap confidence intervals span zero.
6. The descriptive negative mean is driven exclusively by `glass` (where M5 dropped by $-0.0088$ on main grid and $-0.0102$ across all severities). Excluding `glass`, the mean difference across all other datasets is essentially zero ($\approx -0.000066$).

---

## 2. Recomputation by Population

### Population A: Primary Set 1 KB Main Grid ($N = 6$ Numeric Datasets)
- **Aggregation Hierarchy:** 20 conditions per dataset (4 main severities `[0.05, 0.10, 0.20, 0.30]` $\times$ 5 seeds) averaged within dataset first, yielding $N=6$ paired observations.
- **Excluded Datasets:** `mushroom` and `car-evaluation` (0 numeric features; continuous outliers are structurally N/A).

#### Table 1: Population A Dataset-Level Paired Values ($N=6$)

| Dataset Name | Applicable Conditions | M3 Macro-F1 Mean | M5 Macro-F1 Mean | Paired Difference ($M5 - M3$) |
| :--- | :---: | :---: | :---: | :---: |
| `banknote` | 20 | 0.983650 | 0.983835 | **+0.000185** |
| `churn` | 20 | 0.867105 | 0.866450 | **-0.000655** |
| `glass` | 20 | 0.605575 | 0.596740 | **-0.008835** |
| `optdigits` | 20 | 0.971025 | 0.971645 | **+0.000620** |
| `sonar` | 20 | 0.772685 | 0.772685 | **0.000000** |
| `wine-quality` | 20 | 0.306205 | 0.307365 | **+0.001160** |

#### Population A Inferential Statistics ($N=6$):
- **Mean Paired Difference ($\bar{D}$):** **$-0.001254$**
- **Standard Deviation ($s_D$):** $0.003764$
- **Standard Error ($SE_D$):** $0.001537$
- **Paired $t$-test ($df=5$):** $t = -0.8163, \quad \mathbf{p = 0.4514}$
- **Wilcoxon Signed-Rank Test (Pratt):** $W = 10.00, \quad \mathbf{p = 1.0000}$
- **Wilcoxon Signed-Rank Test (Wilcox, dropping 0):** $W = 5.00, \quad \mathbf{p = 0.6250}$
- **95% Bootstrap Confidence Interval (2,000 resamples):** **$[-0.0043, +0.0006]$**
- **Wins / Losses / Ties:** 3 Wins (`wine-quality`, `optdigits`, `banknote`), 2 Losses (`glass`, `churn`), 1 Tie (`sonar`).

---

### Population B: Complete Knowledge-Base Outlier Suite ($N = 6$ Numeric Datasets, Main + Held-Out)
- **Aggregation Hierarchy:** 30 conditions per dataset (4 main + 2 held-out severities `[0.15, 0.25]` $\times$ 5 seeds) averaged within dataset first, yielding $N=6$ paired observations.

#### Table 2: Population B Dataset-Level Paired Values ($N=6$)

| Dataset Name | Applicable Conditions | M3 Macro-F1 Mean | M5 Macro-F1 Mean | Paired Difference ($M5 - M3$) |
| :--- | :---: | :---: | :---: | :---: |
| `banknote` | 30 | 0.982860 | 0.982987 | **+0.000127** |
| `churn` | 30 | 0.865820 | 0.865240 | **-0.000580** |
| `glass` | 30 | 0.593993 | 0.583803 | **-0.010190** |
| `optdigits` | 30 | 0.970750 | 0.971040 | **+0.000290** |
| `sonar` | 30 | 0.777883 | 0.777883 | **0.000000** |
| `wine-quality` | 30 | 0.304113 | 0.303607 | **-0.000507** |

#### Population B Inferential Statistics ($N=6$):
- **Mean Paired Difference ($\bar{D}$):** **$-0.001810$**
- **Standard Deviation ($s_D$):** $0.004121$
- **Standard Error ($SE_D$):** $0.001682$
- **Paired $t$-test ($df=5$):** $t = -1.0761, \quad \mathbf{p = 0.3310}$
- **Wilcoxon Signed-Rank Test (Pratt):** $W = 5.00, \quad \mathbf{p = 0.3750}$
- **95% Bootstrap Confidence Interval (2,000 resamples):** **$[-0.0052, +0.0001]$**
- **Wins / Losses / Ties:** 2 Wins (`optdigits`, `banknote`), 3 Losses (`glass`, `churn`, `wine-quality`), 1 Tie (`sonar`).

---

### Population C: Set 3 Unseen Datasets ($n = 2$ Datasets)
- **Aggregation Hierarchy:** 20 conditions per dataset (4 main severities $\times$ 5 seeds) averaged within dataset.
- **Reporting Mode:** Strictly descriptive ($n=2$, no inferential $p$-values as pre-registered).

#### Table 3: Population C Dataset-Level Paired Values ($n=2$)

| Dataset Name | Applicable Conditions | M3 Macro-F1 Mean | M5 Macro-F1 Mean | Paired Difference ($M5 - M3$) |
| :--- | :---: | :---: | :---: | :---: |
| `adult` | 20 | 0.787675 | 0.787795 | **+0.000120** |
| `letter` | 20 | 0.917760 | 0.917845 | **+0.000085** |

- **Unseen Descriptive Mean Difference:** **$+0.000103$** (M5 is slightly higher than M3 on both unseen datasets under outlier noise).

---

### Population D: Full Platform Universe with Outlier Data ($N = 8$ Datasets: 6 KB + 2 Unseen)
- **Aggregation Hierarchy:** All 220 conditions averaged within their respective datasets first, producing 8 paired dataset observations.
- **Important Qualification:** Explicitly noted as a pooled sample combining 6 KB datasets with 2 Unseen datasets.

#### Table 4: Population D Dataset-Level Paired Values ($N=8$)

| Dataset Name | Tier | Conditions | M3 Mean | M5 Mean | Paired Difference ($M5 - M3$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `adult` | Unseen | 20 | 0.787675 | 0.787795 | **+0.000120** |
| `banknote` | KB Numeric | 30 | 0.982860 | 0.982987 | **+0.000127** |
| `churn` | KB Numeric | 30 | 0.865820 | 0.865240 | **-0.000580** |
| `glass` | KB Numeric | 30 | 0.593993 | 0.583803 | **-0.010190** |
| `letter` | Unseen | 20 | 0.917760 | 0.917845 | **+0.000085** |
| `optdigits` | KB Numeric | 30 | 0.970750 | 0.971040 | **+0.000290** |
| `sonar` | KB Numeric | 30 | 0.777883 | 0.777883 | **0.000000** |
| `wine-quality` | KB Numeric | 30 | 0.304113 | 0.303607 | **-0.000507** |

#### Population D Inferential Statistics ($N=8$):
- **Mean Paired Difference ($\bar{D}$):** **$-0.001332$**
- **Standard Deviation ($s_D$):** $0.003592$
- **Standard Error ($SE_D$):** $0.001270$
- **Paired $t$-test ($df=7$):** $t = -1.0485, \quad \mathbf{p = 0.3293}$
- **Wilcoxon Signed-Rank Test (Pratt):** $W = 14.00, \quad \mathbf{p = 0.6875}$
- **95% Bootstrap Confidence Interval (2,000 resamples):** **$[-0.0039, +0.0001]$**
- **Wins / Losses / Ties:** 4 Wins, 3 Losses, 1 Tie.

---

## 3. Reconciliation with Main Phase 7 Findings

The revised outlier recomputations are completely consistent with the headline Phase 7 conclusions:
1. **No Universal Outlier Degradation:** M5 does *not* suffer a general, statistically significant penalty under outlier perturbations. Across 4 of the 6 main-grid KB datasets and both unseen datasets, M5 achieved equal or superior performance to M3.
2. **The Localized Nature of the Glass Anomaly:** The negative pooled mean across outlier runs is an artifact of extreme vulnerability in a single dataset (`glass`, $\Delta = -0.0088$ to $-0.0102$).
3. **Primary Hypothesis Unaffected:** Whether outlier noise is analyzed on $N=6$ KB datasets or $N=8$ total datasets, the pre-registered decision rule verdict remains identical: **no statistically significant difference exists between M5 and M3 ($p \ge 0.33$).**
