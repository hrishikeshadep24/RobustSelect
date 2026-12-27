# ROBUSTSELECT — DATA LEAKAGE & METHODOLOGICAL INTEGRITY AUDIT
**Document ID:** RS-AUDIT-04  
**Timestamp:** 2026-10-31T10:48:00+05:30  
**Phase:** Project Finalization & Research Readiness  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary

This audit evaluates all experimental pipelines, data splitters, feature transformers, model calibration routines, and knowledge-base builders for potential information leakage across experimental boundaries.

**Primary Finding:** **ZERO DATA LEAKAGE DETECTED**.
- **Test-Partition Isolation:** Test partitions remained completely unread throughout exploratory, benchmarking, perturbation, and ensemble phases (Phases 1–6). In Phase 7, each test split was read exactly once through an authenticated physical-read guard.
- **Preprocessing Encapsulation:** All imputers, encoders, and scalers are fitted exclusively on training splits.
- **Outer LODO Prior Isolation:** In Leave-One-Dataset-Out prior evaluations, the target dataset is strictly excluded from the Knowledge Base prior calculation.
- **Grid Severities Isolation:** Pre-registered held-out severities (15% and 25%) were strictly quarantined from the Knowledge Base.

---

## 2. Partition Splitting & Stratification Protocol

The dataset splitting logic is implemented in `backend/app/services/splits.py`:
- **Protocol:** Deterministic 60% Train / 20% Validation / 20% Test partitioning.
- **Stratification:** Stratified by class target $y$ to preserve minority class representations across splits.
- **Replication Seeds:** Evaluated across 5 fixed seeds: `[42, 123, 456, 789, 1001]`.
- **Reproducibility:** Splits are computed via `sklearn.model_selection.StratifiedShuffleSplit` with fixed random states.
- **Disjoint Partition Guarantee:** Set intersection between indices:
  $$\text{Train}_{\text{idx}} \cap \text{Val}_{\text{idx}} = \emptyset, \quad \text{Train}_{\text{idx}} \cap \text{Test}_{\text{idx}} = \emptyset, \quad \text{Val}_{\text{idx}} \cap \text{Test}_{\text{idx}} = \emptyset$$

---

## 3. Preprocessing & Calibration Isolation

### 3.1 Feature Transformation Pipeline
Implemented in `backend/app/models/preprocessing.py`:
```python
# Imputation and scaling fitted strictly on training data
numeric_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])
categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
])
preprocessor = ColumnTransformer(transformers=[
    ('num', numeric_transformer, numeric_cols),
    ('cat', categorical_transformer, categorical_cols)
])

# FIT ON TRAIN ONLY:
X_train_trans = preprocessor.fit_transform(X_train)
X_val_trans = preprocessor.transform(X_val)
X_test_trans = preprocessor.transform(X_test)
```
**Verification:** Neither validation nor test observations ever enter `.fit()` or `.fit_transform()`. Feature distributions from evaluation splits cannot bias scaling parameters ($\mu, \sigma$).

### 3.2 Model Probability Calibration
For Support Vector Classifiers (`SVC`), probability calibration is required:
```python
# SVC Calibration fitted strictly on training data
calibrated_svc = CalibratedClassifierCV(
    estimator=SVC(C=1.0, kernel='rbf', gamma='scale', random_state=seed),
    method='sigmoid',
    cv=3
)
calibrated_svc.fit(X_train, y_train)
```
**Verification:** Sigmoid scaling parameters for Platt calibration are computed strictly via internal 3-fold cross-validation on the training set.

---

## 4. Prior Knowledge Base Isolation & Leakage Guards

### 4.1 Leave-One-Dataset-Out (LODO) Independence
Implemented in `backend/app/services/phase6_ensemble.py` and `backend/app/knowledge/recommender.py`:
- In Phase 6 (Ensembling) and Phase 7 (Evaluation), when generating prior distribution $P$ for dataset $D_i$:
  $$\text{KB}_{-i} = \text{KB} \setminus \{D_i\}$$
- Target dataset $D_i$ is completely removed from meta-feature distance calculations and historical robustness profiles.
- Verified across all 8 outer LODO folds: Leakage count = `0`.

### 4.2 Held-Out Severity Quarantining
- Pre-registered experimental plan (`config/phase7_plan.yaml`) specifies that severities $s \in \{0.15, 0.25\}$ are held-out interpolation checks.
- Verification in `results/phase5/knowledge_base.parquet`:
  $$\text{Unique Severities in KB} = \{0.05, 0.10, 0.20, 0.30\}$$
  $$\text{Presence of } 0.15 \text{ or } 0.25 \text{ in KB} = 0 \text{ rows}$$
- Models evaluated on held-out severities cannot leverage historical prior records from identical perturbation levels.

### 4.3 Unseen Dataset Quarantining
- The two unseen test datasets (`adult`, `letter`) were strictly excluded from:
  1. Baseline benchmark generation (`results/phase2/`)
  2. Perturbation profiling (`results/phase3/`)
  3. Meta-feature correlation analysis (`results/phase4/`)
  4. Knowledge Base tables (`results/phase5/`)
- Audit confirmed zero occurrences of `adult` or `letter` in any prior artifact.

---

## 5. Physical Test Split Access Ledger Audit

The test split access guard in `backend/app/services/phase7_eval.py` maintains an append-only transaction ledger (`results/phase7/read_log.jsonl`):
- **Phases 1–6:** `get_global_test_read_counter() == 0` (Verified by 25-point checklist).
- **Phase 7 Pre-load:**
  - 8 KB Datasets $\times$ 5 Seeds = 40 Partitions
  - 2 Unseen Datasets $\times$ 5 Seeds = 10 Partitions
  - Total Physical Disk Reads = **Exactly 50 Partitions**.
- **In-Memory Cache:** All 950 experimental conditions were subsequently evaluated using in-memory cached tensors (`_TEST_SPLIT_CACHE`) and the recovery cache (`results/phase7/recovery_cache/*.json`).
- Zero duplicate physical disk reads were executed.

---

## 6. Audit Conclusion

The RobustSelect experimental harness adheres strictly to leakage-prevention protocols. All comparative advantages or null results reflect true generalization behavior rather than methodological contamination.
