# Experimental Methodology & Governance Framework

This document details every architectural design decision, experimental protocol rule, leakage prevention mechanism, and formal limitation of the **RobustSelect** research platform.

---

## 1. Research Question & Formal Objective

### Central Question
> **Which model should you trust when your data is imperfect? Does incorporating pre-computed historical robustness profiles as Bayesian priors improve dynamic classifier ensemble weighting under distribution shift compared to purely validation-tuned or equal-weighted baselines?**

Tabular models encounter a spectrum of corruptions in deployment (missing values, Gaussian feature noise, extreme outliers, label corruptions). When ground-truth feedback is unobserved or strictly restricted, ensemble weights must either be fixed *a priori* or estimated dynamically from uncorrupted or noisy validation splits.

We formalize an adaptive hybrid weighting strategy:
$$\mathbf{w} = (1 - \alpha)\mathbf{w}_{\text{CV}} + \alpha \mathbf{p}$$
where:
- $\mathbf{w}_{\text{CV}}$ represents dynamic likelihood weights derived from localized out-of-fold training cross-validation Macro-F1 via min-max scaling and softmax with temperature $\tau = 0.25$.
- $\mathbf{p}$ represents pre-computed historical robustness priors extracted from the cross-dataset Knowledge Base ($P_{\text{global}}$).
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
- **Methodological Disclosure**: The frozen plan chose $\alpha = 0.25$ from the primary 660-row validation table; on the 520 perturbed-only rows, $\alpha = 0.0$ scores higher. No statistically significant difference detected (Wilcoxon signed-rank test, W = 5.0, Holm p = 0.3125, n = 8, low power); differences are 0.0002 (660-row: alpha 0.25 higher; 520-row: alpha 0 higher).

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

### Controlled Perturbation Taxonomy (4 Types, Severities 5/10/20/30%)
Corruptions applied under four severity tiers ($s \in \{0.05, 0.10, 0.20, 0.30\}$; label noise at $5\%, 10\%, 20\%$) plus $s=0$ baseline:
- **Missing Values (MCAR)**: Feature values masked as missing entries at rate $5\%, 10\%, 20\%, 30\%$; imputed via median (numeric) and mode (categorical).
- **Gaussian Feature Noise**: Additive noise drawn from $\mathcal{N}(0, (s \cdot \sigma_j)^2)$ added to continuous columns at $5\%, 10\%, 20\%, 30\%$.
- **Outliers (Extreme Injection)**: Replaces fraction $5\%, 10\%, 20\%, 30\%$ with $\mu_j \pm 5\sigma_j$.
- **Label Noise (Class Flip)**: Random class permutations applied to fraction $5\%, 10\%, 20\%$ of training labels.

---

## 3. Strict Experimental Governance Rules

### Rule 1: Phase 7 Test Set Isolation & Governance
> **Governance & Completion Status**:
> Earlier partial test runs (`820` conditions) were sealed in quarantine (`results/phase7/quarantine_run2/`) with SHA-256 checksums. Subsequently, following ratified Amendment 3 (`config/phase7_plan_amendment_3.yaml`), the full **950-condition Phase 7 evaluation** was executed with a strict read budget (`50/50` split reads logged in `results/phase7/read_log.jsonl`). Validation-only screens continue to operate strictly on `60%` Train + `20%` Validation splits.

- 950 planned test conditions: 520 main grid conditions + 280 held-out severities ($s \in \{0.15, 0.25\}$) + 150 unseen dataset conditions (Adult & Letter).
- Every dataset is partitioned into an $80\%$ development set ($60\%$ train, $20\%$ validation) and a $20\%$ test split using a locked stratified seed grid (`seeds = [42, 123, 456, 789, 1001]`).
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
  - `config/phase7_plan_amendment_1.yaml` SHA-256: `ca8071446c25662b6e42e4a1b2edbbf5a1afb6102dfe10df7db02397e5c0af35`
  - `config/phase7_plan_amendment_2.yaml` SHA-256: `21ad07c76615534b0200c2c94d681a51851649bdf5d0bd1a2572b982f88b5506`
  - `config/experiment.yaml` locked config version hash: `acddc2117502`

---

## 4. Summary of Tracked Deviations

All formal methodological adjustments are logged under version control in [`docs/phase7_deviations.md`](phase7_deviations.md):
- **(a) `--quick` Mode Test Split Access**: Enforced `use_val_only=True` for preliminary verification.
- **(b) `task-1240` Memory-Only Execution**: Implemented persistent disk-backed read log (`read_log.jsonl`).
- **(c) Concurrent Agent Sessions**: Single-session governance enforced with process verification.
- **(d) SVM Cross-Validation Parameter Alignment**: Aligned out-of-fold discrete prediction fold parameter with Phase 6.
- **(e) Batching & Checkpoint Persistence**: Implemented batch-level checkpointing for test run persistence.
- **(f) `unseen_dataset_rows` Reporting Key**: Included reporting key in evidence summary dictionary.
- **(g) SVM Probability Calibration Degradation**: Observed calibration degradation in 24 of 520 conditions across 8 KB datasets.
- **(h) Unauthorized Test Evaluation Run & Quarantine 2**: Sealed partial unverified run in quarantine with SHA256 verification.
- **(i) Untraced Intermediate Differences**: Standardized canonical code-generated means from parquet files.
- **(j) Sonar SVM Probability Calibration Limitation**: 21 of 75 conditions have calibrated F1 below half of the hard-label F1.
- **(k) Metric Computation Latency Optimization**: Vectorized confusion matrix operations to comply with latency SLA.

---

## 5. Limitations

1. **Small Sample Size ($n = 8$)**: Non-parametric tests across 8 datasets have low statistical power (minimum two-sided Wilcoxon $p$-value is $1/2^7 = 0.0078$). Small true effect sizes ($\Delta < 0.005$) cannot be reliably distinguished from noise.
2. **Weak Meta-Feature Signal**: Classic tabular meta-features (entropy, kurtosis, correlation) do not correlate with perturbation degradation curves (Mantel $r = -0.212, p = 0.424$).
3. **Platt Calibration Limitation on Sonar**: Observation: 21 of 75 conditions have calibrated macro-F1 below half of the hard-label F1 on the Sonar dataset. (Possible explanation, not tested: parameter estimation variance on small validation folds).
4. **Phase 7 Test Split Access Budget & Null Verdict**: Phase 7 completed all 950 pre-registered conditions (`50/50` split reads) under Amendment 3, confirming empirical parity between M5 (`0.8098`) and M3 (`0.8100`, Holm $p = 1.0000$). Earlier interrupted runs remain sealed in quarantine.
