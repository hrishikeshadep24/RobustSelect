# ROBUSTSELECT AMENDMENT 4: REPRODUCIBILITY & DATA LEAKAGE AUDIT
**Document ID:** RS-EXT-AUDIT-03  
**Timestamp:** 2026-10-31T11:59:00+05:30  
**Phase:** External Research Benchmarking (Amendment 4)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/reports/`  
**Supercedes:** None (New deliverable under Amendment 4)

---

## 1. Executive Summary & Verification Protocol

Scientific reproducibility requires that every experimental assertion is supported by an immutable, cryptographically verifiable audit trail. Under **Amendment 4**, all benchmark executions are subject to strict anti-leakage verification, physical read caps, and protocol hash integrity checks.

---

## 2. Cryptographic Pre-Registration Verification

Before launching the external benchmark runner, the complete protocol specification was frozen and hashed:
- **Protocol Configuration File:** [`results/external_benchmark/config/amendment_4_protocol.yaml`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/config/amendment_4_protocol.yaml)
- **Protocol SHA-256 Digest:** `87db2b45a2d329deacb3ad8a5244660d34e4a5c95c98c2b7f3a4bdd7aa1d12b3`
- **Integrity Lock Mechanism:** `run_benchmark.py` programmatically computes the SHA-256 hash of `amendment_4_protocol.yaml` at initialization and matches it against `amendment_4_protocol.hash`. If any parameter is altered, execution raises a `RuntimeError` and terminates immediately.

---

## 3. Physical Partition Read Budget Enforcement

To prevent arbitrary disk re-reads and ensure full reproducibility, Amendment 4 enforces an exact physical partition read budget:
- **Knowledge Base Datasets:** 8 (`wine-quality`, `mushroom`, `churn`, `glass`, `sonar`, `optdigits`, `banknote`, `car-evaluation`).
- **Canonical Seeds:** 5 (`[42, 123, 456, 789, 1001]`).
- **Maximum Permitted Physical Partition Reads:** Exactly **40 physical disk reads** ($8 \times 5 = 40$).
- **Partition Caching Protocol:** Once a partition `(dataset, seed)` is loaded from disk, its splits (`train_indices`, `val_indices`, `test_indices`) and feature matrices are cached in memory. All 13 or 15 perturbation conditions for that partition are evaluated in memory without reloading the raw dataset or partition from disk.
- **Audit Logs:**
  - Write-ahead intent log: [`results/external_benchmark/audit/read_intent.jsonl`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/audit/read_intent.jsonl)
  - Committed read audit log: [`results/external_benchmark/audit/read_log.jsonl`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/external_benchmark/audit/read_log.jsonl)
  - Every committed read records a unique transaction ID (`tx_id`), timestamp, dataset name, random seed, partition row counts (`n_train`, `n_val`, `n_test`), and sequential read number.

---

## 4. Comprehensive Anti-Leakage Safeguards

Every step of the data flow was engineered to guarantee zero test contamination:

```
┌────────────────────────────────────────────────────────────────────────┐
│                     DATA FLOW & LEAKAGE BOUNDARIES                     │
├────────────────────────────────────────────────────────────────────────┤
│ 1. MODEL TRAINING (CORRUPTED TRAIN SPLIT ONLY)                         │
│ • Base models (RF, XGB, SVC, KNN, LogReg, DT) are fit strictly on      │
│   df_pert_train (60% training partition subjected to perturbation).    │
│ • Zero access to validation data or test data during model fitting.    │
├────────────────────────────────────────────────────────────────────────┤
│ 2. SELECTION & COMPETENCE ESTIMATION (VALIDATION SPLIT ONLY)           │
│ • KNORA-E & KNORA-U: Build k-NN index on standardized X_val.           │
│   Local competence is evaluated against y_val.                         │
│ • Caruana Greedy Selection: Forward stepwise selection optimizes       │
│   validation Macro-F1 on val_probs against y_val.                      │
│ • RobustSelect M3/M5: Validation scores v_i derived from 3-fold CV     │
│   on X_train.                                                          │
│ • Zero access to test features or test labels during selection!        │
├────────────────────────────────────────────────────────────────────────┤
│ 3. INFERENCE (TEST FEATURES ONLY)                                      │
│ • Base models predict probabilities test_probs on X_test.              │
│ • KNORA locates nearest validation neighbors for query test instances. │
│ • Final ensemble predictions are generated for all methods.            │
├────────────────────────────────────────────────────────────────────────┤
│ 4. FINAL EVALUATION (QUARANTINED TEST LABELS)                          │
│ • Test labels y_test are accessed strictly after predictions are       │
│   finalized to calculate test Macro-F1.                                │
│ • Zero test scores are fed back into any model selection logic.        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Preservation of Phase 7 Artifacts

Amendment 4 maintains absolute isolation from previous experimental phases:
- Phase 7 files (`results/phase7/phase7_results.json`, `test_runs.parquet`, `read_log.jsonl`) were not modified, overwritten, or re-executed.
- The global Phase 7 test read counter remains locked at 50/50 authorized reads.
- All Amendment 4 outputs, code, checkpoints, and logs are housed strictly within `results/external_benchmark/`.
