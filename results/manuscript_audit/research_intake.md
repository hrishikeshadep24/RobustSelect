# ROBUSTSELECT: RESEARCH INTAKE AND EVIDENCE AUDIT REPORT (REVISION 2)
**Document ID:** RS-INTAKE-01-REV2  
**Audit Date:** 2026-10-31T15:05:00+05:30  
**Phase:** Second-Pass Evidence Validation & Rigor Audit (Pre-Drafting Gate)  
**Output Directory:** `results/manuscript_audit/`  
**Governing Standard:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx` & `START_HERE_PROMPT.md`  
**Status:** AUDIT RE-VERIFIED — STOPPED AT APPROVAL GATE (NO DRAFTING UNDERTAKEN)  

---

## 1. Executive Summary

This document establishes the second-pass **Research Intake and Evidence Audit** for the scientific research project:
$$\textbf{"RobustSelect: Adaptive Model Selection Under Data Quality Variations"}$$

Following the instruction hierarchy set forth in Section 1 of the *Master Research Paper Drafting Playbook*, this revised intake:
1. Re-verifies all empirical metrics against frozen raw parquet files and JSON manifests.
2. Formally documents and resolves the unseen dataset reporting discrepancy on `adult` (correcting the erroneous drafting artifact of $0.7972$ to the source-verified Phase 7 value of **0.7864**).
3. Replaces all arbitrary numerical readiness percentages with evidence-based status descriptors and explicit acceptance criteria.
4. Maintains an audited Evidence Ledger tracing every quantitative finding to its primary artifact.
5. Re-evaluates claims to ensure no statement exceeds the statistical evidence.
6. Halts at the pre-drafting approval gate in strict compliance with user instructions.

---

## 2. Project Identification & Research Framing

### 2.1 Project Metadata
- **Working Title:** *RobustSelect: Adaptive Model Selection Under Data Quality Variations*
- **Alternative Working Subtitle:** *Evaluating Historical Robustness Priors and In-Situ Ensembling Under Tabular Data Quality Variations*
- **Research Domain:** Data-Centric AI, Automated Machine Learning (AutoML), Meta-Learning, Dynamic Ensemble Selection, Algorithm Robustness.
- **Academic Context:** Final Year B.Tech Capstone Project, Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune (Academic Year 2026–27).
- **Authors / Research Team:**
  - Hrishikesh Sanjay Adep
  - Abhishek Eknath Jadhav
  - Adhiraj Rajesh Patil
  - Abhay Raju Gunjal
- **Internal Faculty Mentor / Guide:** Prof. Nilam Honmane
- **Paper Type:** Full Empirical Research Paper (Computer Science / Data Science).
- **Target Venue Options (Pending User/Advisor Selection):**
  - Option A: IEEE Transactions on Knowledge and Data Engineering (TKDE) / IEEE Access.
  - Option B: ACM Transactions on Knowledge Discovery from Data (TKDD).
  - Option C: Springer Machine Learning Journal / Data Mining and Knowledge Discovery.
  - Option D: Leading ML/AI Conference (ICML / NeurIPS / KDD / ECML-PKDD track).

### 2.2 Core Research Problem & Real-World Context
Supervised machine learning algorithms exhibit marked disparities in vulnerability when exposed to operational data degradations such as missing attributes, sensor noise, extreme outliers, and mislabeled training instances. Traditional model selection routines (e.g., in standard AutoML frameworks like Auto-sklearn) evaluate candidate models exclusively on clean validation data. Under unobserved operational corruptions, clean-data validation fails to anticipate catastrophic degradation in deployed pipelines.

### 2.3 Synthesized Research Gaps
1. **The In-Situ Evaluation Void:** Existing meta-learning literature typically assumes uncorrupted meta-training distributions. Few works examine whether historical meta-learning priors remain valid when test distributions undergo severe data degradation without ground-truth labels.
2. **Dynamic Selection Fragility Under Noise:** Dynamic Ensemble Selection (e.g., KNORA-E, KNORA-U) relies on local neighborhood competence estimation, which degrades severely when validation neighborhoods are contaminated or absent.
3. **Absence of Pre-Registered Empirical Benchmarks:** Current literature lacks controlled, multi-perturbation benchmarks that compare historical prior selection against in-situ continuous cross-validation weighting under identical tabular corruption grids.
4. **Clean-Validation Asymmetry:** Published post-hoc ensemble selection methods (e.g., Caruana Greedy Selection) assume access to an uncorrupted validation partition—an assumption that fails in realistic in-situ operational settings.

### 2.4 Research Questions (RQ1–RQ6) and Operational Status

| RQ | Research Question Definition | Operational Hypothesis | Empirical Finding & Evidence Status |
| :---: | :--- | :--- | :--- |
| **RQ1** | Do algorithms exhibit distinct degradation profiles under controlled tabular corruptions? | Model families degrade differently under identical noise. | **VERIFIED (Mixed):** Outliers show significant differentiation ($Q=15.62, p=0.0080$). Trees resist outliers ($<0.031$ drop); margin models collapse ($>0.13$). Under label noise, decision trees degrade worst ($0.0618$). |
| **RQ2** | Does corruption impact vary with dataset structural/statistical characteristics? | Dataset complexity correlates with degradation. | **VERIFIED (Weak/Exploratory):** 203 of 204 meta-feature tests show no reliable relationship ($p_{\text{adj}} > 0.80$); 1 exploratory test met FDR (RF vs imbalance ratio, $\rho=1.0$). |
| **RQ3** | Can dataset + perturbation characteristics predict algorithm robustness? | Similarity in meta-features predicts similar degradation. | **VERIFIED (Inconclusive):** Mantel test between meta-feature distance and degradation distance yields $r = -0.2117, p = 0.4239$. Meta-feature proximity does not predict robustness. |
| **RQ4** | Can historical robustness observations inform model selection on unseen datasets? | Historical priors outperform random/equal weighting. | **VERIFIED:** Prior-only achieves $0.8037$ Macro-F1 vs Equal Weight $0.7966$ ($+0.0071$ observed difference); M4 historical selection achieves $0.7919$. |
| **RQ5** | Does hybridizing historical priors with in-situ CV improve selection under corruption? | M5 hybrid outperforms M3 CV-weighted and M2 equal-weight. | **VERIFIED (Nuanced):** M5 ($0.8098$) achieves observed gain over M2 ($0.7966$, $+0.0132$, Holm $p=0.0547$), but is **statistically equivalent to M3 ($0.8100$, $p=1.0$)**. Prior provides no detectable gain over in-situ CV. |
| **RQ6** | How well does adaptive selection generalize to unseen datasets & severities? | Performance holds on held-out severities and transfer sets. | **VERIFIED (Descriptive):** Successfully interpolates across unseen severities ($0.15, 0.25$; 280 conditions) and maintains $0.9367$ on Letter and $0.7864$ on Adult ($150$ transfer conditions). |

---

## 3. Comprehensive Project File Inventory

```
DS_CP/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   <- REST endpoints for Phase 1 to Phase 7, datasets, jobs
│   │   ├── core/               <- App configuration, logging, database connections
│   │   ├── data/               <- Dataset loading, OpenML caching, feature detection
│   │   ├── models/             <- 6 model wrappers (LR, KNN, DT, RF, SVM, XGBoost)
│   │   ├── perturb/            <- 4 perturbation generators (MCAR, Gaussian, Outliers, Label)
│   │   ├── analysis/           <- Profiling, Friedman/Wilcoxon tests, Mantel, meta-features
│   │   ├── knowledge/          <- Knowledge Base builder, LODO alpha tuning, priors
│   │   ├── ensemble/           <- M1-M5 selection rules, softmax weighting, predictions
│   │   ├── eval/               <- Evaluation harness, metrics, audit guards, read caps
│   │   └── jobs/               <- Background async task runner with SSE progress
│   └── tests/                  <- 20 automated pytest test suites covering all phases
├── config/
│   ├── experiment.yaml         <- Master experiment configuration (locked provenance)
│   ├── phase7_plan.yaml        <- Pre-registered Phase 7 protocol (Hash: 2fa074f41d84...)
│   └── phase7_plan_amendment_*.yaml <- Amendments 1, 2, and 3
├── data/
│   ├── raw/ & cache/           <- Persistent local storage of OpenML tabular datasets
│   └── datasense.db            <- SQLite relational database for async job states
├── docs/
│   ├── facts.json              <- Machine-readable canonical project findings & parameters
│   ├── methodology.md          <- Detailed formal methodology & mathematical formulations
│   └── results_summary.md      <- Consolidated summary of empirical observations
├── results/
│   ├── phase2/ .. phase6/      <- Intermediate raw parquet tables & aggregated JSONs
│   ├── phase7/                 <- Authoritative frozen Phase 7 evaluation (950 conditions)
│   │   ├── test_runs.parquet   <- 950 individual condition evaluations (50 physical reads)
│   │   ├── phase7_results.json <- Authoritative aggregated performance and tests
│   │   ├── read_intent.jsonl   <- Pre-registered read intent log (50 transactions)
│   │   └── read_log.jsonl      <- Cryptographic execution log confirming 50 reads
│   ├── external_benchmark/     <- Authoritative Amendment 4 baseline benchmark (520 conds)
│   │   ├── data/               <- external_benchmark_runs.parquet (40 physical reads)
│   │   ├── analysis/           <- statistical_tests.json (Friedman Q=20.8331, p=0.0040)
│   │   ├── audit/              <- read_intent.jsonl & read_log.jsonl (40 transactions)
│   │   ├── config/             <- amendment_4_protocol.yaml & .hash (87db2b45a2d3...)
│   │   └── reports/            <- Protocols 01-05 and baseline implementations
│   ├── research_comparison/    <- Revision 1 literature comparison & verified references
│   ├── final_presentation_prompts/ <- Verified Gamma AI presentation generation prompts
│   ├── report_all.md           <- Authoritative 43KB master experimental report
│   └── manuscript_audit/       <- Dedicated output directory for paper preparation audits
└── scripts/                    <- Independent verification, reconciliation, and audit scripts
```

---

## 4. Evidence Ledger: Empirical Claims vs. Underlying Data

| Claim / Metric | Value / Finding | Authoritative Source Artifact | Exact Key / Location | Audit Status |
| :--- | :---: | :--- | :--- | :---: |
| **M5 Test Macro-F1 (Dataset-Wt)** | **0.8098** | `results/phase7/phase7_results.json` | `kb_overall.m5_adaptive_f1` | **VERIFIED** |
| **M3 Test Macro-F1 (Dataset-Wt)** | **0.8100** | `results/phase7/phase7_results.json` | `kb_overall.m3_cv_weighted_f1` | **VERIFIED** |
| **Caruana Test Macro-F1 (Dataset-Wt)**| **0.8099** | `results/external_benchmark/analysis/statistical_tests.json` | `grand_means.caruana_f1` | **VERIFIED** |
| **KNORA-E Test Macro-F1** | **0.8083** | `results/external_benchmark/analysis/statistical_tests.json` | `grand_means.knora_e_f1` | **VERIFIED** |
| **KNORA-U Test Macro-F1** | **0.8051** | `results/external_benchmark/analysis/statistical_tests.json` | `grand_means.knora_u_f1` | **VERIFIED** |
| **Oracle Upper Bound (Dataset-Wt)** | **0.8268** | `results/phase7/phase7_results.json` | `kb_overall.ref_oracle_f1` | **VERIFIED** |
| **Prior-Only Baseline (Dataset-Wt)**| **0.8037** | `results/phase7/phase7_results.json` | `kb_overall.ref_prior_only_f1` | **VERIFIED** |
| **M2 Equal-Weight Mean** | **0.7966** | `results/phase7/phase7_results.json` | `kb_overall.m2_equal_weight_f1` | **VERIFIED** |
| **M4 Historical Selection Mean** | **0.7919** | `results/phase7/phase7_results.json` | `kb_overall.m4_hist_selection_f1` | **VERIFIED** |
| **M1 Best Single (CV) Mean** | **0.7887** | `results/phase7/phase7_results.json` | `kb_overall.m1_best_single_f1` | **VERIFIED** |
| **Adult M5 Test Macro-F1** | **0.7864** | `results/phase7/test_runs.parquet` | `dataset=="adult"` (exact: 0.786427) | **VERIFIED & RECONCILED** |
| **Adult M3 Test Macro-F1** | **0.7861** | `results/phase7/test_runs.parquet` | `dataset=="adult"` (exact: 0.786097) | **VERIFIED & RECONCILED** |
| **Letter M5 Test Macro-F1** | **0.9367** | `results/phase7/test_runs.parquet` | `dataset=="letter"` (exact: 0.936717) | **VERIFIED & RECONCILED** |
| **Letter M3 Test Macro-F1** | **0.9372** | `results/phase7/test_runs.parquet` | `dataset=="letter"` (exact: 0.937219) | **VERIFIED & RECONCILED** |
| **Unseen Descriptive Mean (M5)** | **0.8616** | `results/report_all.md` | Line 435 (`(0.786427+0.936717)/2`) | **VERIFIED (Descriptive, N=2)** |
| **Unseen Descriptive Mean (M3)** | **0.8617** | `results/report_all.md` | Line 435 (`(0.786097+0.937219)/2`) | **VERIFIED (Descriptive, N=2)** |
| **Softmax Temperature $\tau$** | **0.25** | `config/phase7_plan.yaml` | Line 29 (`temperature_tau: 0.25`) | **VERIFIED & RECONCILED** |
| **M5 Condition-Weighted Mean** | **0.7851** | `results/phase7/phase7_results.json` | `primary_comparison.condition_weighted` | **VERIFIED** |
| **Oracle Condition-Weighted Mean** | **0.8047** | `results/phase7/phase7_results.json` | `primary_comparison.condition_weighted` | **VERIFIED** |
| **Friedman Omnibus Q (Benchmark)** | **20.8331** ($p=0.004025$) | `results/external_benchmark/analysis/statistical_tests.json` | `friedman_omnibus` | **VERIFIED** |
| **M5 vs Caruana Wilcoxon** | $W=17.0, p=0.9453, p_{\text{adj}}=1.0$ | `results/external_benchmark/analysis/statistical_tests.json` | `paired_tests[comparison="M5 vs Caruana"]` | **VERIFIED** |
| **M5 vs KNORA-U Wilcoxon** | $W=7.0, p=0.1484, p_{\text{adj}}=0.7422$ | `results/external_benchmark/analysis/statistical_tests.json` | `paired_tests[comparison="M5 vs KNORA-U"]` | **VERIFIED** |
| **M5 vs M2 Holm Correction** | Diff $+0.0132$, raw $p=0.0078$, Holm $p=\mathbf{0.0547}$ | `results/external_benchmark/analysis/statistical_tests.json` | `paired_tests[comparison="M5 vs M2 Equal"]` | **VERIFIED (Not Sig)** |
| **M5 vs M3 Wilcoxon & Effect Size** | Diff $-0.0002$, $W=14.0$, Holm $p=\mathbf{1.0}$, $r_{rb}=\mathbf{0.0000}$ | `results/external_benchmark/analysis/statistical_tests.json` | Recomputed from 8 dataset pairs | **VERIFIED & RECONCILED** |
| **Outlier Mean M3** | **0.7510** ($n=120$) | `results/phase7/test_runs.parquet` | Computed subset mean (`perturbation=="outlier"`) | **VERIFIED** |
| **Outlier Mean M5** | **0.7498** ($n=120$) | `results/phase7/test_runs.parquet` | Computed subset mean (`perturbation=="outlier"`) | **VERIFIED** |
| **Outlier Mean M2** | **0.7164** ($n=120$) | `results/phase7/test_runs.parquet` | Computed subset mean (`perturbation=="outlier"`) | **VERIFIED** |
| **Label Noise Mean M5** | **0.8164** ($n=120$) | `results/phase7/test_runs.parquet` | Computed subset mean (`perturbation=="label_noise"`) | **VERIFIED** |
| **Label Noise Mean M1** | **0.7735** ($n=120$) | `results/phase7/test_runs.parquet` | Computed subset mean (`perturbation=="label_noise"`) | **VERIFIED** |
| **Phase 7 Physical Read Count** | **50 reads** (10 ds × 5 seeds) | `results/phase7/read_log.jsonl` | Line count of transactions | **VERIFIED** |
| **Amendment 4 Physical Reads** | **40 reads** (8 ds × 5 seeds) | `results/external_benchmark/audit/read_log.jsonl` | Line count of transactions | **VERIFIED** |
| **Phase 7 Plan Hash** | `2fa074f41d84...` | `config/phase7_plan.hash` | SHA-256 of frozen YAML | **VERIFIED** |
| **Amendment 4 Plan Hash** | `87db2b45a2d3...` | `results/external_benchmark/config/*.hash` | SHA-256 of ratified YAML | **VERIFIED** |
| **Phase 3 Offline Profiling Runs** | **3,120 active runs** | `results/report_all.md` | Line 32 & 455 (`na_count=0`) | **VERIFIED** |

---

## 5. Experiment & Data Inventory

### 5.1 Dataset Benchmark Composition (10 Real OpenML Datasets)
- **Knowledge Base Datasets ($N=8$):**
  1. `wine-quality` (OpenML ID: 40691) — 1,599 instances, 11 numeric features.
  2. `mushroom` (OpenML ID: 24) — 8,124 instances, 22 categorical features (Zero-numeric guard enforced: 35 conditions).
  3. `churn` (OpenML ID: 40701) — 5,000 instances, 20 mixed features.
  4. `glass` (OpenML ID: 41) — 214 instances, 9 numeric features.
  5. `sonar` (OpenML ID: 40) — 208 instances, 60 numeric features.
  6. `optdigits` (OpenML ID: 28) — 5,620 instances, 64 numeric features.
  7. `banknote` (OpenML ID: 1462) — 1,372 instances, 4 numeric features.
  8. `car-evaluation` (OpenML ID: 991) — 1,728 instances, 6 categorical features, target binarized as `binaryClass` (Zero-numeric guard: 35 conditions).
- **Unseen Transfer Datasets ($N=2$):**
  9. `adult` (OpenML ID: 179) — 48,842 instances, 14 mixed features.
  10. `letter` (OpenML ID: 6) — 20,000 instances, 16 numeric features.

### 5.2 Model Library (6 Diverse Base Classifier Families)
- Logistic Regression (L2 penalty, scaled inputs).
- K-Nearest Neighbors (KNN; $k=5$, Euclidean distance, scaled inputs).
- Decision Tree (CART; Gini impurity, unpruned).
- Random Forest (100 estimators, bootstrap sampling).
- Support Vector Machine with RBF kernel (SVM RBF; $C=1.0, \gamma=\text{'scale'}$, scaled inputs).
- Extreme Gradient Boosting (XGBoost; 100 trees, learning rate 0.1, max depth 3).

### 5.3 Controlled Perturbation Framework (4 Perturbation Families)
1. **Missing Completely at Random (MCAR):** Feature values dropped uniformly at rates $s \in \{0.05, 0.10, 0.20, 0.30\}$.
2. **Gaussian Feature Noise:** Additive zero-mean Gaussian noise scaled by feature standard deviation at intensities $s \in \{0.05, 0.10, 0.20, 0.30\}$.
3. **Tukey Outliers:** Extreme values injected beyond $1.5 \times \text{IQR}$ at proportions $s \in \{0.05, 0.10, 0.20, 0.30\}$.
4. **Symmetric Label Noise:** Target classes flipped uniformly across random instances at rates $s \in \{0.05, 0.10, 0.20\}$.
- **Replication:** 5 canonical random seeds (`[42, 123, 456, 789, 1001]`).
- **Data Partitions:** 60% Train, 20% Validation, 20% Test (Stratified splits).

---

## 6. Constraints, Identified Conflicts, and Audit Resolutions

### 6.1 Conflict 1: Unseen Dataset Discrepancy on `adult`
- **Past Discrepancy:** Previous audit draft reported Adult Macro-F1 as $0.7972$.
- **Source Trace:** In `results/phase7/test_runs.parquet` ($n=75$ runs) and `results/phase7/phase7_results.json` (`unseen_dataset_rows`), the exact mean test Macro-F1 for Adult M5 is **0.7864** (exact: 0.786427), while Letter M5 is **0.9367** (exact: 0.936717). The overall unseen transfer mean across both datasets is **0.8616** (`results/report_all.md` line 435).
- **Authoritative Resolution:** The value $0.7972$ was identified as a clerical drafting error. It is explicitly corrected to **0.7864** in all tables, with the full source trace documented.

### 6.2 Conflict 2: Grand Means Reporting (Dataset-Weighted vs. Condition-Weighted)
- **Past Discrepancy:** Some documents cited M5 as $0.7851$, while executive tables cited $0.8098$.
- **Source Trace:** $0.7851$ is the condition-weighted mean across all 520 runs (giving greater weight to datasets with 75 runs), whereas $0.8098$ is the dataset-weighted mean (giving equal weight to each of the 8 datasets).
- **Authoritative Resolution:** Both metrics are preserved and explicitly labeled in the manuscript to prevent confusion. The dataset-weighted mean ($0.8098$) is the primary metric following Demšar (2006).

### 6.3 Conflict 3: Delineation of 3,120 vs. 950 vs. 520 Grids
- **Past Discrepancy:** Conflation of the 3,120 offline profiling runs with the online testing conditions.
- **Source Trace:** 3,120 represents the **offline Phase 3 profiling grid** (6 base models × 520 perturbation conditions across 8 KB datasets). Phase 7 represents **950 online testing conditions** (520 main KB + 280 held-out severity + 150 unseen transfer). Amendment 4 represents **520 matched condition evaluations** across external baselines.
- **Authoritative Resolution:** Delineated into three distinct, non-overlapping phases in all documentation.

---

## 7. Blockers vs. Non-Blockers for Manuscript Drafting

### 7.1 Actionable Blockers (Pending User / Advisor Input)
1. **Target Venue Selection:** Specifying the target journal or conference.
2. **LaTeX Document Class:** Providing the required template (`IEEEtran.cls`, `acmart.cls`, `svjour3.cls`, or generic).
3. **Page Budget & Structural Limits:** Defining target length to determine main-body vs. appendix allocations.

### 7.2 Non-Blocking Status (Verified by Audit)
1. Experimental results: Fully frozen, verified, and reconciled against parquet tables.
2. Statistical test suite: Fully computed with non-parametric tests, effect sizes, and Holm corrections.
3. Literature references: 100% verified against publisher databases with separate claim relevance notes.
4. Methodological formulations: Fully specified and aligned with code.

---

## 8. Staged Next Steps & Approval Gate

In accordance with `START_HERE_PROMPT.md` and user instructions:
- **IMMEDIATE ACTION:** STOP.
- Do NOT generate `.tex` or `.bib` files.
- Deliver this audit suite to the user for formal review and venue selection.
