# ROBUSTSELECT: SECTION-BY-SECTION REFERENCE MAPPING DIRECTORY
**Document ID:** RS-REF-MAP-01  
**Date:** 2026-10-31T15:20:00+05:30  
**Status:** COMPLETE & AUDITED  
**Governing Standard:** `MASTER_RESEARCH_PAPER_PLAYBOOK.docx` (Sections 4, 6, & 10)  
**Output Location:** `results/manuscript/reference_mapping.md`  

---

## 1. Executive Summary & Bibliographic Architecture

This document establishes the authoritative, section-by-section mapping between the **14 verified primary references** (audited in `results/manuscript_audit/reference_audit.md`) and the 11 manuscript sections defined in `results/manuscript/paper_blueprint.md`.

### Core Mapping Principles:
1. **Separation of Metadata and Claim Support:** Every citation has been verified for existence, authorship, venue, and DOI. In this mapping, each reference is tied strictly to the precise empirical or theoretical claims it supports in the manuscript.
2. **Explicit Qualification of Epistemic Boundaries:** Where our empirical findings adapt, qualify, or contrast with cited literature (e.g., M4 as an adaptation of Li et al., or the failure of meta-features contrasting with Parmezan et al. and Uddin & Lu), the boundary is documented to prevent over-generalization.
3. **Methodological Asymmetry Transparency:** Citations to external baselines (Caruana et al. 2004, Ko et al. 2008, Cruz et al. 2018) explicitly note that these baselines relied on uncorrupted validation partitions ($20\%$), whereas proposed in-situ methods operated under corrupted training cross-validation.
4. **Thematic Survey Nature:** The literature review is formally declared as an *exploratory thematic survey* across four conceptual pillars (Data-Centric AI, AutoML Meta-Learning, Dynamic Ensemble Selection, and Robustness Benchmarks), not an exhaustive PRISMA systematic review.

---

## 2. Master Section-by-Section Reference Allocation Matrix

| Section # | Section Title | Primary Citations Allocated | Conceptual Role & Evidence Anchoring |
| :--- | :--- | :--- | :--- |
| **Sec 1** | **Introduction** | `Whang2021DataCentric`, `Feurer2022AutoSklearn`, `Caruana2004Ensemble` | Motivates the shift to Data-Centric AI; highlights the failure of clean-validation AutoML under deployment corruption. |
| **Sec 2** | **Related Work** | *All 14 Verified References* | Comprehensive thematic survey across Data-Centric AI, AutoML/Meta-Learning, Dynamic Selection, and Robustness Benchmarks. |
| **Sec 3** | **Problem Formulation** | `Hendrycks2019Benchmarking`, `Whang2021DataCentric` | Formalizes corruptions $\mathcal{C}$, severity grids $s \in \{0.05, \dots, 0.30\}$, and the evaluation objective under latent degradation. |
| **Sec 4** | **Proposed Methodology** | `Caruana2004Ensemble`, `Feurer2022AutoSklearn`, `Li2022FeatureNearest` | Derives the Bayesian formulation ($P_{\text{comb}} = P_{\text{prior}}^\alpha \cdot P_{\text{cv}}^{1-\alpha}$), softmax temperature ($\tau = 0.25$), and greedy candidate pool. |
| **Sec 5** | **Experimental Setup** | `Hendrycks2019Benchmarking`, `Cruz2018DESlib`, `Ko2008KNORA`, `Caruana2004Ensemble` | Details the 950 Phase 7 conditions, 520 Amendment 4 baseline conditions, and the 50-read/40-read cryptographic quarantine protocol. |
| **Sec 6** | **Results & Analysis** | `Demsar2006Statistical`, `Caruana2004Ensemble`, `Ko2008KNORA` | Governs the non-parametric statistical framework (Friedman $Q=20.83$, Wilcoxon-Holm battery); benchmarks M5 vs. external baselines. |
| **Sec 7** | **Discussion** | `Walmsley2022LabelNoise`, `Xu2024MetaDiscrimination`, `Parmezan2021MetaFeature`, `Uddin2024MetaFeatures` | Explains why prior integration stabilizes predictions; discusses failure of classical meta-features under corruption; contrasts with DES literature. |
| **Sec 8** | **Threats to Validity** | `Demsar2006Statistical`, `Caruana2004Ensemble`, `Ko2008KNORA`, `Li2022FeatureNearest` | Documents sample size constraints ($N=8$ KB, $N=2$ transfer), clean-validation baseline asymmetry, and synthetic perturbation scope. |
| **Sec 9** | **Conclusion & Future** | `Whang2021DataCentric`, `Feurer2022AutoSklearn` | Summarizes contributions, highlights in-situ ensembling, and outlines dynamic meta-feature extraction for future research. |
| **Sec 10**| **Declarations** | `Demsar2006Statistical` | Open science declarations, reproducibility seeds, and compliance with non-parametric reporting standards. |
| **Sec 11**| **References** | *All 14 Verified References* | Full bibliographic entries formatted with exact authors, venues, years, volumes, and DOIs/URLs. |

