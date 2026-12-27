# ROBUSTSELECT: FIGURE AND TABLE SPECIFICATION PLAN
**Document ID:** RS-FIG-TAB-PLAN-03  
**Target Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Authors:** Hrishikesh Sanjay Adep, Abhishek Eknath Jadhav, Adhiraj Rajesh Patil, Abhay Raju Gunjal  
**Faculty Guide / Mentor:** Prof. Nilam Honmane  
**Institution:** Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune  
**Document Status:** MASTER VISUAL & TABULAR SPECIFICATION  
**Governing Standard:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx` (Section 8: Figures, Diagrams, and Tables)  

---

## 1. Executive Summary

This document provides the complete structural specification for all tables and figures planned for the **RobustSelect** manuscript. Following Section 8 of the *Master Playbook*:
- Every table and figure traces directly to immutable raw parquet tables or aggregated JSON manifests in `results/`.
- All tables feature fully boxed borders (`|---|---|`) and tabular numeric alignment.
- All plots feature accessible, colorblind-safe palettes, explicit axis bounds (ensuring the Oracle bar at $0.8268$ is never clipped), and non-zero baseline scales.
- Dataset-weighted means and condition-weighted means are strictly segregated into separate tables or columns.

---

## 2. Master Table Specifications

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 MASTER TABLE INVENTORY                                 │
├───────┬────────────────────────────────────────────┬─────────┬─────────────────────────┤
│ Table │ Table Title                                │ Section │ Primary Data Source     │
├───────┼────────────────────────────────────────────┼─────────┼─────────────────────────┤
│ Tab 1 │ Benchmark Dataset Provenance & Attributes  │ Sec 6.1 │ data/manifest.json      │
│ Tab 2 │ Candidate Classifier Library Architecture  │ Sec 6.2 │ config/experiment.yaml  │
│ Tab 3 │ Controlled Perturbation Grid Parameters    │ Sec 6.3 │ config/phase7_plan.yaml │
│ Tab 4 │ Master Benchmark Performance Scorecard     │ Sec 7.3 │ statistical_tests.json  │
│ Tab 5 │ Dataset-Level Performance Breakdown (N=8)  │ Sec 7.3 │ statistical_tests.json  │
│ Tab 6 │ Perturbation-Specific Robustness Breakdown │ Sec 7.1 │ test_runs.parquet       │
│ Tab 7 │ Demšar Non-Parametric Hypothesis Battery   │ Sec 7.3 │ statistical_tests.json  │
│ Tab 8 │ Held-Out Severity Evaluation (280 Conds)   │ Sec 7.4 │ phase7_results.json     │
│ Tab 9 │ Unseen Dataset Transfer Evaluation (N=2)   │ Sec 7.4 │ test_runs.parquet       │
│ Tab 10│ Methodological Asymmetry Comparison Matrix │ Sec 5.4 │ protocol_03b.md         │
└───────┴────────────────────────────────────────────┴─────────┴─────────────────────────┘
```

---

### Table 1: Benchmark Dataset Provenance & Structural Attributes
- **Placement:** Section 6 (Experimental Setup).
- **Purpose:** Documents the structural characteristics, feature distributions, target classes, and OpenML IDs for all 10 evaluated datasets, noting categorical guard enforcement.
- **Source Artifact:** `docs/facts.json`, OpenML registry.
- **Draft Schema:**

| Dataset Name | Domain / Task | Instances ($N$) | Features ($D$) | Numeric | Categorical | Classes ($C$) | OpenML ID | Categorical Guard? | Role |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `wine-quality` | Physicochemical wine test | 1,599 | 11 | 11 | 0 | 6 | 40691 | No | Knowledge Base |
| `mushroom` | Agaricus species edible/poison| 8,124 | 22 | 0 | 22 | 2 | 24 | **Yes (35 conds)** | Knowledge Base |
| `churn` | Telecom customer churn | 5,000 | 20 | 16 | 4 | 2 | 40701 | No | Knowledge Base |
| `glass` | Forensic glass identification | 214 | 9 | 9 | 0 | 6 | 41 | No | Knowledge Base |
| `sonar` | Submarine mine vs. rock | 208 | 60 | 60 | 0 | 2 | 40 | No | Knowledge Base |
| `optdigits` | Optical handwritten digits | 5,620 | 64 | 64 | 0 | 10 | 28 | No | Knowledge Base |
| `banknote` | Authentic vs. forged banknotes | 1,372 | 4 | 4 | 0 | 2 | 1462 | No | Knowledge Base |
| `car-evaluation`| Vehicle acceptability rating | 1,728 | 6 | 0 | 6 | 2 (`binClass`) | 991 | **Yes (35 conds)** | Knowledge Base |
| `adult` | Census income prediction | 48,842 | 14 | 6 | 8 | 2 | 179 | Isolated | Unseen Transfer |
| `letter` | Capital letter font recognition | 20,000 | 16 | 16 | 0 | 26 | 6 | Isolated | Unseen Transfer |

