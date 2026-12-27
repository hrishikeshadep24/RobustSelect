# ROBUSTSELECT — REPRODUCIBILITY & FEASIBILITY ASSESSMENT
**Document ID:** RS-EXT-03  
**Timestamp:** 2026-10-31T11:44:00+05:30  
**Phase:** External Research Benchmarking & Comparative Positioning  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/research/`  
**Supercedes:** None (New research deliverable)

---

## 1. Executive Summary

This assessment evaluates the technical, computational, and methodological feasibility of reproducing candidate published baseline methods within the RobustSelect benchmarking environment. 

To ensure fair and rigorous experimental conditions, any prospective baseline must satisfy five core criteria:
1. **Algorithmic Compatibility:** Must operate on tabular classification tasks (binary and multiclass) with mixed numerical and categorical features.
2. **Protocol Compatibility:** Must integrate cleanly with our 60/20/20 train/validation/test stratified partition architecture.
3. **Reproducibility Fidelity:** Must have a verified, open-source, peer-reviewed implementation or an unambiguous algorithmic definition that can be implemented without ad-hoc heuristics.
4. **Computational Tractability:** Must execute within realistic computational limits without requiring hundreds of hours of GPU/CPU cluster time.
5. **Scientific Isolability:** Must test the model selection / ensembling mechanism directly without introducing confounding variables (such as simultaneous hyperparameter tuning).

---

## 2. In-Depth Feasibility Analysis by Candidate Method

```
┌────────────────────────────────────────────────────────────────────────┐
│                   BASELINE FEASIBILITY DECISION MATRIX                 │
├─────────────────────────┬──────────────┬───────────────┬───────────────┤
│ Candidate Method        │ Feasibility  │ Compute Cost  │ Verdict       │
├─────────────────────────┼──────────────┼───────────────┼───────────────┤
│ KNORA-E (Cruz/Walmsley) │ Very High    │ Minimal (<5m) │ RECOMMENDED   │
│ KNORA-U (Cruz/Walmsley) │ Very High    │ Minimal (<5m) │ RECOMMENDED   │
│ Caruana Greedy Ensemble │ Very High    │ Instant (<1m) │ RECOMMENDED   │
│ Li et al. Meta-Matcher  │ Complete     │ Already Done  │ EVALUATED(M4) │
│ Auto-sklearn 2.0        │ Infeasible   │ Prohibitive   │ EXCLUDED      │
│ Xu et al. (SD-DES)      │ Low          │ Moderate      │ EXCLUDED      │
│ Garouani et al. Stream  │ Incompatible │ Moderate      │ EXCLUDED      │
└─────────────────────────┴──────────────┴───────────────┴───────────────┘
```

---

### 2.1 Candidate A: Dynamic Ensemble Selection (KNORA-E & KNORA-U via `deslib`)
- **Reference:** Cruz et al. (2018), *JMLR*; Ko et al. (2008), *Pattern Recognition*; Walmsley et al. (2022), *Information Fusion*.
- **Implementation Mechanism:**
  - Evaluates local classifier competence per test query using the $k$-nearest neighbors in the validation space (termed DSEL in the literature).
  - **KNORA-E:** Selects only base models with $100\%$ accuracy in the local neighborhood; falls back dynamically if no model is perfect.
  - **KNORA-U:** Selects any base model that correctly classifies at least one neighbor, weighting votes by local accuracy.
- **Dependency & Integration:**
  - Package: `deslib` (v0.3.5+, available via `pip install deslib`).
  - Native scikit-learn estimator interface (`fit(X_dsel, y_dsel)`, `predict(X_test)`, `predict_proba(X_test)`).
  - Fully compatible with Python 3.10–3.13 and Windows OS.
- **Partition Compatibility:**
  - Perfect alignment: Our `X_train` trains the base model pool; our `X_val` serves as `X_dsel`; held-out `X_test` evaluates final performance.
- **Computational Cost:**
  - Fitting `k-NN` index on validation set ($N \approx 200 - 4,000$ rows) takes $<50 \text{ ms}$ per condition.
  - Total compute time for a 520-condition grid: approximately **3–5 minutes**.
- **Scientific Value:**
  - **Extremely High.** Directly addresses the central question: *Does instance-level dynamic selection (DES) protect against tabular corruptions better than global validation weighting (M3) or global adaptive meta-transfer (M5)?*
- **Verdict:** **HIGHLY RECOMMENDED FOR BENCHMARKING.**

---

### 2.2 Candidate B: Post-Hoc Greedy Ensemble Selection (Caruana et al., 2004)
- **Reference:** Caruana et al. (2004), *Proceedings of ICML*.
- **Implementation Mechanism:**
  - Forward stepwise greedy selection with replacement: iterates over the library of trained base models ($K=6$), iteratively adding the model that maximizes validation Macro-F1.
  - Typically runs for $B = 20$ iterations, producing an integer-weighted ensemble (e.g., 8 trees, 6 XGBoost, 4 SVC, 2 KNN).
- **Dependency & Integration:**
  - Zero external packages required. Native Python logic implemented in $\approx 35$ lines using existing scikit-learn metrics.
- **Partition Compatibility:**
  - Fully compatible with our 60/20/20 train/val/test split.
- **Computational Cost:**
  - Evaluating 6 pre-computed validation prediction arrays over 20 iterations takes $<5 \text{ ms}$ per condition.
  - Total compute time for 520 conditions: **$<10 \text{ seconds}$**.
- **Scientific Value:**
  - **High.** Establishes whether discrete forward model selection outperforms continuous softmax validation weighting (M3) under noisy conditions.
- **Verdict:** **HIGHLY RECOMMENDED FOR BENCHMARKING.**

---

### 2.3 Candidate C: Feature-Nearest Meta-Learning Algorithm Matcher (Li et al., 2022)
- **Reference:** Li et al. (2022), *Journal of Manufacturing Systems*.
- **Implementation Mechanism:**
  - Extracts dataset meta-features, computes Euclidean distance in meta-space to identify the nearest historical dataset, and selects that dataset's best-performing classification algorithm.
- **Current Status in Project:**
  - **ADAPTED AND EVALUATED AS BASELINE M4.** RobustSelect adapts this meta-learning algorithm selection paradigm in **Baseline M4 (Historical Selection)**, using 14 tabular meta-features within a LODO framework to select the single model with the highest global historical robustness prior ($P_{\text{global}}$).
- **Authoritative Phase 7 Findings:**
  - Across the 8 Knowledge Base datasets (520 runs), M4 achieves a dataset-weighted Macro-F1 of **$0.7919$**, compared to **$0.8098$** for M5 and **$0.8100$** for M3.
  - Paired Wilcoxon test against M5: M5 wins 5 datasets, losses 3, ties 0 ($W=10.0, p_{\text{Holm}}=0.6250$).
- **Scientific Value:**
  - Provides a direct empirical demonstration that distance-based meta-feature matching underperforms continuous ensembling when data quality degrades.
- **Verdict:** **ALREADY FULLY EVALUATED AS AUTHORITATIVE BASELINE M4.**

---

### 2.4 Candidate D: Automated Machine Learning CASH Pipeline (Auto-Sklearn 2.0)
- **Reference:** Feurer et al. (2022), *JMLR*.
- **Implementation Mechanism:**
  - Executes Bayesian optimization (SMAC) over algorithm and hyperparameter spaces, warm-started by clean dataset meta-features, followed by post-hoc Caruana ensembling.
- **Dependency & OS Constraints:**
  - The `auto-sklearn` package relies on Linux-specific dependencies (e.g., `pyrfr`, `psutil` process isolation, `swig`) and does not natively execute on Windows without Docker or WSL2 containerization.
- **Computational Infeasibility:**
  - In standard AutoML literature, Auto-sklearn requires a minimum time budget of 10 to 60 minutes per dataset condition.
  - Across our 950-condition grid:
    $$\text{Compute Budget} = 950 \text{ conditions} \times 1 \text{ hour} = 950 \text{ CPU-hours} \approx 39.6 \text{ days continuous execution}$$
  - Even with a constrained 5-minute search budget:
    $$950 \times 5 \text{ minutes} = 4,750 \text{ minutes} \approx 79.2 \text{ CPU-hours}$$
- **Methodological Confounder:**
  - Allowing Auto-sklearn to perform hyperparameter optimization on corrupted training splits introduces a major confounder: performance differences could stem from Bayesian optimization finding regularized hyperparameters (e.g., higher tree depth regularization or L2 penalty) rather than the model selection strategy itself.
- **Verdict:** **EXCLUDED (Computationally Prohibitive & Methodologically Confounded).**

---

### 2.5 Candidate E: Sample Discrimination Framework for DES (Xu et al., 2024)
- **Reference:** Xu et al. (2024), *Knowledge-Based Systems*.
- **Implementation Mechanism:**
  - Trains an auxiliary meta-classifier on sample neighborhood and margin statistics to identify and prune mislabeled instances from the validation pool before running DES.
- **Dependency & Open-Source Status:**
  - No standardized pip package. Requires reimplementing custom sample-level margin extraction and meta-training heuristics from the paper description.
- **Scope Restriction:**
  - Strictly engineered for **label noise**. Cannot process missing feature values (MCAR), Gaussian feature perturbations, or multi-dimensional numeric outliers.
- **Verdict:** **EXCLUDED (Proprietary Implementation & Narrow Noise Scope).**

---

## 3. Implementation Risk Assessment & Isolation Guarantees

Any proposed external benchmark must adhere to strict research isolation protocols:

1. **Zero Contamination of Phase 7:**  
   The frozen Phase 7 results (`results/phase7/phase7_results.json`, `test_runs.parquet`) and the ratified 50-read test guard must remain completely untouched.
2. **Dedicated Workspace & Audit Logs:**  
   All new benchmark executions will be placed in an isolated directory:
   `results/external_benchmark/`
3. **Execution Safety Gate:**  
   No code execution or package installation will occur until the benchmarking protocol is formally reviewed and authorized.
