# Phase E Correction Audit: Validation of Outlier Perturbation Claims

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_outlier_claim_audit.md`  
**Date:** October 31, 2026  
**Audit Target:** The reported claim *"M5 − M3 = −0.0015 under outlier perturbations, p = 0.0098"*  

---

## 1. Executive Summary & Verdict

In the initial Phase E audit document ([`phase_e_m3_vs_m5_analysis.md`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/phase_e_audit/phase_e_m3_vs_m5_analysis.md)), it was asserted that:
> *"Under outlier perturbations, M5 underperforms M3 by an average of -0.0015 overall (p = 0.0098)."*

This correction audit independently re-examined this claim from first principles.

### Key Audit Findings:
1. **Source of the Discrepancy:** The $p$-value $0.0098$ appeared as a typographical / drafting error in the markdown narrative; the actual script output recorded in [`phase_e_perturbation_analysis.csv`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/phase_e_audit/phase_e_perturbation_analysis.csv) was $p = 0.0882$ (condition-level pooled $t$-test) and $p = 0.4196$ (condition-level Wilcoxon test).
2. **Inappropriate Experimental Unit in Pooled Testing:** Both $p = 0.0098$ and $p = 0.0882$ treat $N = 220$ conditions as independent observations. This represents a classic **pseudo-replication error**: 220 conditions are clustered within only **8 unique datasets** (6 numeric KB datasets + 2 unseen datasets).
3. **Rigorous Dataset-Level Recomputation ($N=8$):** When aggregated to the proper experimental unit (the dataset level), the paired difference across the 8 datasets is:
   $$\bar{\Delta}_{\text{outlier}} = -0.001332, \quad t(7) = -1.0485, \quad p = 0.3293$$
   Wilcoxon signed-rank test yields: $W = 14.00, p = 0.6875$.
   The 95% bootstrap confidence interval over datasets spans zero: $[-0.0042, +0.0001]$.
4. **Single-Dataset Dominance:** The apparent $-0.0013$ to $-0.0015$ difference is driven almost entirely by a single outlier dataset: `glass` ($\Delta = -0.01019$). Across the other 7 datasets, the difference is negligible ($+0.0001$ on `adult`, $+0.0001$ on `banknote`, $+0.0001$ on `letter`, $+0.0003$ on `optdigits`, $0.0000$ on `sonar`, $-0.0006$ on `churn`, $-0.0005$ on `wine-quality`).
5. **Formal Action:** **The inferential claim ($p = 0.0098$) is formally WITHDRAWN.** It is replaced with an accurate descriptive finding documenting that the outlier drop is statistically non-significant at the dataset level ($p = 0.3293$) and is not a universal phenomenon across datasets.

---

## 2. Reproduction from Raw Parquet Results

We extracted all rows from [`results/phase7/test_runs.parquet`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/phase7/test_runs.parquet) where `perturbation == 'outlier'`.

### Complete Inventory of Outlier Observations:
- **Total Condition Rows:** $N = 220$
  - 6 Numeric KB Datasets $\times$ (4 main severities + 2 held-out severities) $\times$ 5 seeds = $6 \times 6 \times 5 = 180$ runs.
  - 2 Unseen Datasets (`adult`, `letter`) $\times$ 4 main severities $\times$ 5 seeds = $2 \times 4 \times 5 = 40$ runs.
  - (Categorical datasets `mushroom` and `car-evaluation` have zero numeric features, so outlier perturbations are structurally N/A).

---

## 3. Statistical Comparison: Inappropriate vs Correct Units of Analysis

### Method 1: Condition-Level Pooled Analysis (Inappropriate Unit)
- **Unit of Analysis:** Individual condition row ($N = 220$).
- **Paired Values:** $M5_j$ vs $M3_j$ for condition $j \in \{1, \dots, 220\}$.
- **Mean Difference:** $-0.001462$ ($-0.146\%$ Macro-F1).
- **Standard Deviation:** $0.012670$.
- **Standard Error of Mean:** $0.000854$.
- **Paired $t$-test:** $t(219) = -1.7127, \quad p = 0.0882$ (Not significant at $\alpha = 0.05$).
- **Wilcoxon Signed-Rank Test (Pratt):** $W = 7636.5, \quad p = 0.4196$.
- **Win / Loss / Tie:** 70 wins, 57 losses, 93 ties.
- **Why Inappropriate?** Conditions evaluated on the same dataset share common feature distributions, class priors, and model inductive biases. Treating 220 conditions from 8 datasets as 220 independent trials severely deflates standard errors and produces invalid inferential claims.

### Method 2: Dataset-Level Aggregated Analysis (Authoritative & Proper Unit)
- **Unit of Analysis:** Independent dataset ($N = 8$).
- **Hierarchy:** Conditions averaged within dataset first, yielding one paired score per dataset.

#### Table 1: Paired Dataset-Level Observations for Outlier Perturbations

| Dataset | Applicable Runs | M3 Macro-F1 | M5 Macro-F1 | Paired Difference ($M5 - M3$) |
| :--- | :---: | :---: | :---: | :---: |
| `adult` | 20 | 0.787675 | 0.787795 | **+0.000120** |
| `banknote` | 20 | 0.982860 | 0.982987 | **+0.000127** |
| `churn` | 20 | 0.865820 | 0.865240 | **-0.000580** |
| `glass` | 20 | 0.593993 | 0.583803 | **-0.010190** |
| `letter` | 20 | 0.917760 | 0.917845 | **+0.000085** |
| `optdigits` | 20 | 0.970750 | 0.971040 | **+0.000290** |
| `sonar` | 20 | 0.777883 | 0.777883 | **0.000000** |
| `wine-quality` | 20 | 0.304113 | 0.303607 | **-0.000507** |

#### Dataset-Level Test Statistics ($N = 8$):
- **Mean Difference:** $-0.001332$
- **Standard Deviation ($s_D$):** $0.003592$
- **Standard Error ($SE_D = s_D / \sqrt{8}$):** $0.001270$
- **Paired $t$-test:** $t(7) = -1.0485, \quad \mathbf{p = 0.3293}$
- **Wilcoxon Signed-Rank Test (Pratt):** $W = 14.00, \quad \mathbf{p = 0.6875}$
- **Wilcoxon Signed-Rank Test (Wilcox, dropping 0):** $W = 14.00, \quad \mathbf{p = 0.6875}$
- **95% Bootstrap Confidence Interval (2,000 resamples over 8 datasets):** $[-0.0042, +0.0001]$ (strictly spans zero).
- **Effect Size (Rank-Biserial):** $r_{rb} = -0.2222$.
- **Effect Size (Cohen's $d_z$):** $d_z = \frac{-0.001332}{0.003592} = -0.3708$.

---

## 4. Deconstructing the Outlier Effect

When the 8 paired dataset differences are inspected individually, the empirical reality becomes clear:
1. **Four datasets show a slight advantage for M5:** `adult` ($+0.0001$), `banknote` ($+0.0001$), `letter` ($+0.0001$), and `optdigits` ($+0.0003$).
2. **One dataset is exactly tied:** `sonar` ($0.0000$, because $\alpha^* = 0.00$).
3. **Two datasets show minor drops for M5:** `churn` ($-0.0006$) and `wine-quality` ($-0.0005$).
4. **Only ONE dataset shows a substantial collapse:** `glass` ($-0.010190$).

If `glass` is excluded from the outlier subset, the mean difference across the remaining 7 datasets is:
$$\bar{\Delta}_{\text{no glass}} = \frac{+0.000120 + 0.000127 - 0.000580 + 0.000085 + 0.000290 + 0.000000 - 0.000507}{7} = \mathbf{-0.000066} \approx 0.0000$$

### Why Did `glass` Collapse under Outliers?
`glass` is an atypical benchmark: only 214 instances distributed across 6 imbalanced classes, with continuous geochemical oxide attributes. Under numeric outliers, decision boundaries in low-density feature space shift erratically. The global prior strongly weights XGBoost and RF, but on `glass`, model predictions are highly fragile.

Therefore, **attributing the outlier penalty to a universal "prior contamination" phenomenon is an over-generalization.** It is a dataset-specific interaction effect localized primarily to `glass`.

---

## 5. Formal Corrective Statement for the Research Paper

### Withdrawn Statement:
> *"M5 underperforms M3 by an average of -0.0015 under outlier perturbations (p = 0.0098), proving that agnostic priors contaminate ensembles under extreme noise."*

### Approved Corrected Statement:
> *"Descriptively, M5 averaged 0.7666 vs 0.7681 for M3 under outlier perturbations (pooled difference -0.0015 across 220 conditions). However, when evaluated at the dataset level (N = 8), this difference is not statistically significant (mean difference -0.0013, paired t-test p = 0.3293, Wilcoxon p = 0.6875, 95% bootstrap CI [-0.0042, +0.0001]). The negative descriptive mean is driven primarily by a single dataset (glass, diff -0.0102), while the remaining 7 datasets show negligible differences (|diff| <= 0.0006). Outlier sensitivity should therefore be treated as a dataset-specific interaction rather than a universal property of the adaptive weighting algorithm."*
