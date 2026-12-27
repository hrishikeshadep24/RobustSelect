# Phase E Correction Audit: Mechanistic Evidence & Epistemic Taxonomy of Claims

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_mechanism_evidence.md`  
**Date:** October 31, 2026  
**Audit Target:** Epistemic classification of mechanistic claims regarding Method 5 behavior  

---

## 1. Executive Summary & Audit Mandate

In the initial Phase E findings, several explanatory hypotheses were offered to explain why Method 5 (Adaptive RobustSelect) achieved parity with Method 3 (CV-Weighted). These included descriptions such as *"Bayesian shrinkage,"* *"prior contamination under outliers,"* *"inductive bias mismatch on glass,"* and *"identity collapse on sonar."*

The purpose of this audit is to enforce strict scientific precision by classifying every claim into one of three epistemic categories:
- **Category A: Directly Verified Implementation Facts** (mathematically and programmatically provable from code and data).
- **Category B: Empirically Observed Associations** (statistically documented patterns in the raw results without asserting unproven causality).
- **Category C: Plausible but Unproven Hypotheses** (conjectures that are theoretically consistent but lack direct empirical verification).

---

## 2. Scrutiny of Key Concepts & Terminology

### 2.1 The "Bayesian Shrinkage" Terminology
- **Code Formulation:**
  In `backend/app/services/phase6_ensemble.py`, line 169:
  $$w = \alpha \cdot \text{prior} + (1.0 - \alpha) \cdot \hat{v}$$
- **Mathematical Reality:**
  This is a **linear convex combination** (or linear interpolation) between two discrete probability vectors.
  - It is **not** a Bayesian posterior update. A formal Bayesian update under a Dirichlet-multinomial model or Gaussian process would compute:
    $$P(M_i \mid D) \propto P(M_i) \cdot P(D \mid M_i)$$
    which is multiplicative, not linear additive.
  - While linear blending "shrinks" the empirical validation weights $\hat{v}$ toward the static center of the prior $P$, calling it "Bayesian shrinkage" in an academic paper is technically unjustified and misleading.
- **Audit Ruling:**
  **The phrase "Bayesian shrinkage" must be WITHDRAWN.** It should be replaced with **"linear shrinkage toward a static prior"** or **"convex regularization toward historical baseline weights."**

---

## 3. Comprehensive Epistemic Classification Table

| Claim / Mechanism | Subject Area | Initial Report Wording | Epistemic Status | Audited & Approved Formulation |
| :--- | :--- | :--- | :---: | :--- |
| **1. Sonar Alpha=0 Behavior** | Algorithm Implementation | *"Sonar experienced an identity collapse to M3 because $\alpha = 0$."* | **Category A: Verified Fact** | For `sonar`, the pre-registered outer LODO tuning selected $\alpha^* = 0.00$. When $\alpha = 0.00$, the formula $w = \alpha P + (1-\alpha)\hat{v}$ mathematically evaluates to $w = \hat{v}$. Consequently, M5 and M3 weights and predictions on `sonar` are identical by definition. |
| **2. Temperature-Induced Logit Sharpening** | Algorithm Implementation | *"Softmax temperature $\tau = 0.25$ forces top CV model to capture 60–80% mass."* | **Category A: Verified Fact** | Min-max scaling followed by $\tau = 0.25$ creates a logit differential of $1.0 / 0.25 = 4.0$, producing an exponentiated ratio of $e^{4.0} \approx 54.6$. In-sample CV weights $\hat{v}$ are heavily peaked on the top validation performer. |
| **3. LODO Prior Isolation** | Experimental Governance | *"Outer LODO strictly excluded the evaluated dataset from its fold KB."* | **Category A: Verified Fact** | Verified by hash and code inspection: each outer fold KB table contains exactly 7 datasets; the 8th dataset is absent from all prior calculations. |
| **4. Prior Weight Distribution** | Knowledge Base Properties | *"Global prior is heavily dominated by tree ensembles (XGBoost 0.279, RF 0.235)."* | **Category A: Verified Fact** | Computed directly from Phase 3 evaluations: XGBoost and Random Forest collectively hold $51.38\%$ of the global prior probability mass. |
| **5. Wine Quality Performance Pattern** | Empirical Finding | *"M5 outperforms M3 on Wine Quality across all perturbations and seeds."* | **Category B: Observed Association** | On `wine-quality`, M5 achieved higher mean Macro-F1 than M3 across all 4 perturbation families (mean diff $+0.0035$) and across all 5 independent data partition seeds (5/5 seed wins, 95% seed CI $[+0.0009, +0.0066]$). |
| **6. Glass Performance Pattern** | Empirical Finding | *"M5 underperforms M3 on Glass across all perturbations and seeds."* | **Category B: Observed Association** | On `glass`, M5 achieved lower mean Macro-F1 than M3 across all 4 perturbation families (mean diff $-0.0059$) and across all 5 independent data partition seeds (0/5 seed wins, 95% seed CI $[-0.0129, -0.0017]$). |
| **7. Outlier Performance Divergence** | Empirical Finding | *"M5 is significantly degraded by outlier perturbations (p = 0.0098)."* | **REVISED to Category B (Descriptive Only)** | At the condition level, pooled outlier difference was $-0.0015$. However, at the dataset level ($N=8$), the difference is $-0.0013$ ($p = 0.3293$), driven primarily by a single dataset (`glass`, $\Delta = -0.0102$). The inferential claim is withdrawn. |
| **8. Explanation for Wine Quality Advantage** | Mechanistic Attribution | *"Prior shrinkage stabilizes erratic validation fold variance on noisy data."* | **Category C: Plausible Hypothesis** | While `wine-quality` has high intrinsic noise (baseline F1 $\approx 0.31$) and M5 wins consistently, we did not directly measure fold-to-fold weight variance reduction vs generalization error. Frame as a plausible hypothesis, not a proven fact. |
| **9. Explanation for Glass Disadvantage** | Mechanistic Attribution | *"Inductive bias mismatch between global tree prior and small multiclass geometry."* | **Category C: Plausible Hypothesis** | Plausible because `glass` has unique multiclass structure ($N=214$), but the causal link between prior weight divergence and test classification errors remains an unverified hypothesis. |
| **10. Prior Contamination under Outliers** | Mechanistic Attribution | *"The agnostic prior revives broken linear/kernel models under outliers."* | **Category C: Plausible Hypothesis** | While $P_{global}$ allocates $37.1\%$ to linear/kernel models and those models fail under outliers, on other numeric datasets (`banknote`, `optdigits`, `adult`, `letter`), M5 was equal or slightly higher under outliers. The drop occurred only on `glass`. Thus, universal prior contamination is an unproven generalization. |

---

## 4. Methodological Guidelines for the Final Paper

To maintain pristine scientific rigor:
1. **Never conflate Category A facts with Category C conjectures.**
2. When presenting `wine-quality` and `glass`, describe them as **dataset-specific case studies**:
   - *"While aggregate performance across datasets is tied, individual datasets exhibit consistent divergence across all 5 random partition seeds..."*
3. When discussing why M5 and M3 tie overall, state plainly:
   - *"In-sample stratified 3-fold cross-validation on perturbed training data already provides an effective discriminative signal. Blending a static historical prior with $\alpha = 0.25$ changes final classification decisions in fewer than 3% of test instances, leading to aggregate parity across diverse benchmark tasks."*
