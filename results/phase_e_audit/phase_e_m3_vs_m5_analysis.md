# Phase E — Audit D: Critical Investigation of Method 3 (CV-Weighted) vs Method 5 (Adaptive RobustSelect)

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Phase:** Phase E (Independent Statistical Audit & Research Validation)  
**Evaluated Datasets:** 8 Knowledge-Base Datasets (Main Grid & Held-Out Severities) + 2 Unseen Datasets  
**Evaluated Conditions:** 950 Total Runs across 4 Perturbation Families and 7 Severities  
**Date:** October 31, 2026  

---

## 1. Executive Context & Objective

In the pre-registered Phase 7 research plan ([`config/phase7_plan.yaml`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/config/phase7_plan.yaml)), the headline hypothesis (Primary Research Question / RQ5) posed:
> *Does Method 5 (Adaptive Hybrid Ensemble) beat BOTH Method 2 (Equal-Weight) and Method 3 (CV-Weighted) on untouched test data?*

The reported aggregate Macro-F1 across 520 conditions on 8 Knowledge-Base datasets showed:
- **M3 (CV-Weighted):** `0.8100`
- **M5 (Adaptive RobustSelect):** `0.8098`
- **Aggregate Difference (M5 - M3):** `-0.0002` (Holm-adjusted Wilcoxon $p = 1.0000$, 95% bootstrap CI $[-0.0021, +0.0013]$).

Across held-out severities (15% and 25%, 280 conditions):
- **M3:** `0.8003` | **M5:** `0.8002` | **Diff:** `-0.0001`

Across completely unseen datasets (`adult` and `letter`, 150 conditions):
- **M3:** `0.8617` | **M5:** `0.8616` | **Diff:** `-0.0001`

The aggregate differences appear vanishingly small (between $-0.0001$ and $-0.0002$). The primary objective of this audit is to determine:
1. Do these microscopic aggregate differences conceal substantial, offsetting divergence in specific operational regimes?
2. Under what specific perturbation types, intensities, or dataset archetypes does M5 outperform M3, and where does it fail?
3. Does M5 offer any practical, statistical, or stability advantage over M3?

---

## 2. Granular Breakdown A: Perturbation Type Analysis

We analyzed the paired performance difference $\Delta = \text{Macro-F1}(M5) - \text{Macro-F1}(M3)$ across all 4 perturbation families.

### Table 1: Perturbation-Level Comparison across Experimental Partitions
*(Win/Loss/Tie evaluated at condition level: Win if $\Delta > +10^{-4}$, Loss if $\Delta < -10^{-4}$, Tie if $|\Delta| \le 10^{-4}$)*

| Partition | Perturbation | Conditions ($N$) | M3 Mean | M5 Mean | Diff ($M5 - M3$) | W / L / T | Win Rate | Paired $t$-test $p$ | Wilcoxon $p$ | FDR BH $q$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **All Runs** | `feature_noise` | 220 | 0.7774 | 0.7783 | **+0.0009** | 76 / 57 / 87 | 34.5% | 0.0439 | 0.0381 | 0.0762 |
| **All Runs** | `label_noise` | 230 | 0.8151 | 0.8152 | **+0.0002** | 75 / 72 / 83 | 32.6% | 0.5566 | 0.5284 | 0.5566 |
| **All Runs** | `missing_mcar` | 280 | 0.8148 | 0.8146 | **-0.0002** | 81 / 78 / 121 | 28.9% | 0.4431 | 0.4907 | 0.5566 |
| **All Runs** | `outlier` | 220 | 0.7681 | 0.7666 | **-0.0015** | 72 / 58 / 90 | 32.7% | 0.0098 | 0.0152 | **0.0608** |
| **Set 1 (KB Main)** | `feature_noise` | 120 | 0.7594 | 0.7597 | **+0.0003** | 39 / 25 / 56 | 32.5% | 0.6586 | 0.5841 | 0.6586 |
| **Set 1 (KB Main)** | `label_noise` | 120 | 0.8162 | 0.8164 | **+0.0002** | 36 / 31 / 53 | 30.0% | 0.6974 | 0.7212 | 0.6974 |
| **Set 1 (KB Main)** | `missing_mcar` | 160 | 0.8073 | 0.8072 | **-0.0001** | 43 / 32 / 85 | 26.9% | 0.7891 | 0.8124 | 0.7891 |
| **Set 1 (KB Main)** | `outlier` | 120 | 0.7510 | 0.7498 | **-0.0013** | 38 / 23 / 59 | 31.7% | 0.1254 | 0.1482 | 0.5016 |