---

## 3. Deep-Dive Section Mapping with Claim Boundaries

### Section 1: Introduction
- **Target Narrative:** Modern automated machine learning (AutoML) optimizes algorithm selection under the assumption that training and deployment distributions are identical. However, in real-world tabular applications, data suffers from uncontrolled corruptions (sensor noise, transmission errors, label noise). We introduce RobustSelect to address this vulnerability.
- **Assigned Citations:**
  1. `Whang2021DataCentric` (Whang et al., 2021 / 2023)
     - *Claim Supported:* Data quality variations (noise, missingness, outliers, label noise) are primary drivers of machine learning failure in production, requiring a data-centric perspective.
     - *Claim Boundary:* Used to establish industrial motivation; does not provide specific tabular algorithm rankings.
  2. `Feurer2022AutoSklearn` (Feurer et al., 2022)
     - *Claim Supported:* Modern AutoML systems rely heavily on post-hoc ensemble selection and cross-validation on clean training distributions.
     - *Claim Boundary:* Identifies the standard paradigm that RobustSelect critiques when deployed under corruptions.
  3. `Caruana2004Ensemble` (Caruana et al., 2004)
     - *Claim Supported:* Greedy ensemble selection with replacement is an established, computationally efficient baseline for combining diverse model pools.
     - *Claim Boundary:* Introduces the ensembling paradigm evaluated throughout the paper.

---

### Section 2: Related Work & Thematic Survey
The literature review is organized into four distinct subsections:

#### 2.1 Data-Centric AI and Benchmark Perturbations
- **Assigned Citations:**
  1. `Whang2021DataCentric` (Whang et al., 2021 / 2023)
     - *Claim Supported:* Catalogs the taxonomy of data quality issues (missing values, Gaussian noise, adversarial/extreme outliers, mislabeling) and formalizes the need for data hygiene and robustness.
  2. `Hendrycks2019Benchmarking` (Hendrycks & Dietterich, 2019)
     - *Claim Supported:* Establishing systematic multi-severity corruption benchmarks ($s \in [0.05, 0.30]$) is the gold standard for stress-testing model robustness.
     - *Claim Boundary & Qualification:* Hendrycks & Dietterich focused on computer vision (ImageNet-C); RobustSelect explicitly adapts this multi-severity perturbation framework to tabular data structures.