---

### Table 2: Candidate Base Classifier Library Architecture
- **Placement:** Section 5 (Methodology) / Section 6 (Experimental Setup).
- **Purpose:** Specifies the 6 model families, core hyperparameters, scaling rules, and rationale for diversity.
- **Source Artifact:** `backend/app/models/`, `config/experiment.yaml`.
- **Draft Schema:**

| Algorithm ID | Algorithm Family | Implementation / Wrapper | Key Hyperparameters | Preprocessing Scaler Applied | Diversity Function |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `logistic_regression`| Linear / Margin | `sklearn.linear_model.LogisticRegression` | $L_2$ penalty, $C=1.0$, `lbfgs` | StandardScaler | Linear boundary baseline |
| `knn` | Distance-based Instance | `sklearn.neighbors.KNeighborsClassifier` | $k=5$, Euclidean metric, uniform weights | StandardScaler | Non-parametric local density |
| `decision_tree` | Non-parametric Tree | `sklearn.tree.DecisionTreeClassifier` | Gini impurity, unpruned, `min_samples_split=2`| None (Scale invariant) | Axis-aligned single partitioner |
| `random_forest` | Bagged Ensemble | `sklearn.ensemble.RandomForestClassifier` | 100 estimators, bootstrap=True, max_features='sqrt'| None (Scale invariant) | Variance reduction ensemble |
| `svm_rbf` | Kernel Margin | `sklearn.svm.SVC` | $C=1.0$, RBF kernel, $\gamma=\text{'scale'}$, probability=True | StandardScaler | Non-linear geometric margin |
| `xgboost` | Boosted Ensemble | `xgboost.XGBClassifier` | 100 trees, learning_rate=0.1, max_depth=3, subsample=0.8 | None (Scale invariant) | Bias reduction ensemble |

---

### Table 3: Controlled Perturbation Grid Parameters
- **Placement:** Section 4 (Problem Formulation) / Section 6 (Experimental Setup).
- **Purpose:** Formally specifies the 4 canonical corruption families, mathematical perturbation operators, severity intensities, and seeds.
- **Source Artifact:** `config/phase7_plan.yaml`, `backend/app/perturb/`.

| Perturbation Family | Type | Mathematical Operator | Canonical Severities ($s$) | Held-Out Severities ($s$) | Active Seeds | Excluded Datasets |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Missingness (MCAR)** | Feature | $x_{ij} \to \text{NaN}$ with probability $s$ | $\{0.05, 0.10, 0.20, 0.30\}$ | $\{0.15, 0.25\}$ | 5 seeds | None (All 10 datasets) |
| **Gaussian Noise** | Feature | $\tilde{x}_{ij} = x_{ij} + \mathcal{N}(0, (s \cdot \sigma_j)^2)$ | $\{0.05, 0.10, 0.20, 0.30\}$ | $\{0.15, 0.25\}$ | 5 seeds | `mushroom`, `car-evaluation` |
| **Tukey Outliers** | Feature | $\tilde{x}_{ij} \sim \text{Extremes}(\pm 1.5 \cdot \text{IQR})$ | $\{0.05, 0.10, 0.20, 0.30\}$ | $\{0.15, 0.25\}$ | 5 seeds | `mushroom`, `car-evaluation` |
| **Label Noise** | Target | $\tilde{y}_i \sim \text{Uniform}(\mathcal{Y} \setminus \{y_i\})$ with prob $s$| $\{0.05, 0.10, 0.20\}$ | $\{0.15, 0.25\}$ | 5 seeds | None (All 10 datasets) |

---

### Table 4: Master Headline Performance Scorecard (520 Matched KB Conditions)
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Presents the primary performance comparison across all 10 evaluated strategies. Segregates dataset-weighted means from condition-weighted means.
- **Source Artifact:** `results/external_benchmark/analysis/statistical_tests.json`, `results/phase7/phase7_results.json`.

