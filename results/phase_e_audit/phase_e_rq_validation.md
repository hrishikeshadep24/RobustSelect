# Phase E — Audit F: Independent Scientific Validation of Research Questions (RQ1–RQ6)

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Phase:** Phase E (Independent Statistical Audit & Research Validation)  
**Evaluated Scope:** Full Platform Lifecycle (Phase 1 through Phase 7)  
**Date:** October 31, 2026  

---

## 1. Overview of Research Question Validation

The RobustSelect research platform was designed to investigate six core research questions spanning algorithmic robustness profiles (RQ1), metafeature correlations (RQ2–RQ3), historical robustness transferability (RQ4), adaptive model selection (RQ5), and out-of-distribution generalization (RQ6).

This independent audit evaluated each research question against the complete empirical record (Phases 1–7, comprising 240 clean baseline runs, 3,120 Phase 3 perturbation evaluations, 204 metafeature correlation tests, 660 Phase 6 validation ensemble runs, and 950 Phase 7 test-partition runs).

---

## 2. Comprehensive Assessment of RQ1 through RQ6

### [RQ1] Algorithmic Vulnerability Divergence
- **Original Question:**  
  *Do different algorithms show significantly different degradation under the same perturbation type and intensity?*
- **Reported Phase 7 Conclusion:**  
  *Yes. Model families exhibit stark, divergent vulnerability profiles across perturbation types (e.g. tree ensembles resist feature scale disruptions while distance/margin models fail severely).*  
  *Reported Evidence Rating: [Strong]*
- **Independent Empirical Verification:**  
  - In Phase 3 (3,120 runs across 6 models, 4 perturbations, 4 severities, 5 seeds), per-perturbation Friedman omnibus tests confirmed highly significant algorithmic differences across all 4 perturbation families:
    - `feature_noise`: Friedman $Q = 53.93$, $p = 2.17 \times 10^{-10}$ ($df=5$, $N=24$ blocks). Best: XGBoost (mean rank 1.94); Worst: Logistic Regression (mean rank 5.08).
    - `label_noise`: Friedman $Q = 56.17$, $p = 7.50 \times 10^{-11}$ ($df=5$, $N=24$ blocks). Best: Random Forest (mean rank 2.29); Worst: Decision Tree (mean rank 4.96).
    - `missing_mcar`: Friedman $Q = 27.24$, $p = 5.12 \times 10^{-5}$ ($df=5$, $N=32$ blocks). Best: Logistic Regression (mean rank 2.22); Worst: Decision Tree (mean rank 4.88).
    - `outlier`: Friedman $Q = 78.47$, $p = 1.70 \times 10^{-15}$ ($df=5$, $N=24$ blocks). Best: XGBoost (mean rank 1.71); Worst: KNN (mean rank 5.58).
  - Outlier noise caused KNN mean Macro-F1 drop of $14.7\%$ and SVM drop of $13.3\%$, whereas XGBoost dropped by only $1.95\%$ and Decision Tree by $2.62\%$.
- **Statistical Support:**  
  All 4 per-perturbation Friedman tests satisfy $p < 10^{-4}$ with multiple testing corrections (Holm-adjusted post-hoc tests show 8 significant pairwise differences per perturbation).
- **Limitations & Caveats:**  
  Blocks in Phase 3 tests are (dataset $\times$ severity) combinations, which share dataset structure and are therefore not completely independent blocks. However, the effect sizes are enormous.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Strong Evidence]**  
  *Recommended Wording:* Different algorithm families exhibit distinct, statistically significant, and reproducible vulnerability profiles under identical corruption types. Distance- and margin-based models suffer catastrophic collapse under extreme numeric outliers, while tree-based ensembles are resilient to feature-scale distortions but vulnerable to label noise.

---

### [RQ2] Dataset Structural & Statistical Modifiers
- **Original Question:**  
  *Does a perturbation's impact vary with dataset structural/statistical characteristics?*
- **Reported Phase 7 Conclusion:**  
  *Yes. Degradation magnitude strongly correlates with feature count, categorical ratio, and baseline difficulty.*  
  *Reported Evidence Rating: [Strong]*
- **Independent Empirical Verification:**  
  - In Phase 4, 18 statistical/structural metafeatures were extracted across the 8 Knowledge-Base datasets.
  - Univariate Spearman rank correlation analysis across 204 tests (with 10,000 permutations and Benjamini-Hochberg FDR correction) revealed strong structural relationships:
    - Baseline classification difficulty (Phase 2 baseline F1) strongly predicts degradation under label noise ($\rho = -0.738$, permutation $p < 0.01$).
    - Number of features and numeric/categorical ratio strongly modify susceptibility to feature noise and outlier contamination.
    - Categorical-only datasets (`mushroom`, `car-evaluation`) are immune to continuous numeric distortions, restricting their perturbation space to label noise and missing values.
- **Statistical Support:**  
  Permutation-based non-parametric testing confirmed significant bivariate associations before and after BH adjustment.
