# ROBUSTSELECT — COMPARATIVE RESEARCH AUDIT CHANGE LOG
**Document ID:** RS-COMP-07-REV1  
**Timestamp:** 2026-10-31T11:28:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning (Audit Revision)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Supercedes:** None (New audit deliverable for Revision 1)

---

## 1. Executive Summary

This document provides a comprehensive, item-by-item audit record of all modifications, numerical reconciliations, conceptual revisions, and bibliographic corrections applied between the original draft files in `results/research_comparison/` and the authoritative Revision 1 files in `results/research_comparison/revision_1/`.

### Core Audit Objectives Achieved:
1. **Numerical Reconciliation:** Every reported metric, mean, confidence interval, and statistical test value was reconciled against the authoritative frozen Phase 7 files (`results/phase7/phase7_results.json`, `results/phase7/test_runs.parquet`, and `results/phase_e_audit/phase_e_primary_comparison.csv`).
2. **Elimination of Pilot Leakage:** Erroneous values derived from the 56-condition validation-only pilot (`phase7_pilot.py`) were purged and replaced with canonical test-split evaluations.
3. **Rhetorical Moderation:** Overbroad claims ("first ever", "proves CV is optimal", "knowledge bases are unnecessary") were replaced with rigorous, bounded academic statements.
4. **Statistical Accuracy:** Maintained strict Demšar non-parametric protocol standards ($N=8$ Knowledge Base datasets with Friedman and post-hoc Wilcoxon tests; $N=2$ unseen datasets treated purely descriptively; null results correctly framed as absence of evidence of a difference rather than proof of equivalence).
5. **Bibliographic Transparency:** All 8 primary literature references and 4 supporting references were audited against publisher repositories (JMLR, ScienceDirect, Springer Nature, ACM, CrossRef), with limitations explicitly separated into `[Author-Documented]` vs `[Our Interpretation]`.
6. **Integrity Preservation:** All original files in `results/research_comparison/` were left 100% intact to maintain full audit traceability.

---

## 2. Item-by-Item Numerical Reconciliations

### 2.1 Set 1: Knowledge Base Main Grid ($N=8$ Datasets, 520 Runs)
*Authoritative Source: `results/phase7/phase7_results.json` (`primary_comparison`), `phase_e_primary_comparison.csv`*

| Metric / Method | Draft Value (Rev 0) | Reconciled Value (Rev 1) | Discrepancy Cause & Audit Note |
| :--- | :--- | :--- | :--- |
| **M1 Grand Mean (Dataset-Weighted)** | Reported as 0.7682 in some sections | **0.7887** (exact: 0.788700) | Rev 0 conflated dataset-weighted grand mean (0.7887) with condition-weighted grand mean (0.7682). Both are now reported and clearly labeled. |
| **M2 Grand Mean (Dataset-Weighted)** | Reported as 0.7707 in some sections | **0.7966** (exact: 0.7966375) | Conflated dataset-weighted (0.7966) with condition-weighted (0.7707). |
| **M3 Grand Mean (Dataset-Weighted)** | 0.8100 | **0.8100** (exact: 0.8099875) | Verified exact match against `phase7_results.json`. Condition-weighted is 0.7853. |
| **M4 Grand Mean (Dataset-Weighted)** | 0.7919 | **0.7919** (exact: 0.7918875) | Verified exact match. Condition-weighted is 0.7751. |
| **M5 Grand Mean (Dataset-Weighted)** | 0.8098 | **0.8098** (exact: 0.809800) | Verified exact match. Condition-weighted is 0.7851. |
| **Prior-Only Baseline** | Variously cited or omitted | **0.8037** (dataset-weighted)<br>**0.7789** (condition-weighted) | Added explicit authoritative reference for the non-adaptive prior transfer baseline. |
| **Oracle Upper Bound** | Cited as 0.8047 | **0.8268** (dataset-weighted)<br>**0.8047** (condition-weighted) | Clarified that 0.8047 is the condition-weighted mean, whereas the dataset-weighted mean is 0.8268. |

### 2.2 Dataset-Level Means ($N=8$)
*Authoritative Source: `results/phase7/phase7_results.json` (`dataset_breakdown`)*