| Rank | Method Key | Selection Strategy | Validation Access Privilege | Dataset-Weighted Macro-F1 | Condition-Weighted Macro-F1 | Win / Loss vs. M5 (KB) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| — | **Oracle Ceiling\***| Optimal Model per Condition | Test Split Oracle (Cheating) | **0.8268** | 0.8047 | 8W – 0L |
| 1 | **M3** | Softmax In-Situ CV Ensemble ($\tau=0.25$) | Corrupted Train (3-CV) | **0.8100** | 0.7853 | 4W – 3L – 1T |
| 2 | **Caruana** | Forward Greedy Selection ($B=20$) | Clean Validation (20%) | **0.8099** | 0.7848 | 3W – 5L |
| 3 | **M5** | RobustSelect Adaptive Hybrid ($\tau=0.25$)| Corrupted Train + Prior | **0.8098** | 0.7851 | Reference |
| 4 | **KNORA-E** | Dynamic Oracle Eliminate ($k=7$) | Clean Validation (20%) | **0.8083** | 0.7831 | 4W – 4L |
| 5 | **KNORA-U** | Dynamic Oracle Union ($k=7$) | Clean Validation (20%) | **0.8051** | 0.7801 | 2W – 6L |
| 6 | **Prior-Only** | Historical Meta-Prior (Agnostic) | Historical Knowledge Base | **0.8037** | 0.7789 | 1W – 7L |
| 7 | **M2** | Equal-Weight Uniform Voting ($w=1/6$) | None (Static) | **0.7966** | 0.7707 | 0W – 8L |
| 8 | **M4** | Historical Best (Li et al. inspired) | Historical Knowledge Base | **0.7919** | 0.7751 | 3W – 5L |
| 9 | **M1** | Best Single Model (Argmax CV) | Corrupted Train (3-CV) | **0.7887** | 0.7682 | 1W – 7L |

*\*Oracle is a theoretical upper bound, not an operational selection method.*

---

### Table 5: Dataset-Level Performance Breakdown ($N=8$ Knowledge Base Datasets)
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Full performance matrix showing Macro-F1 across all 8 datasets, enabling granular inspection of high-variance vs. stable domains.
- **Source Artifact:** `results/external_benchmark/analysis/statistical_tests.json` (`dataset_rows`).

| Dataset Name | Runs | M1 Single | M2 Equal | M3 CV-Wt | M4 Hist | M5 Hybrid | KNORA-E | KNORA-U | Caruana | Prior-Only | Oracle |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **wine-quality** | 75 | 0.3098 | 0.3002 | 0.3120 | 0.3180 | **0.3156** | 0.3125 | 0.3042 | 0.3102 | 0.3121 | 0.3387 |
| **mushroom** | 35 | 0.9827 | 0.9988 | 0.9996 | 0.9903 | **0.9996** | 0.9996 | 0.9991 | 0.9993 | 0.9991 | 0.9997 |
| **churn** | 75 | 0.8563 | 0.8066 | 0.8591 | 0.8607 | **0.8603** | 0.8440 | 0.8384 | 0.8613 | 0.8358 | 0.8640 |
| **glass** | 75 | 0.6305 | 0.6027 | 0.6241 | 0.6081 | **0.6182** | 0.6138 | 0.6169 | 0.6181 | 0.5989 | 0.6755 |
| **sonar** | 75 | 0.7069 | 0.7688 | 0.7750 | 0.7918 | **0.7750** | 0.7798 | 0.7773 | 0.7719 | 0.7894 | 0.8242 |
| **optdigits** | 75 | 0.9753 | 0.9763 | 0.9790 | 0.9736 | **0.9793** | 0.9773 | 0.9778 | 0.9784 | 0.9777 | 0.9770 |
| **banknote** | 75 | 0.9873 | 0.9879 | 0.9897 | 0.9805 | **0.9895** | 0.9951 | 0.9903 | 0.9926 | 0.9866 | 0.9944 |
| **car-evaluation** | 35 | 0.8607 | 0.9316 | 0.9414 | 0.8119 | **0.9406** | 0.9443 | 0.9370 | 0.9478 | 0.9297 | 0.9407 |
| **Dataset Grand Mean**| 520 | **0.7887** | **0.7966** | **0.8100** | **0.7919** | **0.8098** | **0.8083** | **0.8051** | **0.8099** | **0.8037** | **0.8268** |

---

### Table 6: Perturbation-Specific Robustness Breakdown ($n=120$ Conditions per Family)
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Answers RQ1 by showing that uniform ensembling collapses under extreme outliers while continuous ensembling maintains resilience.
- **Source Artifact:** `results/phase7/test_runs.parquet` (`df['perturbation'] == ...`).

