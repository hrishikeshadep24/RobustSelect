# Phase E Audit: Dataset Population & Eligibility Reconciliation

**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Document:** `phase_e_dataset_population_reconciliation.md`  
**Date:** October 31, 2026  
**Audit Mandate:** Reconcile the exact dataset population and eligibility criteria across the Knowledge Base, Unseen sets, and perturbation-specific evaluations.

---

## 1. Executive Summary

This document establishes the exact eligibility criteria and population definitions for all datasets in Project RobustSelect, resolving the discrepancy where `adult` and `letter` were included in the outlier table while `mushroom` and `car-evaluation` were absent.

### Key Audit Findings:
1. **The Structural Feature Gate:** `mushroom` and `car-evaluation` are **purely categorical datasets** (zero continuous numeric features). Outlier injection requires scaling continuous numerical features by $k \cdot \sigma$; therefore, outlier perturbations are structurally and pre-registered as **Not Applicable (N/A)** for these two datasets.
2. **Experimental Role Segregation:** `adult` and `letter` are **strictly unseen evaluation datasets** (Set 3), held out from all Phase 1–5 model development, profiling, and Knowledge Base creation.
3. **The Root Cause of the Discrepancy:** In the previous audit script, querying `df[df['perturbation'] == 'outlier'].groupby('dataset')` across the entire Parquet file pooled all rows that received outlier corruptions. Because both numeric KB datasets (6) and unseen datasets (2) have numeric features, exactly 8 datasets emerged. Mislabeling this pooled 8-dataset group as "the eight knowledge-base datasets" conflated two distinct experimental tiers.
4. **Authoritative Clarification:** 
   - The registered Knowledge Base contains **8 datasets**.
   - Exactly **6 of the 8 KB datasets** are eligible for outlier perturbations.
   - Exactly **2 unseen datasets** are eligible for outlier perturbations.
   - Inferential testing of Knowledge Base hypotheses must be conducted strictly on the **6 eligible KB datasets**, while unseen datasets must be reported **descriptively ($n=2$)**.

---

## 2. Complete Dataset Inventory & Eligibility Matrix

| Dataset | Modality / Feature Types | Total Features | Target Classes | Experimental Tier | Outlier Perturbation Eligible? | Reason / Structural Gate |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `wine-quality` | Continuous Numeric | 11 | 6 | Knowledge Base (Set 1 & 2) | **YES** | 11 continuous features |
| `churn` | Mixed (Numeric + Categorical) | 20 | 2 | Knowledge Base (Set 1 & 2) | **YES** | 16 numeric features |
| `glass` | Continuous Numeric | 9 | 6 | Knowledge Base (Set 1 & 2) | **YES** | 9 continuous features |
| `sonar` | Continuous Numeric | 60 | 2 | Knowledge Base (Set 1 & 2) | **YES** | 60 continuous features |
| `optdigits` | Discrete Numeric (Pixel grids) | 64 | 10 | Knowledge Base (Set 1 & 2) | **YES** | 64 numeric features |
| `banknote` | Continuous Numeric | 4 | 2 | Knowledge Base (Set 1 & 2) | **YES** | 4 continuous features |
| `mushroom` | **Categorical Only** | 22 | 2 | Knowledge Base (Set 1 & 2) | **NO (N/A)** | **0 numeric features.** Perturbation engine skips continuous noise/outliers. |
| `car-evaluation`| **Categorical Only** | 6 | 4 | Knowledge Base (Set 1 & 2) | **NO (N/A)** | **0 numeric features.** Perturbation engine skips continuous noise/outliers. |
| `letter` | Discrete Numeric | 16 | 26 | **Unseen Evaluation (Set 3)** | **YES** | 16 numeric features (Descriptive reporting only, $n=2$) |
| `adult` | Mixed (Numeric + Categorical) | 14 | 2 | **Unseen Evaluation (Set 3)** | **YES** | 6 numeric features (Descriptive reporting only, $n=2$) |

---

## 3. Pre-Registered Rules Governing Structural N/A Conditions

In `config/experiment.yaml` (v1.2.0) and Phase 3 verification protocols:
- **Zero-numeric Guard:**
  > *"When a dataset possesses zero numeric features (mushroom, car-evaluation), continuous numeric perturbations (feature_noise, outlier) cannot be generated and are marked as structural N/A. These runs are skipped by design rather than filled with dummy or corrupted data."*
- **Checklist Verification (Check 7 of 32):**
  > *"[PASS] Full grid complete; N/A combinations marked. Evidence: Full grid complete with 3,120 runs; mushroom & car-evaluation noise/outliers marked N/A (0 invalid runs executed, 0 violations, na_count=0)."*

Therefore, the absence of `mushroom` and `car-evaluation` from the outlier analysis is **not a data omission or execution failure**, but a strict adherence to the pre-registered experimental design.

---

## 4. Population Definitions for Outlier Analysis

To eliminate ambiguity, all subsequent outlier analyses must report under one of four explicitly named populations:

### Population A: Set 1 Knowledge-Base Main Grid ($N = 6$ Numeric KB Datasets)
- **Scope:** The 6 numeric datasets belonging to the Knowledge Base evaluated on untouched test splits across main-grid severities (`[0.05, 0.10, 0.20, 0.30]`) and 5 seeds.
- **Datasets ($N=6$):** `banknote`, `churn`, `glass`, `optdigits`, `sonar`, `wine-quality`.
- **Condition Count:** $6 \times 4 \times 5 = 120$ condition runs (20 runs per dataset).
- **Use Case:** Authoritative inferential hypothesis testing for the primary main-grid benchmark.

### Population B: Complete Knowledge-Base Outlier Suite ($N = 6$ Numeric KB Datasets)
- **Scope:** All Knowledge-Base outlier conditions combining Set 1 Main Grid (`[0.05, 0.10, 0.20, 0.30]`) and Set 2 Held-Out Severities (`[0.15, 0.25]`).
- **Datasets ($N=6$):** `banknote`, `churn`, `glass`, `optdigits`, `sonar`, `wine-quality`.
- **Condition Count:** $6 \times 6 \times 5 = 180$ condition runs (30 runs per dataset).
- **Use Case:** Complete assessment of KB outlier behavior across all tested severities.

### Population C: Set 3 Unseen Datasets ($n = 2$ Unseen Datasets)
- **Scope:** Completely unseen datasets evaluated on untouched test splits across main-grid outlier severities (`[0.05, 0.10, 0.20, 0.30]`).
- **Datasets ($n=2$):** `adult`, `letter`.
- **Condition Count:** $2 \times 4 \times 5 = 40$ condition runs (20 runs per dataset).
- **Use Case:** Descriptive assessment of domain transferability (strictly non-inferential).

### Population D: Full Experimental Universe with Outlier Data ($N = 8$ Datasets)
- **Scope:** All datasets in the platform that possess continuous numeric features and were evaluated under outlier noise.
- **Datasets ($N=8$):** 6 KB numeric datasets (`banknote`, `churn`, `glass`, `optdigits`, `sonar`, `wine-quality`) + 2 Unseen datasets (`adult`, `letter`).
- **Condition Count:** $180 \text{ (KB)} + 40 \text{ (Unseen)} = 220$ condition runs.
- **Use Case:** Global exploratory cross-dataset profiling (explicitly documenting that it combines 6 KB datasets with 2 unseen datasets).