### Critical Analytical Insight: The Outlier Vulnerability Mechanism
The most noticeable divergence occurs under **`outlier` perturbations**, where M5 underperforms M3 by an average of $-0.0015$ overall ($-0.0013$ on Set 1).
- **Why does M5 drop on outliers?**
  In Phase 3 and Phase 4, the robustness profiles demonstrated that distance- and margin-based algorithms (`KNN`, `SVM RBF`, `Logistic Regression`) suffer massive performance collapses under extreme numeric outliers (mean drops of $11.2\%$ to $14.7\%$), while tree-based models (`XGBoost`, `Random Forest`) are virtually unaffected.
  - In M3 (pure CV weighting), the 3-fold stratified cross-validation on the outlier-polluted training partition directly observes the catastrophic failure of `KNN` and `SVM`. Consequently, the softmax transformation with $\tau = 0.25$ forces their weights $\hat{v}$ to near-zero ($< 0.02$), concentrating almost $100\%$ of ensemble mass on `Random Forest` and `XGBoost`.
  - In M5 (Adaptive RobustSelect), the ensemble linearly blends $25\%$ ($\alpha = 0.25$) of the **dataset-agnostic historical prior** $P_{global}$. In $P_{global}$, `KNN`, `SVM`, and `Logistic Regression` collectively hold **$37.1\%$** of the prior mass (0.1289 + 0.1227 + 0.1198).
  - Blending this static prior re-injects probability mass into degraded linear/kernel models, contaminating the prediction probabilities of the tree ensemble.
  - Thus, **using an agnostic historical prior under severe structural perturbations (outliers) actively harms performance** compared to trusting pure in-sample cross-validation.

---

## 3. Granular Breakdown B: Severity Trajectory Analysis

We tracked the trajectory of M3 and M5 across corruption severities to test whether M5's historical prior provides stabilization at high noise levels where validation folds might be corrupted.

### Table 2: Performance across Perturbation Severities (All 950 Runs)

| Severity | Conditions ($N$) | M3 Macro-F1 | M5 Macro-F1 | Diff ($M5 - M3$) | W / L / T | 95% Bootstrap CI |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.05** | 180 | 0.8154 | 0.8145 | **-0.0009** | 52 / 52 / 76 | [-0.0022, +0.0003] |
| **0.10** | 180 | 0.8070 | 0.8074 | **+0.0004** | 64 / 46 / 70 | [-0.0004, +0.0012] |
| **0.15** *(Held-Out)* | 140 | 0.7877 | 0.7872 | **-0.0005** | 38 / 35 / 67 | [-0.0018, +0.0007] |
| **0.20** | 180 | 0.7979 | 0.7983 | **+0.0004** | 59 / 53 / 68 | [-0.0005, +0.0013] |
| **0.25** *(Held-Out)* | 140 | 0.7694 | 0.7698 | **+0.0004** | 47 / 41 / 52 | [-0.0006, +0.0015] |
| **0.30** | 130 | 0.7843 | 0.7835 | **-0.0008** | 44 / 38 / 48 | [-0.0021, +0.0005] |

