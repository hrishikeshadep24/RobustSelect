# ROBUSTSELECT — COMPETING BASELINE ASSESSMENT & COMPARABILITY
**Document ID:** RS-COMP-04  
**Timestamp:** 2026-10-31T11:22:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary

This assessment rigorously analyzes whether additional published methods from the literature should be implemented as experimental baselines, whether they can be fairly evaluated under the existing protocol, and why cross-study metric comparisons between published papers are methodologically invalid without direct re-execution under identical conditions.

> [!IMPORTANT]
> **Strict Research Integrity Notice:**  
> The existing Phase 7 experimental results are **frozen** (all 50 physical test partition reads have been consumed and cryptographically audited). No additional code has been implemented, and no experimental runs have been executed. Any future baseline integration would require registering an independent follow-up study (Phase 8) subject to explicit user authorization.

---

## 2. The Fallacy of Direct Metric Comparison Across Studies

A common flaw in machine learning papers is comparing Macro-F1 scores published in prior literature directly against numbers obtained in a new study. Such comparisons are scientifically invalid for several critical reasons:
1. **Different Dataset Subsets & Partition Seeds:** Published studies (e.g., Walmsley et al., 2022; Xu et al., 2024; Li et al., 2022) evaluate distinct subsets of UCI/KEEL datasets using different train/validation/test split ratios (e.g., 50/50 or 10-fold CV vs 60/20/20 stratified splits) and unaligned random seeds.
2. **Incomparable Perturbation Mechanics:** While Walmsley et al. inject label noise at $5\%$ to $40\%$ on training sets, their injection mechanics (pair-flip vs symmetric uniform) and post-hoc evaluation on clean test splits differ from continuous feature noise and extreme outlier injectors.
3. **Hyperparameter Differences:** Different studies employ disparate base-model hyperparameter defaults and preprocessing strategies (e.g., min-max vs z-score standardization).

**Scientific Principle:** Valid algorithmic comparison requires evaluating all competing methods on the **exact same partitions, under identical random seeds, using the same preprocessing pipeline, and measured by the same metric implementation.**

---

## 3. Systematic Assessment of Potential Competing Baselines

We examine four prominent candidate baselines identified in the literature survey:

### 3.1 Baseline A: Dynamic Ensemble Selection (DES-lib / KNORA-E & FIRE-DES++)
- **Reference:** Cruz et al. (2018), *DES-lib: A Dynamic ensemble selection library in Python*; Walmsley et al. (2022), *Information Fusion*.
- **Why Relevant:** DES represents the primary alternative to static ensembling. It selects or weights classifiers locally per query instance based on performance in its $k$-nearest neighbors region ($k=7$).
- **Algorithm Description:** For each test instance $x$, identify $k$ nearest neighbors in the validation split. Measure validation accuracy of each base model in this local region. Select models exceeding a competence threshold (KNORA-E) or weight predictions by local competence.
- **Reproducibility:** High. Fully open-source and maintained in the standard `deslib` Python library.
- **Protocol Feasibility:** Feasible under the existing 60/20/20 split. Competence can be calculated on the perturbed validation set and evaluated on the test set.
- **Necessity Verdict:** **OPTIONAL (Recommended for Future Work / Phase 8).**  
  *Justification:* RobustSelect's core research question focuses on **global dataset-level prior transfer** versus **global empirical CV weighting** (M5 vs M3). Comparing global ensembling against instance-level dynamic selection is an interesting orthogonal inquiry, but is not required to answer the primary thesis question.