| Perturbation Family | Conditions ($n$) | M1 Single | M2 Equal | M3 CV-Wt | M4 Hist | M5 Hybrid | Prior-Only | Oracle | Key Empirical Finding |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Tukey Outliers** | 120 | 0.7447 | 0.7164 | **0.7510** | 0.7484 | **0.7498** | 0.7335 | 0.7659 | M2 collapses; continuous weighting preserves robustness. |
| **Label Noise** | 120 | 0.7735 | 0.8016 | **0.8162** | 0.7848 | **0.8164** | 0.8116 | 0.8248 | M5 outperforms single model M1 by **+0.0429** Macro-F1. |
| **Gaussian Noise** | 120 | 0.7503 | 0.7495 | **0.7594** | 0.7674 | **0.7597** | 0.7573 | 0.7875 | Tree ensembles demonstrate top resilience ($<0.01$ drop). |
| **MCAR Missingness** | 160 | 0.7954 | 0.8041 | **0.8073** | 0.7935 | **0.8072** | 0.8047 | 0.8316 | Continuous weighting provides consistent $+0.012$ gain. |

---

### Table 7: Demšar Non-Parametric Hypothesis Testing Battery
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Answers RQ4 and RQ5 under strict Demšar standards, reporting Wilcoxon $W$, raw $p$, rank-biserial effect sizes, 95% CIs, and step-down Holm-Bonferroni adjusted $p$-values.
- **Source Artifact:** `results/external_benchmark/analysis/statistical_tests.json`.

| Comparison | Mean Diff ($\bar{d}$) | Win / Loss / Tie | Wilcoxon $W$ | Raw $p$-value | Rank-Biserial $r_{rb}$ | 95% Bootstrap CI | Holm Rank ($\times k$) | Holm $p$-value | Statistical Conclusion |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **M5 vs. M2 Equal** | **$+0.0132$** | 8W – 0L – 0T | 0.0 | 0.007812 | $+1.0000$ | $[+0.0045, +0.0260]$ | 1st ($\times 7$) | **0.0547** | **Not statistically significant at $\alpha = 0.05$** |
| **M5 vs. M1 Single**| **$+0.0211$** | 7W – 1L – 0T | 5.0 | 0.078125 | $+0.7222$ | $[+0.0015, +0.0435]$ | 2nd ($\times 6$) | **0.4688** | Inconclusive after correction |
| **M5 vs. KNORA-U** | **$+0.0046$** | 6W – 2L – 0T | 7.0 | 0.148438 | $+0.6111$ | $[+0.0001, +0.0101]$ | 3rd ($\times 5$) | **0.7422** | Inconclusive after correction |
| **M5 vs. M4 Hist** | **$+0.0179$** | 5W – 3L – 0T | 10.0 | 0.312500 | $+0.4444$ | $[-0.0027, +0.0513]$ | 4th ($\times 4$) | **1.0000** | Inconclusive after correction |
| **M5 vs. Caruana** | **$-0.0002$** | 5W – 3L – 0T | 17.0 | 0.945312 | $+0.0556$ | $[-0.0028, +0.0023]$ | 5th ($\times 3$) | **1.0000** | Statistically indistinguishable |
| **M5 vs. KNORA-E** | **$+0.0015$** | 4W – 4L – 0T | 18.0 | 1.000000 | $0.0000$ | $[-0.0026, +0.0062]$ | 6th ($\times 2$) | **1.0000** | Statistically indistinguishable |
| **M5 vs. M3 CV-Wt**| **$-0.0002$** | 3W – 4L – 1T | 14.0 | 1.000000 | **$0.0000$** | $[-0.0022, +0.0013]$ | 7th ($\times 1$) | **1.0000** | Statistically indistinguishable |

---

### Table 8: Held-Out Severity Evaluation (280 Conditions)
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Answers RQ6 by evaluating interpolation robustness across intermediate severities $s \in \{0.15, 0.25\}$.
- **Source Artifact:** `results/phase7/phase7_results.json` (`heldout_overall`).

