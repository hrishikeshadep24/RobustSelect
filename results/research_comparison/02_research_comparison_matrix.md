# ROBUSTSELECT — COMPARATIVE RESEARCH MATRIX
**Document ID:** RS-COMP-02  
**Timestamp:** 2026-10-31T11:18:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning  
**Repository Location:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Overview

This matrix provides a detailed, attribute-by-attribute comparison between **RobustSelect** and eight closely related, peer-reviewed studies published in prominent venues (JMLR, Information Fusion, Knowledge-Based Systems, Journal of Manufacturing Systems, Journal of Big Data, Information Sciences, Expert Systems with Applications).

---

## 2. Comparative Research Matrix

| Paper | Research Objective | Methodology | Datasets | Data Quality Variations | Model Selection Strategy | Evaluation Metrics | Main Findings | Limitations | Difference from RobustSelect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Feurer et al. (2022)** *Auto-Sklearn 2.0* [JMLR] | Automate algorithm selection and hyperparameter optimization without manual pipeline tuning | Meta-learning for warm-starting Bayesian optimization (SMAC) followed by Caruana ensemble selection | 39 OpenML AutoML benchmark datasets | None. Evaluated strictly on clean, unperturbed tabular data | Bayesian optimization guided by acquisition function + post-hoc greedy ensembling | Balanced Error Rate, Accuracy, Rank | Meta-learning warm-starts find high-performing pipelines faster than random search or static defaults | High computational cost (hours per dataset); assumes clean training and test splits | Auto-sklearn optimizes clean CASH pipelines; RobustSelect evaluates fixed candidate algorithms under progressive tabular corruptions without heavy search |
| **Walmsley et al. (2022)** [Information Fusion] | Investigate how label noise affects the competence estimation of Dynamic Selection (DES) algorithms | Experimental analysis injecting controlled symmetric and pair-flip label noise into training splits | 16 UCI benchmark classification datasets | Synthetic label noise ($5\%$ to $40\%$ noise levels) | Dynamic Selection (KNORA-E, KNORA-U, DES-P, FIRE-DES++) | Classification Accuracy, Friedman test, Wilcoxon test | Label noise severely corrupts local neighborhood competence; filtering improves DES robustness | Evaluates only label noise (no missing values, Gaussian noise, or outliers); no cross-dataset prior transfer | Walmsley et al. evaluate local instance-level selection under label noise only; RobustSelect evaluates global adaptive ensembling across 4 corruption families |
| **Xu et al. (2024)** [Knowledge-Based Systems] | Improve dynamic classifier selection accuracy under severe label noise | Meta-learning sample discrimination framework to identify and filter noisy instances before DES | 20 benchmark datasets from UCI and KEEL | Symmetric and asymmetric label noise ($10\%$ to $40\%$) | Sample-filtered Dynamic Ensemble Selection | Classification Accuracy, Macro-F1, Wilcoxon test | Meta-learned sample discrimination prevents noisy instances from biasing local competence regions | Restricted strictly to label noise; requires training an auxiliary meta-classifier on sample characteristics | Xu et al. filter corrupted training instances locally; RobustSelect models corruption profiles globally to adaptively blend model weights |
| **Li et al. (2022)** [J. Manuf. Syst.] | Automate algorithm selection for industrial classification tasks | Extracted 32 statistical, information, and distance meta-features; $k$-NN meta-learning matcher | 34 popular UCI and industrial benchmark datasets | None. Evaluated on clean industrial datasets | Top-1 feature-nearest algorithm recommendation | Classification Accuracy, Ranking Error, F1 | Meta-feature matching effectively predicts suitable classification algorithms for manufacturing problems | Evaluates static clean data only; recommends single models rather than ensembled combinations | Li et al. recommend single algorithms on clean data; RobustSelect evaluates ensembling robustness under progressive data quality degradation |
| **Garouani et al. (2022)** [J. Big Data] | Automate algorithm selection and configuration in industrial big data streams | Meta-knowledge base relating dataset characteristics to pipeline performance metrics | Multiple industrial big data streams and UCI benchmarks | Distribution shifts inherent to streaming data (no controlled injection) | Meta-model recommendation of top-$k$ candidate algorithms | Accuracy, Execution Time, Memory Footprint | Meta-learning reduces exploration time by $70\%$ compared to grid search | Does not systematically vary corruption severity; heuristic mapping without formal hypothesis testing | Garouani et al. focus on computational throughput in streaming big data; RobustSelect conducts controlled statistical hypothesis testing under 4 corruptions |
| **Shao et al. (2023)** *EFFECT* [Inf. Sci.] | Provide human-understandable explanations for meta-learning algorithm recommendations | Meta-explanation framework using SHAP values computed over dataset meta-features | Real classification benchmarks from OpenML and UCI | None. Evaluated on clean tabular benchmarks | Meta-learner predicting algorithm accuracy rankings | NDCG, Ranking Loss, Explanation Fidelity | Explanations reveal which meta-features (e.g., class imbalance, feature ratio) drive model choices | Explanations describe clean data properties; does not explain degradation under data quality variations | Shao et al. explain clean meta-feature choices; RobustSelect quantifies algorithmic degradation trajectories under explicit data corruptions |
| **Parmezan et al. (2021)** [Expert Syst. Appl.] | Automate recommendation of feature selection methods based on dataset properties | Extracted comprehensive meta-features to train meta-models recommending feature selectors | 213 OpenML and UCI benchmark datasets | None. Clean data feature-selection benchmarks | Meta-classifier predicting top-performing feature selection method | Accuracy, Kendall's tau, Spearman's rho | Meta-learning successfully identifies optimal feature selection methods across diverse dimensionalities | Focuses entirely on feature selection preprocessing rather than model selection or ensembling | Parmezan et al. recommend feature selection algorithms; RobustSelect evaluates predictive model ensembling under multi-type data quality variations |
| **Demšar (2006)** [JMLR] | Establish rigorous, non-parametric statistical testing protocols for comparing classifiers | Theoretical and empirical comparison of omnibus and post-hoc statistical tests | Benchmark suites across multiple datasets | Methodological paper on benchmark design | Not an algorithm selection system (statistical standard) | Friedman omnibus test, Wilcoxon signed-rank test, Bonferroni/Holm corrections | Recommends non-parametric rank tests (Friedman + post-hoc Wilcoxon) over paired t-tests or ANOVA | Low statistical power when number of benchmark datasets $N < 10$ | Demšar establishes the inferential standard implemented by RobustSelect; RobustSelect executes Demšar's exact protocol across 950 conditions |

