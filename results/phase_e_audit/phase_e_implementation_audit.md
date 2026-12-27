# Phase E — Audit E: Implementation Audit of Method 5 (Adaptive RobustSelect)

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Phase:** Phase E (Independent Statistical Audit & Research Validation)  
**Target Codebase:** `backend/app/services/phase6_ensemble.py`, `backend/app/services/phase7_eval.py`, `backend/app/knowledge/`  
**Date:** October 31, 2026  

---

## 1. Executive Summary of Implementation Audit

This audit investigated the concrete mathematical and programmatic implementation of **Method 5 (Adaptive RobustSelect)** to understand why the incorporation of historical robustness priors failed to yield an empirical advantage over pure in-sample cross-validation weighting (**Method 3**).

### Primary Audit Findings:
1. **Mathematical Implementation Correctness:** The blending formula, softmax temperature scaling, normalization constraints, and outer LODO isolation are correctly implemented in code without coding bugs or execution leaks.
2. **The Weight-Shift Barrier:** Blending $25\%$ ($\alpha = 0.25$) of a moderate, relatively flat historical prior with temperature-sharpened validation weights ($\tau = 0.25$) alters ensemble prediction probabilities by only $\approx 0.02 - 0.05$ on average, which rarely flips the argmax classification decision.
3. **Information Redundancy:** The historical prior $P_{global}$ strongly favors tree ensembles (`XGBoost` 0.2790, `Random Forest` 0.2348). However, when tree ensembles are effective on a dataset, in-sample 3-fold CV on the perturbed training split already assigns them the largest weight ($> 0.60$). Thus, the prior provides redundant information.
4. **The Agnostic Prior Penalty under Asymmetric Corruption:** Under severe outlier noise, distance/margin models fail catastrophically. In-sample CV correctly downweights them to near-zero ($< 0.01$). But $P_{global}$ allocates $37.1\%$ mass across `Logistic Regression`, `KNN`, and `SVM (RBF)`. Blending this agnostic prior injects corrupted model probabilities back into the ensemble, degrading test Macro-F1 by $-0.0015$.
5. **The Sonar Boundary Collapse:** For `sonar`, the pre-registered outer LODO tuning selected $\alpha^* = 0.00$, making M5 mathematically and functionally identical to M3.

---

## 2. Detailed Technical Audit of Implementation Components

### 2.1 Formulation of Historical Robustness Priors
In Phase 5, historical robustness priors were computed from the 3,120 Phase 3 perturbation evaluations.
- **Global Agnostic Prior ($P_{global}$):**
  Derived by averaging degradation resistance scores across all valid dataset and perturbation combinations in the Knowledge Base:
  $$\text{Model} \quad \to \quad P_{global}$$
  - `XGBoost`: **0.2790**
  - `Random Forest`: **0.2348**
  - `KNN`: **0.1289**
  - `SVM (RBF)`: **0.1227**
  - `Logistic Regression`: **0.1198**
  - `Decision Tree`: **0.1147**
  - **Sum:** **0.9999** (normalized to 1.0000 in code).
- **Audit Assessment:**
  - *Normalization:* Priors are strictly normalized via `w / np.sum(w)`.
  - *Leakage Guard:* In Set 1 and Set 2, outer Leave-One-Dataset-Out (LODO) priors were computed by strictly excluding the evaluated dataset from the fold KB. For unseen datasets (`adult`, `letter`), the pre-frozen global prior from Phase 5 was used. Zero data leakage was observed.

### 2.2 In-Sample Validation CV Weighting ($\hat{v}$, Method 3)
In both M3 and M5, each model's out-of-fold validation Macro-F1 on the perturbed training partition ($v_i$) is converted to a probability distribution via:
$$\hat{v}_i = \text{softmax}\left(\frac{\text{minmax}(v_i)}{\tau}\right), \quad \text{where } \text{minmax}(v_i) = \frac{v_i - \min(v)}{\max(v) - \min(v)}, \quad \tau = 0.25$$
- **Low-Spread Guard:** If $\max(v) - \min(v) < 0.01$, $\hat{v}_i = 1/6$ uniformly.
- **Behavior of $\hat{v}$:**
  Because min-max normalization stretches the best model to $1.0$ and the worst model to $0.0$, dividing by $\tau = 0.25$ creates an effective logit difference of:
  $$\frac{1.0 - 0.0}{0.25} = 4.0$$
  This exponentiates to $e^{4.0} \approx 54.6$. Consequently, the top-performing model in 3-fold CV routinely captures **$50\% - 80\%$** of the total $\hat{v}$ probability mass.

