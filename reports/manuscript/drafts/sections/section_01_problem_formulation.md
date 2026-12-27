# Section 1: Problem Formulation and Research Objectives

## 1.1 Research Problem and Motivation

Operational machine learning systems routinely encounter data quality degradation, including missing attributes, sensor distortion, extreme outliers, and label noise (Whang et al., 2023; Jarrahi et al., 2023). Unlike vision or natural language processing, where spatial or sequential structures provide inductive regularization, tabular data exhibits heterogeneous attribute types, unstandardized scales, and an absence of spatial locality, rendering it acutely vulnerable to input corruptions (Fu et al., 2024).

Formally, extending Rice's algorithm selection framework (Rice, 1976), let a tabular dataset be $D = \{(\mathbf{x}_i, y_i)\}_{i=1}^N$, with features $\mathbf{x}_i \in \mathcal{X}$ and discrete labels $y_i \in \mathcal{Y} = \{1, \dots, C\}$. Operational deployment subjects inputs to an unobserved corruption operator $T_s: \mathcal{X} \to \tilde{\mathcal{X}}$ parameterized by severity $s \in [0, 1]$. Given a candidate portfolio of $K$ diverse classification models $\mathcal{M} = \{m_1, \dots, m_K\}$, model selection aims to determine an ensemble weighting $\mathbf{w} \in \Delta^{K-1}$ maximizing Macro-F1 on corrupted test data $\tilde{D}_{\text{test}} \sim P_{\text{corrupt}}(\mathbf{x}, y)$.

Conventional Automated Machine Learning (AutoML) frameworks and post-hoc selection methods benchmark models via cross-validation (CV) on uncorrupted training splits or clean validation partitions (Caruana et al., 2004; Feurer et al., 2022). This introduces an unmodeled operational vulnerability: models that maximize clean-validation accuracy often degrade catastrophically under test-time corruptions (Hendrycks & Dietterich, 2019). Because ground-truth labels are unavailable at deployment, an operational system cannot query a clean validation oracle. Model selection must therefore operate *in-situ*, relying solely on corrupted training folds and historical domain knowledge.

## 1.2 Research Gap

Existing literature in automated model selection exhibits four primary limitations:

1. **Absence of Tabular Corruption Benchmarks:** While vision benchmarks standardize multi-severity corruptions (e.g., ImageNet-C) (Hendrycks & Dietterich, 2019; Erichson et al., 2024), tabular domains lack systematic benchmarks mapping degradation trajectories across canonical corruption types (Fu et al., 2024; Zha et al., 2025).
2. **Fragility of Local Dynamic Selection:** Dynamic ensemble selection (DES) frameworks (e.g., KNORA) (Ko et al., 2008; Cruz et al., 2018) estimate instance competence via $k$-nearest validation neighbors. Under label or feature noise, nearest-neighbor graphs degrade rapidly, causing selection failure (Walmsley et al., 2022; Xu et al., 2024).
3. **Unverified Transfer of Tabular Meta-Features:** Meta-learning routinely assumes statistical dataset meta-features (e.g., skewness, kurtosis) predict algorithm suitability (Parmezan et al., 2021; Uddin & Lu, 2024). Whether meta-features predict model degradation under corruption remains unproven. Across the eight knowledge-base datasets in this study, 203 of 204 Benjamini-Hochberg FDR-adjusted tests yielded $p_{\text{adj}} > 0.80$, and a matrix permutation test revealed no significant association between meta-feature distance and algorithm degradation distance ($r = -0.2117, p = 0.4239$).
4. **Dependence on Clean Validation Oracles:** Established ensembling methods, including greedy forward selection (Caruana et al., 2004), assume access to uncorrupted validation data. Selection strategies operating strictly *in-situ* on corrupted training folds remain largely unaddressed.

## 1.3 Research Questions and Objectives

This study addresses the Main Research Question (**MRQ**):
> *Can historical meta-learning priors of algorithm robustness improve in-situ model selection on an unseen target dataset subject to operational data quality variations, when evaluated strictly on target datasets excluded from the prior's knowledge base, compared to empirical in-situ cross-validation alone?*

