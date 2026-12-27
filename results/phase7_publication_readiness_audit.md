# PHASE 7 — FINAL PUBLICATION READINESS AUDIT REPORT
**Document Version:** 1.0.0  
**Audit Date:** October 30, 2026  
**Audited Target:** Full Phase 7 Evaluation Protocol (950 Planned Experimental Conditions)  
**Repository Path:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Execution Nature:** Strict Read-Only Audit (Zero Test Partition Disk Reads; Zero Code Modifications)  
**Auditor Role:** Senior Software Engineer, AI/ML Researcher, Research Paper Reviewer  

---

## 1. Executive Summary

This audit evaluates the publication readiness of the full 950-condition Phase 7 evaluation for the **RobustSelect** framework (presented in the research paper *\"Learn2Prompt: A Hybrid Explainable Framework for Prompt Quality Evaluation and Optimization\"* / *RobustSelect Adaptive Model Selection Under Data Degradation*).

Following the successful completion, byte-level verification, and archival of the 56-condition validation-only pilot (`archive/phase7_pilot_20261030_123734/`), this pre-execution audit assesses the frozen research protocol (`config/phase7_plan.yaml`), Amendment 2 (`config/phase7_plan_amendment_2.yaml`), test-partition access guards, full execution paths (`backend/app/services/phase7_eval.py`, `main.py`), and statistical methodology.

### Headline Audit Findings:
1. **Pilot & Archive Integrity [PASS]:** All 56 completed pilot condition records, manifest checksums, historical failure logs, and the 3 quarantined full-run directories are intact and verified byte-for-byte. Exactly zero test partition reads were consumed during the pilot.
2. **Experimental Grid Alignment [PASS / WARNING]:** The mathematical condition grid comprises exactly **950 conditions** across 8 Knowledge Base datasets and 2 Unseen datasets across 5 seeds. However, two discrepancies exist: (a) `config/phase7_plan.yaml` contains an inherited typo `conditions_count: 624` for Set 1 (which actually totals 520; 624 was the row count of the Phase 5 Knowledge Base); (b) the severities implemented in `phase7_eval.py` (`[0.05, 0.10, 0.20, 0.30]`) mirror canonical master config `config/experiment.yaml` but diverge from the values listed in `phase7_plan.yaml` (`[0.05, 0.10, 0.20, 0.40/0.50]`).
3. **Seed 101112 Cache Key Mismatch [BLOCKER]:** In `backend/app/services/phase7_eval.py`, the pre-load loop caches test splits under key `(dataset, 101112)`, whereas `evaluate_condition_on_test` remaps seed 101112 to 1001 before calling `load_guarded_test_split(dataset, 1001)`. This mismatch causes an immediate cache miss on the first condition with seed 101112, incrementing `_GLOBAL_TEST_READ_COUNTER` past 50 and raising a fatal runtime access violation.
4. **`main.py` Gate vs Checkpoint Recovery Deadlock [BLOCKER]:** In `main.py`, line 72460 unconditionally aborts if `results/phase7/read_log.jsonl` already exists. If a 950-condition run is interrupted midway (e.g. at condition 500 after 6 hours), restarting the process to resume from checkpoint (pre-registered rule AMEND-02) is hard-blocked by `main.py`.
5. **Statistical Power Limitation [WARNING]:** With $N = 8$ Knowledge Base datasets and Holm-Bonferroni correction across 4 paired tests, Method 5 must win on all 8 datasets to achieve adjusted $p < 0.05$. If M5 loses on even 1 dataset, Holm-adjusted $p > 0.05$. This power limitation must be explicitly disclosed in the research paper.
6. **Overall Gate Status:** **READY AFTER SPECIFIED FIXES**.

---

## 2. Frozen Protocol Verification

The integrity of the pre-registered frozen evaluation plan and its formal amendments was verified against stored reference SHA-256 hashes:

| Document / Artifact | Canonical Path | Stored Reference Hash | Computed SHA-256 Hash | Integrity Status |
| :--- | :--- | :--- | :--- | :---: |
| **Frozen Phase 7 Plan** | `config/phase7_plan.yaml` | `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700` | `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700` | **PASS (EXACT)** |
| **Plan Amendment 1** | `config/phase7_plan_amendment_1.yaml` | `378d38853a4ef4f55a16d860d4b9f3458bfa780d6f2fa0ee4c7be4ec6fe8df84` | `378d38853a4ef4f55a16d860d4b9f3458bfa780d6f2fa0ee4c7be4ec6fe8df84` | **PASS (EXACT)** |
| **Plan Amendment 2** | `config/phase7_plan_amendment_2.yaml` | `21ad07c76615534b0200c2c94d681a51851649bdf5d0bd1a2572b982f88b5506` | `21ad07c76615534b0200c2c94d681a51851649bdf5d0bd1a2572b982f88b5506` | **PASS (EXACT)** |
| **Pilot Runs Parquet** | `results/phase7_pilot/pilot_runs.parquet` | Manifest `b46a99e0afdf...` | `b46a99e0afdf60ab87d2831a23a6e25f15c78e4ae8aaab6854f42e5680cb9e74` | **PASS (EXACT)** |
| **Pilot Results JSON** | `results/phase7_pilot/pilot_results.json` | Manifest `a3a267ff4027...` | `a3a267ff4027a021ce3b681eb4552cd472098196fe979b548818474c4f8f800b` | **PASS (EXACT)** |
| **Pilot Report MD** | `results/phase7_pilot/pilot_report.md` | Manifest `0477144f974a...` | `0477144f974a69d487d5c9bf69a09feaf499712ac8ffb207025a90719ed28b84` | **PASS (EXACT)** |
| **Task 2015 Forensic Log** | `results/phase7_pilot/failed_task_2015.log` | Manifest `e6fbdcbe8744...` | `e6fbdcbe8744b9343d7fea07150fbc20f5d9ac4b9248554f458665a22f7d3914` | **PASS (EXACT)** |
| **Task 345 Forensic Log** | `results/phase7_pilot/failed_task_345.log` | Manifest `dc6f13120b1d...` | `dc6f13120b1d8447d818d8027ae3f5e4d549f4a156a8f41aad5999922a8c20ec` | **PASS (EXACT)** |
| **Archived Backup** | `archive/phase7_pilot_20261030_123734/` | `manifest.json` | All 5 files match byte-for-byte | **PASS (EXACT)** |
| **Quarantine Run 1** | `results/phase7/quarantine/` | Documented in `phase7_deviations.md` | Preserved untouched (1 file) | **PASS** |
| **Quarantine Run 2** | `results/phase7/quarantine_run2/` | Parquet hash `8062b71e946a...` | Preserved untouched (2 files) | **PASS** |
| **Quarantine Run 3** | `results/phase7/quarantine_run3/` | Forensic record | Preserved untouched (2 files) | **PASS** |

### Verified Protocol Principles:
- **Zero In-Sample Contamination:** Outer Leave-One-Dataset-Out (LODO) fold-specific knowledge bases for Knowledge Base datasets.
- **Unseen Dataset Parameter Freezing:** Unseen datasets (`adult`, `letter`) evaluated with frozen parameters derived strictly from Phase 6 validation optimization ($\alpha^* = 0.25$, validation Macro-F1 = 0.8121; $P_{global}$ weights frozen).
- **Held-Out Severity Isolation:** Severities 0.15 and 0.25 are strictly absent from the Phase 5 Knowledge Base (asserted at launch).
- **One-Shot Test Access:** Exactly 50 partition reads authorized.

---

## 3. Complete 950-Condition Experimental Grid

The Phase 7 experiment is structured into three distinct evaluation sets comprising exactly **950 unique experimental conditions**:

```
========================================================================================================
                                     PHASE 7 EXPERIMENTAL GRID (950 CONDITIONS)
========================================================================================================
Set 1: Knowledge Base Main Grid (Untouched Test Split, Standard Severities)      : 520 conditions (54.7%)
Set 2: Knowledge Base Held-Out Severities (Untouched Test Split, 15% & 25%)      : 280 conditions (29.5%)
Set 3: Completely Unseen Datasets (Untouched Test Split, adult & letter)         : 150 conditions (15.8%)
--------------------------------------------------------------------------------------------------------
TOTAL EVALUATION CONDITIONS                                                      : 950 conditions (100%)
========================================================================================================
```

### Detailed Breakdown by Dataset and Evaluation Set:

| Dataset | Modality | Set 1: Main Grid Conditions | Set 2: Held-Out Sev Conditions | Set 3: Unseen Conditions | Total Conditions | Evaluated Seeds |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **wine-quality** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **churn** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **glass** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **sonar** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **optdigits** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **banknote** | Numeric (KB) | 15 perts × 5 seeds = **75** | 8 perts × 5 seeds = **40** | — | **115** | 42, 123, 456, 789, 1001/101112 |
| **mushroom** | Categorical (KB) | 7 perts × 5 seeds = **35** | 4 perts × 5 seeds = **20** | — | **55** | 42, 123, 456, 789, 1001/101112 |
| **car-evaluation** | Categorical (KB) | 7 perts × 5 seeds = **35** | 4 perts × 5 seeds = **20** | — | **55** | 42, 123, 456, 789, 1001/101112 |
| **letter** | Numeric (Unseen) | — | — | 15 perts × 5 seeds = **75** | **75** | 42, 123, 456, 789, 1001/101112 |
| **adult** | Mixed (Unseen) | — | — | 15 perts × 5 seeds = **75** | **75** | 42, 123, 456, 789, 1001/101112 |
| **TOTAL** | — | **520** | **280** | **150** | **950** | — |

### Grid Perturbation & Severity Schedule:
- **Numerical Datasets (15 main conditions):**
  - `missing_mcar`: 4 severities (`0.05, 0.10, 0.20, 0.30`)
  - `feature_noise`: 4 severities (`0.05, 0.10, 0.20, 0.30`)
  - `outlier`: 4 severities (`0.05, 0.10, 0.20, 0.30`)
  - `label_noise`: 3 severities (`0.05, 0.10, 0.20`)
- **Categorical Datasets (7 main conditions):**
  - `missing_mcar`: 4 severities (`0.05, 0.10, 0.20, 0.30`)
  - `label_noise`: 3 severities (`0.05, 0.10, 0.20`)
  - *(Feature noise and outlier injections are mathematically inadmissible on pure categorical features).*
- **Held-Out Severities (Set 2):**
  - Severities: `0.15` and `0.25` across applicable perturbations (8 for numerical, 4 for categorical).

---

## 4. Test-Partition Read Authorization Audit

The research protocol pre-registers an irreversible budget of exactly **50 physical test-partition reads**:
$$\text{Authorized Reads} = (8\text{ KB Datasets} \times 5\text{ Seeds}) + (2\text{ Unseen Datasets} \times 5\text{ Seeds}) = 40 + 10 = 50\text{ Reads}$$

### Audit of Authorization & Guard Mechanisms:
1. **Physical Read Counter (`_GLOBAL_TEST_READ_COUNTER`):**
   - Implemented in `backend/app/services/phase7_eval.py` via `load_guarded_test_split()`.
   - Increments strictly when a JSON partition file is read from disk.
   - Enforces `if _GLOBAL_TEST_READ_COUNTER > 50: raise RuntimeError(...)`.
   - **Current Global Counter Status:** Exactly **0** (all 50 reads remain unspent).
2. **Persistent Audit Log (`results/phase7/read_log.jsonl`):**
   - Implemented pursuant to Rule AMEND-01.
   - Every physical read appends `{"dataset": d, "seed": s, "timestamp": t, "timestamp_iso": iso, "pid": pid, "read_counter": c}` to disk.
   - Survives process termination and abnormal process exits.
3. **In-Memory Partition Caching (`_TEST_SPLIT_CACHE`):**
   - Stores partitions in a Python dictionary so that each partition is loaded from disk once and reused across all perturbation conditions for that dataset and seed.
4. **Pre-Loading Loop:**
   - Lines 416–428 of `phase7_eval.py` synchronously call `load_guarded_test_split(d, s)` for all 10 datasets and 5 seeds before launching condition evaluation.
   - Asserts `get_global_test_read_counter() == 50`.

### CRITICAL GUARD FLAW (BLOCKER 1):
```python
# In pre-load loop (phase7_eval.py:417):
for d in kb_datasets + unseen_datasets:
    for s in run_seeds: # run_seeds = [42, 123, 456, 789, 101112]
        load_guarded_test_split(d, s) # caches under (d, 101112)

# Inside evaluate_condition_on_test (phase7_eval.py:176, 189):
actual_seed = 1001 if seed == 101112 else seed
split = load_guarded_test_split(dataset_name, actual_seed) # requests (d, 1001)!
```
- **Consequence:** `_TEST_SPLIT_CACHE` has key `(d, 101112)`, but condition execution requests `(d, 1001)`.
- When the condition evaluation reaches seed 101112, it misses the cache, attempts a 51st physical disk read, and immediately crashes with:
  `RuntimeError: TEST SPLIT ACCESS VIOLATION: Exceeded maximum 50 test partition reads (counter=51)!`
- **Audit Classification:** **BLOCKER**. Must normalize the cache key in `load_guarded_test_split` prior to execution.

---

## 5. Full Execution-Path Audit

A line-by-line inspection of the execution path in `main.py` and `backend/app/services/phase7_eval.py` revealed:

### Execution Pipeline Components:
1. **Dataset Loading & Preprocessing [PASS]:**
   - `detect_features()` correctly handles numerical vs categorical columns across all 10 datasets.
   - `build_model_pipeline()` correctly configures standard scaling for scale-sensitive models (`Logistic Regression`, `KNN`, `SVM (RBF)`) and bypasses scaling for tree ensembles.
   - `CalibratedClassifierCV` is correctly applied to SVM (RBF) for probabilistic soft voting.
2. **Perturbation Engine [PASS]:**
   - `apply_perturbation()` uses `df.copy()`, guaranteeing raw datasets in memory are never mutated.
   - Deterministic seeds derived via `derive_perturbation_seed()` guarantee reproducible perturbations across runs.
3. **Probability Conversion & Ensemble Weights [PASS]:**
   - `convert_v_to_distribution()` called with `(v_list, tau=TAU)` matches the function signature.
   - `compute_ensemble_weights()` correctly combines priors with validation CV vectors.
4. **Checkpointing & Deduplication [PASS]:**
   - Checkpointed every 20 conditions to `results/phase7/test_runs.parquet`.
   - Enforces `drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])`.
5. **Statistical Calculations [PASS]:**
   - Real Holm-Bonferroni step-down correction implemented in `holm_bonferroni()`.
   - Paired Wilcoxon test with Pratt zero-handling and BCa bootstrap CIs across datasets.
   - Omnibus Friedman test blocking on datasets.

### EXECUTION CRASH RECOVERY DEADLOCK (BLOCKER 2):
```python
# In main.py (line 72460):
read_log = ROOT_DIR / "results" / "phase7" / "read_log.jsonl"
if read_log.exists():
    print(f"ERROR: Refusing run! results/phase7/read_log.jsonl already exists ({read_log.stat().st_size} bytes).")
    print("Quarantine prior log before starting a fresh run.")
    sys.exit(1)
```
- **Consequence:** If the process is interrupted after evaluating e.g. 500 conditions, `read_log.jsonl` contains the 50 partition read records.
- Although `phase7_eval.py` contains logic to resume from `test_runs.parquet` (Rule AMEND-02), executing `python main.py --phase 7 --i-understand-this-reads-test` will be immediately rejected by `main.py`.
- If an operator manually deletes or quarantines `read_log.jsonl`, the resumed process will re-read the 50 splits from disk, violating exact-once test reading.
- **Audit Classification:** **BLOCKER**. `main.py` must support an authorized `--resume` flag that validates an existing `read_log.jsonl` and checkpoint without repeating physical disk reads.

---

## 6. Dataset-Specific Risk Assessment

| Dataset | Sample Size / Features / Classes | Modality | Known Specific Risks | Mitigation / Audit Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **wine-quality** | 1,599 rows / 11 num / 6 classes | Numeric | Imbalanced classes (class 3 and 8 have few instances). | Stratified split preserves classes; `zero_division=0` in macro-F1. **[PASS]** |
| **churn** | 3,333 rows / 16 num, 3 cat / 2 classes | Numeric/Mixed | Categorical column encoding during perturbation. | Cat features isolated from noise/outlier perturbations. **[PASS]** |
| **car-evaluation** | 1,728 rows / 6 cat / 4 classes | Categorical | Purely categorical; zero numeric features. | Perturbations restricted to MCAR and label noise. **[PASS]** |
| **mushroom** | 8,124 rows / 22 cat / 2 classes | Categorical | Purely categorical; contains missing values in raw form. | Preprocessing pipeline imputes categorical features; noise/outlier bypassed. **[PASS]** |
| **glass** | 214 rows / 9 num / 6 classes | Numeric | Very small sample size ($N = 214$); high variance across folds. | 3-fold Stratified CV handles small folds cleanly. **[PASS]** |
| **sonar** | 208 rows / 60 num / 2 classes | Numeric | High-dimensional ($D = 60$); low sample size. | Standard scaling prevents distance collapse; $\alpha^* = 0.0$ pre-frozen. **[PASS]** |
| **banknote** | 1,372 rows / 4 num / 2 classes | Numeric | Very high baseline accuracy (>98%); near ceiling. | Log loss and macro-F1 remain valid; no division by zero. **[PASS]** |
| **optdigits** | 5,620 rows / 64 num / 10 classes | Numeric | 64 features, 10 classes; high CPU cost per fold. | Parallel threads or sequential workers must manage memory. **[PASS]** |
| **letter** | 20,000 rows / 16 num / 26 classes | Numeric (Unseen) | 26 classes; slow model fitting (~2.5 min/condition); large probability matrices. | Verified in Pilot condition 41-48 without memory leakage. **[PASS]** |
| **adult** | 48,842 rows / 6 num, 8 cat / 2 classes | Mixed (Unseen) | Largest dataset; Calibrated SVM on 32k rows takes ~6-8 min/condition. | Verified in Pilot condition 49-56; requires adequate CPU time budget. **[PASS]** |

---

## 7. Statistical Methodology Review

### 1. Primary Research Question & Decision Rule
- **Primary Hypothesis:** Does Method 5 (Adaptive Hybrid Ensemble) beat BOTH Method 2 (Equal-Weight) and Method 3 (CV-Weighted) on untouched test data?
- **Decision Rule:**
  $$\text{Superiority Declared} \iff (p_{\text{adj}}(\text{M5 vs M2}) < 0.05 \land \Delta > 0) \land (p_{\text{adj}}(\text{M5 vs M3}) < 0.05 \land \Delta > 0)$$
- **Holm-Bonferroni Correction:** Applied across the 4 paired comparisons:
  1. M5 vs M2 (Equal-Weight)
  2. M5 vs M3 (CV-Weighted)
  3. M5 vs M1 (Best Single Model)
  4. M5 vs M4 (Historical Selection Only)

### 2. Methodological Strengths:
- **Zero In-Sample Leakage:** Outer LODO guarantees that when evaluating dataset $D$, the historical knowledge base was trained exclusively on the other 7 KB datasets.
- **Appropriate Unit of Analysis:** Averaging conditions within dataset before conducting paired tests avoids pseudoreplication and maintains genuine independent degrees of freedom ($N = 8$).
- **Non-Parametric Rigor:** Wilcoxon signed-rank test with Pratt zero-handling makes no normality assumptions.
- **Bootstrap Confidence Intervals:** 2,000 resamples over datasets provide distribution-free confidence intervals on paired differences.

### 3. Critical Methodological Limitations (Must Disclose in Publication):
1. **Low Statistical Power ($N = 8$ KB Datasets):**
   - The minimum two-tailed Wilcoxon $p$-value for $N = 8$ is $p = 2 \times 2^{-8} = 0.0078125$.
   - After Holm-Bonferroni correction ($4 \times p$), the minimum adjusted $p$-value is $0.03125$.
   - If Method 5 loses or ties on even ONE dataset (7 wins, 1 loss: raw $p = 0.0156$), Holm-adjusted $p = 0.0625 > 0.05$, failing significance.
   - *Publication Disclosure:* The paper must state that the statistical test has high stringency and low power against subtle effect sizes, requiring near-unanimous dataset superiority to achieve statistical significance.
2. **Unseen Datasets ($N = 2$):**
   - With only 2 datasets (`adult`, `letter`), inferential $p$-values are mathematically undefined. Results must remain strictly descriptive.
3. **Sub-Group Exploratory Nature:**
   - Perturbation-level and severity-level breakdowns are exploratory. Inferential error control applies only to the primary dataset-level comparisons.

---

## 8. Runtime and Resource Estimation

### Measured Baseline Benchmarks (from Pilot Task 743 and Task 345):
- **56 Pilot Conditions Runtime:** 5,286.61 seconds (~88.1 minutes).
- **Small Numeric Datasets (`wine-quality`, `churn`, `car-eval`):** ~10 to 15 seconds per condition.
- **`letter` (20,000 rows, 26 classes):** ~150 seconds per condition.
- **`adult` (48,842 rows, Calibrated SVM):** ~400 seconds per condition.
- **Memory Footprint:** 231 MB (Python Working Set).
- **Disk Storage:** `pilot_runs.parquet` = 13.8 KB (56 rows).

### Full 950-Condition Projections:

| Component | Condition Count | Est. Seconds / Condition | Total CPU Seconds | Total Wall-Clock Hours (Sequential) | Total Wall-Clock Hours (4 Threads) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Small KB Datasets (6 datasets)** | 600 | 12 s | 7,200 s | 2.0 hrs | 0.6 hrs |
| **Medium KB Dataset (`optdigits`)** | 100 | 75 s | 7,500 s | 2.1 hrs | 0.7 hrs |
| **Categorical KB Datasets (2 datasets)** | 100 | 15 s | 1,500 s | 0.4 hrs | 0.1 hrs |
| **Unseen Dataset: `letter`** | 75 | 150 s | 11,250 s | 3.1 hrs | 1.0 hrs |
| **Unseen Dataset: `adult`** | 75 | 400 s | 30,000 s | 8.3 hrs | 2.6 hrs |
| **TOTALS** | **950** | **~60 s (mean)** | **57,450 s** | **~15.9 CPU Hours** | **~5.0 to 5.5 Hours** |

### Resource Requirements:
- **RAM:** Minimum 2.0 GB free (Peak memory with 4 threads on `adult` is ~1.2 GB).
- **Disk Space:** Less than 50 MB required (Parquet file ~150 KB; JSON/MD reports ~25 KB; logs ~20 MB).
- **Processor:** 4+ physical CPU cores strongly recommended to achieve ~5 hour execution time.

---

## 9. Pilot-to-Full-Experiment Consistency Review

| Audit Parameter | 56-Condition Pilot | Full 950-Condition Experiment | Consistency Status |
| :--- | :--- | :--- | :---: |
| **Evaluation Mode** | Validation partitions only (`val_indices`) | Untouched held-out test split (`test_indices`) | **Consistent by Design** |
| **Test Disk Reads** | Exactly 0 reads consumed | Exactly 50 reads authorized | **Consistent by Design** |
| **Model Set** | 6 models (LR, KNN, DT, RF, SVM, XGB) | 6 models (identical hyperparameters & pipelines) | **PASS** |
| **Methods Evaluated** | M1, M2, M3, M4, M5, Ref Oracle, Ref Prior | M1, M2, M3, M4, M5, Ref Oracle, Ref Prior | **PASS** |
| **Tau Parameter** | $\tau = 0.25$ | $\tau = 0.25$ | **PASS** |
| **Unseen Alpha** | $\alpha^* = 0.25$ | $\alpha^* = 0.25$ | **PASS** |
| **Unseen $P_{global}$** | Reconciled Phase 6 vector | Reconciled Phase 6 vector | **PASS** |
| **Metric Aggregation** | Mean over conditions, then unweighted mean | Mean over conditions, then unweighted mean | **PASS** |
| **Report Schemas** | JSON, Parquet, and Markdown | JSON, Parquet, and Markdown | **PASS** |

---

## 10. Identified Bugs and Required Fixes

The audit identified two critical BLOCKERS and two WARNINGS that must be addressed before launching the full 950-condition experiment:

### 1. [BLOCKER] Cache Key Mismatch for Seed 101112 / 1001
- **File:** `backend/app/services/phase7_eval.py` (lines 95, 123, 176, 189)
- **Problem:** `load_guarded_test_split(d, seed)` uses `(d, seed)` as cache key. Pre-load loop passes `101112`. Inside `evaluate_condition_on_test`, it remaps `101112` to `1001` before calling `load_guarded_test_split(dataset, 1001)`. This results in a cache miss, attempts a 51st read, and crashes with a test read access violation.
- **Required Fix:** In `load_guarded_test_split`, normalize the cache key to the canonical split key (e.g. `key = (dataset_name, 1001 if seed == 101112 else seed)`), and populate both `(dataset_name, seed)` and `(dataset_name, actual_seed)` in `_TEST_SPLIT_CACHE`.

### 2. [BLOCKER] `main.py` Refuses Checkpoint Resumption if `read_log.jsonl` Exists
- **File:** `main.py` (line 72460)
- **Problem:** `main.py` unconditionally aborts if `results/phase7/read_log.jsonl` exists. If a multi-hour 950-condition run is interrupted, resuming from checkpoint is impossible without triggering an abort.
- **Required Fix:** Update `main.py` Phase 7 gate to allow an explicit `--resume` flag that verifies the integrity of existing `read_log.jsonl` (exactly 50 logged reads) and `test_runs.parquet` without aborting.

### 3. [WARNING] Severities Mismatch Between Frozen Plan and Implementation
- **File:** `backend/app/services/phase7_eval.py` vs `config/phase7_plan.yaml`
- **Problem:** `phase7_plan.yaml` specifies severities up to 0.40/0.50, but code and `config/experiment.yaml` hardcode `[0.05, 0.10, 0.20, 0.30]`.
- **Required Fix:** Acknowledge this configuration divergence in the pre-execution notes, confirming the canonical grid is aligned with `experiment.yaml` (v1.2.0) and Amendment 2.

### 4. [WARNING] Thread Safety on Global Test Read Counter
- **File:** `backend/app/services/phase7_eval.py`
- **Problem:** Parallel workers running with `n_jobs=4, prefer="threads"` could experience race conditions if a cache miss occurs.
- **Required Fix:** Once Blocker 1 is fixed, all 50 partitions are guaranteed cached in memory before parallel threads spawn. Add a `threading.Lock()` to `load_guarded_test_split` as a defensive safeguard.

---

## 11. Pre-Execution Checklist

Before the user authorizes the execution of Phase 7, the following checklist must be satisfied:

- [x] Completed 56-condition pilot results preserved and archived.
- [x] SHA-256 manifest of pilot results verified byte-for-byte.
- [x] Frozen plan hash verified against `config/phase7_plan.hash`.
- [x] Amendment 2 hash verified against `config/phase7_plan_amendment_2.hash`.
- [x] Zero physical test partition reads consumed to date.
- [ ] Fix Blocker 1: Normalize cache key for seed 101112/1001 in `phase7_eval.py`.
- [ ] Fix Blocker 2: Support authorized checkpoint resumption in `main.py`.
- [ ] Add defensive `threading.Lock` to test split read guard.
- [ ] Ensure dedicated terminal / background daemon with ~6 hour execution window.
- [ ] User authorization with `--i-understand-this-reads-test` flag.

---

## 12. Final Execution Gate Recommendation

### Canonical Recommendation:
# **READY AFTER SPECIFIED FIXES**

### Justification:
The research methodology, protocol freeze, isolation guards, statistical tests, and pilot data are scientifically sound and publication-grade. However, execution cannot proceed immediately because the two identified BLOCKER bugs (the seed 101112 cache key mismatch and the `main.py` checkpoint-resumption deadlock) will guarantee a fatal execution crash or prevent crash recovery during the 950-condition run.

Once these specific code fixes are implemented and verified with zero test reads, the experiment will be fully ready for authorized execution.