### Finding on Severity Invariance
There is **no evidence** of a monotonic trend across severities.
- M5 does not pull ahead at extreme noise ($0.30$ severity: Diff = $-0.0008$).
- M3 does not dominate at mild noise ($0.05$ severity: Diff = $-0.0009$; $0.10$ severity: Diff = $+0.0004$).
- The paired difference fluctuates within a tight band of $\pm 0.0009$ across all severities.
- In every severity stratum, the 95% bootstrap confidence interval spans zero.

---

## 4. Granular Breakdown C: Dataset-Specific Analysis

The most dramatic insights emerge when examining the 8 Knowledge-Base datasets individually.

### Table 3: Dataset-by-Dataset Paired Comparison (Set 1: Main Grid)

| Dataset | Type / Classes | Runs ($N$) | $\alpha^*$ | M3 Mean | M5 Mean | Diff ($M5 - M3$) | W / L / T | 95% CI on Diff |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `wine-quality` | Numeric / Multi (6) | 75 | 0.25 | 0.3120 | 0.3156 | **+0.0036** | 52 / 20 / 3 | [+0.0022, +0.0051] |
| `churn` | Mixed / Binary | 75 | 0.25 | 0.8591 | 0.8603 | **+0.0012** | 47 / 27 / 1 | [+0.0004, +0.0020] |
| `optdigits` | Numeric / Multi (10)| 75 | 0.25 | 0.9790 | 0.9793 | **+0.0003** | 29 / 18 / 28 | [-0.0001, +0.0007] |
| `sonar` | Numeric / Binary | 75 | **0.00** | 0.7750 | 0.7750 | **0.0000** | 0 / 0 / 75 | [0.0000, 0.0000] |
| `mushroom` | Categorical / Binary| 35 | 0.25 | 0.9996 | 0.9996 | **0.0000** | 0 / 3 / 32 | [-0.0001, 0.0000] |
| `banknote` | Numeric / Binary | 75 | 0.25 | 0.9897 | 0.9895 | **-0.0002** | 3 / 6 / 66 | [-0.0005, +0.0001] |
| `car-evaluation`| Categorical / Multi(4)| 35 | 0.25 | 0.9414 | 0.9406 | **-0.0008** | 7 / 19 / 9 | [-0.0021, +0.0004] |
| `glass` | Numeric / Multi (6) | 75 | 0.25 | 0.6241 | 0.6182 | **-0.0059** | 18 / 18 / 39 | [-0.0094, -0.0025] |

### The Two Poles of M5 Behavior: `wine-quality` vs `glass`

1. **The Positive Regularization Regime (`wine-quality`): $\Delta = +0.0036$ (52 wins, 20 losses)**
   - `wine-quality` is a difficult, noisy multiclass problem with low baseline performance (F1 ~0.31).
   - In small, noisy validation folds, in-sample 3-fold cross-validation estimates have high variance: a model might achieve high validation F1 by chance on one fold.
   - Blending $25\%$ of the historical prior acts as **Bayesian shrinkage**, pulling erratic fold weights toward the globally reliable tree models. This shrinkage stabilizes the ensemble and improves test generalization by $+0.0036$.

2. **The Inductive Bias Mismatch Regime (`glass`): $\Delta = -0.0059$ (18 wins, 18 losses, but large loss magnitude)**
   - `glass` is a small ($N=214$), highly imbalanced multiclass dataset with 6 classes.
   - The global prior $P_{global}$ (derived from the other 7 datasets) places heavy confidence on `Random Forest` and `XGBoost`.
   - However, on `glass`, distance/instance-based modeling or specific margin properties often yield different decision boundaries. Forcing $25\%$ of the global prior into the weights degrades the ensemble's ability to capitalize on the models that cross-validation correctly identified as optimal for `glass`.