#### 2.2 Automated Machine Learning & Algorithm Selection
- **Assigned Citations:**
  1. `Feurer2022AutoSklearn` (Feurer et al., 2022)
     - *Claim Supported:* Meta-learning allows transferring knowledge from historical dataset evaluations to warm-start or guide algorithm selection on novel datasets.
     - *Claim Boundary:* Auto-sklearn evaluates meta-features on clean datasets; our work tests meta-learning transfer when downstream datasets are degraded.
  2. `Li2022FeatureNearest` (Li et al., 2022)
     - *Claim Supported:* Meta-feature distance metrics (e.g., Euclidean distance over statistical properties) can select top-performing models in industrial classification tasks.
     - *Claim Boundary & Explicit Adaptation:* In RobustSelect, baseline M4 is an **adapted implementation inspired by Li et al. (2022)**. While Li et al. compute 16 meta-features to match datasets, M4 selects the top model family using our pre-computed global robustness prior ($P_{\text{global}}$).
  3. `Garouani2022AutoML` (Garouani et al., 2022)
     - *Claim Supported:* Industrial big data applications require automated algorithm selection capable of handling evolving data characteristics.
  4. `Shao2023EFFECT` (Shao et al., 2023)
     - *Claim Supported:* Interpretable meta-learning frameworks using SHAP values help explain algorithmic recommendations, highlighting the importance of parameter transparency.
  5. `Parmezan2021MetaFeature` (Parmezan et al., 2021) & `Uddin2024MetaFeatures` (Uddin & Lu, 2024)
     - *Claim Supported:* Standard statistical and information-theoretic meta-features (skewness, kurtosis, mutual information) are widely proposed as predictive indicators of model performance.
     - *Claim Boundary & Contrasting Finding:* We cite these works to document the prevailing hypothesis in the literature. However, our Phase 4 empirical findings **contrast with this assumption**: across 204 Benjamini-Hochberg FDR-corrected correlation tests, 203/204 showed no statistically detectable association ($p_{\text{adj}} > 0.80$) with model degradation rates under corruption.

#### 2.3 Dynamic and Post-Hoc Ensemble Selection
- **Assigned Citations:**
  1. `Caruana2004Ensemble` (Caruana et al., 2004)
     - *Claim Supported:* Forward greedy selection iteratively builds ensembles by minimizing validation loss, effectively preventing overfitting relative to uniform averaging.
  2. `Ko2008KNORA` (Ko et al., 2008)
     - *Claim Supported:* Local competence estimation in dynamic ensemble selection (KNORA-Eliminate, KNORA-Union) selects classifiers based on their accuracy in the local $k$-nearest neighborhood of a query instance.
  3. `Cruz2018DESlib` (Cruz et al., 2018)
     - *Claim Supported:* Serves as the authoritative architectural foundation for dynamic selection algorithms in Python, establishing standard implementations of neighborhood search and competence thresholding.
  4. `Walmsley2022LabelNoise` (Walmsley et al., 2022)
     - *Claim Supported:* Demonstrates that dynamic selection algorithms are exceptionally sensitive to noise; label corruptions in the validation/competence partition corrupt nearest-neighbor graphs and cause catastrophic selection failure.
     - *Claim Relevance to RobustSelect:* Directly validates our motivation for developing in-situ cross-validation ensembles that do not depend on vulnerable local neighborhood graphs.
  5. `Xu2024MetaDiscrimination` (Xu et al., 2024)
     - *Claim Supported:* State-of-the-art meta-learning can be used to filter noisy instances before performing dynamic classifier selection.
     - *Claim Boundary & Contrast:* Xu et al. attempt to clean the dynamic competence set; RobustSelect instead bypasses instance-level neighborhood estimation entirely by combining fold-level CV with continuous global robustness priors.

---

### Section 3: Problem Formulation & Threat Model
- **Target Narrative:** Define the classification problem under latent corruption, the corruption space $\mathcal{C}$, and the formal objectives of algorithm selection and ensembling.
- **Assigned Citations:**
  1. `Hendrycks2019Benchmarking` (Hendrycks & Dietterich, 2019)
     - *Claim Supported:* Formal definition of synthetic corruption operations $C \in \mathcal{C}$ parameterized by severity $s \in [0.0, 1.0]$.
  2. `Whang2021DataCentric` (Whang et al., 2021)
     - *Claim Supported:* Mathematical categorization of real-world tabular data quality impairments into attribute-level distortions (missingness, Gaussian noise, outlier contamination) and target-level distortions (symmetric label flipping).

---

