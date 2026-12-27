# ROBUSTSELECT — RECOMMENDED EXTERNAL BENCHMARK PROTOCOL & DESIGN
**Document ID:** RS-EXT-04  
**Timestamp:** 2026-10-31T11:46:00+05:30  
**Phase:** External Research Benchmarking & Comparative Positioning  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/research/`  
**Supercedes:** None (New research deliverable)

---

## 1. Executive Summary

This document formalizes the recommended experimental benchmarking plan to evaluate **RobustSelect** against the most relevant published machine learning methods.

Based on our feasibility assessment, we recommend a focused, high-impact benchmark featuring **three external baseline methods** from top-tier published research, alongside our existing authoritative baselines (M1–M5):
1. **KNORA-E** (Ko et al., 2008; Cruz et al., 2018; Walmsley et al., 2022): Dynamic Ensemble Selection via $k$-Nearest Oracle Eliminate.
2. **KNORA-U** (Ko et al., 2008; Cruz et al., 2018; Walmsley et al., 2022): Dynamic Ensemble Selection via $k$-Nearest Oracle Union.
3. **Greedy Post-Hoc Ensemble Selection** (Caruana et al., 2004): Forward stepwise validation ensembling with replacement.
4. *(Contextual)* **Historical Algorithm Selection** (Inspired by Li et al., 2022): Meta-learning selection (evaluated as authoritative **Baseline M4**).

---

## 2. Selection Justification: Methodological Complementarity

The recommended baseline suite creates a complete, mathematically coherent continuum of model selection and ensembling strategies:

```
┌────────────────────────────────────────────────────────────────────────┐
│               TAXONOMY OF EVALUATED MODEL SELECTION REGIMES            │
├────────────────────────────────────────────────────────────────────────┤
│ 1. SINGLE-MODEL SELECTION REGIMES                                      │
│ • M1 (In-Situ Best Single): Selects 1 model via global CV on train.    │
│ • M4 (Historical Selection): Selects 1 model via global LODO prior     │
│   P_global across historical KB datasets.                              │
├────────────────────────────────────────────────────────────────────────┤
│ 2. GLOBAL ENSEMBLING REGIMES                                           │
│ • M2 (Equal Weight): Uniform convex combination across all K models.   │
│ • M3 (CV-Weighted): Continuous softmax validation-weighted combination.│
│ • Caruana Ensemble (Caruana et al.): Discrete forward greedy selection│
│   with replacement based on validation performance.                    │
│ • M5 (RobustSelect): Adaptive linear blending of historical prior P    │
│   and in-situ validation weights v_hat (w = α·P + (1-α)·v_hat).        │
├────────────────────────────────────────────────────────────────────────┤
│ 3. INSTANCE-LEVEL DYNAMIC SELECTION REGIMES                            │
│ • KNORA-E (Cruz et al.): Per-query elimination of incompetent models   │
│   using local k-NN (k=7) in validation space.                          │
│ • KNORA-U (Cruz et al.): Per-query soft voting proportional to local   │
│   accuracy in validation space.                                        │
└────────────────────────────────────────────────────────────────────────┘
```

This design answers three fundamental research questions for the research paper:
1. **Global vs Local:** *Does instance-level dynamic selection (KNORA) protect against tabular corruptions better than global validation ensembling (M3/M5)?*
2. **Continuous vs Discrete:** *Does continuous softmax weighting (M3) outperform discrete forward greedy ensembling (Caruana)?*
3. **In-Situ vs Prior:** *Does historical meta-transfer add measurable value over in-situ validation under any ensembling regime?*

---

## 3. Fair Experimental Protocol (Strict Environmental Alignment)

To guarantee that numerical comparisons satisfy **Type A (Direct Experimental Comparison)** standards, the external benchmark will execute under exact alignment with the Phase 7 protocol:

### 3.1 Datasets and Partitions
- **Knowledge Base Suite ($N=8$ Datasets):** `wine-quality`, `mushroom`, `churn`, `glass`, `sonar`, `optdigits`, `banknote`, `car-evaluation`.
- **Partition Ratio:** 60% Training / 20% Validation / 20% Held-Out Test.
- **Random Seeds:** 5 stratified replication seeds (`[42, 123, 456, 789, 1001]`).
- **Total Condition Grid:** 520 runs (matching Phase 7 Set 1 main grid).

### 3.2 Candidate Model Pool ($K=6$)
All methods evaluate the **exact same 6 base classifiers** trained on corrupted training splits:
1. Random Forest (`RandomForestClassifier`, 100 trees)
2. XGBoost (`XGBClassifier`, 100 estimators, max depth 6)
3. Support Vector Machine (`SVC`, RBF kernel, probability=True)
4. $k$-Nearest Neighbors (`KNeighborsClassifier`, $k=5$)
5. Logistic Regression (`LogisticRegression`, max_iter=1000)
6. Decision Tree (`DecisionTreeClassifier`)

### 3.3 Data Perturbations Evaluated
Exact reproduction of the 4 perturbation families across approved severity tiers:
1. `missing_mcar`: Missing Completely at Random ($5\%, 10\%, 20\%, 30\%$).
2. `feature_noise`: Additive Gaussian noise ($\sigma = 1.0$; $5\%, 10\%, 20\%, 30\%$).
3. `outlier`: Extreme numeric outliers ($k = 5.0 \times \text{IQR}$; $5\%, 10\%, 20\%, 30\%$).
4. `label_noise`: Symmetric random label flipping ($5\%, 10\%, 20\%, 30\%$).

### 3.4 Target Evaluation Metric
- **Unweighted Macro-Averaged F1 Score (Macro-F1):**
  $$\text{Macro-F1} = \frac{1}{C} \sum_{c=1}^{C} \frac{2 \cdot P_c \cdot R_c}{P_c + R_c}$$
  Guarantees robust penalization of minority class degradation in imbalanced datasets (`glass`, `car-evaluation`, `churn`).

---

## 4. Execution Isolation & Integrity Guards

To ensure that the authoritative Phase 7 results remain protected:

1. **Isolation Boundary:**  
   All benchmark outputs, logs, and parity checks will be stored exclusively in:
   `results/external_benchmark/`
2. **Re-Use of Frozen Base Model Predictions:**  
   To prevent consuming unauthorized test reads or introducing non-deterministic model retraining, the external benchmark will utilize the **saved out-of-fold validation predictions and test predictions from Phase 7** as input to KNORA-E, KNORA-U, and Caruana.
3. **Zero Test Read Consumption:**  
   By operating on cached model probability matrices generated during the approved Phase 7 run, the external benchmark executes in **memory-only mode**, requiring **zero additional disk reads of raw test partitions**.

---

## 5. Statistical Evaluation Plan (Demšar Standard)

Following Demšar (2006) for multiple classifiers over multiple datasets:

### 5.1 Dataset-Level Aggregation
Individual condition Macro-F1 scores will be aggregated per dataset:
$$\bar{F}_{1, d}^{(m)} = \frac{1}{C_d} \sum_{c=1}^{C_d} \text{Macro-F1}(m, d, c)$$
Yielding $N=8$ independent dataset-level observations for each evaluated method.

### 5.2 Omnibus Friedman Rank Test
- Evaluates the null hypothesis that all candidate methods (M1, M2, M3, M4, M5, KNORA-E, KNORA-U, Caruana) perform equivalently across datasets.
- Degrees of freedom: $df = 7$. Significance threshold: $\alpha = 0.05$.

### 5.3 Post-Hoc Paired Wilcoxon Signed-Rank Tests
- Paired comparisons between RobustSelect (M5) and each competitor:
  - M5 vs KNORA-E
  - M5 vs KNORA-U
  - M5 vs Caruana Greedy Ensemble
  - M5 vs M4 (Li et al.)
- Multiplicity control: **Holm-Bonferroni step-down correction** to maintain family-wise error rate at $\alpha = 0.05$.
- Effect size & confidence intervals: **2,000-resample non-parametric bootstrap 95% confidence intervals** for mean paired differences.

---

## 6. Execution Prerequisites & Review Gate

Execution will not commence until:
1. The user formally approves this benchmarking protocol.
2. The `deslib` package is reviewed for workspace installation compatibility.
3. An explicit execution command is authorized by the user.