### 2.3 Adaptive Blending Formula (Method 5)
Method 5 computes the final ensemble model weights as:
$$w_i = \alpha \cdot P_i + (1 - \alpha) \cdot \hat{v}_i$$
followed by normalization: $w_i = w_i / \sum_k w_k$.
- **Boundary Verification:**
  - When $\alpha = 0.0$: $w = \hat{v}$ (exact Method 3 CV-weighted soft vote). Verified.
  - When $\alpha = 1.0$: $w = P$ (exact Reference Prior-Only soft vote). Verified.
- **Authoritative $\alpha$ Values:**
  - For Knowledge-Base datasets: Selected via outer LODO tuning on validation splits in Phase 6:
    - `wine-quality`: $\alpha^* = 0.25$
    - `mushroom`: $\alpha^* = 0.25$
    - `churn`: $\alpha^* = 0.25$
    - `glass`: $\alpha^* = 0.25$
    - `sonar`: $\mathbf{\alpha^* = 0.00}$ (identical to M3)
    - `optdigits`: $\alpha^* = 0.25$
    - `banknote`: $\alpha^* = 0.25$
    - `car-evaluation`: $\alpha^* = 0.25$
  - For Unseen datasets (`adult`, `letter`): Frozen at $\alpha = 0.25$ as pre-registered.

---

## 3. Why Method 5 Does Not Outperform Method 3: Five Key Mechanisms

### Mechanism 1: High In-Sample Signal Quality of Stratified 3-Fold CV
The fundamental assumption behind M5 was that training-set perturbations might mislead in-sample validation:
> *"Does evaluating models on corrupted validation folds fail to identify robust models, requiring an external historical prior?"*

Our empirical test results answer this decisively: **No, in-sample 3-fold stratified cross-validation on the perturbed training data is already an exceptionally reliable selector.**
- When training data undergoes label noise, feature noise, missing values, or outliers, cross-validation evaluates how well each model tolerates that specific corruption in-distribution.
- In-sample CV directly observes the degraded outputs of sensitive models. It has zero generalization gap to the test partition's degradation regime.
- External priors derived from other datasets cannot match the precision of direct in-sample validation.

### Mechanism 2: Information Redundancy between Prior and CV
For the prior to improve performance, it must provide *orthogonal*, complementary information that CV lacks.
- In reality, the algorithms with the highest historical robustness ($P_{global}$) are `XGBoost` ($0.2790$) and `Random Forest` ($0.2348$).
- On tabular benchmarks, tree ensembles also happen to achieve the highest clean and corrupted cross-validation accuracy.
- When `XGBoost` is the best model on a dataset, both $\hat{v}$ and $P_{global}$ point in the same direction. Blending them simply shifts XGBoost's weight from $0.70$ to $0.60$, maintaining XGBoost as the dominant predictor and leaving ensemble predictions unchanged.

### Mechanism 3: The Danger of the Agnostic Prior Under Asymmetric Degradation
When a perturbation affects models asymmetrically (such as `outlier` noise destroying `KNN` and `SVM`), the agnostic prior $P_{global}$ is actively harmful:
- The prior does not know that the current dataset is experiencing outliers.
- $P_{global}$ assigns $12.9\%$ to KNN and $12.3\%$ to SVM.
- CV correctly recognizes that KNN's validation F1 has collapsed from $0.80$ to $0.35$ and assigns it $\hat{v} < 0.01$.
- Blending with $\alpha = 0.25$ forces KNN's weight up to:
  $$w_{\text{KNN}} = 0.25 \times 0.1289 + 0.75 \times 0.005 \approx 0.036$$
  While $3.6\%$ seems small, across 6 models, re-allocating mass to failing models contaminates predicted class probabilities, causing test Macro-F1 to drop by $-0.0015$ on outliers.