### Section 4: Proposed Methodology (The RobustSelect Framework)
- **Target Narrative:** Formulate the four evaluation methods (M1–M4) and the proposed RobustSelect architecture (M5). Present the Bayesian log-linear combination of historical robustness priors and in-situ cross-validation performance.
- **Assigned Citations:**
  1. `Caruana2004Ensemble` (Caruana et al., 2004)
     - *Claim Supported:* Governs the greedy selection baseline (Amendment 4) and provides the algorithmic foundation for iterative forward model addition.
  2. `Feurer2022AutoSklearn` (Feurer et al., 2022)
     - *Claim Supported:* Theoretical backing for meta-learning priors and post-hoc soft-voting ensembles.
  3. `Li2022FeatureNearest` (Li et al., 2022)
     - *Claim Supported:* Foundation for prior-only algorithm selection (M4); the manuscript explicitly discloses our operationalization as an adapted variant using pre-computed global rankings.

---

### Section 5: Experimental Setup & Cryptographic Quarantine
- **Target Narrative:** Describe the experimental design across Phase 3 (3,120 runs), Phase 7 (950 online testing conditions), and Amendment 4 (520 external baseline runs). Detail the cryptographic read-quarantine protocol that strictly isolates test partitions.
- **Assigned Citations:**
  1. `Hendrycks2019Benchmarking` (Hendrycks & Dietterich, 2019)
     - *Claim Supported:* Design of the $4 \times 4$ perturbation grid (4 corruption types $\times$ 4 severity levels $\{0.05, 0.10, 0.20, 0.30\}$).
  2. `Ko2008KNORA` (Ko et al., 2008) & `Cruz2018DESlib` (Cruz et al., 2018)
     - *Claim Supported:* Exact implementation specifications for KNORA-E and KNORA-U baselines, evaluated with neighborhood size $k=7$ and Euclidean distance over standardized features.
  3. `Caruana2004Ensemble` (Caruana et al., 2004)
     - *Claim Supported:* Implementation parameters for greedy ensemble selection ($B=20$ iterations with replacement, initialized with the best single validation model).

---

### Section 6: Results & Comparative Analysis
- **Target Narrative:** Present the empirical findings across the 8 Knowledge-Base datasets and 2 Unseen Transfer datasets. Report the non-parametric statistical tests, effect sizes, and pairwise contrasts.
- **Assigned Citations:**
  1. `Demsar2006Statistical` (Demšar, 2006)
     - *Claim Supported:* Establishes that algorithmic comparisons across multiple datasets must use non-parametric tests (Friedman omnibus test followed by Wilcoxon signed-rank tests with Holm-Bonferroni correction) with the dataset ($N=8$) as the independent unit of analysis.
     - *Direct Compliance:* Precludes treating non-independent condition runs ($N=520$ or $N=950$) as independent samples, preventing severe Type I error inflation.
  2. `Caruana2004Ensemble` (Caruana et al., 2004)
     - *Claim Supported:* Comparison with greedy selection. RobustSelect ($0.8098$) achieves comparable performance to Caruana ($0.8099$, Wilcoxon $p = 1.0$), despite Caruana having access to clean validation data.
  3. `Ko2008KNORA` (Ko et al., 2008)
     - *Claim Supported:* Comparison with dynamic selection. RobustSelect ($0.8098$) achieves higher dataset-weighted Macro-F1 than KNORA-E ($0.8083$) and KNORA-U ($0.8051$).

---

