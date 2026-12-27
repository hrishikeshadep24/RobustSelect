# ROBUSTSELECT — COMPETING BASELINE ASSESSMENT & COMPARABILITY (REVISION 1)
**Document ID:** RS-COMP-04-REV1  
**Timestamp:** 2026-10-31T11:32:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning (Audit Revision)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Supercedes:** `results/research_comparison/04_competing_baseline_assessment.md` (Original preserved)

---

## 1. Executive Summary

This assessment analyzes candidate competing methods from the published literature, evaluates their reproducibility and methodological comparability within our experimental protocol, and clarifies why direct comparisons against published benchmark metrics from other papers are scientifically invalid.

> [!IMPORTANT]
> **Protocol & Evidence Preservation Rule:**  
> The Phase 7 empirical results are **frozen** under ratified research amendments. All 50 physical test-partition reads were consumed and cryptographically audited. No code modifications, package installations, or re-executions were performed during this audit. Any future baseline integration would require a separately registered study (e.g., Phase 8).

---

## 2. Methodological Incomparability of Published Metrics

A frequent pitfall in empirical machine learning is comparing Macro-F1 scores directly across different published papers. Such comparisons are invalid due to several confounding factors:
1. **Disparate Dataset Sampling & Partitions:** Published studies (e.g., Walmsley et al., 2022; Xu et al., 2024; Li et al., 2022) evaluate differing subsets of OpenML/UCI/KEEL benchmarks. Variations in train/val/test splits (e.g., 50/50, 10-fold CV vs our 60/20/20 stratified split) and random seeds significantly alter benchmark difficulty.
2. **Incompatible Perturbation Protocols:** In label noise literature (e.g., Walmsley et al.), noise is typically injected into training labels while evaluating on clean test splits, or using asymmetric pair-flip logic. In RobustSelect, corruptions span four distinct families (MCAR missingness, Gaussian noise, extreme outliers, and label noise) applied symmetrically across defined severity tiers.
3. **Hyperparameter Confounding:** Differences in base-model hyperparameters, feature scalers, and probability calibrators introduce variance unrelated to the core selection strategy.

**Methodological Standard:** Fair algorithmic comparisons require evaluating competing methods on the **exact same partitions, with identical preprocessing, under the same random seeds, and measured with the same metric implementation.**

---

## 3. Systematic Assessment of Candidate Published Baselines

### 3.1 Candidate A: Dynamic Ensemble Selection (DES-lib / KNORA-E & FIRE-DES++)
- **Reference:** Cruz et al. (2018), *JMLR*; Walmsley et al. (2022), *Information Fusion*.
- **Relevance:** DES is the primary alternative to static ensembling, selecting or weighting classifiers locally per test query instance using its $k$-nearest neighbors in the validation space.
- **Algorithm Description:** For each incoming test instance $x_q$, locate its $k$ nearest neighbors ($k=7$) in the validation split. Measure the local validation accuracy of each candidate base classifier. Dynamically select classifiers meeting a competence threshold (KNORA-E) or weight base classifier outputs proportionally to local accuracy.
- **Reproducibility:** High. Implemented in the standard, open-source `deslib` Python library.
- **Protocol Feasibility:** Feasible under our 60/20/20 partition design. Competence can be calculated on the corrupted validation set and tested on the held-out test split.
- **Necessity Verdict:** **OPTIONAL (Recommended for a Future Follow-up Study).**  
  *Justification:* RobustSelect focuses specifically on **global cross-dataset prior transfer** versus **global validation cross-validation weighting** (M5 vs M3). Comparing global ensembling against instance-level dynamic selection is an orthogonal research direction, not required to test whether historical dataset priors transfer.

