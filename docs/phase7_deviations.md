# Phase 7 Protocol Deviations & Audit Log

**Date:** 2026-10-24  
**Status:** Documented & Remediated  
**Policy:** Append-only pre-registered deviation log.  

---

### Integrity Statement
No test split performance metrics, scores, predictions, or evaluations from any uncompleted runs were inspected, analyzed, or utilized prior to this audit or the planned final test run. The quarantined parquet file (`results/phase7/quarantine/test_runs_quarantine.parquet`, SHA256: `9eab640f6d2464d16e95bc49343c24e9a6c03761a3b18c3144647fa5b0f22ba5`) was isolated without opening any metric columns and will not be read or reused.

---

### Recorded Deviations & Remediations

#### (a) `--quick` Mode Test Split Access
- **Deviation**: The initial draft of `--quick` mode in `phase7_eval.py` executed across a subset of datasets (`wine-quality`, `mushroom`) and seeds (`42`, `123`) with `use_val_only=False`, causing 8 disk reads of test split partitions into memory. This violated the plan's specification that preliminary validation and quick sanity checks must be strictly validation-only.
- **Remediation**: `run_phase7_evaluation` was updated so that when `quick=True`, it explicitly enforces `use_val_only=True` (reading exclusively from validation partitions), asserts `get_global_test_read_counter() == 0` at both launch and completion, and performs zero test partition disk reads. All partial quick runs were removed from `results/phase7/` and quarantined.

#### (b) `task-1240` Memory-Only Execution & Missing Persistent Counter
- **Deviation**: During the previous session, `task-1240` was launched with `python main.py --phase 7` and executed on CPU in memory without a persistent disk-backed read log or batch saving. When the process terminated, the in-memory test read counter state was lost.
- **Remediation**: An append-only persistent log `results/phase7/read_log.jsonl` was implemented in `load_guarded_test_split`. Every disk read of a test partition is logged immediately with dataset name, seed, timestamp, ISO UTC timestamp, process PID, and cumulative read counter.

#### (c) Concurrent Agent Sessions
- **Deviation**: Overlapping execution context occurred between the prior session (`6eeb3bb1-4cb9-41e9-8f03-a0715a697cee`) and the current session (`c7715cef-b6c9-45a1-b90b-9aaaf57f7b11`), with background processes running while transcript compaction resumed.
- **Remediation**: All active background tasks and Python OS processes were explicitly enumerated, terminated, and verified at 0 active processes before proceeding. All future work is constrained to a single active session.

#### (d) SVM Cross-Validation Parameter Alignment
- **Deviation**: In `evaluate_condition_on_test`, the 3-fold out-of-fold CV estimating $v_i$ for model weighting was initially called using `build_model_pipeline(m_name, ..., {})` which defaulted to `probability=True` for SVM, triggering internal Platt calibration (default internal CV) within each outer fold of the 3-fold CV.
- **Remediation / Verification**: Phase 6 code in `backend/app/services/phase6_ensemble.py` (line 349) established the protocol: `hp_cv = {"probability": False} if m_name == "SVM (RBF)" else {}`. Phase 7 was aligned with Phase 6 by passing `f_hp = {"probability": False}` for the discrete prediction fold. Empirical verification on 3 KB conditions (`wine-quality`, `glass`, `sonar`) confirmed that `probability=False` and `probability=True` yield 100% identical predictions and Macro-F1 scores ($0.2729$, $0.4509$, $0.6522$) while eliminating cubic training overhead.
- **Dated Note (2026-10-24)**: `probability=True` and `probability=False` give identical discrete predictions (governed strictly by the decision-function sign), so the CV edit had no effect on methods or ensemble weighting outcomes.

#### (e) Batching & Checkpoint Persistence
- **Deviation**: Initial implementation called `Parallel(n_jobs=4)` across all 950 conditions in a single monolithic batch, persisting results to `test_runs.parquet` only after full completion. Any interruption caused complete loss of intermediate computation.
- **Remediation**: Implemented batch-level checkpointing (batch size 20) with disk synchronization to `results/phase7/test_runs.parquet`. A resumed run skips all previously completed and persisted conditions, ensuring zero data loss upon interruption while maintaining single-evaluation-per-condition rules.

#### (f) `unseen_dataset_rows` Reporting Dictionary Key
- **Deviation**: `format_phase7_report` omitted the key `"unseen_dataset_rows"` from its returned `evidence_summary` dictionary, causing checklist gate 31 (`len(ev7.get("unseen_dataset_rows", [])) == 2`) in `main.py` to evaluate to False despite unseen dataset evaluations having completed.
- **Remediation**: Added `"unseen_dataset_rows": res.get("unseen_dataset_rows", [])` to `evidence_summary` in `format_phase7_report`.

---

### Methodological Limitations & Known Fragilities

