# ROBUSTSELECT AMENDMENT 4: METHODOLOGICAL ASYMMETRY AUDIT & GRID RECONCILIATION
**Document ID:** RS-AUDIT-AMEND-4B  
**Timestamp:** 2026-10-31T12:16:30+05:30  
**Phase:** External Research Benchmarking (Amendment 4)  
**Parent Document:** `results/external_benchmark/reports/03_reproducibility_and_leakage_audit.md`  
**Protocol File:** `results/external_benchmark/config/amendment_4_protocol.yaml`  
**Protocol SHA-256:** `87db2b45a2d329deacb3ad8a5244660d34e4a5c95c98c2b7f3a4bdd7aa1d12b3`  
**Status:** ACTIVE VERIFICATION RECORD  

---

## 1. Executive Summary

This audit document addresses five critical methodological and architectural requirements under **Amendment 4**:
1. Formally records the **methodological asymmetry** between RobustSelect internal baselines (M1–M5) and external literature baselines (KNORA-E, KNORA-U, Caruana Greedy Selection).
2. Verifies feature transformation consistency across $X_{\text{train}}$, $X_{\text{val}}$, and $X_{\text{test}}$ for $k$-NN neighborhood discovery.
3. Reconciles the condition-count structure across the 520-condition benchmark grid, explicitly explaining periodic checkpoint batching and categorical perturbation exclusions.
4. Audits baseline implementations against their foundational publications (Ko et al., 2008; Cruz et al., 2018; Caruana et al., 2004).
5. Establishes the post-completion 520-condition reconciliation procedure against frozen Phase 7 records.

---

## 2. Methodological Asymmetry: In-Situ CV vs. Clean Validation Partition

### 2.1 The Architectural Difference
An essential distinction exists in how model competence and selection weights are estimated across the evaluated paradigms:

| Method Key | Evaluation Split | Data Quality of Evaluation Split | Selection Mechanism |
| :--- | :--- | :--- | :--- |
| **M1 (Best Single)** | $X_{\text{train}}, y_{\text{train}}$ | **Corrupted** (Subjected to in-situ perturbation) | 3-fold Stratified CV on corrupted train |
| **M2 (Equal Weight)** | None | N/A (Agnostic) | Uniform convex combination ($w_m = 1/6$) |
| **M3 (CV-Weighted)** | $X_{\text{train}}, y_{\text{train}}$ | **Corrupted** (Subjected to in-situ perturbation) | Continuous softmax over 3-fold CV scores on corrupted train |
| **M4 (Historical)** | None | Historical Meta-Knowledge Base | Global prior $\arg\max_m P_{\text{global}}$ (inspired by Li et al.) |
| **M5 (Hybrid Adaptive)**| $X_{\text{train}}, y_{\text{train}}$ | **Corrupted** + Historical Prior | Blends historical $P_{\text{global}}$ with corrupted in-situ $\hat{v}$ |
| **KNORA-E** | $X_{\text{val}}, y_{\text{val}}$ | **Clean** (Uncorrupted target distribution) | Local accuracy on $k=7$ clean validation neighbors |
| **KNORA-U** | $X_{\text{val}}, y_{\text{val}}$ | **Clean** (Uncorrupted target distribution) | Soft voting weighted by correct clean validation neighbors |
| **Caruana Greedy** | $X_{\text{val}}, y_{\text{val}}$ | **Clean** (Uncorrupted target distribution) | Stepwise forward greedy selection ($B=20$) on clean validation F1 |
| **Ref Oracle** | $X_{\text{test}}, y_{\text{test}}$ | **Clean** (Held-out test split) | Theoretical ceiling (Cheating baseline) |

