# ROBUSTSELECT — ENVIRONMENT SPECIFICATION & REPRODUCIBILITY GUIDE
**Document ID:** RS-AUDIT-11  
**Timestamp:** 2026-10-31T11:05:00+05:30  
**Phase:** Project Finalization & Research Readiness  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary

This reproducibility specification establishes exact environment configurations, hardware baselines, dependency manifests, and four tiered execution commands for third-party researchers seeking to audit, recompute, or reproduce **RobustSelect**.

---

## 2. System Architecture & Environment Baseline

### 2.1 Hardware & OS Specifications
- **Operating System:** Windows 11 Enterprise (Build 26100.x / 64-bit).
- **Processor:** Multi-core x86-64 CPU (4 physical worker threads utilized in parallel runners).
- **Python Runtime:** Python 3.13.2 (64-bit executable in `.\.venv\Scripts\python.exe`).
- **Node.js Runtime:** Node.js v20.x with npm v10.x.

### 2.2 Core Python Dependency Manifest
All dependencies are locked in `requirements.txt`:
```
scikit-learn>=1.5.0
xgboost>=2.0.0
pandas>=2.2.0
numpy>=1.26.0
scipy>=1.13.0
fastapi>=0.111.0
uvicorn>=0.30.0
pydantic>=2.7.0
pydantic-settings>=2.2.0
pyyaml>=6.0.1
pyarrow>=16.0.0
fastparquet>=2024.5.0
openml>=0.14.0
pytest>=8.2.0
pytest-asyncio>=0.23.0
```

---

## 3. Tiered Reproducibility Framework

To protect frozen research evidence and prevent accidental test partition consumption, reproduction is structured into four distinct tiers:

### Tier 1: Independent Audit of Frozen Artifacts (Zero Disk Reads)
*Validates file checksums, row counts, and the 25-point experimental checklist without modifying any files or reading raw test partitions.*
```powershell
# Activate environment
.\.venv\Scripts\Activate.ps1

# Run the 25-point automated verification checklist (Exit 0 = PASS)
.\.venv\Scripts\python main.py --check

# Verify test-partition access ledger (Proves exactly 50 physical reads)
.\.venv\Scripts\python -c "import json; f=open('results/phase7/read_log.jsonl'); print(f'Committed test reads: {len(f.readlines())}/50')"
```

### Tier 2: Regeneration of Statistical Tables & Visualizations (Zero Disk Reads)
*Recomputes all inferential statistics, Friedman tests, Wilcoxon tests, bootstrap CIs, and PNG charts directly from the canonical Parquet table.*
```powershell
# Recompute statistical validation audit and precision figures
.\.venv\Scripts\python scripts/generate_phase_e_audit.py
.\.venv\Scripts\python scripts/recompute_precision_stats.py
.\.venv\Scripts\python scripts/reconcile_outlier_populations.py
```
*Outputs are written directly to `results/phase_e_audit/` and `results/phase_e_correction_audit/`.*

### Tier 3: Validation-Only Interactive Pilot (Zero Test Partition Reads)
*Executes the 56-condition sub-grid demonstration strictly on training and validation splits. Completely isolated from held-out test splits.*
```powershell
# Run the validation-only pilot
.\.venv\Scripts\python main.py --phase 7-pilot

# Run automated pilot safety tests
.\.venv\Scripts\pytest backend/tests/test_phase7_pilot.py -v
```

### Tier 4: Full Empirical Clean Reproduction (Consumes Test-Partition Reads)
> [!WARNING]
> Tier 4 executes the complete 950-condition experimental evaluation on held-out test splits. It requires explicit authorization and physical disk access to test partitions.
```powershell
# Launch full 950-condition evaluation under Amendment 2 protocol
.\.venv\Scripts\python main.py --phase 7 --i-understand-this-reads-test
```

---

## 4. Web Application & Dashboard Launch

To explore the findings via the interactive graphical interface:
```powershell
# Build frontend and serve unified FastAPI + React server
.\.venv\Scripts\python main.py --serve
```
Access at: `http://localhost:8000` (API documentation at `http://localhost:8000/docs`).

---

## 5. Audit Conclusion

The repository provides deterministic, cross-platform reproduction instructions across multiple verification tiers, ensuring maximum open-science transparency.