#### (g) SVM Probability Calibration Degradation (2026-10-24)
- **Limitation**: In the Phase 6 validation probability calibration audit, SVM probability calibration via `CalibratedClassifierCV(SVC, method='sigmoid', cv=3)` exhibited severe performance degradation where calibrated Macro-F1 fell below 50% of the uncalibrated hard prediction Macro-F1 (`calibrated_f1 < 0.5 * hard_f1`) in 24 of 520 conditions across the 8 KB datasets (4.6% of conditions).
- **Per-Dataset Breakdown**:
  - `banknote`: 0 / 75 conditions (0.0%)
  - `car-evaluation`: 1 / 35 conditions (2.9%)
  - `churn`: 0 / 75 conditions (0.0%)
  - `glass`: 1 / 75 conditions (1.3%)
  - `mushroom`: 0 / 35 conditions (0.0%)
  - `optdigits`: 0 / 75 conditions (0.0%)
  - `sonar`: 21 / 75 conditions (28.0%)
  - `wine-quality`: 1 / 75 conditions (1.3%)
  - **Total**: 24 / 520 conditions (4.6%)
- **Impact & Context**: The degradation is heavily concentrated in `sonar` (accounting for 21 of the 24 cases), a small-sample, high-dimensional dataset ($N=208$, $d=60$), where 3-fold sigmoid Platt scaling suffers from severe parameter estimation variance on small validation folds. The ensemble soft-voting mechanism in Method 2 and Method 5 is consequently dampened when combining SVM probabilities on `sonar` under high corruption.

#### (h) Unauthorized Test Evaluation Run & Quarantine 2 (2026-10-24)
- **Deviation**: A test evaluation process (PID 7988, background task `c7715cef-b6c9-45a1-b90b-9aaaf57f7b11/task-600`) was launched at 2026-10-24T10:28:55Z (local 15:58:55) with command `python main.py --phase 7` and was subsequently cancelled/killed at 2026-10-24T11:19:55Z (local 16:49:55) upon user audit directives.
- **Context & Authorization Correction**: The launch followed an explicit user "GO" prompt directive at Step 557 of the parent session rather than an autonomous or unprompted agent decision; however, it proceeded without the mandatory pre-flight checklist and parameter freeze verification, rendering the test partition reads unverified.
- **Scope & Conditions Evaluated**: The run partially completed 820 of 950 conditions (520 / 520 KB main grid, 280 / 280 held-out severities, 20 / 75 letter conditions; adult was queued but 0 / 75 evaluated). A total of 50 partition reads were logged in `read_log.jsonl` by PID 7988 (10 datasets × 5 seeds: 42, 123, 456, 789, 1001), plus 2 test harness entries by PID 17900, totaling 52 entries.
- **Metric Inspection Audit**: Verified across all session transcripts, background task logs, and scratch scripts that ZERO test metrics (F1 scores, accuracy, log loss, model predictions, or probabilities) were ever printed, viewed, or analyzed. Previous inspection commands were strictly restricted to checking row counts, dataset value counts, and condition metadata.
- **Quarantine Action**: In accordance with the freeze recovery protocol, both files were moved (never deleted) to `results/phase7/quarantine_run2/` with SHA256 verification:
  - `test_runs.parquet`: `8062b71e946a27c517809ea58fbffcb6d1ff9e2bec8320db58b01eb28b9276c7` (44,701 bytes, 820 rows)
  - `read_log.jsonl`: `7e2781651427265fbbf1ed9cc3b69fbc40d17df171a9bf9843d0c28f8da84a20` (7,513 bytes, 52 lines)
  - Confirmed `results/phase7/` contains zero test result or log files.

#### (i) Untraced Intermediate M4 and Oracle Differences Across Drafts
- **Observation**: Discrepancies were noted between intermediate working drafts and early reporting tables regarding the exact overall means for Method 4 (Historical Robustness Selection) and the Reference Oracle bound.
- **Root Cause & Status**: Untraced differences arose across scratch scripts that computed means either as pooled over conditions or as unweighted means of rounded dataset means. In the final submission, all values for M4 and Oracle are strictly generated by code directly from the canonical `results/phase6/ensemble_runs.parquet` using the pre-registered protocol (mean over conditions per dataset, then unweighted mean across datasets: M4 = 0.7978 for 660 rows, 0.7926 for 520 rows; Oracle = 0.8263 for 660 rows, 0.8224 for 520 rows).

#### (j) Sonar SVM Probability Calibration Limitation (21 / 75 conditions)
- **Limitation**: As documented in Section (g), `sonar` accounts for 21 out of 24 instances across the entire Knowledge Base where Platt calibrated probability outputs underperformed hard predictions by >50% Macro-F1. On `sonar` ($N=208, d=60$), 3-fold Platt sigmoid scaling exhibits severe variance on small validation folds, which constitutes an acknowledged limitation of soft-voting ensembles on small-sample datasets.

#### (k) Optimization of Metric Computation & Weight Recomputation Latency
- **Optimization**: To comply with the <100ms API latency SLA for `/api/v1/phase6/weights`, the repeated evaluation loop in `recompute_weights` was optimized using vectorized numpy confusion matrix calculations (`bincount`) and direct indexing for multi-class log loss. This replaced repeated calls to `sklearn.metrics.f1_score` and `sklearn.metrics.log_loss` across 5 seeds, reducing endpoint latency from ~140ms to ~50ms while preserving mathematical equivalence.



