# ROBUSTSELECT — COMPARATIVE LITERATURE ANALYSIS (REVISION 1)
**Document ID:** RS-COMP-01-REV1  
**Timestamp:** 2026-10-31T11:25:00+05:30  
**Phase:** Comparative Research & Benchmark Positioning (Audit Revision)  
**Target Repository:** `C:\Users\hrish\Desktop\3rd year\1st sem\DS\cp\DS_CP\DS_CP`  
**Supercedes:** `results/research_comparison/01_literature_comparison.md` (Original preserved)

---

## 1. Executive Summary & Problem Framing

Machine learning benchmarks traditionally evaluate algorithms on curated, pristine datasets under the implicit assumption that training, validation, and deployment partitions share clean, identically distributed feature representations. In production tabular deployments (healthcare, credit scoring, industrial manufacturing, and forensic analysis), data quality varies dynamically due to missing sensor telemetry, calibration drift, Gaussian transmission noise, transcription errors, and asymmetric label flipping.

The **RobustSelect** project investigates an empirical research question:
> *Does the best-performing machine learning model shift when tabular data quality varies, and does transferring historical robustness priors across datasets provide a measurable advantage over validation-based ensembling?*

This document reviews five intersecting bodies of literature:
1. Automated Machine Learning (AutoML) & CASH (Combined Algorithm Selection and Hyperparameter optimization)
2. Meta-Learning for Tabular Classification
3. Algorithmic Robustness under Controlled Data Quality Perturbations
4. Dynamic and Adaptive Ensemble Weighting
5. Data-Centric AI and Data Quality Engineering

---

## 2. Review of Thematic Research Streams

### 2.1 Automated Machine Learning (AutoML) & Algorithm Selection
The Combined Algorithm Selection and Hyperparameter optimization (CASH) problem was formalized by Thornton et al. (Auto-WEKA, 2013) and extended by Feurer et al. (Auto-sklearn, 2015; Auto-sklearn 2.0, 2022).
- **Established Findings:** Auto-sklearn demonstrates that Bayesian optimization (SMAC) combined with meta-learning (warm-starting hyperparameter search from historical dataset similarity) and post-hoc greedy ensemble selection (Caruana et al., 2004) significantly improves classification performance on clean benchmarks compared to standalone models.
- **Scope Boundary Relative to RobustSelect:** AutoML systems are primarily engineered for clean data regimes. In production scenarios where incoming data exhibits unknown or progressive degradation, running full Bayesian optimization pipelines from scratch incurs substantial computational overhead. Furthermore, meta-features extracted from clean historical datasets may provide inaccurate initialization priors for heavily corrupted datasets.

### 2.2 Meta-Learning for Tabular Classification
Meta-learning frameworks extract statistical, information-theoretic, and landmark meta-features to predict algorithm performance on new tasks:
- **Li et al. (2022):** Extracted 32 dataset characteristics across 34 manufacturing and UCI datasets, using feature-nearest algorithm selection ($k$-NN) to match algorithms to industrial problem profiles.
- **Garouani et al. (2022, 2023):** Developed meta-knowledge bases and autoencoder-kNN meta-models to recommend top-$k$ classification configurations across industrial big data streams.
- **Shao et al. (EFFECT, 2023):** Introduced an explainable meta-learning framework utilizing SHAP values over dataset meta-features to interpret why a particular algorithm is recommended for a given tabular dataset.
- **Parmezan et al. (2021):** Evaluated meta-learning models to automate the recommendation of feature-selection algorithms across 213 benchmark datasets.
- **Scope Boundary Relative to RobustSelect:** Existing meta-learning frameworks extract meta-features almost exclusively from *unperturbed* data. They do not treat corruption family (missingness, additive noise, extreme outliers, label noise) or corruption severity tiers ($5\%$ to $30\%$) as explicit variables within the meta-learning space.

### 2.3 Algorithmic Robustness Under Controlled Data Perturbations
- **Computer Vision Benchmarks:** Hendrycks & Dietterich (2019) introduced ImageNet-C, formalizing 15 corruption types across 5 severity levels to benchmark deep learning robustness. However, continuous image corruptions (e.g., blur, frost, fog) do not map directly to tabular data structures.
- **Tabular Data Perturbations:** While empirical studies examine isolated noise types (e.g., Frenay & Verleysen, 2014, on label noise; Batista & Monard, 2003, on missing data imputation), multi-type corruption evaluations across progressive severities remain relatively rare in tabular domains.
- **Walmsley et al. (2022):** Systematically analyzed the vulnerability of Dynamic Selection (DES) algorithms under synthetic label noise across 16 datasets, finding that label noise severely corrupts local competence estimation.
- **Xu et al. (2024):** Proposed a meta-learning-based sample discrimination framework to filter noisy instances before applying dynamic classifier selection under label noise.

### 2.4 Dynamic Ensemble Selection (DES) & Adaptive Weighting
Ensembling combines diverse base models to mitigate individual model fragility:
- **Static Ensembling:** Stacking (Wolpert, 1992) and cross-validation weighting assign fixed global weights across all test observations based on validation-set performance.
- **Dynamic Selection (DES):** Techniques such as KNORA-E, KNORA-U (Ko et al., 2008), and DES-lib (Cruz et al., 2018) evaluate classifier competence locally within the $k$-nearest neighbors of each specific test instance.
- **Scope Boundary Relative to RobustSelect:** Dynamic Ensemble Selection methods compute competence on local validation neighborhoods without incorporating historical cross-dataset robustness knowledge. Conversely, pure historical prior transfer ignores local empirical validation signals on the target dataset.

---

## 3. Methodological Positioning of RobustSelect

| Dimension | Standard AutoML (e.g., Auto-sklearn) | Dynamic Ensemble Selection (e.g., DES-lib) | RobustSelect Framework (This Study) |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Joint algorithm selection and hyperparameter optimization | Per-instance local classifier selection | Global adaptive ensembling under data quality degradation |
| **Data Quality Assumption** | Clean / static tabular data | Clean local regions (vulnerable to noise) | Multi-corruption perturbations (MCAR, Gaussian noise, outliers, label noise) |
| **Prior Mechanism** | Bayesian optimization warm-start | None (instance-level $k$-NN competence) | Leave-One-Dataset-Out (LODO) transfer prior blended linearly with validation CV weights |
| **Decision Rule** | Highest expected acquisition / validation F1 | Competence threshold in local region | Pre-registered dual-criterion superiority test vs CV-weighted ensemble |
| **Evaluation Scope** | Single dataset clean split | Clean benchmark suites | 950 conditions (8 KB datasets + 2 Unseen datasets across 6 severities) |

---

## 4. Key Takeaways for Academic Reporting

1. **Established Literature:** Extensive published research confirms that data quality degradation impacts algorithm performance, and that ensembling generally mitigates individual model fragility on clean data.
2. **Identified Gap:** Prior meta-learning and algorithm-selection frameworks have largely focused on clean data benchmarks, while prior robustness ensembling studies have focused almost exclusively on local instance selection under label noise alone.
3. **RobustSelect Study:** Investigates whether historical, dataset-level robustness priors can be transferred across datasets to guide model selection under progressive tabular corruptions, evaluating this hypothesis against empirical validation baselines using non-parametric statistical tests across 8 Knowledge Base datasets and 2 unseen test datasets.
