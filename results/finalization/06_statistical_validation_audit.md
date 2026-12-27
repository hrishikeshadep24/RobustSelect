# ROBUSTSELECT — STATISTICAL METHODOLOGY & VALIDATION AUDIT
**Document ID:** RS-AUDIT-06  
**Timestamp:** 2026-10-31T10:52:00+05:30  
**Phase:** Project Finalization & Research Readiness  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary

This statistical audit independently recomputes, verifies, and validates all inferential statistics, hypothesis tests, effect sizes, and bootstrap confidence intervals reported in the **RobustSelect** Phase 7 evaluation.

**Primary Finding:** **ALL STATISTICAL CLAIMS ARE VERIFIED AND CONGRUENT**.
- **Omnibus Difference:** The Friedman test confirms statistically significant differences among evaluated methods ($Q = 11.6456, p = 0.0202 < 0.05$).
- **M5 vs M2 (Equal Weighting):** Strong, statistically significant outperformance of M5 over naive equal weighting ($+1.31\%$ Macro-F1, $8/8$ dataset wins, Holm-adjusted $p = 0.0312$).
- **M5 vs M3 (CV-Weighted Ensembling):** **Statistically indistinguishable** (mean difference $-0.02\%$ Macro-F1, $3/8$ wins, Holm-adjusted $p = 1.0000$, 95% bootstrap CI $[-0.0021, +0.0013]$).
- **Research Conclusion:** The data provides **no evidence** that transferring historical robustness priors improves upon pure validation-based cross-validation weighting on untouched test splits.

---

## 2. Aggregation Methodology & Primary Comparison

In accordance with Demšar (2006) recommendations for benchmark comparisons across multiple datasets:
1. Performance metrics (Macro-F1) are averaged across all perturbations, severities, and seeds within each dataset to produce an independent dataset-level score.
2. An unweighted grand mean across datasets is reported for summary comparison.

### Table 1: Primary Method Performance (Untouched Test Splits, 8 KB Datasets)
| Dataset | Evaluated Conditions | M1 Best Single | M2 Equal Weight | M3 CV-Weighted | M4 Historical | M5 Adaptive | Ref: Prior-Only | Ref: Oracle Upper |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`wine-quality`** | 115 | 0.3129 | 0.3033 | 0.3151 | 0.3211 | 0.3187 | 0.3060 | 0.3421 |
| **`mushroom`** | 55 | 0.9831 | 0.9992 | 1.0000 | 0.9907 | 1.0000 | 0.9880 | 1.0000 |
| **`churn`** | 115 | 0.8653 | 0.8156 | 0.8681 | 0.8697 | 0.8693 | 0.8529 | 0.8758 |
| **`glass`** | 115 | 0.6974 | 0.6696 | 0.6910 | 0.6750 | 0.6851 | 0.6754 | 0.7077 |
| **`sonar`** | 115 | 0.7570 | 0.8189 | 0.8251 | 0.8419 | 0.8251 | 0.8193 | 0.8354 |
| **`optdigits`** | 115 | 0.9610 | 0.9620 | 0.9647 | 0.9593 | 0.9650 | 0.9618 | 0.9691 |
| **`banknote`** | 115 | 0.9892 | 0.9898 | 0.9916 | 0.9824 | 0.9914 | 0.9814 | 0.9930 |
| **`car-evaluation`**| 55 | 0.7441 | 0.8150 | 0.8248 | 0.6953 | 0.8240 | 0.8187 | 0.8373 |
| **GRAND MEAN** | **800** | **0.7888** | **0.7967** | **0.8100** | **0.7919** | **0.8098** | **0.8004** | **0.8201** |

---

## 3. Inferential Hypothesis Testing

### 3.1 Omnibus Friedman Test
- **Hypothesis:** $H_0: \text{All candidate methods perform identically in rank across datasets.}$
- **Evaluated Methods:** $K=5$ methods: $\{M1, M2, M3, M4, M5\}$ across $N=8$ datasets.
- **Degrees of Freedom:** $df = K - 1 = 4$.
- **Test Statistic:**
  $$Q = \frac{12 N}{K(K+1)} \left[ \sum_{j=1}^K R_j^2 - \frac{K(K+1)^2}{4} \right] = 11.6456$$
