# ROBUSTSELECT AMENDMENT 4: DEDICATED EXTERNAL TEST BENCHMARK PROTOCOL
**Document ID:** RS-AMEND-04  
**Ratification Timestamp:** 2026-10-31T11:55:00+05:30  
**Protocol File:** `results/external_benchmark/config/amendment_4_protocol.yaml`  
**Protocol SHA-256 Hash:** `87db2b45a2d329deacb3ad8a5244660d34e4a5c95c98c2b7f3a4bdd7aa1d12b3`  
**Status:** RATIFIED & LOCKED  

---

## 1. Executive Summary & Objective

The objective of Amendment 4 is to establish a dedicated, scientifically defensible, and leakage-free empirical benchmark evaluating **RobustSelect** against three leading ensemble-selection methods from published peer-reviewed research:
1. **KNORA-E (k-Nearest Oracle Eliminate)** (Ko et al., 2008; Cruz et al., 2018; Walmsley et al., 2022)
2. **KNORA-U (k-Nearest Oracle Union)** (Ko et al., 2008; Cruz et al., 2018; Walmsley et al., 2022)
3. **Caruana Post-Hoc Greedy Ensemble Selection** (Caruana et al., 2004)

These methods are compared alongside the authoritative Phase 7 baseline methods:
- **M1:** In-situ Best Single Model (by 3-fold CV on corrupted train)
- **M2:** Equal-Weight Uniform Ensemble
- **M3:** Continuous Softmax Validation-Weighted Ensemble ($\alpha = 0.0$)
- **M4:** Historical Model Selection ($P_{\text{global}}$ prior, inspired by Li et al., 2022)
- **M5:** RobustSelect Hybrid Adaptive Ensembling ($\alpha^* P_{\text{global}} + (1 - \alpha^*) \hat{v}$)
- **Ref Oracle:** Test Split Best Single Model Upper Bound
- **Ref Prior:** Pure Historical Prior Ensemble ($\alpha = 1.0$)

---

## 2. Experimental Consistency Parameters

To ensure 100% comparability with Phase 7 results, Amendment 4 enforces exact parameter matching:

### 2.1 Datasets Evaluated ($N=8$ Knowledge Base Datasets)
- `wine-quality` (1599 rows, 11 features)
- `mushroom` (8124 rows, 22 categorical features)
- `churn` (3333 rows, 20 features)
- `glass` (214 rows, 9 features, 6 classes)
- `sonar` (208 rows, 60 features, 2 classes)
- `optdigits` (5620 rows, 64 features, 10 classes)
- `banknote` (1372 rows, 4 features, 2 classes)
- `car-evaluation` (1728 rows, 6 categorical features)

### 2.2 Stratified Partitions & Random Seeds
- Exact 60% Train / 20% Validation / 20% Test stratified splits using the pre-computed row indices stored in `results/phase7/recovery_cache/`.
- Canonical seeds: `[42, 123, 456, 789, 1001]`.

### 2.3 Corruption Grid & Severities
- Perturbation families: `missing_mcar`, `feature_noise`, `outlier`, `label_noise`.
- Severities: clean baseline ($0.00$), $0.05, 0.10, 0.20, 0.30$.
- Categorical-only guard: `mushroom` and `car-evaluation` skip numeric feature noise and outlier injections (35 runs each, 75 runs for remaining 6 datasets $\rightarrow$ total 520 conditions).

### 2.4 Candidate Base Model Pool ($K=6$)
1. Random Forest (`RandomForestClassifier`, 100 trees)
2. XGBoost (`XGBClassifier`, 100 estimators, max depth 6)
3. Support Vector Machine (`SVC`, RBF kernel, calibrated probabilities)
4. $k$-Nearest Neighbors (`KNeighborsClassifier`, $k=5$)
5. Logistic Regression (`LogisticRegression`, max_iter=1000)
6. Decision Tree (`DecisionTreeClassifier`)

---

## 3. Algorithmic Specifications for New Baselines

### 3.1 KNORA-E (Strict Local Competence Elimination)
- **Validation DSEL:** 20% clean validation split ($X_{\text{val}}, y_{\text{val}}$).
- **Metric & Neighborhood:** Euclidean distance over standardized features (via `StandardScaler` fit on $X_{\text{train}}$); default neighborhood size $k=7$.
- **Elimination Rule:** Select only base models achieving 100% accuracy on all $k$ nearest neighbors in $X_{\text{val}}$.
- **Dynamic Relaxation:** If no model is 100% accurate, decrement neighborhood to $k-1$ down to 1.
- **Fallback Rule:** If no model is correct on the nearest neighbor ($k=1$), fall back to equal-weight voting across all $K=6$ base models.
- **Prediction:** Average predicted probability distribution of selected models.

### 3.2 KNORA-U (Soft Local Competence Union)
- **Validation DSEL:** 20% clean validation split ($X_{\text{val}}, y_{\text{val}}$).
- **Selection Rule:** Select all base models correctly classifying at least one neighbor ($>0\%$ local accuracy).
- **Vote Weighting:** Each selected model receives a weight $w_m$ equal to its number of correct predictions in the neighborhood ($w_m \in \{1, \dots, k\}$), normalized to sum to 1.0.
- **Fallback Rule:** If all models have 0 correct, fall back to equal-weight voting.
- **Prediction:** Weighted probability average across models.

### 3.3 Caruana Post-Hoc Greedy Ensemble Selection
- **Validation Evaluation:** 20% clean validation split ($X_{\text{val}}, y_{\text{val}}$).
- **Optimization Loop:** Starts with an empty ensemble bag $E = \emptyset$. For $t = 1, \dots, B$ ($B=20$ iterations with replacement), greedily add the candidate model from the 6 base models that maximizes validation Macro-F1.
- **Weight Vector:** Integer bag weights $w_m = \frac{\text{count}(m \in E)}{B}$.
- **Prediction:** Convex combination of test probability matrices using the bag weights.

---

## 4. Cryptographic & Leakage Safeguards

To ensure absolute scientific integrity:
1. **Pre-Registration Lock:** This protocol was hashed (`87db2b45a2d329deacb3ad8a5244660d34e4a5c95c98c2b7f3a4bdd7aa1d12b3`) before running any benchmark execution.
2. **Audit Logging:** Every partition load is preceded by write-ahead intent logging in `results/external_benchmark/audit/read_intent.jsonl` and committed to `results/external_benchmark/audit/read_log.jsonl`.
3. **Partition Access Cap:** Exactly 40 physical partition reads are permitted ($8 \text{ datasets} \times 5 \text{ seeds}$). Once a partition is loaded, all 13 or 15 perturbation conditions for that partition are evaluated in memory.
4. **Zero Test Label Leakage:** Test features $X_{\text{test}}$ are used solely for model prediction and $k$-NN neighbor queries. Test labels $y_{\text{test}}$ are strictly quarantined until predictions for all methods are committed to disk.
5. **Phase 7 Immobility:** All Phase 7 artifacts remain untouched.