### 3.2 Candidate B: Automated Machine Learning CASH Pipeline (Auto-sklearn 2.0)
- **Reference:** Feurer et al. (2022), *Journal of Machine Learning Research*.
- **Relevance:** Auto-sklearn represents the state-of-the-art in general-purpose automated algorithm selection and hyperparameter optimization on clean tabular data.
- **Algorithm Description:** Executes Bayesian optimization (SMAC) over a joint algorithm and hyperparameter search space, warm-started by clean dataset meta-features, followed by post-hoc Caruana greedy ensembling.
- **Reproducibility:** Moderate. Implemented in the `auto-sklearn` package (Linux-native; requires WSL or Docker containerization on Windows systems).
- **Protocol Feasibility:** **Computationally Prohibitive and Methodologically Confounded.**  
  *Justification:*
  1. *Scaling Estimate:* In standard AutoML benchmarks, Auto-sklearn is typically allocated a budget of 1 hour per dataset condition. Across our 950-condition grid, a full CASH search would hypothetically scale to approximately $950 \text{ CPU-hours} \approx 40 \text{ days}$ of continuous execution. While shorter time budgets (e.g., 5 minutes) exist, Auto-sklearn's Bayesian optimization typically requires substantial time to converge.
  2. *Methodological Confounder:* Combining iterative hyperparameter tuning with algorithm selection on corrupted training data introduces a major confounding variable: performance differences could result from hyperparameter search finding regularized parameters rather than the model selection strategy itself.
- **Necessity Verdict:** **EXCLUDED (Methodologically Confounded & Impractical Grid Scope).**

### 3.3 Candidate C: Sample Discrimination Framework for DES Under Noise
- **Reference:** Xu et al. (2024), *Knowledge-Based Systems*.
- **Relevance:** Evaluates classifier selection under severe label noise using a sample-level meta-classifier to filter noisy instances before ensembling.
- **Algorithm Description:** Trains an auxiliary classifier on margin and neighborhood features to identify corrupted instances in the validation region, excluding them before running dynamic ensemble selection.
- **Reproducibility:** Low. The sample discrimination meta-learner requires custom feature extraction and proprietary training routines not fully standardized in open-source libraries.
- **Protocol Feasibility:** Restricted strictly to label noise. The method cannot handle continuous feature noise, missing values, or multi-dimensional outliers.
- **Necessity Verdict:** **EXCLUDED (Specialized Single-Noise Scope).**

### 3.4 Candidate D: Feature Nearest-Neighbor Algorithm Selector
- **Reference:** Li et al. (2022), *Journal of Manufacturing Systems*; Parmezan et al. (2021).
- **Relevance:** Represents direct meta-learning without ensembling: extracts dataset meta-features, queries a historical database for the nearest dataset, and picks that dataset's single best algorithm.
- **Status in RobustSelect:** **ALREADY IMPLEMENTED AS METHOD M4 (Historical Selection)!**  
  *Justification:* RobustSelect already includes this exact baseline: M4 selects the single best model based strictly on historical Knowledge Base prior profiles. In our frozen results, M4 achieved $0.7919$ Macro-F1 on the Set 1 main grid, underperforming both M3 ($0.8100$) and M5 ($0.8098$).

---

## 4. Methodological Completeness of the Existing Baseline Suite

The five evaluated methods and two reference bounds provide a balanced and self-contained experimental hierarchy:

| Method Code | Method Name | Methodological Role | Prior Information Used? | Local Validation Used? |
| :---: | :--- | :--- | :---: | :---: |
| **M1** | Best Single (CV) | Standard empirical model selection | No | Yes (3-fold CV) |
| **M2** | Equal-Weight Ensemble | Naive ensembling baseline | No | No (Uniform $1/K$) |
| **M3** | CV-Weighted Ensemble | Empirical validation-weighted ensemble | No | Yes (3-fold CV) |
| **M4** | Historical Selection | Pure meta-learning single model (Li et al.) | Yes (KB Prior $P$) | No |
| **M5** | Adaptive RobustSelect | Linear convex combination: $\alpha P + (1-\alpha)\hat{v}$ | Yes (KB Prior $P$) | Yes (3-fold CV) |
| **--** | Prior-Only Baseline | Pure meta-learning ensemble weighting | Yes (KB Prior $P$) | No |
| **--** | Oracle Upper Bound | Theoretical performance ceiling | Theoretical (Test $y$) | Theoretical |

**Conclusion:** The existing baseline suite directly tests the core hypothesis regarding the utility of historical prior transfer versus empirical validation weighting without requiring additional experimental runs.