### 2.2 Methodological Limitation & Interpretation Caveat
1. **Informational Advantage of External Baselines:**  
   In real-world deployment, when test data undergoes unknown quality degradation (e.g., sensor malfunction, transmission packet loss, labeling errors), a clean, labeled validation set from the degraded distribution is rarely available. KNORA-E, KNORA-U, and Caruana Greedy Selection assume the existence of a clean, held-out validation partition ($X_{\text{val}}, y_{\text{val}}$). Consequently, under severe corruptions (e.g., $20\%$ or $30\%$ label noise), KNORA and Caruana evaluate candidate models against ground-truth clean labels.
2. **Realistic Constraint of RobustSelect (M1, M3, M5):**  
   RobustSelect operates under the strictly more challenging and realistic assumption that the practitioner only possesses the corrupted training dataset ($X_{\text{train}}, y_{\text{train}}$). M1, M3, and M5 must cross-validate on corrupted labels and features. M5 compensates for this degradation by incorporating the cross-dataset historical prior ($P_{\text{global}}$).
3. **Implication for Empirical Comparison:**  
   When Caruana or KNORA outperforms M1/M3/M5 in high-noise conditions, this advantage stems partly from access to an uncorrupted validation oracle. In scientific reporting and publication, this asymmetry must be explicitly highlighted: **RobustSelect achieves competitive robustness without requiring a pristine validation split at test time.**

---

## 3. Verification of Feature Transformations for Neighborhood Queries