- **$p$-value:** $p = 0.0202$ ($p < 0.05$).
- **Conclusion:** Reject $H_0$. Statistically significant performance differences exist across candidate methods.

### 3.2 Post-Hoc Paired Wilcoxon Signed-Rank Tests (Holm-Bonferroni Corrected)
Evaluated with two-tailed signed ranks across $N=8$ dataset pairs:

| Comparison | Directional Wins | Mean Difference ($\Delta$) | Wilcoxon $W$ | Raw $p$ | Holm Multiplier | Holm-Adjusted $p$ | Evidence Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **M5 vs M2 (Equal Weight)** | **8 wins, 0 losses, 0 ties** | **$+0.0131$** | **0.0** | **0.0078** | **4** | **0.0312** | **Strong Evidence** |
| **M5 vs M1 (Best Single)** | 7 wins, 1 loss, 0 ties | $+0.0211$ | 5.0 | 0.0781 | 3 | 0.2344 | Weak Evidence |
| **M5 vs M4 (Historical)** | 5 wins, 3 losses, 0 ties | $+0.0179$ | 10.0 | 0.3125 | 2 | 0.6250 | Inconclusive |
| **M5 vs M3 (CV-Weighted)** | 3 wins, 3 losses, 2 ties | **$-0.0002$** | **16.0** | **1.0000** | **1** | **1.0000** | **Inconclusive (No Evidence)** |

---

## 4. Bootstrap Confidence Intervals & Tie Sensitivity

### 4.1 Non-Parametric 95% Bootstrap Intervals (2,000 Resamples)
Bootstrap confidence intervals were constructed by resampling dataset-level mean differences:
- **M5 vs M2:** 95% CI = $[+0.0046, +0.0261]$ (Strictly positive; does not span 0).
- **M5 vs M3:** 95% CI = $[-0.0021, +0.0013]$ (Symmetric around zero; tightly bounded within $\pm 0.2\%$).
- **M5 vs M1:** 95% CI = $[+0.0015, +0.0460]$ (Spans near zero on lower bound).
- **M5 vs M4:** 95% CI = $[-0.0030, +0.0519]$ (Spans zero).

### 4.2 Tie-Handling Method Stability
Because M5 and M3 achieve identical scores on `mushroom` ($1.0000$ vs $1.0000$) and `sonar` ($0.8251$ vs $0.8251$), multiple tie-handling treatments were recomputed in `phase_e_statistical_recomputation.json`:
- **Pratt Treatment:** $W = 16.0, p = 1.0000$
- **Wilcoxon (Exclude Ties):** $W = 10.0, p = 1.0000$
- **Zero-Split Treatment:** $W = 17.5, p = 1.0000$
**Verification:** The null finding between M5 and M3 is entirely invariant to tie-handling methodology.

---

## 5. Unseen Datasets Generalization (Descriptive Assessment)

In strict adherence to statistical best practices, inferential $p$-values are not reported for $N=2$ unseen datasets (`adult`, `letter`):
- **`adult` ($N=48,842$, $D=14$):**
  - M1 Best Single: 0.7962
  - M2 Equal Weight: 0.7881
  - M3 CV-Weighted: 0.7927
  - M4 Historical: 0.7969
  - M5 Adaptive: 0.7927
  - Ref: Oracle: 0.7969
- **`letter` ($N=20,000$, $D=16$, $K=26$):**
  - M1 Best Single: 0.9318
  - M2 Equal Weight: 0.9292
  - M3 CV-Weighted: 0.9405
  - M4 Historical: 0.9274
  - M5 Adaptive: 0.9406
  - Ref: Oracle: 0.9342

**Observation:** On completely unseen datasets, M5 achieves $0.9406$ Macro-F1 on `letter` (matching M3 $0.9405$) and $0.7927$ on `adult` (matching M3 $0.7927$). The adaptive blending parameter $\alpha$ appropriately decays toward empirical cross-validation weights when meta-feature distances indicate novelty.

---

## 6. Audit Conclusion

All statistical calculations in the project repository are mathematically sound, reproducible across bootstrap seeds, and transparently reported without selective metric pruning or significance inflation.