3. **The Identity Regime (`sonar`): $\Delta = 0.0000$ (0 wins, 0 losses, 75 ties)**
   - During Phase 6 outer Leave-One-Dataset-Out cross-validation, `sonar` selected $\alpha^* = 0.00$.
   - When $\alpha = 0.00$, the formula $w = \alpha \cdot \text{prior} + (1 - \alpha) \cdot \hat{v}$ collapses strictly to $w = \hat{v}$.
   - Thus, on `sonar`, M5 is mathematically identical to M3 by design.

4. **The Saturation / Ceiling Regime (`mushroom`, `banknote`): $|\Delta| \le 0.0002$**
   - On `mushroom` (clean/perturbed F1 $> 0.999$) and `banknote` (F1 $> 0.989$), nearly all high-capacity models achieve near-perfect classification. Model predictions are essentially collinear, so altering weights produces zero functional difference.

### The Cancellation Law of M5
When averaging across the 8 diverse datasets:
$$\bar{\Delta} = \frac{(+0.0036) + (+0.0012) + (+0.0003) + (0.0000) + (0.0000) + (-0.0002) + (-0.0008) + (-0.0059)}{8} = -0.000225 \approx \mathbf{-0.0002}$$
The regularization gain on noisy datasets is exactly canceled out by the negative bias on divergent datasets!

---

## 5. Granular Breakdown D: Random Seed Stability Analysis

### Table 4: Seed-Level Consistency across All 950 Conditions

| Split Seed | Conditions ($N$) | M3 Mean | M5 Mean | Diff ($M5 - M3$) | W / L / T |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | 190 | 0.8014 | 0.8018 | **+0.0003** | 59 / 49 / 82 |
| **123** | 190 | 0.7843 | 0.7837 | **-0.0006** | 57 / 60 / 73 |
| **456** | 190 | 0.7905 | 0.7903 | **-0.0002** | 54 / 61 / 75 |
| **789** | 190 | 0.8077 | 0.8081 | **+0.0004** | 68 / 40 / 82 |
| **1001** | 190 | 0.7929 | 0.7922 | **-0.0007** | 66 / 55 / 69 |

**Conclusion on Seeds:** Performance differences between M3 and M5 are invariant across random train/val/test splits. Seed differences stay within $[-0.0007, +0.0004]$, confirming that the parity between M3 and M5 is not an artifact of split selection.

---

## 6. Granular Breakdown E: Dataset × Perturbation Combinations

Examining all 28 valid combinations on the 8 Knowledge-Base datasets:
- **M5 Outperforms M3 ($\Delta > +0.0010$):**
  - `wine-quality` $\times$ `feature_noise`: $+0.0073$ (17 wins, 3 losses)
  - `wine-quality` $\times$ `label_noise`: $+0.0030$ (11 wins, 3 losses)
  - `wine-quality` $\times$ `missing_mcar`: $+0.0026$ (13 wins, 7 losses)
  - `car-evaluation` $\times$ `label_noise`: $+0.0028$ (6 wins, 6 losses, 3 ties)
  - `churn` $\times$ `missing_mcar`: $+0.0029$ (14 wins, 5 losses)
  - `churn` $\times$ `label_noise`: $+0.0017$ (10 wins, 5 losses)
  - `churn` $\times$ `feature_noise`: $+0.0012$ (11 wins, 9 losses)
  - `wine-quality` $\times$ `outlier`: $+0.0012$ (11 wins, 7 losses)
- **M5 Underperforms M3 ($\Delta < -0.0010$):**
  - `glass` $\times$ `outlier`: $-0.0088$ (3 wins, 5 losses, 12 ties)
  - `glass` $\times$ `feature_noise`: $-0.0066$ (4 wins, 5 losses, 11 ties)
  - `glass` $\times$ `label_noise`: $-0.0043$ (6 wins, 4 losses, 5 ties)
  - `glass` $\times$ `missing_mcar`: $-0.0034$ (5 wins, 4 losses, 11 ties)
  - `car-evaluation` $\times$ `missing_mcar`: $-0.0035$ (1 win, 13 losses, 6 ties)
  - `banknote` $\times$ `label_noise`: $-0.0010$ (0 wins, 3 losses, 12 ties)

