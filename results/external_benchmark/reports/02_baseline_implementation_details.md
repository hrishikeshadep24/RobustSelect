# ROBUSTSELECT AMENDMENT 4: BASELINE IMPLEMENTATION DETAILS & ALGORITHMIC FORMULATIONS
**Document ID:** RS-EXT-IMPL-02  
**Timestamp:** 2026-10-31T11:58:00+05:30  
**Phase:** External Research Benchmarking (Amendment 4)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/reports/`  
**Supercedes:** None (New deliverable under Amendment 4)

---

## 1. Executive Summary

This document provides complete, transparent algorithmic formulations, code listings, and hyperparameter specifications for the external baseline methods evaluated under **RobustSelect Amendment 4**:
1. **KNORA-E (k-Nearest Oracle Eliminate)**
2. **KNORA-U (k-Nearest Oracle Union)**
3. **Caruana Post-Hoc Greedy Ensemble Selection**

All three methods are implemented in [`results/external_benchmark/src/external_baselines.py`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/src/external_baselines.py). They operate on the exact same six base classification models as RobustSelect, use strictly the 20% validation split ($X_{\text{val}}, y_{\text{val}}$) for competence estimation and ensemble construction, and evaluate on held-out test splits without seeing test labels during method selection.

---

## 2. Mathematical Formulations & Implementations

### 2.1 KNORA-E (k-Nearest Oracle Eliminate)
- **Literature References:** Ko et al. (2008), *Pattern Recognition*; Cruz et al. (2018), *JMLR*.
- **Concept:** Local Dynamic Classifier Selection. A classifier is deemed competent for a test query $x_q$ if and only if it correctly classifies **all** validation instances in $x_q$'s immediate neighborhood.
- **Mathematical Specification:**
  1. Standardize features using a `ColumnTransformer` (median imputation for numeric + `StandardScaler`; `OneHotEncoder` for categorical) fit strictly on $X_{\text{train}}$.
  2. For a test query $x_q \in X_{\text{test}}$, locate its $k = 7$ nearest neighbors in the validation space $X_{\text{val}}$ (termed DSEL):
     $$\omega_q = \{x_{v,1}, \dots, x_{v,k}\} \subseteq X_{\text{val}}$$
  3. Identify the subset of base classifiers $C^* \subseteq \mathcal{C}$ achieving $100\%$ accuracy across $\omega_q$:
     $$C^* = \{c_j \in \mathcal{C} : c_j(x_{v,i}) = y_{v,i}, \forall x_{v,i} \in \omega_q\}$$
  4. **Dynamic Relaxation:** If $|C^*| = 0$ (no classifier is 100% accurate on all 7 neighbors), shrink the neighborhood to $k-1$:
     $$\omega_q^{(k-1)} = \{x_{v,1}, \dots, x_{v,k-1}\}$$
     Repeat until at least one classifier achieves 100% accuracy on the reduced neighborhood.
  5. **Fallback Rule:** If $k$ reaches 1 and $|C^*| = 0$ (no classifier correctly predicts even the single nearest neighbor), fall back to uniform voting across all $K=6$ base models.
  6. **Prediction:**
     $$\hat{P}_{\text{KNORA-E}}(y = c \mid x_q) = \frac{1}{|C^*|} \sum_{c_j \in C^*} \hat{P}_{c_j}(y = c \mid x_q)$$

---

### 2.2 KNORA-U (k-Nearest Oracle Union)
- **Literature References:** Ko et al. (2008), *Pattern Recognition*; Cruz et al. (2018), *JMLR*.
- **Concept:** Soft Dynamic Ensemble Selection. Unlike KNORA-E's strict elimination, KNORA-U includes any base classifier that correctly classifies **at least one** neighbor, weighting its vote by the number of correct neighbors.
- **Mathematical Specification:**
  1. Locate the $k = 7$ nearest validation neighbors $\omega_q$ for query $x_q$.
  2. For each base classifier $c_j \in \mathcal{C}$, compute its correct neighbor count:
     $$n_j = \sum_{x_{v,i} \in \omega_q} \mathbb{I}(c_j(x_{v,i}) = y_{v,i})$$
  3. Identify the competent union: $C^* = \{c_j \in \mathcal{C} : n_j \ge 1\}$.
  4. If $\sum_{j=1}^K n_j = 0$ (all models have 0 correct), assign uniform weights $w_j = 1/K$.
  5. Otherwise, normalize the vote weights:
     $$w_j = \frac{n_j}{\sum_{m=1}^K n_m}$$
  6. **Prediction:**
     $$\hat{P}_{\text{KNORA-U}}(y = c \mid x_q) = \sum_{j=1}^K w_j \hat{P}_{c_j}(y = c \mid x_q)$$

---

### 2.3 Caruana Post-Hoc Greedy Ensemble Selection
- **Literature Reference:** Caruana et al. (2004), *Proceedings of the 21st ICML*, pp. 18–25.
- **Concept:** Stepwise forward greedy model selection with replacement from a fixed library of models, optimized against validation set Macro-F1.
- **Mathematical Specification:**
  1. Initialize empty ensemble bag $E_0 = \emptyset$.
  2. For iteration $t = 1, \dots, B$ ($B = 20$ iterations):
     - For each candidate base model $m \in \mathcal{C}$:
       - Construct candidate ensemble $E_t' = E_{t-1} \cup \{m\}$.
       - Compute ensemble predicted probability on validation split:
         $$\bar{P}_{E_t'}(y \mid X_{\text{val}}) = \frac{1}{t} \left( \sum_{e \in E_{t-1}} \hat{P}_e(y \mid X_{\text{val}}) + \hat{P}_m(y \mid X_{\text{val}}) \right)$$
       - Compute validation Macro-F1:
         $$S(m) = \text{Macro-F1}(y_{\text{val}}, \bar{P}_{E_t'})$$
     - Greedily select model maximizing validation score:
       $$m_t^* = \arg\max_{m \in \mathcal{C}} S(m)$$
       (Ties broken deterministically by model registration order).
     - Update ensemble bag: $E_t = E_{t-1} \cup \{m_t^*\}$.
  3. Compute normalized bag weights:
     $$w_m = \frac{\text{count}(m \in E_B)}{B}$$
  4. **Prediction on Held-Out Test Set:**
     $$\hat{P}_{\text{Caruana}}(y = c \mid X_{\text{test}}) = \sum_{m \in \mathcal{C}} w_m \hat{P}_m(y = c \mid X_{\text{test}})$$

---

## 3. Comparison with RobustSelect Internal Baselines

| Baseline Key | Method Name | Selection Domain | Selection Mechanism | Weight Type |
| :--- | :--- | :--- | :--- | :--- |
| **M1** | Best Single Model | In-situ train (3-fold CV) | Discrete $\arg\max_m v_i$ | Discrete 1-hot ($1.0$ for top model) |
| **M2** | Equal-Weight Uniform | Global default | Uniform convex combination | Fixed uniform ($w_m = 1/6$) |
| **M3** | CV-Weighted Ensemble | In-situ train (3-fold CV) | Continuous softmax normalized validation scores | Continuous simplex ($w_m = v_i / \sum v$) |
| **M4** | Historical Selection | Cross-dataset (LODO) | Global prior $\arg\max_m P_{\text{global}}$ (inspired by Li et al.) | Discrete 1-hot ($1.0$ for top historical model) |
| **M5** | RobustSelect Adaptive | Hybrid (Prior + Validation) | Linear blending: $w = \alpha^* P_{\text{global}} + (1 - \alpha^*) \hat{v}$ | Continuous simplex |
| **Caruana** | Greedy Post-Hoc | In-situ validation split | Stepwise forward greedy selection ($B=20$) | Integer bag fractions ($w_m \in \{0, 0.05, \dots, 1.0\}$) |
| **KNORA-E** | Oracle Eliminate | Local validation ($k$-NN, $k=7$) | Instance-level 100% competence elimination | Dynamic per query sample (uniform among oracles) |
| **KNORA-U** | Oracle Union | Local validation ($k$-NN, $k=7$) | Instance-level soft voting proportional to accuracy | Dynamic per query sample (weighted by neighbor count) |
| **Ref Oracle**| Test Upper Bound | Test split (Cheating) | $\arg\max_m \text{Macro-F1}(y_{\text{test}}, \hat{y}_{m,\text{test}})$ | Theoretical performance ceiling |