### 3.2 Baseline B: Automated Machine Learning CASH Pipeline (Auto-sklearn 2.0)
- **Reference:** Feurer et al. (2022), *Journal of Machine Learning Research*.
- **Why Relevant:** Auto-sklearn represents the current state-of-the-art in general-purpose automated tabular model selection and ensemble construction.
- **Algorithm Description:** Given training data, run Bayesian optimization (SMAC) over algorithm choices and hyperparameter spaces with a fixed compute budget (e.g., 1 hour per condition), warm-started by clean meta-features, followed by post-hoc Caruana greedy ensemble selection.
- **Reproducibility:** Moderate-to-High. Implemented in the `auto-sklearn` package (Linux-native; requires WSL or Docker on Windows).
- **Protocol Feasibility:** **Poor / Impractical under the Current Evaluation Grid.**  
  *Justification:* Evaluating Auto-sklearn across 950 individual conditions with a standard 1-hour time budget per condition would require $950 \text{ hours} \approx 40 \text{ days}$ of continuous compute. Moreover, running extensive hyperparameter search on corrupted training data introduces a confounder: performance differences could stem from hyperparameter tuning rather than model selection resilience.
- **Necessity Verdict:** **EXCLUDED (Methodologically Confounded & Computationally Prohibitive).**

### 3.3 Baseline C: Sample Discrimination Framework for DES Under Noise
- **Reference:** Xu et al. (2024), *Knowledge-Based Systems*.
- **Why Relevant:** Specifically designed to improve classifier selection under severe label noise by training an auxiliary meta-classifier to filter noisy instances before ensembling.
- **Algorithm Description:** Trains a sample-level meta-classifier on margin and neighborhood features to classify instances as "clean" or "noisy". Discards predicted noisy instances from the validation competence region before running dynamic selection.
- **Reproducibility:** Low-to-Moderate. Requires custom implementation; training code for the sample-level meta-classifier is proprietary or complex to re-engineer.
- **Protocol Feasibility:** Restricted to label noise only. Does not handle missing values, Gaussian feature noise, or extreme outliers.
- **Necessity Verdict:** **EXCLUDED (Specialized Scope; Fails on Multi-Type Corruptions).**

### 3.4 Baseline D: Feature Nearest-Neighbor Algorithm Selector
- **Reference:** Li et al. (2022), *Journal of Manufacturing Systems*; Parmezan et al. (2021).
- **Why Relevant:** Represents direct meta-learning without ensembling: uses $k$-NN over dataset meta-features to pick a single best algorithm.
- **Algorithm Description:** Extract dataset meta-features. Find nearest historical dataset in meta-feature space. Recommend the algorithm that performed best on that historical dataset.
- **Status in RobustSelect:** **ALREADY IMPLEMENTED AS METHOD M4 (Historical Selection)!**  
  *Justification:* RobustSelect already includes this exact baseline: M4 selects the single best model based strictly on historical Knowledge Base prior profiles. In our frozen results, M4 achieved $0.7919$ Macro-F1, significantly underperforming both M3 ($0.8100$) and M5 ($0.8098$).

---

## 4. Summary of Experimental Baseline Coverage

The existing set of evaluated methods in RobustSelect provides a complete, methodologically self-contained hierarchy:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   ROBUSTSELECT METHOD HIERARCHY                        │
├─────────┬──────────────────────┬───────────────────────────────────────┤
│ Method  │ Designation          │ Methodological Role                   │
├─────────┼──────────────────────┼───────────────────────────────────────┤
│ **M1**  │ Best Single (CV)     │ Standard empirical baseline (no prior)│
│ **M2**  │ Equal-Weight Ensemble│ Naive ensemble baseline               │
│ **M3**  │ CV-Weighted Ensemble │ Empirical validation-weighted baseline│
│ **M4**  │ Historical Selection │ Meta-learning single model (Li et al.)│
│ **M5**  │ Adaptive Linear Blend│ RobustSelect transfer framework       │
│ --      │ Prior-Only Baseline  │ Pure transfer without local signal    │
│ --      │ Oracle Upper Bound   │ Theoretical maximum performance ceiling│
└─────────┴──────────────────────┴───────────────────────────────────────┘
```

**Conclusion:** The existing five comparative methods plus two reference bounds provide a rigorous, balanced, and sufficient experimental framework to evaluate the research questions without requiring new experimental runs.
