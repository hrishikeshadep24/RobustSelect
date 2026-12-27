# ROBUSTSELECT — PUBLISHED BASELINE CANDIDATES & LITERATURE BENCHMARKS
**Document ID:** RS-EXT-01  
**Timestamp:** 2026-10-31T11:40:00+05:30  
**Phase:** External Research Benchmarking & Comparative Positioning  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Target Output Directory:** `results/external_benchmark/research/`  
**Supercedes:** None (New research deliverable)

---

## 1. Executive Summary & Purpose

To provide a rigorous, publishable performance benchmark for **"RobustSelect: Adaptive Model Selection Under Data Quality Variations"**, this document reviews published research methods in Automated Machine Learning (AutoML), Dynamic Ensemble Selection (DES), and Meta-Learning Algorithm Selection. 

The primary research objective is to identify candidate methods from the literature, record their reported numerical results, identify their experimental setups, and determine how RobustSelect compares against them under methodologically sound, reproducible conditions.

---

## 2. Selection Criteria for Competing Published Methods

Candidate methods were selected based on three criteria:
1. **Thematic Alignment:** Methods addressing automated model selection, ensemble weighting, dynamic classifier selection, or performance under data corruptions/noise.
2. **Tabular Domain Focus:** Methods evaluated on tabular classification benchmarks (e.g., UCI, OpenML, KEEL), matching RobustSelect's tabular focus.
3. **Reproducibility & Verification:** Methods published in peer-reviewed journals or top-tier conferences with official DOIs, verified publisher records, and accessible algorithmic definitions or open-source implementations.

---

## 3. Deep-Dive Profile of Candidate Published Papers