| Method Identifier | Selection Paradigm | Mean Macro-F1 (Severities 0.15 & 0.25) | Delta vs. Oracle | Interpolation Stability Finding |
| :--- | :--- | :---: | :---: | :--- |
| **Oracle Ceiling** | Upper Bound | 0.8139 | Reference | Theoretical upper bound |
| **M3 CV-Weighted** | In-situ Continuous CV | **0.7963** | $-0.0176$ | Tracks intermediate noise smoothly |
| **M5 RobustSelect** | Hybrid Adaptive Blend | **0.7961** | $-0.0178$ | Preserves parity with M3 ($0.7961$ vs $0.7963$) |
| **Prior-Only** | Historical Meta-Prior | 0.7879 | $-0.0260$ | Discrete prior exhibits slight baseline decay |
| **M2 Equal-Weight** | Uniform Voting (1/6) | 0.7816 | $-0.0323$ | Penalized by corrupted outlier models |
| **M4 Historical** | Historical Best Single | 0.7801 | $-0.0338$ | Single model selection exhibits high variance |
| **M1 Best Single** | In-Situ Argmax CV | 0.7758 | $-0.0381$ | Highest degradation among all methods |

---

### Table 9: Unseen Dataset Transfer Evaluation (150 Conditions) — DESCRIPTIVE ($N=2$)
- **Placement:** Section 7 (Empirical Results).
- **Purpose:** Answers RQ6 by evaluating zero-shot cross-domain transfer to completely unseen datasets using pre-frozen global prior $P_{\text{global}}$ and frozen $\alpha^* = 0.25$.
- **Source Artifact:** `results/phase7/test_runs.parquet`, `results/report_all.md` lines 400 & 435.

| Unseen Dataset | Runs | M1 Single | M2 Equal | M3 CV-Wt | M4 Hist | M5 Hybrid | Prior-Only | Oracle | Detailed Lineage & Arithmetic |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **adult** (ID: 179) | 75 | 0.7881 | 0.7829 | 0.7861 | 0.7886 | **0.7864** | 0.7831 | 0.7889 | Exact parquet means: M3 = $0.786097$, M5 = $0.786427$. Reconciled. |
| **letter** (ID: 6) | 75 | 0.9274 | 0.9235 | 0.9372 | 0.9249 | **0.9367** | 0.9325 | 0.9303 | Exact parquet means: M3 = $0.937219$, M5 = $0.936717$. Reconciled. |
| **Descriptive Mean ($N=2$)** | 150 | **0.8578** | **0.8532** | **0.8617** | **0.8567** | **0.8616** | **0.8578** | **0.8596** | Exact arithmetic: M3 = $\frac{0.786097 + 0.937219}{2} = \mathbf{0.8617}$; M5 = $\frac{0.786427 + 0.936717}{2} = \mathbf{0.8616}$. |

---

### Table 10: Methodological Asymmetry Comparison Matrix
- **Placement:** Section 5 (Methodology) / Section 8 (Discussion).
- **Purpose:** Explicitly documents the three architectural and data access asymmetries between proposed in-situ methods and external baselines.
- **Source Artifact:** `results/external_benchmark/reports/03b_methodological_asymmetry.md`.

| Methodological Dimension | RobustSelect (M5) & M3 | Caruana Greedy Selection | KNORA-E & KNORA-U |
| :--- | :--- | :--- | :--- |
| **Validation Data Split** | **Corrupted Training Folds (In-Situ)** | **Uncorrupted Clean Validation (20%)** | **Uncorrupted Clean Validation (20%)** |
| **Validation Cleanliness Assumption**| None (Operates on dirty inputs) | Strict clean oracle required | Strict clean oracle required |
| **Aggregation Level** | Corpus-level global weight vector | Corpus-level global weight vector | Query-level instance-specific ensemble |
| **Model Weighting Mechanism** | Continuous softmax temperature ($\tau=0.25$)| Discrete integer bagging ($B=20$) | Discrete subset voting (0 or count) |
| **Candidate Pruning** | All 6 models retained ($w_m > 0$) | Non-selected models get $w_m = 0$ | Incompetent models get $w_m = 0$ |
| **Historical Knowledge Transfer**| Pre-trained offline meta-prior ($P_{\text{global}}$)| None | None |

---