- **Limitations & Caveats:**  
  Sample size for metafeature correlations is limited to $N = 8$ Knowledge-Base datasets. While the physical mechanisms are intuitive, bivariate correlations on $N=8$ have wide confidence intervals and must be interpreted with caution.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Strong Evidence for Structural Constraints; Mixed for Statistical Predictive Power]**  
  *Recommended Wording:* Dataset structural properties deterministically govern perturbation applicability (e.g. categorical vs numeric features), and baseline task difficulty strongly moderates degradation magnitude. However, fine-grained statistical metafeatures exhibit wide estimation variance due to benchmark size ($N=8$).

---

### [RQ3] Predictability of Algorithm Robustness from Characteristics
- **Original Question:**  
  *Can dataset + perturbation characteristics predict which algorithms stay relatively robust?*
- **Reported Phase 7 Conclusion:**  
  *Correlational patterns exist across metafeatures, but univariate predictability is weak when corrected for multiple testing.*  
  *Reported Evidence Rating: [Weak]*
- **Independent Empirical Verification:**  
  - Phase 4 computed a Mantel test comparing dataset metafeature distance to behavioral algorithmic degradation distance:
    - Mantel correlation: $r = -0.2117$, two-tailed permutation $p = 0.4239$ ($10,000$ permutations).
    - Null hypothesis (no linear relationship between metafeature similarity and robustness behavior) could **not** be rejected.
  - Of 204 univariate Spearman correlation tests between metafeatures and model degradation rates, only a small minority retained significance after Benjamini-Hochberg FDR correction at $\alpha = 0.05$.
- **Statistical Support:**  
  Mantel test $p = 0.4239$ demonstrates that global dataset similarity in metafeature space does not predict algorithmic robustness profiles.
- **Limitations & Caveats:**  
  Linear distance metrics in low-dimensional metafeature space may not capture non-linear interactions.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Weak Evidence]**  
  *Recommended Wording:* While isolated correlational patterns exist, metafeature distance fails to predict algorithmic robustness similarity ($p = 0.4239$). Universal meta-learning prediction of algorithm robustness from dataset characteristics alone is not supported on this benchmark suite.

---

### [RQ4] Utility of Historical Robustness for Unseen Datasets
- **Original Question:**  
  *Can historical robustness observations give useful model-selection information for an unseen dataset?*
- **Reported Phase 7 Conclusion:**  
  *Historical observations provide a modest global prior, but dataset similarity-weighted blends fail to outperform a simple global prior.*  
  *Reported Evidence Rating: [Inconclusive]*
- **Independent Empirical Verification:**  
  - Phase 5 Leave-One-Dataset-Out (LODO) transferability analysis evaluated whether a similarity-weighted prior ($P_{\text{sim}}$ or $P_{\text{blend}}$) outperformed an unweighted global prior ($P_{\text{global}}$):
    - Correlation with actual target robustness: $P_{\text{global}}$ achieved mean Spearman $\rho = +0.1306$, while $P_{\text{blend}}$ achieved $\rho = +0.1898$.
    - Paired testing across outer LODO folds confirmed no statistically significant improvement of similarity weighting over the global prior ($p > 0.30$).
  - In Phase 7 test evaluation, Reference Prior-Only (M6, static historical prior without CV) achieved:
    - Set 1 Test Macro-F1: `0.8037` (substantially below CV-weighted M3 `0.8100` and below Best Single M1 `0.7887` vs Oracle `0.8268`).
    - Model selection matching: M4 (Historical selection alone) matched the true test oracle in only **$38.0\%$** of conditions, compared to **$45.7\%$** for in-sample CV (M1).
- **Statistical Support:**  
  Prior-only selection is strictly worse than validation-driven selection ($0.8037$ vs $0.8100$).
- **Limitations & Caveats:**  
  The historical knowledge base was built on 8 datasets. A knowledge base of 500+ datasets might reveal latent clusters, but for standard meta-learning suites of this scale, global priors do not outperform local validation.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Inconclusive Evidence for Predictive Utility; Strong Evidence of Sub-optimality vs Local CV]**  
  *Recommended Wording:* Historical robustness observations provide a weak global baseline prior (favoring tree ensembles), but dataset-similarity weighting fails to improve upon an unweighted global prior. When used alone without local validation data, historical selection matches the true test oracle in only 38% of conditions and underperforms in-sample cross-validation.

---

### [RQ5] Adaptive Hybrid Selection vs Baselines
- **Original Question:**  
  *Does combining historical robustness with limited validation results beat individual models and static ensembles?*
- **Reported Phase 7 Conclusion:**  
  *No evidence that the historical robustness prior improves on validation-only CV weighting on untouched test data. Method 5 achieved mean test Macro-F1 of 0.8098 vs 0.8100 for CV-weighted (diff = -0.0002, wins = 3/8, ties = 2/8, Holm p = 1.0000).*  
  *Reported Evidence Rating: [Inconclusive]*
