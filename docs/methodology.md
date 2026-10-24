# Experimental Methodology & Governance Framework

This document details every architectural design decision, experimental protocol rule, leakage prevention mechanism, and formal limitation of the **DataSense (RobustSelect)** research platform.

---

## 1. Research Question & Formal Objective

### Central Question
> **Does incorporating pre-computed historical robustness profiles as Bayesian priors improve dynamic classifier ensemble weighting under distribution shift compared to purely validation-tuned or equal-weighted baselines?**

Tabular models encounter a spectrum of corruptions in deployment (missing values, sensor noise, scaling shifts, label corruptions, class imbalance shifts). When ground-truth feedback is unavailable or strictly restricted, ensemble weights must either be fixed *a priori* or estimated dynamically from uncorrupted or noisy validation splits.

We formalize an adaptive hybrid weighting strategy:
$$\mathbf{w} = (1 - \alpha)\mathbf{w}_{\text{CV}} + \alpha \mathbf{p}$$
where:
- $\mathbf{w}_{\text{CV}}$ represents dynamic likelihood weights derived from localized out-of-fold validation performance (Brier score or Macro-F1 probability calibration via softmax temperature $T = 0.5$).
- $\mathbf{p}$ represents pre-computed historical robustness priors extracted from the cross-dataset Knowledge Base.
- $\alpha \in [0.0, 1.0]$ is a shrinkage parameter controlling the balance between dynamic data evidence and historical prior belief.

---

## 2. Model Selection & Perturbation Design

### Candidate Estimators
We selected 5 representative tabular learning algorithms spanning distinct inductive biases:
1. **Logistic Regression (LR)**: Linear decision boundary with $L_2$ regularization. Highly sensitive to feature scaling and non-linear interactions.
2. **Random Forest (RF)**: Bagged non-linear decision trees. Invariant to monotonic scaling, highly resilient to uninformative features and localized noise.
3. **Gradient Boosting (GBDT / XGBoost)**: Sequentially boosted decision trees optimizing pseudo-residuals. Exceptional discriminative power, vulnerable to severe label noise.
4. **Support Vector Machine (SVM)**: Kernelized RBF margin classifier. Requires calibrated Platt scaling for posterior probability extraction.
5. **Multi-Layer Perceptron (MLP)**: Feedforward neural network with ReLU activations and early stopping. Highly sensitive to covariate scaling shifts.

### Controlled Perturbation Taxonomy
Six realistic corruptions were applied under four severity tiers ($s \in \{0.05, 0.10, 0.20, 0.30\}$ or equivalent):
- **Missing Completely At Random (MCAR)**: Feature values masked to NaN at rate $s$; imputed via median (numeric) and mode (categorical).
- **Gaussian Feature Noise**: Additive noise drawn from $\mathcal{N}(0, (s \cdot \sigma_j)^2)$ added to continuous columns.
- **Out-of-Range Outliers**: Heavy-tailed Cauchy perturbations displacing values by $> 5$ standard deviations.
- **Uniform Label Noise**: Random symmetric label permutation applied to fraction $s$ of rows.
- **Class Imbalance Shift**: Geometric majority subsampling skewing natural class balance up to 10:1 ratio.
- **Feature Scaling Drift**: Multiplicative feature distortion testing scale invariance.

---

## 3. Strict Experimental Governance Rules

To prevent common meta-learning pitfalls (e.g., look-ahead bias, test split contamination, optimistic overfitting), three cardinal rules are cryptographically and procedurally enforced:

### Rule 1: The 20% Held-Out Test Split Is NEVER Used for Tuning
- Every dataset is partitioned into an $80\%$ development set ($60\%$ train, $20\%$ validation) and a $20\%$ held-out test split using a locked stratified seed grid (`master_seed = 42`).
- All hyperparameter tuning, Platt probability calibrations, meta-feature extractions, and prior shrinkage selections ($\alpha^*$) are conducted exclusively on the $80\%$ development folds.
- The test split is evaluated only once in Phase 7 under the frozen plan hash. In this primary submission copy, test reads are strictly zero (`test_read_counter = 0`).

### Rule 2: Unseen Datasets Are NEVER Injected into the Knowledge Base
- Phase 5 evaluates prior transfer using a strict **Nested Leave-One-Dataset-Out (LODO)** protocol across 8 validation datasets:
  - Outer fold: One dataset $D_{\text{test}}$ is completely held out.
  - Inner folds: Hyperparameters and prior blending weights ($\lambda^*$) are optimized on the remaining 7 datasets.
  - The Knowledge Base and meta-feature standardization matrices exclude $D_{\text{test}}$ entirely.
- Descriptive holdout datasets (**Adult** and **Letter**) are never incorporated into Knowledge Base training sets.

### Rule 3: Zero-Leakage Cryptographic Guard
- All Phase 7 evaluation scripts require pre-verification of:
  - `config/phase7_plan.yaml` SHA-256 (`785d1e2e...`)
  - `config/phase7_plan_amendment_1.yaml` (`3bfdf56a...`)
  - `config/phase7_plan_amendment_2.yaml` (`482a45d0...`)
- If `results/phase7/read_log.jsonl` exists in the working directory, execution halts immediately to prevent double-dipping.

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
4. **Validation-Only Results in Primary Build**: All reported results in this submission build represent validation performance; Phase 7 test evaluation is deliberately unexecuted in this copy to ensure zero leakage.