## 3. Master Figure Specifications

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 MASTER FIGURE INVENTORY                                │
├───────┬────────────────────────────────────────────┬─────────┬─────────────────────────┤
│ Figure│ Figure Caption                             │ Section │ Visualization Type      │
├───────┼────────────────────────────────────────────┼─────────┼─────────────────────────┤
│ Fig 1 │ RobustSelect Architectural Workflow & Firewalls│ Sec 5.1 │ Vector Dataflow Diagram │
│ Fig 2 │ Base Classifier Degradation Profiles per Pert.│ Sec 7.1 │ Grouped Vulnerability Bars│
│ Fig 3 │ Master Comparative Headline Bar Chart      │ Sec 7.3 │ Extended Horizontal Bar │
│ Fig 4 │ Demšar Critical Difference Rank Diagram    │ Sec 7.3 │ Critical Difference Axis│
│ Fig 5 │ Sensitivity of Alpha Blending Parameter    │ Sec 7.4 │ Line Chart across Folds │
└───────┴────────────────────────────────────────────┴─────────┴─────────────────────────┘
```

---

### Figure 1: RobustSelect Architectural Workflow & Cryptographic Firewalls
- **Placement:** Section 5 (Methodology).
- **Type:** Clear vector system architecture and dataflow diagram.
- **Elements:**
  1. Offline Knowledge Base Construction (Phase 3: 3,120 profiling runs $\to$ Phase 5: $P_{\text{global}}$).
  2. Data Ingestion & Feature Detection (real-time).
  3. Anti-Leakage Partition Firewall (Stratified 60% Train, 20% Val, 20% Test; write-ahead intent logging; 50/40 physical read caps).
  4. In-Situ 3-Fold Cross-Validation on Corrupted Training Data ($\tau = 0.25 \to \hat{v}$).
  5. Hybrid Adaptive Weighting Engine ($w_m = \alpha^* P_{\text{global}} + (1 - \alpha^*) \hat{v}$).
  6. Final Test Prediction & Evaluation.

---

### Figure 2: Algorithmic Degradation Profiles per Perturbation Family
- **Placement:** Section 7 (Empirical Results).
- **Type:** Grouped vertical bar chart (6 algorithms × 4 perturbations) showing mean Macro-F1 drop $\Delta$.
- **Source Artifact:** `results/report_all.md` lines 38–64.
- **Visual Design Rules:**
  - Colorblind-safe palette (LR: Blue `#3B82F6`, KNN: Purple `#8B5CF6`, DT: Amber `#F59E0B`, RF: Green `#10B981`, SVM: Pink `#EC4899`, XGB: Dark Rose `#BE185D`).
  - Highlights tree resilience under outliers (drops $\le 0.0309$) and distance/margin collapse (drops $\ge 0.1329$).
  - Highlights decision tree vulnerability under label noise (drop $0.0618$).

---

### Figure 3: Master Comparative Performance Bar Chart (Unclipped Horizontal Bars)
- **Placement:** Section 7 (Empirical Results).
- **Type:** Clean horizontal bar chart displaying all 10 evaluated methods across the 520 matched KB conditions.
- **Source Artifact:** `results/external_benchmark/analysis/statistical_tests.json` (`grand_means`).
- **Formatting Constraint:**
  - **Horizontal X-axis range strictly from 0.0 to 1.0 (with ticks at `[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]`).**
  - Bar widths scale proportionally so that Oracle ($0.8268$) maintains comfortable breathing room and is **never visually clipped** at the chart border.
  - Value labels displayed immediately to the right of each bar: Oracle ($0.8268$), M3 ($0.8100$), Caruana ($0.8099$), M5 ($0.8098$), KNORA-E ($0.8083$), KNORA-U ($0.8051$), Prior ($0.8037$), M2 ($0.7966$), M4 ($0.7919$), M1 ($0.7887$).

---

### Figure 4: Demšar Critical Difference Rank Diagram
- **Placement:** Section 7 (Empirical Results).
- **Type:** Standard Demšar Critical Difference (CD) diagram across the 8 deployable methods.
- **Source Artifact:** `results/external_benchmark/analysis/statistical_tests.json`.
- **Visual Representation:** Average ranks plotted along an axis; methods connected by horizontal bars indicate no statistically significant difference after Holm-Bonferroni correction ($p > 0.05$). Visually illustrates the statistical cluster connecting M5, M3, and Caruana.

---

### Figure 5: Sensitivity of Alpha Blending Parameter ($\alpha^*$)
- **Placement:** Section 7 (Empirical Results) / Section 8 (Discussion).
- **Type:** Multi-line plot showing validation Macro-F1 as $\alpha$ varies from $0.0$ (pure CV) to $1.0$ (pure prior) across the 8 LODO folds.
- **Source Artifact:** `docs/facts.json` (`alpha_table_520`), `results/phase5/lodo_evaluation.json`.
- **Key Insight Illustrated:** Shows that performance peaks near $\alpha = 0.25$ in 5 folds, but the difference between $\alpha = 0.0$ and $\alpha = 0.25$ is extremely shallow, visually explaining why the hybrid prior confers no detectable statistical benefit over in-situ CV alone.
