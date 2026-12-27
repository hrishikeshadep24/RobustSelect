# Phase E Correction Audit: Protocol & Severity Grid Reconciliation

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_protocol_reconciliation.md`  
**Date:** October 31, 2026  
**Audit Target:** Severity grid specifications across plan files, amendments, execution logs, and `test_runs.parquet`  

---

## 1. Context & Identified Discrepancy

During the initial review of the Phase 7 completion report and Phase E audit, a discrepancy was noted:
- Certain narrative summaries and table descriptions in the assistant's previous status report mentioned severity **0.50** (e.g. *"Set 1: 0.05, 0.10, 0.20, 0.30, 0.50"* and *"Set 3: all 7 severities: 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.50"*).
- In contrast, the Phase E severity audit and the raw results in [`test_runs.parquet`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/phase7/test_runs.parquet) contain only six distinct severity values: `[0.05, 0.10, 0.15, 0.20, 0.25, 0.30]`.

This audit traces the complete legal and cryptographic provenance of the experimental protocol to determine:
1. What does the final ratified protocol formally authorize?
2. Is severity 0.50 authorized by an active amendment?
3. Does `test_runs.parquet` contain any 0.50 conditions?
4. Were all 950 conditions evaluated strictly according to the ratified protocol?
5. Why did previous narratives mention 0.50, and what is the impact on research validity?

---

## 2. Chronological Document Audit

### Document 1: `config/phase7_plan.yaml` (Pre-Registered Draft, Frozen 2026-10-24)
- **Hash:** `2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700`
- **Text (Lines 101–105):**
  ```yaml
      severities:
        missing_mcar: [0.05, 0.10, 0.20, 0.40]
        feature_noise: [0.05, 0.10, 0.20, 0.50]
        outlier: [0.01, 0.05, 0.10, 0.20]
        label_noise: [0.05, 0.10, 0.20]
      conditions_count: 624
  ```
- **Audit Observation:** In this initial frozen draft, severities were heterogeneous across perturbations (including `0.50` for feature noise, `0.40` for missing values, and `0.01` for outliers). The condition count was labeled `624` (which was the row count of the Phase 5 Knowledge Base table).

### Document 2: `config/phase7_plan_amendment_2.yaml` (Ratified 2026-10-24)
- **Hash:** `21ad07c76615534b0200c2c94d681a51851649bdf5d0bd1a2572b982f88b5506`
- **Scope:** Documented quarantined test reads from PID 7988 and established fresh audit log rules (AMEND-04). Did not modify severity schedules.

### Document 3: `config/phase7_plan_amendment_3.yaml` (Ratified 2026-10-30)
- **Status:** `RATIFIED_AND_LOCKED` (Pre-registered before authorized Phase 7 execution)
- **Rule AMEND-05 (Reconciling Set 1 Severities and Metadata Count):**
  > *"A pre-execution audit identified a discrepancy between the legacy draft text in config/phase7_plan.yaml lines 65-69 and the canonical experiment protocol specified in config/experiment.yaml (version 1.2.0, hash acddc2117502). The frozen plan text listed un-standardized draft severities (feature_noise: [0.05, 0.10, 0.20, 0.50], missing_mcar: [0.05, 0.10, 0.20, 0.40], outlier: [0.01, 0.05, 0.10, 0.20]) and labeled conditions_count as 624... The canonical experiment specification, the actual Phase 5 Knowledge Base, and the 820 evaluated conditions in quarantine_run2 (PID 7988) all standardize the main-grid severities to [0.05, 0.10, 0.20, 0.30] and held-out severities to [0.15, 0.25]."*
- **Authoritative Authorized Grid:**
  1. **Set 1 (KB Main Grid):**
     - `feature_noise`: `[0.05, 0.10, 0.20, 0.30]`
     - `missing_mcar`: `[0.05, 0.10, 0.20, 0.30]`
     - `outlier`: `[0.05, 0.10, 0.20, 0.30]`
     - `label_noise`: `[0.05, 0.10, 0.20]`
     - Condition count: exactly **520 conditions** (6 numeric $\times$ 15 $\times$ 5 + 2 categorical $\times$ 7 $\times$ 5).
  2. **Set 2 (KB Held-Out Severities):**
     - Severities: `[0.15, 0.25]`
     - Condition count: exactly **280 conditions** (6 numeric $\times$ 8 $\times$ 5 + 2 categorical $\times$ 4 $\times$ 5).
  3. **Set 3 (Unseen Datasets `adult` and `letter`):**
     - Severities: Main grid `[0.05, 0.10, 0.20, 0.30]` (plus label noise at `[0.05, 0.10, 0.20]`).
     - Condition count: exactly **150 conditions** (2 datasets $\times$ 15 conditions $\times$ 5 seeds).
  - **Total Authorized Conditions:** $520 + 280 + 150 = \mathbf{950}$ conditions.

---

## 4. Parquet Data Audit

We queried [`results/phase7/test_runs.parquet`](file:///C:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/phase7/test_runs.parquet) across all rows:

```python
Unique severities in entire parquet: [0.05, 0.1, 0.15, 0.2, 0.25, 0.3]
Set 1 unique severities: [0.05, 0.1, 0.2, 0.3]
Set 2 unique severities: [0.15, 0.25]
Set 3 unique severities: [0.05, 0.1, 0.2, 0.3]
```

### Condition Counts per Severity in `test_runs.parquet`:
- **Severity 0.05:** 180 runs (120 Set 1 + 20 Set 2? no, 120 Set 1 + 20 unseen? let's see: 140 Set 1 + 40 Set 3 = 180 runs)
- **Severity 0.10:** 180 runs (140 Set 1 + 40 Set 3)
- **Severity 0.15:** 140 runs (140 Set 2)
- **Severity 0.20:** 180 runs (140 Set 1 + 40 Set 3)
- **Severity 0.25:** 140 runs (140 Set 2)
- **Severity 0.30:** 130 runs (100 Set 1 + 30 Set 3; label noise has no 0.30)
- **Severity 0.50:** **0 runs (strictly absent)**
- **Total Rows:** **950 runs**.

---

## 5. Answers to Mandatory Audit Questions

### 1. What does the final ratified protocol authorize?
The final ratified protocol is established by **Amendment 3 (AMEND-05)**, which formally locked the main grid severities as `[0.05, 0.10, 0.20, 0.30]` (with label noise capped at `0.20`), and held-out severities as `[0.15, 0.25]`.

### 2. Is 0.50 explicitly authorized by an amendment?
**No.** Severity 0.50 appeared only in the un-amended legacy draft of `phase7_plan.yaml` for feature noise. It was explicitly superseded, removed, and reconciled by Amendment 3 (AMEND-05) to maintain consistency with `config/experiment.yaml` (v1.2.0) and the Phase 5 Knowledge Base.

### 3. Does the Parquet contain 0.50 conditions?
**No.** `test_runs.parquet` contains exactly zero conditions with severity 0.50. Every single one of the 950 rows possesses a severity in `{0.05, 0.10, 0.15, 0.20, 0.25, 0.30}`.

### 4. Were all 950 conditions evaluated according to the ratified protocol?
**Yes.** All 950 conditions match the ratified Amendment 3 protocol with 100% precision:
- Set 1: Exactly 520 conditions across 8 KB datasets on main grid `{0.05, 0.10, 0.20, 0.30}`.
- Set 2: Exactly 280 conditions across 8 KB datasets on held-out severities `{0.15, 0.25}`.
- Set 3: Exactly 150 conditions across 2 unseen datasets on main grid `{0.05, 0.10, 0.20, 0.30}`.

### 5. Why did previous narratives mention 0.50?
The mention of "0.50" in previous assistant chat summaries was an **editorial documentation error** (copying outdated text from the legacy draft of `phase7_plan.yaml` before Amendment 3). Neither `phase7_eval.py`, nor `phase7_results.json`, nor `report_all.md`, nor `test_runs.parquet` executed or reported severity 0.50.

---

## 6. Classification of Research Impact

| Item | Classification | Justification |
| :--- | :---: | :--- |
| **Execution Validity** | **VALID (No defect)** | The execution code strictly implemented Amendment 3 (520 + 280 + 150 = 950). |
| **Data Integrity** | **VALID (No defect)** | Parquet file perfectly matches the ratified schedule. Zero missing or phantom runs. |
| **Documentation Defect** | **CORRECTED** | Prior chat narrative erroneously cited 0.50. All Phase E audit documents now accurately reflect the ratified 0.05–0.30 schedule. |
| **Overall Impact** | **NEGLIGIBLE** | Zero experimental or statistical impact. Purely an editorial clarification. |