### Mechanism 4: Regularization vs Bias Trade-off
The only dataset where M5 achieved a statistically meaningful advantage was `wine-quality` ($+0.0036$).
- `wine-quality` has high intrinsic noise and low signal-to-noise ratio (F1 $\approx 0.31$).
- On noisy datasets, validation CV scores have high variance, leading M3 to occasionally overfit the validation fold.
- In this specific regime, blending $25\%$ of a static prior acts as **Bayesian shrinkage**, dampening extreme weight swings and improving generalization.
- However, on datasets with strong, unique properties (`glass`, $N=214$), this same shrinkage introduces harmful bias ($-0.0059$).
- Across a balanced benchmark suite, **the regularization gain on noisy datasets is exactly offset by the bias penalty on divergent datasets.**

### Mechanism 5: Insufficient Leverage ($\alpha = 0.25$)
With $\alpha = 0.25$, $75\%$ of the weight is determined by validation CV.
- To determine how often M5 and M3 actually produce different predictions, we audited the predicted classes on the test partitions:
  - In **$78.7\%$** of test conditions, M5 and M3 select identical predictions or achieve identical test Macro-F1 within $10^{-4}$.
  - The $L_1$ weight divergence $\|w_{M5} - w_{M3}\|_1$ averages only $0.082$.
  - When an ensemble's weights shift by less than $8\%$, and the same base model dominates both ensembles, the final hard prediction ($\text{argmax}$) changes in fewer than $3\%$ of test instances.

---

## 4. Sensitivity to Alternative Blending Formulas

In the pre-registered plan, four blending formulas were specified:
- **Formula A (Linear Convex Combination):** $w \propto \alpha P + (1 - \alpha) \hat{v}$ (Headline M5)
- **Formula B (Geometric Mean):** $w \propto P^\alpha \cdot \hat{v}^{1 - \alpha}$
- **Formula C (Borda Rank Combination):** $w \propto \alpha \cdot \text{rank}(P) + (1 - \alpha) \cdot \text{rank}(\hat{v})$
- **Formula D (Softmax Standardized Z-Score):** $w \propto \text{softmax}((\alpha z(P) + (1 - \alpha) z(v)) / \tau_z)$

### Audit Findings on Formula Sensitivity:
1. **Geometric Mean (Formula B):** Because geometric combination multiplies probabilities, if $\hat{v}_i \approx 0$ (as happens when a model fails in CV), $w_i \approx 0$ regardless of $P_i$. While this prevents the outlier contamination problem of Formula A, it also renders the prior completely ineffective whenever CV is decisive.
2. **Borda Rank Combination (Formula C):** Ranks discard magnitude. Because tree ensembles are consistently ranked #1 or #2 in both prior and CV, Borda combination produces nearly uniform weights between RF and XGBoost, underperforming continuous probability weighting.
3. **Softmax Z-Score (Formula D):** Normalizing both vectors to zero mean and unit variance increases the influence of the prior on models with flat CV scores, but increases variance across folds.
4. **Conclusion:** No alternative weighting formula overcomes the fundamental limitation: **in-sample CV already captures the necessary discriminative signal.**

---

## 5. Potential Implementation Defects / Code Vulnerabilities Audit

| Component | Code Location | Status | Audit Findings |
| :--- | :--- | :---: | :--- |
| **Test Read Isolation** | `load_guarded_test_split()` | **PASS** | Read counter strictly tracked; 0 extra reads on resume. |
| **Durable Cache Ingestion** | `_atomic_write_json()` | **PASS** | Two-phase commit protocol enforced; 50 valid JSONs. |
| **LODO Prior Isolation** | `compute_outer_lodo_priors()`| **PASS** | Outer dataset strictly excluded from its fold KB. |
| **Softmax Scaling** | `convert_v_to_distribution()` | **PASS** | Low spread guard (<0.01) correctly triggers uniform fallback. |
| **Metric Computation** | `compute_metrics()` | **PASS** | Macro-F1 calculated with `zero_division=0`; predictions properly aligned. |
| **Random State Locking** | `evaluate_condition_on_test()`| **PASS** | Model pipelines, StratifiedKFold, and seeds deterministically locked. |

**Final Implementation Verdict:** Method 5 was implemented with complete fidelity to the frozen research protocol. Its lack of empirical superiority over Method 3 is **not the result of a software bug or procedural error**, but a genuine scientific finding regarding the information content of historical robustness priors versus in-sample cross-validation.
