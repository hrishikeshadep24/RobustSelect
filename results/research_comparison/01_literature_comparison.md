# ROBUSTSELECT — COMPARATIVE LITERATURE ANALYSIS
**Document ID:** RS-COMP-01  
**Timestamp:** 2026-10-31T11:15:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning  
**Repository Location:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  

---

## 1. Executive Summary & Problem Framing

Machine learning benchmarks traditionally evaluate algorithms on pristine, curated datasets under the implicit assumption that training and deployment data share identically distributed, high-quality feature spaces. In operational tabular domains (finance, healthcare, manufacturing, and forensics), however, data quality fluctuates dynamically due to missing sensor reads, precision degradation, calibration drift, transmission noise, and transcription errors.

The **RobustSelect** project investigates the core research question:
> *Does the best-performing machine learning model shift when tabular data quality varies, and can adaptive model selection with historical prior transfer outperform empirical validation baselines?*

This document provides a systematic review of five intersecting bodies of literature:
1. Automated Machine Learning (AutoML) & Algorithm Selection
2. Meta-Learning for Tabular Classification
3. Algorithmic Robustness under Data Quality Perturbations
4. Dynamic and Adaptive Ensemble Weighting
5. Data-Centric AI and Data Quality Engineering

---

## 2. Review of Thematic Research Streams

### 2.1 Automated Machine Learning (AutoML) & Algorithm Selection
The foundational formulation of Combined Algorithm Selection and Hyperparameter optimization (CASH) was formalized by Thornton et al. (Auto-WEKA, 2013) and extended by Feurer et al. (Auto-sklearn, 2015; Auto-sklearn 2.0, 2022).
- **Accomplishment:** Auto-sklearn demonstrates that Bayesian optimization (SMAC) combined with meta-learning (warm-starting from similar datasets) and post-hoc ensemble selection (Caruana et al., 2004) significantly outperforms standalone single models on clean benchmarks.
- **Critical Limitation Relevant to RobustSelect:** AutoML pipelines assume that datasets are static and clean. When data quality degrades at deployment time, the optimization search space becomes computationally prohibitive to rerun from scratch, and meta-features extracted from clean historical datasets may provide misleading initialization priors.

### 2.2 Meta-Learning for Tabular Classification
Meta-learning systems extract statistical, information-theoretic, and landmark meta-features to map dataset properties to algorithm performance:
- **Li et al. (2022):** Extracted 32 dataset characteristics across 34 manufacturing and UCI datasets, using feature-nearest algorithm selection to match algorithms to industrial problem profiles.
- **Garouani et al. (2022, 2023):** Built meta-knowledge bases and autoencoder-kNN meta-models to recommend top-$k$ classification configurations across industrial big data streams.
- **Shao et al. (EFFECT, 2023):** Developed an explainable meta-learning framework utilizing SHAP values over meta-features to explain why a particular classifier is recommended for a given tabular dataset.
- **Parmezan et al. (2021):** Evaluated meta-learning for feature selection recommendation across 213 benchmark datasets.
- **Critical Limitation Relevant to RobustSelect:** Existing meta-learning frameworks extract meta-features exclusively from the *unperturbed* data distribution. None of these systems explicitly model corruption type (missingness, Gaussian noise, outliers, label noise) or progressive severity tiers ($5\%$ to $30\%$) as dynamic axes in the meta-learning space.

### 2.3 Algorithmic Robustness Under Controlled Data Perturbations
- **Computer Vision Precedents:** Hendrycks & Dietterich (2019) introduced ImageNet-C, formalizing 15 corruption types across 5 severity levels. This standardized corruption benchmark revealed that architectural improvements on clean data do not necessarily translate to robust out-of-distribution performance.
- **Tabular Data Perturbations:** While several empirical studies examine isolated noise types (e.g., Frenay & Verleysen, 2014, on label noise; Batista & Monard, 2003, on missing data imputation), comprehensive multi-corruption tabular benchmarks have remained scarce.
- **Walmsley et al. (2022):** Systematically investigated the sensitivity of Dynamic Selection algorithms to label noise across 16 datasets, showing that local competence estimation degrades rapidly when training labels are noisy.
- **Xu et al. (2024):** Proposed a meta-learning-based sample discrimination framework to filter noisy instances before applying dynamic classifier selection under label noise.

### 2.4 Dynamic Ensemble Selection (DES) & Adaptive Weighting
Ensemble selection seeks to combine diverse base classifiers:
- **Static Ensembling:** Stacking (Wolpert, 1992) and cross-validation weighting assign fixed global weights across all instances.
- **Dynamic Selection (DES):** Techniques such as KNORA-E, KNORA-U (Ko et al., 2008), and DES-lib (Cruz et al., 2018) evaluate classifier competence locally within the $k$-nearest neighbors of a query test instance.
- **Critical Limitation Relevant to RobustSelect:** Dynamic Ensemble Selection methods compute competence on the target validation partition without incorporating historical robustness priors learned across other datasets. Conversely, pure prior transfer ignores local empirical validation signals.

---

## 3. Positioning RobustSelect

| Dimension | Standard AutoML (e.g., Auto-sklearn) | Dynamic Ensemble Selection (e.g., DES-lib) | RobustSelect Framework |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Joint algorithm selection and hyperparameter optimization | Per-instance local classifier selection | Global adaptive ensembling under data quality degradation |
| **Data Quality Assumption** | Clean / static tabular data | Clean local regions (vulnerable to noise) | Multi-corruption perturbations (MCAR, noise, outliers, label flips) |
| **Prior Mechanism** | Bayesian optimization warm-start | None (instance-level $k$-NN competence) | LODO transfer prior blended linearly with validation CV weights |
| **Decision Rule** | Highest expected acquisition / validation F1 | Competence threshold in local region | Pre-registered dual-criterion superiority test vs CV-weighted ensemble |
| **Evaluation Scope** | Single dataset clean split | Clean benchmark suites | 950 conditions (8 KB + 2 Unseen datasets across 6 severities) |

---

## 4. Key Takeaways for the Research Paper

1. Existing research extensively demonstrates that data quality degradation alters algorithm performance, but has studied corruptions in isolated silos (mostly label noise or missingness alone).
2. Existing meta-learning literature has largely ignored corruption type and severity as first-class meta-features.
3. RobustSelect explicitly unifies multi-type data quality degradation with meta-learning prior transfer, providing a rigorous, pre-registered experimental test of whether historical robustness priors transfer to unseen data quality conditions.