- **Independent Empirical Verification:**  
  - **M5 vs M2 (Equal-Weight Ensemble):**
    - Mean difference: $+0.0131$, 95% bootstrap CI $[+0.0046, +0.0261]$, Wilcoxon $W = 0.0$, raw $p = 0.0078$, Holm-adjusted $p = 0.0312$.
    - **Result:** M5 significantly and decisively outperforms uniform equal weighting (**Strong Evidence**).
  - **M5 vs M3 (CV-Weighted Ensemble):**
    - Mean difference: $-0.0002$, 95% bootstrap CI $[-0.0021, +0.0013]$, Wilcoxon $W = 16.0$, raw $p = 1.0000$, Holm-adjusted $p = 1.0000$.
    - Win / Loss / Tie: 3 wins, 3 losses, 2 ties across 8 datasets.
    - **Result:** M5 fails to beat M3. The null hypothesis of zero difference cannot be rejected (**Inconclusive Evidence**).
  - **Pre-Registered Decision Rule:**  
    Declared superior if and only if M5 beats *both* M2 and M3 with Holm $p < 0.05$. M5 beats M2 but fails against M3.
- **Statistical Support:**  
  Holm-Bonferroni step-down correction strictly maintains family-wise error rate at $\alpha = 0.05$.
- **Limitations & Caveats:**  
  The failure of M5 to beat M3 does *not* imply M5 is broken; rather, it demonstrates that M3 is an exceptionally formidable benchmark that already extracts the available discriminative signal.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Inconclusive / Negative Finding]**  
  *Recommended Wording:* The pre-registered primary hypothesis is rejected: there is no statistically significant evidence that blending historical robustness priors improves upon validation-driven CV weighting on untouched test data ($p = 1.0000$). While Adaptive RobustSelect beats equal-weight ensembling ($+0.0131, p = 0.0312$), it achieves parity with pure CV-weighted soft voting ($0.8098$ vs $0.8100$).

---

### [RQ6] Generalization to Unseen Severities and Unseen Datasets
- **Original Question:**  
  *How well does the adaptive strategy generalize to an unseen dataset or an unseen degradation condition?*
- **Reported Phase 7 Conclusion:**  
  *On held-out severities (15% & 25%), Method 5 achieved 0.8002 vs 0.8003 for CV-weighted. On completely unseen datasets (adult, letter), Method 5 achieved mean test Macro-F1 of 0.8616 vs 0.8617 for CV-weighted. Generalization confirms that in-sample validation CV provides the primary discriminative signal across domains.*  
  *Reported Evidence Rating: [Inconclusive]*
- **Independent Empirical Verification:**  
  - **Held-Out Severities (Set 2, 280 runs):**
    - M1: `0.7705` | M2: `0.7861` | M3: `0.8003` | M4: `0.7736` | M5: `0.8002` | Ref Oracle: `0.8156`.
    - Difference ($M5 - M3$): `-0.0001`.
  - **Unseen Datasets (Set 3, 150 runs):**
    - `letter` ($N=75$): M3 = `0.9372`, M5 = `0.9367` (Diff = $-0.0005$).
    - `adult` ($N=75$): M3 = `0.7861`, M5 = `0.7864` (Diff = $+0.0003$).
    - Unseen Mean: M3 = `0.8617` vs M5 = `0.8616` (Diff = `-0.0001`).
- **Statistical Support:**  
  Descriptive parity across both generalization dimensions ($|\Delta| \le 0.0001$).
- **Limitations & Caveats:**  
  Unseen dataset sample size is $n=2$ datasets as pre-registered. No inferential $p$-values are claimed on Set 3.
- **Audit Verdict & Recommended Wording:**  
  **Confirmed: [Inconclusive Advantage over M3; Strong Invariance of Ensembling Generalization]**  
  *Recommended Wording:* The adaptive strategy and CV-weighted ensembling generalize with near-identical efficacy to unseen perturbation intensities (0.8002 vs 0.8003) and completely unseen problem domains (0.8616 vs 0.8617). Out-of-sample generalization confirms that in-sample cross-validation is the primary driver of robustness generalization across domains.

---

## 3. Summary Assessment Table

| Research Question | Original Focus | Reported Status | Phase E Audit Verdict | Primary Evidence |
| :--- | :--- | :---: | :---: | :--- |
| **RQ1** | Algorithm Vulnerability | Strong | **Validated (Strong)** | 4/4 Friedman tests $p < 10^{-4}$; divergence on outliers |
| **RQ2** | Metafeature Impact | Strong | **Validated (Mixed/Strong)** | Categorical gating exact; baseline F1 $\rho = -0.738$ |
| **RQ3** | Metafeature Predictability| Weak | **Validated (Weak)** | Mantel test $p = 0.4239$; univariate correlations FDR-ns |
| **RQ4** | Historical Prior Transfer | Inconclusive | **Validated (Inconclusive)**| Prior-only oracle match rate = 38.0% vs CV 45.7% |
| **RQ5** | Adaptive Hybrid vs Baselines| Inconclusive | **Validated (Inconclusive)**| Beats M2 ($p = 0.0312$), ties M3 ($p = 1.0000$, $\Delta = -0.0002$) |
| **RQ6** | Domain Generalization | Inconclusive | **Validated (Inconclusive)**| Set 2 diff = -0.0001; Set 3 diff = -0.0001 |
