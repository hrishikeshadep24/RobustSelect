# ROBUSTSELECT — SOURCE-CODE IMPLEMENTATION AUDIT
**Document ID:** RS-AUDIT-02  
**Timestamp:** 2026-10-31T10:18:30+05:30  
**Phase:** Project Finalization & Readiness Review  
**Repository Location:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Primary Files Audited:**  
- `backend/app/services/phase6_ensemble.py`
- `backend/app/services/phase7_eval.py`
- `backend/app/knowledge/recommender.py`
- `backend/app/models/preprocessing.py`

---

## 1. Executive Summary

This source-code audit systematically inspects the algorithmic implementations of all six comparative methods (M1 through M5 plus the Oracle and Prior-Only baselines). Every mathematical operation, normalization step, selection rule, and fallback mechanism was verified against the frozen pre-registered experimental protocol (Amendment 3).

**Primary Finding:** The algorithmic implementation strictly conforms to the ratified experimental plan. The adaptive method (M5) is implemented as a deterministic **linear convex combination** between a transfer prior distribution $P$ and an empirical cross-validation performance distribution $\hat{v}$. The code does not implement a formal Bayesian posterior update, and theoretical descriptions have been reconciled to eliminate loose "Bayesian shrinkage" terminology.

---

## 2. Method-by-Method Verification

### M1 — Best Single Model (CV-Selected)
- **Selection Logic:** Evaluates 3-fold stratified cross-validation macro-F1 ($v_m$) on the perturbed training split for each candidate model $m \in \{\text{RandomForest}, \text{GradientBoosting}, \text{SVC}, \text{KNN}, \text{LogisticRegression}, \text{ExtraTrees}\}$. Selects $m^* = \arg\max_{m} v_m$.
- **Training Procedure:** Base models are fitted strictly on the training partition. For SVC, calibration is performed via `CalibratedClassifierCV(SVC(...), method="sigmoid", cv=3)` fitted on training data.
- **Prediction Procedure:** Predicts class probabilities on the target partition using $m^*$.
- **Implementation Location:** `backend/app/services/phase7_eval.py` (lines 352-354):
  ```python
  best_cv_model = max(MODELS, key=lambda m: v_scores[m])
  m1_m = single_metrics[best_cv_model]
  ```
- **Verification Result:** PASS. No test split access occurs during selection.

### M2 — Equal-Weight Ensemble
- **Weight Calculation:** Static uniform weights across all $K=6$ models:
  $$w_i = \frac{1}{K} = \frac{1}{6} \approx 0.166667$$
- **Prediction Procedure:** Soft voting combining predicted probabilities:
  $$p_{\text{eq}} = \sum_{i=1}^K w_i \cdot p_i(x)$$
- **Implementation Location:** `backend/app/services/phase7_eval.py` (lines 356-358):
  ```python
  w_eq = np.ones(len(MODELS)) / len(MODELS)
  p_eq = sum(w_eq[i] * eval_probs[m] for i, m in enumerate(MODELS))
  m2_m = compute_metrics(y_test, p_eq)
  ```
- **Verification Result:** PASS. Correct uniform combination.

### M3 — CV-Weighted Ensemble ($\alpha = 0.0$)
- **Weight Calculation:** Derives an empirical performance distribution $\hat{v}$ from out-of-fold CV scores $v$:
  1. Computes spread: $\Delta = \max(v) - \min(v)$.
  2. If $\Delta < 0.01$, falls back to uniform distribution ($1/6$).
  3. Otherwise, normalizes scores: $v_{\text{minmax}} = \frac{v - \min(v)}{\Delta}$.
  4. Computes temperature-scaled softmax: $\hat{v} = \text{softmax}(v_{\text{minmax}} / \tau)$, with $\tau = 0.25$.
- **Prediction Procedure:** Soft voting:
  $$p_{\text{cv}} = \sum_{i=1}^K \hat{v}_i \cdot p_i(x)$$
- **Implementation Location:** `backend/app/services/phase6_ensemble.py` (lines 134-146) & `phase7_eval.py` (lines 360-362).
- **Verification Result:** PASS. Implements non-linear temperature scaling with low-variance guard.

### M4 — Historical Selection
- **Selection Logic:** Selects the single model that holds the maximum prior probability in the historical transfer distribution $P$:
  $$m_{\text{hist}} = \arg\max_{m} P_m$$
- **Prior Source:**
  - For Knowledge Base datasets: Computed via Leave-One-Dataset-Out (LODO), aggregating win-rates across the other 7 KB datasets only. The target dataset is strictly excluded.
  - For Unseen transfer datasets (`adult`, `letter`): Uses the global aggregate prior $P_{\text{global}}$ derived from all 8 KB datasets.
- **Implementation Location:** `backend/app/services/phase7_eval.py` (lines 364-375):
  ```python
  best_hist_model = MODELS[int(np.argmax(prior_vec))]
  m4_m = single_metrics[best_hist_model]
  ```
