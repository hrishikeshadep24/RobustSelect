# ROBUSTSELECT — COMPARATIVE RESEARCH MATRIX (REVISION 1)
**Document ID:** RS-COMP-02-REV1  
**Timestamp:** 2026-10-31T11:28:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning (Audit Revision)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Supercedes:** `results/research_comparison/02_research_comparison_matrix.md` (Original preserved)

---

## 1. Overview & Verification Protocol

This matrix compares **RobustSelect** against eight peer-reviewed benchmark studies. All bibliographic entries have been independently verified against official publisher records (JMLR, Elsevier ScienceDirect, Springer Nature, ACM Digital Library, and CrossRef).

To ensure academic transparency, the **Limitations** column explicitly distinguishes:
1. **[Author-Documented]**: Limitations explicitly acknowledged by the original paper's authors.
2. **[Our Interpretation]**: Analytical scope assessment formulated specifically in the context of the RobustSelect research questions.

---

## 2. Comparative Research Matrix

| Paper & Bibliographic Details | Research Objective | Proposed Methodology | Evaluated Datasets | Data Quality Variations | Model Selection Strategy | Evaluation Metrics | Author-Reported Main Findings | Limitations ([Author-Documented] vs [Our Interpretation]) | Methodological Relationship to RobustSelect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Feurer et al. (2022)**<br>*Auto-Sklearn 2.0*<br>JMLR, 23(261):1–61<br>DOI: [10.48550/arXiv.2007.04074](https://doi.org/10.48550/arXiv.2007.04074) | Automate combined algorithm selection and hyperparameter optimization (CASH) without manual configuration | Meta-learning for warm-starting Bayesian optimization (SMAC) followed by Caruana greedy ensemble selection | 39 OpenML AutoML benchmark datasets | None. Evaluated strictly on clean, unperturbed tabular data | Bayesian optimization guided by acquisition function + post-hoc ensembling | Balanced Error Rate, Classification Accuracy, Rank | Meta-learning warm-starts find high-performing pipelines faster than random search or static defaults | **[Author-Documented]:** High computational cost (requires up to several hours per dataset); can overfit small training sets.<br>**[Our Interpretation]:** Assumes clean training/test data; does not evaluate resilience under progressive tabular corruptions. | Auto-sklearn optimizes clean CASH pipelines using heavy search; RobustSelect evaluates fixed candidate models under progressive tabular corruptions without iterative hyperparameter optimization. |
| **Walmsley et al. (2022)**<br>Inf. Fusion, 80:104–120<br>DOI: [10.1016/j.inffus.2021.10.015](https://doi.org/10.1016/j.inffus.2021.10.015) | Investigate how label noise impacts Dynamic Selection (DES) algorithms | Injected synthetic symmetric and pair-flip label noise into training sets; evaluated DES competence estimation | 16 UCI benchmark classification datasets | Synthetic label noise ($5\%$ to $40\%$ noise levels) | Dynamic Ensemble Selection (KNORA-E, KNORA-U, DES-P, FIRE-DES++) | Classification Accuracy, Friedman omnibus test, Wilcoxon test | Label noise severely corrupts local neighborhood competence; noise filtering improves DES robustness | **[Author-Documented]:** Filtering strategies can remove valuable boundary instances in high-overlap regions.<br>**[Our Interpretation]:** Evaluates label noise only (no missingness, Gaussian noise, or outliers); instance-level local selection without cross-dataset prior transfer. | Walmsley et al. evaluate local instance-level dynamic selection under label noise; RobustSelect evaluates global adaptive ensembling across 4 distinct corruption families. |
| **Xu et al. (2024)**<br>Knowl.-Based Syst., 295:111811<br>DOI: [10.1016/j.knosys.2024.111811](https://doi.org/10.1016/j.knosys.2024.111811) | Improve dynamic classifier selection accuracy under severe label noise | Meta-learning sample discrimination framework to identify and filter noisy instances before DES | 20 benchmark datasets from UCI and KEEL | Symmetric and asymmetric label noise ($10\%$ to $40\%$) | Sample-filtered Dynamic Ensemble Selection | Classification Accuracy, Macro-F1, Wilcoxon signed-rank test | Meta-learned sample discrimination prevents noisy instances from biasing local competence regions | **[Author-Documented]:** Discrimination accuracy drops when noise levels exceed $40\%$; computational overhead from training sample-level meta-classifiers.<br>**[Our Interpretation]:** Restricted strictly to label noise; requires training an auxiliary meta-classifier on sample characteristics. | Xu et al. filter corrupted training instances locally; RobustSelect models corruption profiles globally to adaptively blend model weights. |
| **Li et al. (2022)**<br>J. Manuf. Syst., 62(4):767–776<br>DOI: [10.1016/j.jmsy.2021.03.007](https://doi.org/10.1016/j.jmsy.2021.03.007) | Automate algorithm selection for industrial classification tasks | Extracted 32 statistical, information, and distance meta-features; $k$-NN meta-learning matcher | 34 popular UCI and industrial benchmark datasets | None. Evaluated on clean industrial datasets | Feature-nearest single algorithm recommendation | Classification Accuracy, Ranking Error, F1 | Meta-feature matching effectively predicts suitable classification algorithms for manufacturing problems | **[Author-Documented]:** Prediction accuracy depends heavily on the quality and diversity of historical meta-training cases.<br>**[Our Interpretation]:** Evaluates static clean data only; recommends single models rather than ensembled combinations. | Li et al. recommend single algorithms on clean data; RobustSelect adapts this concept in baseline M4 (Historical Selection) and tests linear ensembling under data corruptions. |
| **Garouani et al. (2022)**<br>J. Big Data, 9:57<br>DOI: [10.1186/s40537-022-00612-4](https://doi.org/10.1186/s40537-022-00612-4) | Automate algorithm selection and configuration in industrial big data streams | Meta-knowledge base relating dataset characteristics to pipeline performance metrics | Multiple industrial big data streams and UCI benchmarks | Distribution shifts inherent to streaming data (no controlled injection) | Meta-model recommendation of top-$k$ candidate algorithms | Classification Accuracy, Execution Time, Memory Footprint | Meta-learning reduces exploration time by $70\%$ compared to grid search | **[Author-Documented]:** High meta-feature extraction latency on large data streams.<br>**[Our Interpretation]:** Heuristic mapping without controlled corruption severity tiers; does not perform formal statistical hypothesis testing on test splits. | Garouani et al. focus on computational throughput in streaming big data; RobustSelect conducts controlled statistical hypothesis testing under 4 corruptions. |
| **Shao et al. (2023)**<br>*EFFECT*<br>Inf. Sci., 622:211–234<br>DOI: [10.1016/j.ins.2022.11.144](https://doi.org/10.1016/j.ins.2022.11.144) | Provide human-understandable explanations for meta-learning algorithm recommendations | Meta-explanation framework using SHAP values computed over dataset meta-features | Real classification benchmarks from OpenML and UCI | None. Evaluated on clean tabular benchmarks | Meta-learner predicting algorithm accuracy rankings | NDCG, Ranking Loss, Explanation Fidelity | Explanations reveal which meta-features (e.g., class imbalance, feature ratio) drive model choices | **[Author-Documented]:** Computing SHAP values across extensive meta-feature sets is computationally demanding.<br>**[Our Interpretation]:** Explanations describe clean data properties; does not explain degradation under data quality variations. | Shao et al. explain clean meta-feature choices; RobustSelect quantifies algorithmic degradation trajectories under explicit data corruptions. |
| **Parmezan et al. (2021)**<br>Expert Syst. Appl., 185:115589<br>DOI: [10.1016/j.eswa.2021.115589](https://doi.org/10.1016/j.eswa.2021.115589) | Automate recommendation of feature selection methods based on dataset properties | Extracted comprehensive meta-features to train meta-models recommending feature selectors | 213 OpenML and UCI benchmark datasets | None. Clean data feature-selection benchmarks | Meta-classifier predicting top-performing feature selection method | Accuracy, Kendall's $\tau$, Spearman's $\rho$ | Meta-learning successfully identifies optimal feature selection methods across diverse dimensionalities | **[Author-Documented]:** Performance varies significantly across different classifier families used to evaluate the selected features.<br>**[Our Interpretation]:** Focuses entirely on feature selection preprocessing rather than model selection or ensembling. | Parmezan et al. recommend feature selection algorithms; RobustSelect evaluates predictive model ensembling under multi-type data quality variations. |
| **Demšar (2006)**<br>JMLR, 7:1–30<br>URL: [jmlr.org/papers/v7/demsar06a.html](https://www.jmlr.org/papers/v7/demsar06a.html) | Establish rigorous, non-parametric statistical testing protocols for comparing classifiers | Theoretical and empirical comparison of omnibus and post-hoc statistical tests | Benchmark suites across multiple datasets | Methodological paper on benchmark design | Statistical testing standard | Friedman omnibus test, Wilcoxon signed-rank test, Bonferroni/Holm corrections | Recommends non-parametric rank tests (Friedman + post-hoc Wilcoxon) over paired t-tests or ANOVA | **[Author-Documented]:** Low statistical power when number of benchmark datasets $N < 10$ (minimum achievable two-tailed Wilcoxon $p$-value for $N=8$ is $\approx 0.0078$).<br>**[Our Interpretation]:** Methodological standard directly adopted by RobustSelect for evaluating $N=8$ Knowledge Base datasets. | Demšar establishes the inferential standard implemented by RobustSelect; RobustSelect executes Demšar's exact protocol across 950 conditions. |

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

1. **Distinct Research Scopes:** Prior literature has established AutoML optimization on clean data (Feurer et al.) and local dynamic selection under label noise (Walmsley et al., Xu et al.).
2. **First-Class Corruption Axis:** RobustSelect introduces a structured evaluation framework where corruption family and severity tiers serve as systematic experimental axes.
3. **Transparent Methodology:** Limitations are explicitly attributed either to original author declarations or our own analytical interpretation.
