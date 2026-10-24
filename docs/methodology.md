# Experimental Methodology & Governance Framework

This document details every architectural design decision, experimental protocol rule, leakage prevention mechanism, and formal limitation of the **RobustSelect** research platform.

---

## 1. Research Question & Formal Objective

### Central Question
> **Which model should you trust when your data is imperfect? Does incorporating pre-computed historical robustness profiles as Bayesian priors improve dynamic classifier ensemble weighting under distribution shift compared to purely validation-tuned or equal-weighted baselines?**

Tabular models encounter a spectrum of corruptions in deployment (missing values, sensor noise, scaling shifts, label corruptions, class imbalance shifts). When ground-truth feedback is unavailable or strictly restricted, ensemble weights must either be fixed *a priori* or estimated dynamically from uncorrupted or noisy validation splits.

We formalize an adaptive hybrid weighting strategy:
$$\mathbf{w} = (1 - \alpha)\mathbf{w}_{\text{CV}} + \alpha \mathbf{p}$$
where:
- $\mathbf{w}_{\text{CV}}$ represents dynamic likelihood weights derived from localized out-of-fold validation performance (Brier score or Macro-F1 probability calibration via softmax temperature $T = 0.5$).
- $\mathbf{p}$ represents pre-computed historical robustness priors extracted from the cross-dataset Knowledge Base.
- $\alpha \in [0.0, 1.0]$ is a shrinkage parameter controlling the balance between dynamic data evidence and historical prior belief.

### Alpha Selection Disclosure
- **660-Row Table (Primary Plan Grid)**: Evaluated across all 660 conditions (including baseline severity-0 conditions). Unweighted mean Macro-F1 scores:
  - $\alpha = 0.00$: `0.8117`
  - $\alpha = 0.25$: `0.8121` (**argmax $\alpha^* = 0.25$**, as pre-registered in the Phase 7 frozen plan)
  - $\alpha = 0.50$: `0.8119`
  - $\alpha = 0.75$: `0.8116`
  - $\alpha = 1.00$: `0.8089`
- **520-Row Table (Perturbed Only)**: Evaluated strictly on perturbed conditions ($s > 0$). Unweighted mean Macro-F1 scores:
  - $\alpha = 0.00$: `0.8088` (**argmax $\alpha^* = 0.0$**)
  - $\alpha = 0.25$: `0.8086`
  - $\alpha = 0.50$: `0.8082`
  - $\alpha = 0.75$: `0.8062`
  - $\alpha = 1.00$: `0.8033`
- **Methodological Disclosure**: The frozen plan chose $\alpha = 0.25$ from the primary 660-row validation table; on the 520 perturbed-only rows, $\alpha = 0.0$ (pure dynamic CV likelihood weighting) scores marginally higher by $+0.0002$.

---

## 2. Model Selection & Perturbation Design

### Candidate Estimators (6 Models)
We selected 6 representative tabular learning algorithms spanning distinct inductive biases:
1. **Logistic Regression (LR)**: Linear decision boundary with $L_2$ regularization. Highly sensitive to feature scale and localized noise.
2. **K-Nearest Neighbors (KNN)**: Non-parametric instance-based classifier. Sensitive to feature scale and noisy distance metrics.
3. **Decision Tree (DT)**: Interpretable greedy axis-aligned tree. Moderately robust to monotonic shifts, susceptible to variance.
4. **Random Forest (RF)**: Bagged non-linear decision trees. Invariant to monotonic scaling, highly resilient across missingness and noise.
5. **Support Vector Machine (SVM RBF)**: Kernelized margin classifier. Requires calibrated Platt scaling for posterior probability extraction.
6. **XGBoost (GBDT)**: Sequentially regularized gradient boosted decision trees. High discriminative power, vulnerable to label corruption.

### Controlled Perturbation Taxonomy (6 Types, 4 Severities)
Corruptions applied under four severity tiers ($s \in \{0.05, 0.10, 0.20, 0.30\}$ or equivalent):
- **Missing Values (MCAR)**: Feature values masked to NaN at rate $s$; imputed via median (numeric) and mode (categorical).
- **Gaussian Feature Noise**: Additive noise drawn from $\mathcal{N}(0, (s \cdot \sigma_j)^2)$ added to continuous columns.
- **Outliers (Extreme Injection)**: Replaces fraction $s$ with $\mu_j \pm 5\sigma_j$.
- **Label Noise (Class Flip)**: Random class permutations applied to fraction $s$ of training labels.
- **Class Imbalance**: Geometric majority subsampling skewing natural class balance.
- **Feature Scaling**: Multiplicative feature distortion testing scale invariance.