---

## 3. Structural Comparison of Problem Formulations

```
Auto-sklearn:
  X_clean ─────────────────────────► [ Meta-Learning Warm-Start ] ──► [ Bayesian Opt ] ──► [ Ensemble Selection ]

Dynamic Selection (Walmsley / Xu):
  X_noisy (Labels) ────────────────► [ Sample Discrimination / DES ] ──► [ Local Instance Selection ]

RobustSelect (This Study):
  X_corrupted (Noise, Missing, Outliers, Labels)
         │
         ├───► [ 3-Fold Stratified CV on Corrupted Train ] ───────► v_hat (Validation Signal)
         │                                                                   │
         └───► [ Meta-Features ] ──► [ LODO Historical Robustness KB ] ──► P (Transfer Prior)
                                                                             │
                                                                   w = α·P + (1-α)·v_hat
                                                                             │
                                                                   [ Empirical Null Result: M5 ≈ M3 ]
```

---

## 4. Key Takeaways from the Matrix

1. **Absence of Multi-Corruption Meta-Learning:** Not a single existing meta-learning or algorithm-selection framework evaluates combined multi-corruption tabular data (missingness, Gaussian noise, outliers, and label noise) across progressive severity scales.
2. **Local vs Global Adaptation:** Existing robustness literature in ensembling (e.g., Walmsley et al., Xu et al.) focuses exclusively on local per-sample dynamic selection under label noise, whereas RobustSelect investigates whether global cross-dataset robustness knowledge can be transferred.
3. **Rigorous Methodological Foundation:** RobustSelect strictly implements the Demšar (2006) non-parametric testing standard, ensuring that comparative claims are supported by legitimate inferential statistics rather than uncorrected raw averages.