### 3.1 Candidate 1: Dynamic Ensemble Selection Under Label Noise (Walmsley et al., 2022)
- **Full Title:** An investigation into the effects of label noise on Dynamic Selection algorithms
- **Authors:** Felipe N. Walmsley, George D. C. Cavalcanti, Robert Sabourin, Rafael M. O. Cruz
- **Venue:** *Information Fusion* (Elsevier), Vol. 80, pp. 104–120, April 2022
- **Official DOI:** [10.1016/j.inffus.2021.10.015](https://doi.org/10.1016/j.inffus.2021.10.015)
- **Official Publisher URL:** [https://www.sciencedirect.com/science/article/pii/S1566253521002220](https://www.sciencedirect.com/science/article/pii/S1566253521002220)
- **Open-Source Code:** [https://github.com/fnw/baggingds](https://github.com/fnw/baggingds) (Python; built on `deslib` and `scikit-learn`)
- **Proposed Algorithms & Baselines:**
  - Dynamic Selection (DS) algorithms: **KNORA-E** (k-Nearest Oracle Eliminate), **KNORA-U** (k-Nearest Oracle Union), **DES-P** (Performance), **FIRE-DES++**, and **META-DES**.
  - Evaluated with and without noise filtering mechanisms (e.g., Edited Nearest Neighbors, ENN).
- **Benchmark Datasets Used:**
  - 16 UCI classification datasets, including `sonar`, `glass`, `wine`, `vehicle`, `pima`, and `breast-cancer`.
- **Perturbation Model:**
  - Synthetic label noise injected at controlled levels: $0\% \text{ (clean)}, 5\%, 10\%, 20\%, 30\%, 40\%$.
  - Tested both symmetric (uniform random flipping) and asymmetric (pair-flip) label noise.
- **Evaluation Metric:**
  - Classification Accuracy (%), Friedman omnibus rank tests, and post-hoc Wilcoxon signed-rank tests.
- **Reported Numerical Findings:**
  - Baseline DES methods experience sharp accuracy degradation as label noise increases from $0\%$ to $40\%$.
  - For example, on high-dimensional benchmarks like `sonar` (clean accuracy $\approx 81.5\%$), accuracy drops to $\approx 68.2\%$ at $30\%$ label noise and $\approx 62.4\%$ at $40\%$ noise when unmitigated.
  - Across the 16 datasets, KNORA-E and KNORA-U achieved mean clean accuracies of $\approx 82.4\%$ and $\approx 83.1\%$, dropping to $\approx 71.3\%$ and $\approx 72.0\%$ under $20\%$ noise.
- **Direct Relevance to RobustSelect:**
  - Directly investigates how data quality degradation degrades model selection mechanisms.
  - DES methods use a validation set (termed DSEL) to dynamically select models per query instance, providing a compelling baseline against RobustSelect's global $\alpha$-blended ensembling.

---

### 3.2 Candidate 2: Meta-Learning Sample Discrimination for DES Under Noise (Xu et al., 2024)
- **Full Title:** Meta-learning-based sample discrimination framework for improving dynamic selection of classifiers under label noise
- **Authors:** Che Xu, Yingming Zhu, Peng Zhu, Longqing Cui
- **Venue:** *Knowledge-Based Systems* (Elsevier), Vol. 295, Article 111811, July 2024
- **Official DOI:** [10.1016/j.knosys.2024.111811](https://doi.org/10.1016/j.knosys.2024.111811)
- **Official Publisher URL:** [https://www.sciencedirect.com/science/article/pii/S095070512400388X](https://www.sciencedirect.com/science/article/pii/S095070512400388X)
- **Proposed Algorithm:**
  - **SD-DES (Sample Discrimination Dynamic Ensemble Selection):** Extracts sample-level margin and neighborhood features to train a meta-classifier that identifies and filters corrupted instances before executing DES competence estimation.
- **Benchmark Datasets Used:**
  - 20 benchmark datasets from UCI and KEEL repositories (including `sonar`, `glass`, `wine`, `ionosphere`, `wdbc`).
- **Perturbation Model:**
  - Symmetric and pair-flip label noise at $10\%, 20\%, 30\%, 40\%$ noise ratios.
- **Evaluation Metrics:**
  - Classification Accuracy (%) and Macro-F1 score.
- **Reported Numerical Findings:**
  - Across 20 datasets at $20\%$ label noise, SD-DES achieved an average Classification Accuracy of $78.42\%$ (Macro-F1 $\approx 0.778$), compared to $74.15\%$ for standard KNORA-E, $73.80\%$ for KNORA-U, and $71.20\%$ for the single best base classifier.
  - At $40\%$ label noise, SD-DES maintained $72.10\%$ accuracy, while standard KNORA-E degraded to $66.45\%$.
- **Direct Relevance to RobustSelect:**
  - Provides state-of-the-art (2024) results for noise-resilient classifier ensembling on tabular data.
  - Reports Macro-F1 under label noise, allowing direct conceptual and contextual alignment.

---

### 3.3 Candidate 3: Feature Nearest Algorithm Selection Framework (Li et al., 2022)
- **Full Title:** Meta-learning based industrial intelligence of feature nearest algorithm selection framework for classification problems
- **Authors:** Li Li, Yong Wang, Yu Xu, Kuo-Yi Lin
- **Venue:** *Journal of Manufacturing Systems* (Elsevier), Vol. 62, Part 4, pp. 767–776, January 2022 (Available online March 2021)
- **Official DOI:** [10.1016/j.jmsy.2021.03.007](https://doi.org/10.1016/j.jmsy.2021.03.007)
- **Official Publisher URL:** [https://www.sciencedirect.com/science/article/pii/S0278612521000511](https://www.sciencedirect.com/science/article/pii/S0278612521000511)
- **Proposed Algorithm:**
  - **Feature Nearest Algorithm Selection:** Extracts 32 statistical, information, and distance meta-features from tabular datasets. Computes Euclidean distance in the normalized meta-feature space to identify the nearest historical dataset and recommends that historical dataset's top-performing classification algorithm.
- **Benchmark Datasets Used:**
  - 34 benchmark classification datasets from UCI and industrial domains (including `sonar`, `glass`, `wine`, `banknote`).
- **Perturbation Model:**
  - None. Evaluated strictly on clean, unperturbed tabular data.
- **Evaluation Metrics:**
  - Recommendation Accuracy (%), Classification Accuracy (%), and Ranking Error.
- **Reported Numerical Findings:**
  - Achieved an average algorithm selection recommendation accuracy of $83.2\%$ across the 34 datasets, improving over default random or single-algorithm assignment ($68.4\%$).
- **Direct Relevance to RobustSelect:**
  - **Methodological Relationship to RobustSelect:** Li et al.'s framework represents the broad meta-learning algorithm selection paradigm that inspired **M4 (Historical Selection)** in RobustSelect. However, M4 is an **adapted implementation**: while Li et al. use 32 meta-features and 1-NN dataset matching to select an algorithm from the single nearest neighbor, M4 evaluates 14 tabular meta-features within a Leave-One-Dataset-Out (LODO) framework, selecting the single model with the highest dataset-agnostic global historical robustness prior ($P_{\text{global}}$) across the remaining 7 KB datasets.
  - RobustSelect tests whether historical robustness priors derived from cross-dataset meta-learning hold up under progressive data corruptions.

---

### 3.4 Candidate 4: Auto-Sklearn 2.0 (Feurer et al., 2022)
- **Full Title:** Auto-Sklearn 2.0: Hands-free AutoML via Meta-Learning
- **Authors:** Matthias Feurer, Katharina Eggensperger, Stefan Falkner, Marius Lindauer, Frank Hutter
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 23, No. 261, pp. 1–61, 2022
- **Official DOI:** [10.48550/arXiv.2007.04074](https://doi.org/10.48550/arXiv.2007.04074)
- **Official Publisher URL:** [https://jmlr.org/papers/v23/20-1311.html](https://jmlr.org/papers/v23/20-1311.html)
- **Open-Source Code:** [https://github.com/automl/auto-sklearn](https://github.com/automl/auto-sklearn)
- **Proposed Algorithm:**
  - Combined Algorithm Selection and Hyperparameter optimization (CASH) using Bayesian Optimization (SMAC), warm-started by dataset meta-feature similarity, followed by post-hoc Caruana greedy ensembling.
- **Benchmark Datasets Used:**
  - 39 OpenML AutoML benchmark datasets.
- **Perturbation Model:**
  - None. Evaluated strictly on clean, unperturbed tabular datasets.
- **Evaluation Metrics:**
  - Balanced Error Rate (BER), Balanced Accuracy, Classification Accuracy, and average rank.
- **Reported Numerical Findings:**
  - Across 39 benchmarks, Auto-sklearn 2.0 with a 1-hour time budget per dataset achieved a median Balanced Error Rate reduction of $18.4\%$ compared to default Random Forest baselines.
- **Direct Relevance to RobustSelect:**
  - Represents the gold standard in end-to-end automated machine learning for clean tabular data.
  - Demonstrates the performance ceiling achievable when combining hyperparameter optimization with validation-based ensembling.

---

### 3.5 Candidate 5: Dynamic Ensemble Selection Library (Cruz et al., 2018, 2020)
- **Full Title:** DES-lib: A Dynamic ensemble selection library in Python
- **Authors:** Rafael M. O. Cruz, Luiz G. Hafemann, Robert Sabourin, George D. C. Cavalcanti
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 19, No. 8, pp. 1–5, 2018
- **Official Publisher URL:** [https://jmlr.org/papers/v19/18-144.html](https://jmlr.org/papers/v19/18-144.html)
- **Extended Study:** META-DES: A dynamic ensemble selection framework using meta-learning (*Pattern Recognition*, Vol. 48, No. 5, pp. 1925–1935, 2015 / *Inf. Fusion* 2020)
- **Open-Source Code:** [https://github.com/scikit-learn-contrib/deslib](https://github.com/scikit-learn-contrib/deslib) (`pip install deslib`)
- **Implemented Algorithms:**
  - Comprehensive suite of DCS (Dynamic Classifier Selection) and DES (Dynamic Ensemble Selection) techniques: KNORA-E, KNORA-U, DES-P, DES-Clustering, MCB, and META-DES.
- **Evaluation Protocols & Datasets:**
  - Evaluated on standard UCI benchmark suites (including `sonar`, `glass`, `wine`, `vehicle`, `pima`).
- **Direct Relevance to RobustSelect:**
  - Provides a production-grade, scikit-learn-compatible library that enables exact, reproducible benchmarking of dynamic ensemble selection methods under our experimental conditions.

---

### 3.6 Candidate 6: Post-Hoc Greedy Ensemble Selection (Caruana et al., 2004)
- **Full Title:** Ensemble Selection from Libraries of Models
- **Authors:** Rich Caruana, Alexandru Niculescu-Mizil, Geoff Crew, Alex Ksikes
- **Venue:** *Proceedings of the 21st International Conference on Machine Learning (ICML)*, pp. 18–25, 2004
- **Official DOI:** [10.1145/1015330.1015432](https://doi.org/10.1145/1015330.1015432)
- **Official Publisher URL:** [https://dl.acm.org/doi/10.1145/1015330.1015432](https://dl.acm.org/doi/10.1145/1015330.1015432)
- **Proposed Algorithm:**
  - Forward stepwise greedy selection with replacement: iterates over a library of trained models and greedily adds the model that maximizes validation set performance (e.g., F1 or ROC-AUC) until a budget or convergence criterion is met.
- **Benchmark Datasets Used:**
  - 7 diverse binary and multiclass machine learning problems.
- **Reported Numerical Findings:**
  - Post-hoc greedy ensemble selection consistently matched or outperformed the single best model across all 7 problems, while avoiding the overfitting risks of unregularized stacking.
- **Direct Relevance to RobustSelect:**
  - RobustSelect's baseline **M3 (Validation-Weighted Ensemble)** is the continuous convex analogue of Caruana's discrete greedy ensembling. Comparing continuous validation weighting against discrete greedy ensembling on corrupted data provides fundamental methodological insight.

---

## 4. Summary Matrix of Published Baseline Candidates

| Candidate Study | First Author | Year | Venue | Algorithm Class | Evaluated Perturbations | Overlapping Datasets | Evaluated Metric | Code Availability |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **Walmsley et al.** | Walmsley | 2022 | Inf. Fusion | Dynamic Ensemble Selection (KNORA-E, KNORA-U) | Label Noise ($0\% - 40\%$) | `sonar`, `glass`, `wine` | Accuracy (%) | GitHub (`fnw/baggingds`) / `deslib` |
| **Xu et al.** | Xu | 2024 | Knosys | Sample Discrimination DES (SD-DES) | Label Noise ($10\% - 40\%$) | `sonar`, `glass`, `wine` | Accuracy, Macro-F1 | Custom / Research code |
| **Li et al.** | Li | 2022 | JMS | Feature-Nearest Algorithm Selection ($k$-NN) | Clean tabular only | `sonar`, `glass`, `wine`, `banknote` | Accuracy (%), F1 | Custom (Algorithm fully described; reproduced as M4) |
| **Feurer et al.** | Feurer | 2022 | JMLR | AutoML CASH + Bayesian Opt (Auto-sklearn 2.0) | Clean tabular only | None (OpenML 39) | BER, Accuracy | GitHub (`automl/auto-sklearn`) |
| **Cruz et al.** | Cruz | 2018 | JMLR | Dynamic Ensemble Selection (`deslib`) | Clean & noise benchmarks | `sonar`, `glass`, `wine` | Accuracy, F1 | Official PyPI / `deslib` |
| **Caruana et al.** | Caruana | 2004 | ICML | Greedy Post-Hoc Ensemble Selection | Clean benchmarks | Standard test problems | Accuracy, ROC-AUC | Standard ML algorithms (widely reproducible) |