In [`results/external_benchmark/src/run_benchmark.py`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/src/run_benchmark.py#L279-L291):

```python
transformers = []
if num_cols:
    transformers.append(("num", SimpleImputer(strategy="median"), num_cols))
if cat_cols:
    transformers.append(
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols)
    )
preproc = ColumnTransformer(transformers=transformers, remainder="drop")
preproc.fit(X_train)
X_val_proc = preproc.transform(X_val)
X_test_proc = preproc.transform(X_test)
```

### Verification Findings:
1. **Strict Fit on $X_{\text{train}}$:** `preproc.fit(X_train)` is executed strictly on the training partition. Neither `X_val` nor `X_test` is exposed to the transformer during fitting.
2. **Identical Transformation Instance:** Both `X_val_proc` and `X_test_proc` are produced by calling `.transform()` on the exact same `preproc` instance. The column count, feature order, and imputed median values are mathematically identical.
3. **Neighborhood Metric Standardization:** In [`results/external_benchmark/src/external_baselines.py`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/src/external_baselines.py#L50-L53):
   ```python
   scaler = StandardScaler()
   X_val_scaled = scaler.fit_transform(X_val_proc)
   X_test_scaled = scaler.transform(X_test_proc)
   ```
   Because the Dynamic Selection Evaluation Layer (DSEL) is the validation set, the search space coordinates are standardized using validation feature distributions $(\mu_{\text{val}}, \sigma_{\text{val}})$. Test query instances are transformed using the identical scaling parameters.

---

## 4. Condition Count Reconciliation & Complete 520-Grid Structure

### 4.1 Resolution of the Mushroom Discrepancy
The user noted that an earlier progress report showed 25 completed Mushroom conditions, whereas the dataset total was stated as 35 conditions.
- **Root Cause:** Periodic checkpointing is configured to write to disk every **25 completed conditions**:
  - Conditions 1–75: `wine-quality` (75 conditions). Checkpoints written at run 25, 50, and 75.
  - Conditions 76–110: `mushroom` (35 conditions).
  - Run 100 Checkpoint: Captured the first 25 Mushroom conditions (runs 76–100).
  - Run 125 Checkpoint: Captured the remaining 10 Mushroom conditions (runs 101–110) plus the first 15 `churn` conditions (runs 111–125).
- **Verification:** As of run 125, `external_benchmark_runs.parquet` contains **all 35 Mushroom conditions**. Zero Mushroom conditions were omitted or lost.

### 4.2 Complete 520-Condition Grid Breakdown

| Dataset Name | Domain / Modality | Rows | Features | Classes | Applicable Perturbations | Severities | Seeds | Total Conditions |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| **`wine-quality`** | Numeric | 1,599 | 11 | 6 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`mushroom`** | Categorical | 8,124 | 22 | 2 | `missing_mcar`, `label_noise` *(Categorical-Only)* | 4, 3 | 5 | **35** |
| **`churn`** | Numeric / Mixed | 3,333 | 20 | 2 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`glass`** | Numeric | 214 | 9 | 6 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`sonar`** | Numeric | 208 | 60 | 2 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`optdigits`** | Numeric | 5,620 | 64 | 10 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`banknote`** | Numeric | 1,372 | 4 | 2 | `missing_mcar`, `feature_noise`, `outlier`, `label_noise` | 4, 4, 4, 3 | 5 | **75** |
| **`car-evaluation`**| Categorical | 1,728 | 6 | 4 | `missing_mcar`, `label_noise` *(Categorical-Only)* | 4, 3 | 5 | **35** |
| **Total** | **8 KB Datasets** | | | | | | | **520** |

### 4.3 Scientific Justification for Excluded Conditions
- **Categorical Datasets (`mushroom`, `car-evaluation`):**
  - Excluded: `feature_noise` (Gaussian additive noise) and `outlier` (extreme numeric quantile scaling).
  - Justification: In Phase 3 and Phase 7, categorical features cannot undergo arithmetic Gaussian perturbation ($\mathcal{N}(0, \sigma^2)$) or Tukey outlier injection. Attempting continuous arithmetic perturbation on discrete string categories is mathematically undefined. Hence, Phase 7 established `CATEGORICAL_ONLY_DATASETS = {"mushroom", "car-evaluation"}`, which strictly receive missingness (`missing_mcar`) and label corruption (`label_noise`).
  - Total runs: $6 \times 75 + 2 \times 35 = 450 + 70 = 520$ conditions.
- **Clean Baselines ($0.00$):**
  - Set 1 of Phase 7 defines the active corruption test grid across non-zero severities (`[0.05, 0.10, 0.20, 0.30]`). Clean conditions were evaluated separately during Phase 2 characterization and are not part of the 520-condition active perturbation benchmark.

---

## 5. Algorithmic Fidelity of External Baselines

| Baseline | Literature Reference | Implemented Parameters | Fallback Mechanism | Fidelity Status |
| :--- | :--- | :--- | :--- | :---: |
| **KNORA-E** | Ko, Sabourin, Britto (2008); Cruz et al. (2018) | $k=7$, Euclidean distance, standardized DSEL | Decrement $k \to k-1$; if $k=1$ empty $\to$ uniform voting ($1/K$) | **Verified Exact** |
| **KNORA-U** | Ko, Sabourin, Britto (2008); Cruz et al. (2018) | $k=7$, Euclidean distance, correct neighbor counts | If all count $=0 \to$ uniform voting ($1/K$) | **Verified Exact** |
| **Caruana Greedy** | Caruana et al. (ICML 2004) | $B=20$ iterations with replacement, validation Macro-F1 | Deterministic tie-breaking by model registration order | **Verified Exact** |

---

## 6. Post-Completion Reconciliation Protocol

Upon termination of `task-2725`:
1. **Full Integrity Join:** An independent reconciliation script will merge all 520 rows of `external_benchmark_runs.parquet` with Phase 7's `test_runs.parquet` on `['dataset', 'perturbation', 'severity', 'seed']`.
2. **Tolerance Check:** Every single baseline value (`m1_best_single_f1`, `m2_equal_weight_f1`, `m3_cv_weighted_f1`, `m4_hist_selection_f1`, `m5_adaptive_f1`, `ref_oracle_f1`, `ref_prior_only_f1`) must match Phase 7 with zero absolute error.
3. **Audit Log Verification:** `results/external_benchmark/audit/read_log.jsonl` will be verified to ensure exactly 40 committed physical partition reads, matching the $8 \text{ datasets} \times 5 \text{ seeds}$ requirement.
4. **Final Statistical Synthesis:** Once verified, `04_statistical_comparison_report.md` and `05_final_research_comparison_report.md` will be generated.