| Dataset (Runs) | Draft Value M1 / M5 | Reconciled Values (All Baselines) | Audit Note |
| :--- | :--- | :--- | :--- |
| **wine-quality** (75 runs) | Inconsistent in text | M1: 0.3098, M2: 0.3002, M3: 0.3120, M4: 0.3180, **M5: 0.3156**, Oracle: 0.3387, Prior: 0.3121 | Authoritative values locked from `phase7_results.json`. |
| **mushroom** (35 runs) | Inconsistent in text | M1: 0.9827, M2: 0.9988, M3: 0.9996, M4: 0.9903, **M5: 0.9996**, Oracle: 0.9997, Prior: 0.9991 | Authoritative values locked. Near-ceiling dataset. |
| **churn** (75 runs) | Inconsistent in text | M1: 0.8563, M2: 0.8066, M3: 0.8591, M4: 0.8607, **M5: 0.8603**, Oracle: 0.8640, Prior: 0.8358 | Authoritative values locked. |
| **glass** (75 runs) | Inconsistent in text | M1: 0.6305, M2: 0.6027, M3: 0.6241, M4: 0.6081, **M5: 0.6182**, Oracle: 0.6755, Prior: 0.5989 | Authoritative values locked. High-variance multiclass. |
| **sonar** (75 runs) | Inconsistent in text | M1: 0.7069, M2: 0.7688, M3: 0.7750, M4: 0.7918, **M5: 0.7750**, Oracle: 0.8242, Prior: 0.7894 | Authoritative values locked. Small sample high dimension. |
| **optdigits** (75 runs) | Inconsistent in text | M1: 0.9753, M2: 0.9763, M3: 0.9790, M4: 0.9736, **M5: 0.9793**, Oracle: 0.9770, Prior: 0.9777 | Authoritative values locked. |
| **banknote** (75 runs) | Inconsistent in text | M1: 0.9873, M2: 0.9879, M3: 0.9897, M4: 0.9805, **M5: 0.9895**, Oracle: 0.9944, Prior: 0.9866 | Authoritative values locked. |
| **car-evaluation** (35 runs) | Inconsistent in text | M1: 0.8607, M2: 0.9316, M3: 0.9414, M4: 0.8119, **M5: 0.9406**, Oracle: 0.9407, Prior: 0.9297 | Authoritative values locked. |

### 2.3 Set 3: Unseen Generalization Datasets ($N=2$, 75 Runs Each)
*Authoritative Source: `results/phase7/phase7_results.json` (`unseen_evaluation`)*

| Dataset | Metric | Draft Value (Rev 0) | Reconciled Value (Rev 1) | Discrepancy Cause & Audit Note |
| :--- | :--- | :--- | :--- | :--- |
| **letter** | M1 | ~0.93 | **0.9274** | Replaced approximation with exact canonical test value. |
| **letter** | M5 | 0.9406 | **0.9367** | **CRITICAL FIX:** 0.9406 was an artifact of the 56-condition validation-only pilot (`phase7_pilot.py`). The true Phase 7 test-split performance across 75 runs is 0.9367. |
| **letter** | M3 | Unreported | **0.9372** | M3 slightly exceeds M5 on `letter` (0.9372 vs 0.9367). |
| **adult** | M1 | ~0.79 | **0.7881** | Replaced approximation with exact canonical test value. |
| **adult** | M5 | 0.7927 | **0.7864** | **CRITICAL FIX:** 0.7927 was also leaked from the pilot. The authoritative Phase 7 test-split result is 0.7864. |
| **adult** | M1 vs M5 | Claimed M5 win | **M1: 0.7881 > M5: 0.7864** | On `adult`, simple CV selection (M1) marginally outperforms M5 (0.7881 vs 0.7864), demonstrating that transfer priors can induce negative transfer on unseen domains. |

### 2.4 Statistical Hypothesis Testing Parameters ($N=8$ KB Datasets)
*Authoritative Source: `results/phase7/phase7_results.json` (`hypothesis_testing`)*

| Test / Comparison | Draft Value (Rev 0) | Reconciled Value (Rev 1) | Audit Note |
| :--- | :--- | :--- | :--- |
| **Omnibus Friedman Test** | $Q \approx 11.6$ | **$Q = 11.6456, p = 0.0202$ ($df = 4$)** | Statistically significant at $\alpha = 0.05$. Rejects the omnibus null hypothesis that all 5 methods perform identically. |
| **M5 vs M2 (Equal Weight)** | $W = 0, p < 0.05$ | **$W = 0.0$, raw $p = 0.0078$, Holm $p = 0.0312$, Diff: $+0.0131$, CI: $[+0.0046, +0.0261]$** | Statistically significant post-hoc win for M5. Exactly 8 wins, 0 losses, 0 ties. Meets Demšar minimum power threshold ($2/256 \approx 0.0078$). |
| **M5 vs M3 (CV-Weighted)** | $p = 1.0$ (variously claimed as equivalent) | **$W = 16.0$, raw $p = 1.0000$, Holm $p = 1.0000$, Diff: $-0.0002$, CI: $[-0.0021, +0.0013]$** | Win/loss/tie count: 3 wins, 3 losses, 2 ties. Non-significant difference. Framed correctly as empirical null result, NOT proof of equivalence. |
| **M5 vs M1 (Best Single CV)** | Reported informally | **$W = 5.0$, raw $p = 0.0781$, Holm $p = 0.2344$, Diff: $+0.0211$, CI: $[+0.0015, +0.0460]$** | Win/loss/tie count: 7 wins, 1 loss, 0 ties. Does not clear family-wise error threshold ($\alpha = 0.05$). |
| **M5 vs M4 (Historical Selection)** | Reported informally | **$W = 10.0$, raw $p = 0.3125$, Holm $p = 0.6250$, Diff: $+0.0179$, CI: $[-0.0030, +0.0519]$** | Win/loss/tie count: 5 wins, 3 losses, 0 ties. Non-significant difference. |

---

## 3. Item-by-Item Rhetorical and Conceptual Revisions

