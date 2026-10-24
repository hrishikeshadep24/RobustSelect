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
- **Deviation**: In `evaluate_condition_on_test`, the 3-fold out-of-fold CV estimating $v_i$ for model weighting was initially called using `build_model_pipeline(m_name, ..., {})` which defaulted to `probability=True` for SVM, triggering internal Platt calibration (5-fold CV) within each outer fold of the 3-fold CV.
- **Remediation / Verification**: Phase 6 code in `backend/app/services/phase6_ensemble.py` (line 349) established the protocol: `hp_cv = {"probability": False} if m_name == "SVM (RBF)" else {}`. Phase 7 was aligned with Phase 6 by passing `f_hp = {"probability": False}` for the discrete prediction fold. Empirical verification on 3 KB conditions (`wine-quality`, `glass`, `sonar`) confirmed that `probability=False` and `probability=True` yield 100% identical predictions and Macro-F1 scores ($0.2729$, $0.4509$, $0.6522$) while eliminating cubic training overhead.

#### (e) Batching & Checkpoint Persistence
- **Deviation**: Initial implementation called `Parallel(n_jobs=4)` across all 950 conditions in a single monolithic batch, persisting results to `test_runs.parquet` only after full completion. Any interruption caused complete loss of intermediate computation.
- **Remediation**: Implemented batch-level checkpointing (batch size 20) with disk synchronization to `results/phase7/test_runs.parquet`. A resumed run skips all previously completed and persisted conditions, ensuring zero data loss upon interruption while maintaining single-evaluation-per-condition rules.

#### (f) `unseen_dataset_rows` Reporting Dictionary Key
- **Deviation**: `format_phase7_report` omitted the key `"unseen_dataset_rows"` from its returned `evidence_summary` dictionary, causing checklist gate 31 (`len(ev7.get("unseen_dataset_rows", [])) == 2`) in `main.py` to evaluate to False despite unseen dataset evaluations having completed.
- **Remediation**: Added `"unseen_dataset_rows": res.get("unseen_dataset_rows", [])` to `evidence_summary` in `format_phase7_report`.