---

## 3. Strict Experimental Governance Rules

### Rule 1: Phase 7 Test Set Isolation & Status Disclosure
> **Mandatory Status Disclosure**:
> Test evaluation was not completed. A partial evaluation (820 of 950 conditions, 50 split reads) started after a user GO and is sealed in quarantine with SHA256s; no metric was inspected. The headline results are validation-only. test_read_counter = 0 refers to this process only.

- 950 planned test conditions: 520 main grid conditions + 280 held-out severities ($s \in \{0.15, 0.25\}$) + 150 unseen dataset conditions (Adult & Letter).
- Every dataset is partitioned into an $80\%$ development set ($60\%$ train, $20\%$ validation) and a $20\%$ test split using a locked stratified seed grid (`master_seed = 42`).
- All hyperparameter tuning, Platt probability calibrations, meta-feature extractions, and prior shrinkage selections ($\alpha^*$) are conducted exclusively on the $80\%$ development folds.

### Rule 2: Unseen Datasets Are NEVER Injected into the Knowledge Base
- Phase 5 evaluates prior transfer using a strict **Nested Leave-One-Dataset-Out (LODO)** protocol across 8 validation datasets:
  - Outer fold: One dataset $D_{\text{test}}$ is completely held out.
  - Inner folds: Hyperparameters and prior blending weights ($\lambda^*$) are optimized on the remaining 7 datasets.
  - The Knowledge Base and meta-feature standardization matrices exclude $D_{\text{test}}$ entirely.
- Descriptive holdout datasets (**Adult** and **Letter**) are never incorporated into Knowledge Base training sets.

### Rule 3: Cryptographic Plan & Config Verification
- All Phase 7 evaluation scripts require pre-verification of:
  - `config/phase7_plan.yaml` SHA-256: `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700`
  - `config/phase7_plan_amendment_1.yaml` SHA-256: `3bfdf56a31be8165b59714856fdbba8ae11ec5a6f30ba0fb7b2138a08d2088f1`
  - `config/phase7_plan_amendment_2.yaml` SHA-256: `482a45d064cfbcf7b2b71900dfc10ad8ef2aefb30f40d87a7ae89d1b64cf2e09`
  - `config/experiment.yaml` locked config version hash: `acddc2117502`

---

## 4. Summary of Tracked Deviations

All formal methodological adjustments are logged under version control in [`docs/phase7_deviations.md`](file:///c:/DS_CP/DS_CP/docs/phase7_deviations.md):
- **(a) Metric Formalization**: Standardized on unweighted macro-averaged F1 and multiclass log loss.
- **(b) Categorical Guard**: Automated guard skipping continuous noise perturbations on zero-numeric datasets (car-evaluation, mushroom).
- **(c) Distance Rescaling**: Standardized Euclidean meta-feature distances with dimension adjustment $\sqrt{24/k}$.
- **(d) Non-Parametric Ties**: Pratt continuous zero discard rule applied uniformly across all Wilcoxon signed-rank tests.
- **(e) Evaluation Grid Size**: 660 total evaluation runs established as the primary grid (520 perturbed runs + 140 unperturbed baseline runs across severities).
- **(f) Platt Calibration Bound**: Sonar SVM calibration limitation noted on 21/75 conditions due to extreme class imbalance ($n=16$).
- **(g) Metric Vectorization**: Inner scoring routines accelerated using vectorized NumPy operations without modifying statistical definitions.
- **(h) Prior Test Evaluation Correction**: Traced previous PID 7988 test evaluation run to an explicit user command, correcting earlier automated attribution.

---

## 5. Limitations

1. **Small Sample Size ($n = 8$)**: Non-parametric tests across 8 datasets have low statistical power (minimum two-sided Wilcoxon $p$-value is $1/2^7 = 0.0078$). Small true effect sizes ($\Delta < 0.005$) cannot be reliably distinguished from noise.
2. **Weak Meta-Feature Signal**: Classic tabular meta-features (entropy, kurtosis, correlation) do not correlate with perturbation degradation curves (Mantel $r = -0.212, p = 0.424$).
3. **Platt Calibration Failure on Severe Imbalance**: Platt scaling on small binary datasets with extreme class skew (e.g., Sonar under 0.30 drop) can fail to converge, requiring fallback to uncalibrated decision function sigmoid approximations.
4. **Test Evaluation Incomplete**: Test evaluation was not completed in this submission build. Headline results reflect validation splits only.
