# RobustSelect: Section II Related Work Verification Report

**Document ID:** RS-VERIF-RW-01  
**Timestamp:** 2026-10-31T20:40:00+05:30  
**Target Venue:** IEEE Conference (Two-Column Format, Strictly 6 Pages Maximum)  
**Governing Standard:** Authoritative Bibliography & Research Landscape Audit  

---

## 1. Bibliography Mapping & Citation Verification

Every reference cited in `related_work.tex` was verified against the frozen 20-entry reference library (`references.bib`). Zero references were fabricated or altered.

| # | BibTeX Citation Key | Authors & Year | Venue / Type | Thematic Sub-Area Supported | Verification Status |
| :-: | :--- | :--- | :--- | :--- | :---: |
| 1 | `Rice1976AlgorithmSelection` | Rice (1976) | Adv. Computers | Foundational algorithm selection problem mapping dataset characteristics to algorithms | **VERIFIED** |
| 2 | `Dietterich2000Ensemble` | Dietterich (2000) | MCS 2000 | Core ensemble theory: statistical, computational, representational reasons | **VERIFIED** |
| 3 | `Caruana2004Ensemble` | Caruana et al. (2004) | ICML 2004 | Post-hoc forward stepwise ensemble selection with replacement | **VERIFIED** |
| 4 | `Demsar2006Statistical` | Demšar (2006) | JMLR | Non-parametric statistical comparisons (Friedman, Wilcoxon) across datasets | **VERIFIED** |
| 5 | `Garcia2008Pairwise` | García & Herrera (2008) | JMLR | Post-hoc pairwise tests and FWER control (Holm, Hochberg) | **VERIFIED** |
| 6 | `Ko2008KNORA` | Ko et al. (2008) | Pattern Recogn. | Dynamic ensemble selection ($k$-nearest oracle eliminate and union) | **VERIFIED** |
| 7 | `Cruz2018DESlib` | Cruz et al. (2018) | JMLR | Dynamic classifier and ensemble selection framework (DES-lib) | **VERIFIED** |
| 8 | `Hendrycks2019Benchmarking` | Hendrycks & Dietterich (2019) | ICLR 2019 | Benchmarking model robustness to common corruptions and perturbations | **VERIFIED** |
| 9 | `Parmezan2021MetaFeature` | Parmezan et al. (2021) | ESWA | Meta-feature characterization and automated algorithm recommendation | **VERIFIED** |
| 10 | `Whang2021DataCentric` | Whang et al. (2021/2023) | VLDB J. / IEEE DEB | Data-centric AI perspective on data collection, quality, and model evaluation | **VERIFIED** |
| 11 | `Feurer2022AutoSklearn` | Feurer et al. (2022) | JMLR | AutoML via meta-learning and post-hoc ensemble selection (Auto-Sklearn 2.0) | **VERIFIED** |
| 12 | `Li2022FeatureNearest` | Li et al. (2022) | JMS | Meta-learning algorithm selection via feature-nearest neighbors | **VERIFIED** |
| 13 | `Walmsley2022LabelNoise` | Walmsley et al. (2022) | Inf. Fusion | Investigation of label noise effects on dynamic selection algorithms | **VERIFIED** |
| 14 | `Jarrahi2023Principles` | Jarrahi et al. (2023) | CACM | Foundational principles of data-centric artificial intelligence | **VERIFIED** |
| 15 | `Tornede2023AlgorithmSelection` | Tornede et al. (2023) | Machine Learning | Comprehensive survey of algorithm selection on a meta level | **VERIFIED** |
| 16 | `Erichson2024NoisyMix` | Erichson et al. (2024) | AISTATS 2024 | Boosting model robustness to common corruptions via noise perturbation | **VERIFIED** |
| 17 | `Fu2024TabularDataCentric` | Fu et al. (2024) | CIKM 2024 | Tabular data-centric AI: challenges and learning under imperfect quality | **VERIFIED** |
| 18 | `Uddin2024MetaFeatures` | Uddin & Lu (2024) | Sci. Reports | Dataset meta-level and statistical features affecting ML performance | **VERIFIED** |
| 19 | `Xu2024MetaDiscrimination` | Xu et al. (2024) | KBS | Meta-learning dynamic selection under label noise | **VERIFIED** |
| 20 | `Zha2025DataCentricSurvey` | Zha et al. (2025) | ACM Comput. Surv. | Data-centric AI survey: data quality, imperfect labels, missingness | **VERIFIED** |

- **Total Bibliography Keys:** 20.
- **Keys Used in Section II:** 20 (100% utilization of the frozen reference library).
- **Missing / Unresolved Keys:** 0.
- **Fabricated Citations:** 0.

---

## 2. Research Integrity & Cross-Section Consistency

| Item | Status | Detailed Finding |
| :--- | :---: | :--- |
| **No Bayesian Misattribution** | **PASS** | RobustSelect is presented as a convex combination heuristic blending historical robustness priors with in-situ CV softmax weights; never described as a formal Bayesian posterior. |
| **No Statistical Overstatements** | **PASS** | Does not claim M5 is statistically superior to M3 or Caruana; highlights empirical parity. |
| **Accurate Baseline Distinctions** | **PASS** | Explicitly distinguishes KNORA's query-level dynamic selection from corpus-level ensemble weighting; notes that M4 is an adapted baseline inspired by meta-learning principles rather than an exact replication of Li et al. |
| **Information Asymmetry Acknowledged** | **PASS** | Highlights that external baselines (Caruana, KNORA) assume uncorrupted validation splits, whereas RobustSelect operates without clean validation feedback. |
| **Appropriately Scoped Gap** | **PASS** | Does not claim to be the first study on data quality or ensembles; defines the gap specifically as combining historical robustness profiling with in-situ CV weighting under corrupted training data without clean validation oracles. |

---

## 3. Physical Layout Fit for 6-Page Conference Ceiling

- **Prose Word Count:** 518 words (approx. 560 words including LaTeX markup and citations).
- **Target Budget:** 450–600 words.
- **Physical Column Footprint:** In IEEE two-column format (10 pt font, 12 pt leading, ~56 lines per column), Section II occupies approximately 1.1 columns on Page 2 (Column 3 and upper part of Column 4), transitioning directly into Section III (Methodology).
- **Page Budget Compliance:** Perfectly matches the provisional page allocation defined in `page_budget.md`.

---

## 4. Final Verdict

**PASS.** Section II is technically comprehensive, cites 100% of the verified 20-entry reference library with zero fabrications, defines a defensible research gap, and fits the strict 6-page conference budget.