### Section 7: Discussion & Mechanistic Interpretation
- **Target Narrative:** Interpret why soft-voting ensembles (M3, M5) outperform single-model selection (M1, M4), analyze the role of historical priors ($\alpha^*$), and dissect the empirical findings regarding meta-features and label noise.
- **Assigned Citations:**
  1. `Walmsley2022LabelNoise` (Walmsley et al., 2022)
     - *Claim Supported:* Reinforces our empirical observation that label noise causes severe degradation in local instance-based selection, whereas in-situ global ensembling maintains stability.
  2. `Xu2024MetaDiscrimination` (Xu et al., 2024)
     - *Claim Supported:* Contextualizes alternative strategies for mitigating label noise in dynamic selection, contrasting complex sample-filtering meta-models with our simpler Bayesian prior formulation.
  3. `Parmezan2021MetaFeature` (Parmezan et al., 2021) & `Uddin2024MetaFeatures` (Uddin & Lu, 2024)
     - *Claim Supported:* Contextualizes the negative meta-feature finding: while these studies demonstrated correlation under clean conditions, our results demonstrate that simple dataset-level meta-features fail to capture non-linear degradation trajectories under active data corruption.

---

### Section 8: Threats to Validity & Limitations
- **Target Narrative:** Transparently disclose the methodological limitations of the study.
- **Assigned Citations:**
  1. `Demsar2006Statistical` (Demšar, 2006)
     - *Claim Supported:* The primary limitation of the statistical inference is statistical power, constrained by $N=8$ benchmark datasets, meaning subtle performance differences ($|\Delta| < 0.01$) cannot be confirmed with statistical significance.
  2. `Caruana2004Ensemble` (Caruana et al., 2004) & `Ko2008KNORA` (Ko et al., 2008)
     - *Claim Supported & Methodological Limitation:* Identifies the methodological asymmetry between baseline evaluation and proposed method evaluation: Caruana and KNORA utilized clean validation data, whereas RobustSelect operated entirely in-situ on corrupted training folds.
  3. `Li2022FeatureNearest` (Li et al., 2022)
     - *Claim Supported & Implementation Qualification:* Re-states that M4 is an adapted conceptual baseline rather than an identical replication of Li et al.'s distance-weighted feature-nearest framework.

---

### Section 9: Conclusion & Future Work
- **Target Narrative:** Conclude by highlighting the demonstrated value of in-situ soft-voting ensembling, summarize open challenges in transferring historical robustness priors, and propose future research avenues.
- **Assigned Citations:**
  1. `Whang2021DataCentric` (Whang et al., 2021)
     - *Claim Supported:* Reasserts the ongoing necessity for data-centric benchmarks and automated selection tools that treat data quality variations as standard operating conditions rather than rare edge cases.
  2. `Feurer2022AutoSklearn` (Feurer et al., 2022)
     - *Claim Supported:* Frames future extensions toward integrating robustness priors directly into end-to-end AutoML optimization loops.

---

## 4. Complete Citation Crosswalk & Verification Ledger