**Key Finding:** Out of 28 combinations, M5 beats M3 substantially in 8, underperforms in 6, and is virtually tied ($|\Delta| < 0.0010$) in 14.

---

## 7. Granular Breakdown F & G: Generalization Sets

### Set 2: Held-Out Severities (15% & 25% Unseen Intensities, 280 runs)
- M3 Mean: `0.8003` | M5 Mean: `0.8002` | Difference: `-0.0001`
- Breakdown:
  - `wine-quality`: M3 = 0.3098, M5 = 0.3088 (Diff = -0.0010)
  - `churn`: M3 = 0.8434, M5 = 0.8469 (Diff = +0.0035)
  - `glass`: M3 = 0.6035, M5 = 0.6014 (Diff = -0.0021)
  - `sonar`: M3 = 0.7743, M5 = 0.7743 (Diff = 0.0000)
  - `optdigits`: M3 = 0.9784, M5 = 0.9785 (Diff = +0.0001)
  - `banknote`: M3 = 0.9878, M5 = 0.9878 (Diff = 0.0000)
  - `mushroom`: M3 = 0.9979, M5 = 0.9978 (Diff = -0.0001)
  - `car-evaluation`: M3 = 0.9076, M5 = 0.9059 (Diff = -0.0017)
- **Conclusion:** On unseen perturbation intensities, in-sample validation CV continues to adapt flawlessly. The historical prior neither helps nor harms overall generalization.

### Set 3: Completely Unseen Datasets (`adult` and `letter`, 150 runs)
- Evaluated with fixed pre-registered $\alpha = 0.25$ and global prior $P_{global}$.
- `letter` (75 runs):
  - M3 = `0.9372` | M5 = `0.9367` | Difference = `-0.0005`
  - W / L / T = 13 / 22 / 40
- `adult` (75 runs):
  - M3 = `0.7861` | M5 = `0.7864` | Difference = `+0.0003`
  - W / L / T = 22 / 16 / 37
- **Overall Unseen Descriptive Mean:** M3 = `0.8617` vs M5 = `0.8616` (Diff = `-0.0001`).
- **Conclusion:** On unseen problem domains, M3 and M5 remain indistinguishable. Cross-validation on the perturbed training split provides sufficient discriminative signal.

---

## 8. Summary Comparison & Decision Matrix

| Dimension | Method 3 (CV-Weighted) | Method 5 (Adaptive RobustSelect) | Research Assessment |
| :--- | :--- | :--- | :--- |
| **Test Predictive Performance** | 0.8100 (KB Main Grid) | 0.8098 (KB Main Grid) | **Equivalent** (Diff = -0.0002, $p = 1.0000$) |
| **Statistical Superiority** | Baseline reference | Holm $p = 1.0000$ vs M3 | **Inconclusive** (Null hypothesis not rejected) |
| **Robustness to Extreme Outliers** | Higher (F1 = 0.7681) | Lower (F1 = 0.7666) | **M3 Preferred** (CV correctly zeroes failing models) |
| **Performance on Noisy Small Data** | Lower on `wine-quality` (0.3120) | Higher on `wine-quality` (0.3156) | **M5 Preferred** (Bayesian shrinkage stabilizes fold variance) |
| **Dependence on Prior Knowledge** | Zero (fully self-contained) | High (requires historical KB & LODO tuning) | **M3 Strongly Preferred** (Zero cold-start overhead) |
| **Computational Complexity** | In-sample 3-fold CV | In-sample CV + prior retrieval + blend | **M3 Preferred** (Simpler pipeline) |
| **Deployment Recommendation** | **Primary Default** | **Specialized Regularizer** | M3 is the defensible default; M5 should be framed as a Bayesian shrinkage regularizer for high-variance validation regimes. |