We structure the investigation around six Supporting Research Questions (**SRQs**):
- **SRQ1 (Vulnerability Profiling):** Do candidate classifiers exhibit differential, perturbation-specific degradation profiles across missingness, Gaussian noise, Tukey outliers, and label noise?
- **SRQ2 (Meta-Feature Predictability):** Across the eight knowledge-base datasets, do structural meta-features predict degradation rates under controlled corruptions?
- **SRQ3 (Dataset Similarity Transfer):** Across the eight knowledge-base datasets, does proximity in meta-feature space correlate with similarity in degradation profiles?
- **SRQ4 (Prior Transfer Efficacy):** Does combining historical priors with in-situ CV improve test Macro-F1 over in-situ CV alone on target datasets excluded from the knowledge base?
- **SRQ5 (Baseline Comparison with Access Asymmetry):** How does in-situ CV ensembling compare against external greedy (Caruana) and dynamic (KNORA) selection, given their clean-validation access advantage?
- **SRQ6 (Held-Out Severities and Transfer Stability):** How does selection performance behave across held-out corruption severities ($s \in \{0.15, 0.25\}$), and what descriptive stability is observed on two unseen transfer datasets?

Correspondingly, we define four core Research Objectives (**ROs**):
1. **RO1:** Construct a multi-severity tabular corruption benchmark evaluating six base classifier families across four perturbation classes at severities $s \in [0.05, 0.30]$.
2. **RO2:** Formulate an in-situ continuous CV ensembling method (Method M3) using temperature-scaled softmax weighting ($\tau = 0.25$) on corrupted training folds.
3. **RO3:** Formulate a hybrid selection architecture (Method M5) blending historical robustness priors with in-situ CV scores via convex combination ($w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$).
4. **RO4:** Conduct non-parametric statistical hypothesis testing (Friedman omnibus and step-down Holm-adjusted Wilcoxon tests) following Demšar (2006) and García and Herrera (2008), with the dataset ($N=8$) as the independent unit of analysis.

## 1.4 Scope and Research Contributions

The empirical scope is restricted to supervised tabular classification across eight OpenML Knowledge Base datasets and two unseen transfer benchmarks. Candidate algorithms comprise six model families: Logistic Regression, $k$-NN, Decision Trees, Random Forests, SVM (RBF), and XGBoost. Perturbations are synthetic operations with severity $s \in [0.05, 0.30]$. Crucially, external baselines (Caruana and KNORA) access a pristine 20% validation split, whereas proposed in-situ methods operate strictly on corrupted training folds. Evaluation on two unseen datasets (Adult and Letter) provides descriptive evidence of stability across 150 conditions, rather than inferential proof of universal generalization.

Within this bounded scope, this study delivers five verified contributions:

1. **Mapping Tabular Vulnerability Profiles:** We demonstrate that classifier degradation is perturbation-specific: tree-based models maintain stability under extreme Tukey outliers, whereas distance- and margin-based models suffer severe degradation (Friedman $Q = 15.62, p = 0.0080$).
2. **In-Situ Continuous CV Defense:** We establish that temperature-scaled softmax weighting on corrupted training folds (Method M3, Macro-F1 = $0.8100$) provides an effective defense against corruption, outperforming single-model CV selection (Method M1, Macro-F1 = $0.7898$).
3. **Empirical Parity of Historical Robustness Priors:** We provide an empirical audit demonstrating that blending historical robustness priors with in-situ CV (Method M5, Macro-F1 = $0.8098$) achieves empirical parity with in-situ CV alone (Method M3, Macro-F1 = $0.8100$; paired Wilcoxon $W = 14.0, p = 1.0$), establishing that in-situ CV provides the primary selection signal under the evaluated operational conditions.
4. **Competitive Parity Under Validation Access Asymmetry:** We demonstrate that in-situ continuous ensembling matches the performance of Caruana Greedy Selection ($0.8098$ vs. $0.8099$, Wilcoxon $p = 1.0$) and numerically exceeds Dynamic Selection (KNORA-E: $0.8083$; KNORA-U: $0.8051$), despite Caruana and KNORA receiving privileged access to an uncorrupted validation partition.
5. **Controlled Test Isolation Protocol:** We execute an evaluation protocol governed by strict physical test-read caps (50 reads for Phase 7, 40 reads for Amendment 4) with write-ahead transaction logging, ensuring verifiable isolation of test partitions.
