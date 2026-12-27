# ROBUSTSELECT — REPOSITORY & VERSION-CONTROL AUDIT
**Document ID:** RS-AUDIT-01  
**Timestamp:** 2026-10-31T10:17:00+05:30  
**Phase:** Project Finalization & Readiness Review  
**Repository Location:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Git Branch:** `master`  
**Git Status:** Dirty (Controlled working copy containing frozen Phase 7 executions, Phase E audits, and finalization harness)

---

## 1. Executive Summary & Repository Identity Resolution

During the initial invocation of this project review, the active command working directory was set to:
`c:\Users\hrish\Desktop\2nd year\2nd sem\edi\Learn2Prompt`

A thorough inspection of that path confirmed that `Learn2Prompt` is a completely distinct Next.js web application for prompt engineering education. All genuine files, source trees, configurations, frozen experimental data, audit ledgers, and statistical reports for **RobustSelect (Adaptive Model Selection Under Data Quality Variations)** reside exclusively at:
`C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`

This conflict was resolved immediately without touching any non-RobustSelect files. The true repository was confirmed by locating the frozen Phase 7 artifacts (`results/phase7/test_runs.parquet`, SHA-256: `606515197b27e3bbe832f72fab1f8c205e6c4fd9b438f58bbff46f76f2324a35`), the frozen plan (`config/phase7_plan.yaml`, SHA-256: `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700`), the ratified Amendment 3 (`config/phase7_plan_amendment_3.yaml`, SHA-256: `0c46d160009c01c7db3363a80ebb960d33271b343630361951a28912157a5ea2`), and the Phase E correction audit records (`results/phase_e_correction_audit/`).

---

## 2. Version Control & Git History Audit

### 2.1 Branch & Commit Baseline
- **Active Branch:** `master`
- **Head Commit:** `77e208d` (2026-10-25) — `feat: real what-if recommender, strict wording cleanup, isolation proof, and UI screenshots`
- **Preceding Relevant Commits:**
  - `d8f2ade` (2026-10-25): `feat: smart uploads, session-scoped my datasets layer, holdouts and LODO UI fixes`
  - `13b5c9c` (2026-10-25): `fix(frontend): add ESLint configuration and resolve linter errors`
  - `369154b` (2026-10-25): `docs: record fresh clone audit log and complete Part G verification`
  - `e294f02` (2026-10-25): `feat(non-method): final correction pass UI, e2e tests, verification logs, and documentation`
  - `976aaa1` (2026-10-25): `fix(method-adjacent): dataset parquet conversion and recommender validation guards`
  - `f6eb36e` (2026-10-25): `chore: add .gitattributes enforcing LF on config and hash files`

### 2.2 Uncommitted Working-Copy Changes
The working tree contains post-commit modifications necessary to execute, resume, audit, and finalize Phase 7 and Phase E:
1. `main.py`: Addition of `--phase 7-pilot` (validation-only pilot) and `--resume` (durable checkpoint recovery without duplicate test reads).
2. `backend/app/services/phase7_eval.py`: Hardened execution pipeline with durable recovery cache, transaction intent ledger (`read_intent.jsonl`), atomic fsync writes, and post-read assertions.
3. `results/report_all.md`: Consolidated experimental report updated with frozen Phase 7 summaries.
4. `requirements.txt`: Locked dependency list.
5. Screenshot updates in `docs/screenshots/` generated during UI validation.

### 2.3 Untracked Files & Additions
- `results/phase7/`: Contains the primary experimental output (`test_runs.parquet`, `phase7_results.json`, `read_log.jsonl`, `read_intent.jsonl`, and `recovery_cache/`).
- `results/phase7_pilot/`: Validation-only pilot run outputs (zero test partition reads consumed).
- `results/phase_e_audit/`: Initial Phase E independent statistical audit files.
- `results/phase_e_correction_audit/`: Final Phase E correction audit reports reconciling severity grids, outlier analysis, and dataset populations.
- `results/finalization/`: Current project finalization and research readiness deliverables.
- `config/phase7_plan_amendment_3.yaml`: Ratified Amendment 3 defining the frozen evaluation schedule.

---