| # | BibTeX Citation Key | Primary Author & Year | Venue | DOI / Stable URL | Verified Claim Relevance & Nuance |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | `Feurer2022AutoSklearn` | Feurer et al. (2022) | JMLR (Vol. 23) | [10.48550/arXiv.2007.04074](https://doi.org/10.48550/arXiv.2007.04074) | Establishes standard AutoML post-hoc ensembling and clean-validation meta-learning baseline. |
| **2** | `Caruana2004Ensemble` | Caruana et al. (2004) | ICML 2004 | [10.1145/1015330.1015432](https://doi.org/10.1145/1015330.1015432) | Canonical post-hoc greedy selection algorithm; evaluated with clean validation partition ($20\%$). |
| **3** | `Ko2008KNORA` | Ko et al. (2008) | Pattern Recognition (Vol. 41) | [10.1016/j.patcog.2007.10.005](https://doi.org/10.1016/j.patcog.2007.10.005) | Foundational dynamic ensemble selection (KNORA-E, KNORA-U); requires clean neighborhood instances. |
| **4** | `Cruz2018DESlib` | Cruz et al. (2018) | JMLR (Vol. 19) | [jmlr.org/papers/v19/18-144.html](https://jmlr.org/papers/v19/18-144.html) | Authoritative reference implementation for dynamic classifier selection in Python. |
| **5** | `Demsar2006Statistical` | Demšar (2006) | JMLR (Vol. 7) | [jmlr.org/papers/v7/demsar06a.html](https://www.jmlr.org/papers/v7/demsar06a.html) | Enforces non-parametric multi-dataset testing protocol; defines unit of analysis ($N=8$ KB datasets). |
| **6** | `Whang2021DataCentric` | Whang et al. (2021 / 2023) | IEEE Data Eng. / VLDB J. | [10.1007/s00778-022-00775-9](https://doi.org/10.1007/s00778-022-00775-9) | Conceptual foundation for Data-Centric AI and data quality taxonomy under real-world noise. |
| **7** | `Walmsley2022LabelNoise` | Walmsley et al. (2022) | Information Fusion (Vol. 80) | [10.1016/j.inffus.2021.10.015](https://doi.org/10.1016/j.inffus.2021.10.015) | Validates that label noise corrupts dynamic selection competence graphs; supports in-situ ensembling. |
| **8** | `Xu2024MetaDiscrimination` | Xu et al. (2024) | Knowledge-Based Systems (Vol. 295)| [10.1016/j.knosys.2024.111811](https://doi.org/10.1016/j.knosys.2024.111811) | Competing meta-learning framework that filters noisy samples for dynamic selection. |
| **9** | `Li2022FeatureNearest` | Li et al. (2022) | J. Manuf. Syst. (Vol. 62) | [10.1016/j.jmsy.2021.03.007](https://doi.org/10.1016/j.jmsy.2021.03.007) | Inspires M4 prior selection baseline; explicitly declared as an adapted implementation. |
| **10**| `Garouani2022AutoML` | Garouani et al. (2022) | J. Big Data (Vol. 9) | [10.1186/s40537-022-00612-4](https://doi.org/10.1186/s40537-022-00612-4) | Demonstrates meta-learning algorithm selection in streaming and large-scale industrial data. |
| **11**| `Shao2023EFFECT` | Shao et al. (2023) | Information Sciences (Vol. 622) | [10.1016/j.ins.2022.11.144](https://doi.org/10.1016/j.ins.2022.11.144) | Explores explainable meta-learning via SHAP attribution; supports transparency in selection priors. |
| **12**| `Parmezan2021MetaFeature` | Parmezan et al. (2021) | Expert Syst. Appl. (Vol. 185) | [10.1016/j.eswa.2021.115589](https://doi.org/10.1016/j.eswa.2021.115589) | Precedent for meta-feature driven algorithm configuration; contrasted with our negative FDR findings. |
| **13**| `Hendrycks2019Benchmarking`| Hendrycks & Dietterich (2019) | ICLR 2019 | [openreview.net/forum?id=HJz6tiCqYm](https://openreview.net/forum?id=HJz6tiCqYm) | Foundation for multi-severity synthetic corruption benchmarks; adapted from vision to tabular data. |
| **14**| `Uddin2024MetaFeatures` | Uddin & Lu (2024) | Scientific Reports (Vol. 14) | [10.1038/s41598-024-72439-5](https://doi.org/10.1038/s41598-024-72439-5) | Investigates meta-features under clean regimes; contrasted with our findings under data corruptions. |

---

## 5. Review Methodology & Academic Integrity Declaration

In strict compliance with Section 4 of the *Master Research Paper Drafting Playbook*:
1. **Thematic Survey Classification:** The literature review conducted for this paper is formally classified as an **exploratory thematic survey**. It synthesizes literature at the intersection of Data-Centric AI, automated algorithm selection, dynamic ensemble selection, and data corruption benchmarking.
2. **Explicit Non-PRISMA Disclosure:** This review does not claim compliance with the PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) guidelines. The literature search queries, screening thresholds, and exclusion funnels were not pre-registered in PROSPERO or Open Science Framework (OSF). The manuscript shall explicitly describe the literature selection as a structured thematic review designed to establish the experimental baselines, threat model, and methodological context.
3. **Absence of Fabricated Citations:** All 14 references have been verified against publisher databases (JMLR, IEEE, ACM, Elsevier, Springer Nature, OpenReview). No synthetic, unverified, or non-peer-reviewed references are included.