- **Verification Result:** PASS. Clean LODO isolation enforced.

### M5 — Adaptive RobustSelect Method
- **Mathematical Formulation:**
  Linear convex combination between transfer prior $P$ and empirical CV likelihood $\hat{v}$:
  $$w = \alpha P + (1 - \alpha) \hat{v}, \quad \alpha \in [0.0, 1.0]$$
- **Weight Normalization:**
  $$w_i \ge 0, \quad \sum_{i=1}^K w_i = 1.0$$
  If $\sum w_i \le 0$ (degenerate edge case), falls back to uniform $1/K$.
- **Alpha Tuning Logic:**
  - For Knowledge Base datasets: $\alpha^*$ is determined via nested LODO cross-validation across the other 7 KB datasets, optimizing validation Macro-F1 over $\alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\}$. The target dataset's validation or test performance is never observed during tuning.
  - For Unseen datasets: Fixed transfer $\alpha = 0.25$ ratified in Amendment 3.
- **Implementation Location:** `backend/app/services/phase6_ensemble.py` (lines 149-198) & `phase7_eval.py` (lines 377-380):
  ```python
  w_m5 = compute_ensemble_weights(prior_vec, v_hat, alpha_val, formula="linear")
  p_m5 = sum(w_m5[i] * eval_probs[m] for i, m in enumerate(MODELS))
  m5_m = compute_metrics(y_test, p_m5)
  ```
- **Verification Result:** PASS. Exact implementation of linear convex combination.

### Reference Oracle (Upper Bound)
- **Definition:** Selects post-hoc the single model achieving the highest Macro-F1 on the physical test partition:
  $$m_{\text{oracle}} = \arg\max_{m} F_1(y_{\text{test}}, \hat{y}_m)$$
- **Role:** Counterfactual theoretical upper bound demonstrating the loss incurred by imperfect model selection.
- **Implementation Location:** `backend/app/services/phase7_eval.py` (lines 382-384).
- **Verification Result:** PASS. Strictly an evaluative ceiling; never provided to deployable models.

### Reference Prior-Only Ensemble
- **Definition:** Soft voting ensemble utilizing the prior weights directly:
  $$w = P \quad (\text{equivalent to } \alpha = 1.0)$$
- **Implementation Location:** `backend/app/services/phase7_eval.py` (lines 386-388).
- **Verification Result:** PASS. Evaluates the value of historical transfer without in-sample adaptation.

---

## 3. Mathematical & Epistemic Verification of M5

### 3.1 Linear Convex Regularization vs. "Bayesian Shrinkage"
The M5 formulation is:
$$w_i = \alpha P_i + (1 - \alpha) \hat{v}_i$$

1. **Why it is NOT a Bayesian update:**
   - A conjugate Dirichlet-Multinomial Bayesian update would multiply prior odds by empirical likelihoods:
     $$P(m \mid D) \propto P(m) \cdot \prod p(y \mid x, m)$$
     or perform geometric pooling: $w_i \propto P_i^\alpha \cdot \hat{v}_i^{1-\alpha}$.
   - Linear addition $w = \alpha P + (1-\alpha) \hat{v}$ is an **arithmetic mixture / linear convex combination** of two probability vectors on the simplex $\Delta^{K-1}$.
2. **Epistemic Classification:**
   - The method operates as **linear convex regularization**, pulling the noisy empirical estimate $\hat{v}$ toward the historical baseline prior $P$ with shrinkage strength $\alpha$.
   - All references to "Bayesian shrinkage" have been formally corrected in documentation to ensure scientific precision.

---

## 4. Method Verification Summary Table

| Method | Role | Selection / Weighting Formula | Information Input | Leakage Free? | Implementation Status |
|---|---|---|---|---|---|
| **M1** | Standard Baseline | $m^* = \arg\max_m v_m$ | 3-Fold Stratified CV on Train | YES | VERIFIED |
| **M2** | Standard Baseline | $w_i = 1/6$ | None (Fixed Uniform) | YES | VERIFIED |
| **M3** | Primary Contender | $w_i = \text{softmax}(\text{minmax}(v)_i / 0.25)$ | 3-Fold Stratified CV on Train | YES | VERIFIED |
| **M4** | Transfer Baseline | $m^* = \arg\max_m P_m$ | Outer LODO Prior $P$ | YES | VERIFIED |
| **M5** | Proposed Method | $w = \alpha^* P + (1 - \alpha^*) \hat{v}$ | LODO Prior $P$ + CV $\hat{v}$ + LODO $\alpha^*$ | YES | VERIFIED |
| **Oracle** | Theoretical Bound | $m^* = \arg\max_m F_1(y_{\text{test}}, \hat{y}_m)$ | Post-hoc Test Split Performance | N/A (Bound) | VERIFIED |
| **Prior-Only**| Ablation Bound | $w = P$ ($\alpha = 1.0$) | Outer LODO Prior $P$ | YES | VERIFIED |

**Conclusion:** All algorithms are implemented as documented with zero structural leaks.