## 3. Comprehensive Repository File Classification

The repository comprises 1,278 workspace files (excluding virtual environment `.venv/`, git database `.git/`, and cache `.pytest_cache/`). Every relevant file is classified below into one of seven functional categories:

| Category | Definition | Key Files & Directories | Preservation Rule |
|---|---|---|---|
| **1. Production Implementation** | Core algorithms, web services, API routers, frontend components, recommender engines | `backend/app/main.py`, `backend/app/api/`, `backend/app/models/`, `backend/app/knowledge/`, `frontend/src/` | Preserve. Subject to software quality and unit testing. |
| **2. Experimental Implementation** | Execution runners, perturbation injectors, evaluation harnesses, CV weighting | `backend/app/services/phase6_ensemble.py`, `backend/app/services/phase7_eval.py`, `backend/app/perturb/engine.py`, `backend/app/services/splits.py` | Preserve frozen. Read-only execution guards. |
| **3. Research Configuration** | Experimental plans, protocol amendments, SHA-256 hashes | `config/phase7_plan.yaml`, `config/phase7_plan.hash`, `config/phase7_plan_amendment_1.yaml`, `config/phase7_plan_amendment_2.yaml`, `config/phase7_plan_amendment_3.yaml` | Strictly frozen. Modifying hashes breaks execution gates. |
| **4. Frozen Results** | Empirical test evaluations, recovery cache, audit ledgers, benchmark parquet tables | `results/phase7/test_runs.parquet`, `results/phase7/phase7_results.json`, `results/phase7/read_log.jsonl`, `results/phase7/recovery_cache/`, `results/phase5/knowledge_base.parquet` | Strictly read-only. Cryptographically locked. |
| **5. Audit & Verification Utilities** | Verification scripts, statistical re-computation engines, ledger verifiers | `scripts/recompute_precision_stats.py`, `scripts/reconcile_outlier_populations.py`, `backend/tests/test_audit_guards.py`, `backend/tests/test_phase7_recovery.py` | Retain for independent verification and audit trail. |
| **6. Documentation** | Project guides, README, protocol descriptions, audit reports | `README.md`, `results/report_all.md`, `results/phase_e_correction_audit/*.md`, `results/finalization/*.md` | Version-controlled and updated to reflect verified findings. |
| **7. Temporary / Debugging Artifacts** | Diagnostic test scripts created during interactive audits | `scripts/inspect_datasets_provenance.py`, `scripts/validate_statistical_numbers.py`, `scripts/test_*.py` | Safe to preserve in `scripts/scratch/` or archive; do not delete. |

---

## 4. Duplicate Source Files & Unused Modules Audit

1. **Plan Amendments:**
   - `config/phase7_plan_amendment_3.yaml` (Ratified Amendment 3, active).
   - `config/phase7_plan_amendment_3_proposed.yaml` (Draft version before ratification).
   - *Status:* Both exist. `main.py` explicitly loads `config/phase7_plan_amendment_3.yaml`. The proposed draft is retained as historical evidence of the pre-registration revision process.
2. **Test File Backups:**
   - `backend/tests/test_phase7_eval.py.orig` and `backend/tests/test_phase7_recovery.py.orig` preserved as exact pre-edit snapshots prior to post-execution test harness adjustment.
3. **Quarantine Directories:**
   - `results/phase7/quarantine/`, `results/phase7/quarantine_run2/`, `results/phase7/quarantine_run3/`:
   - These directories contain earlier abandoned or interrupted runs that were properly quarantined in compliance with the pre-registered protocol before the successful 950-condition run was resumed and finalized.
   - *Status:* Retained as proof of protocol adherence and audit trail integrity.

---

## 5. Archival Proposal

To preserve all research evidence while maintaining repository clarity:
1. **Never delete** any file in `results/phase7/`, `results/phase_e_correction_audit/`, or `config/`.
2. Temporary scripts (`scripts/test_*.py`) created during Phase E audits should be cataloged and preserved in `scripts/archive/` rather than purged, allowing external auditors to reproduce every verification step.
3. Create a formal `finalization_artifact_manifest.json` recording every finalized artifact with its SHA-256 hash, size, and category.