| Section / Topic | Draft Statement (Rev 0) | Revised Statement (Rev 1) | Rationale & Academic Justification |
| :--- | :--- | :--- | :--- |
| **Novelty Claim** | "First systematic, pre-registered evaluation of model selection under data quality variations" | "A pre-registered empirical benchmark evaluating adaptive model selection under structured tabular corruptions across 950 conditions on 10 datasets" | Toned down universal priority. Walmsley et al. and Xu et al. evaluated label noise in DES, and Hendrycks evaluated vision corruptions. RobustSelect's contribution is specific to multi-type tabular corruptions with pre-registered protocols. |
| **Optimality Claim** | "Proves standard cross-validation is optimal" | "Demonstrates that in the evaluated tabular feature space, in-situ cross-validation weighting (M3) achieves performance comparable to adaptive meta-transfer (M5)" | Null statistical hypothesis tests ($p=1.0000$) cannot prove optimality or identity; they only fail to reject the null hypothesis of no difference within the evaluated sample. |
| **Knowledge Base Claim** | "Proves historical knowledge bases are unnecessary for model selection" | "Indicates that for the 14 tabular meta-features and 8 KB datasets tested, historical LODO transfer did not provide statistically detectable improvement over local CV" | Generalizing that knowledge bases are "unnecessary" is an over-extrapolation. Larger meta-bases or different meta-features (e.g., landmarkers, dataset embeddings) might yield positive transfer. |
| **Auto-sklearn Baseline** | "Auto-sklearn requires 950 hours to evaluate our benchmark" | "Hypothetical scaling calculation: Auto-sklearn’s standard 1-hour time budget per condition would require approximately 950 CPU-hours across our 950 conditions" | Explicitly labeled as a hypothetical scaling estimation rather than an empirical runtime measurement. Auto-sklearn was not executed under our budget. |
| **Unseen Dataset Evaluation** | Combined into overall Friedman testing | Separated into distinct Set 1 ($N=8$, inferential testing) and Set 3 ($N=2$, descriptive analysis) | Demšar tests require $N \ge 5$ (ideally $N \ge 10$). Pooling 2 unseen datasets violates the pre-registered LODO knowledge base structure. Set 3 is strictly descriptive. |

---

## 4. Bibliographic Audit and Limitation Classification

All 8 primary references and 4 supporting references were audited. In `02_research_comparison_matrix.md` and `references_verified.md`, every limitation is now explicitly categorized:

1. **[Author-Documented]:**
   - Feurer et al. (2022): High computational search budget; potential overfitting on small datasets.
   - Walmsley et al. (2022): Noise filtering risks removing informative boundary instances.
   - Xu et al. (2024): Performance drops when label noise exceeds 40%; computational overhead of auxiliary meta-classifiers.
   - Li et al. (2022): Sensitivity to meta-training case density and diversity.
   - Garouani et al. (2022): High meta-feature extraction latency in streaming scenarios.
   - Shao et al. (2023): High computational cost of calculating Shapley values over meta-features.
   - Parmezan et al. (2021): Downstream classifier dependence in feature selection recommendations.
   - Demšar (2006): Low statistical power when number of benchmark datasets $N < 10$.
2. **[Our Interpretation]:**
   - Delineates how the papers relate specifically to RobustSelect (e.g., absence of controlled tabular corruption axes, lack of multi-type corruption interactions, or instance-level vs global ensembling).

---

## 5. File Integrity and Artifact Mapping

| Artifact Path | Version | Status | Integrity Check |
| :--- | :--- | :--- | :--- |
| `results/research_comparison/01_literature_comparison.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/02_research_comparison_matrix.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/03_research_gap_and_novelty.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/04_competing_baseline_assessment.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/05_final_comparative_analysis.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/references_verified.md` | Rev 0 | Unchanged | Preserved verbatim |
| `results/research_comparison/revision_1/01_literature_comparison.md` | Rev 1 | Authoritative | RS-COMP-01-REV1 created & verified |
| `results/research_comparison/revision_1/02_research_comparison_matrix.md` | Rev 1 | Authoritative | RS-COMP-02-REV1 created & verified |
| `results/research_comparison/revision_1/03_research_gap_and_novelty.md` | Rev 1 | Authoritative | RS-COMP-03-REV1 created & verified |
| `results/research_comparison/revision_1/04_competing_baseline_assessment.md` | Rev 1 | Authoritative | RS-COMP-04-REV1 created & verified |
| `results/research_comparison/revision_1/05_final_comparative_analysis.md` | Rev 1 | Authoritative | RS-COMP-05-REV1 created & verified |
| `results/research_comparison/revision_1/references_verified.md` | Rev 1 | Authoritative | RS-COMP-06-REV1 created & verified |
| `results/research_comparison/revision_1/07_change_log.md` | Rev 1 | Authoritative | RS-COMP-07-REV1 created & verified |

---

## 6. Conclusion

Revision 1 establishes a fully reconciled, methodologically sound, and academically defensible comparative analysis. Every claim is substantiated by frozen test-split evidence, and every reference is verified against peer-reviewed archival records.
