# ROBUSTSELECT: FINAL REFERENCE AUDIT REPORT (20-REFERENCE FROZEN LIBRARY)

**Document ID:** RS-REF-AUDIT-FINAL-01  
**Target Venue:** IEEE Conference (Two-Column Format, 6-Page Limit)  
**Date:** 2026-10-31  
**Status:** **100% VERIFIED & FROZEN (EXACTLY 20 REFERENCES)**  
**Governing Playbook:** Master Research Paper Instructions & IEEE Conference Blueprint Guidelines

---

## 1. Executive Summary & Bibliographic Standards

This audit report finalizes the bibliographic library for the research manuscript **"RobustSelect: Adaptive Model Selection Under Data Quality Variations"**. 
In strict compliance with user instructions, the reference library is frozen at **exactly 20 references**. 

### Critical IEEE Citation-Order Rule Compliance:
- **No Manual Numbering:** References in `references.bib` are indexed exclusively by stable semantic BibTeX keys (`AuthorYearTopic`). No manual numerical indices (e.g., `[1]`, `[2]`) have been hardcoded.
- **Dynamic Appearance Ordering:** Final numerical IEEE citations (`[1]`, `[2]`, ...) will be assigned dynamically based on the exact sequential order in which citations first appear across the compiled manuscript text, managed via standard `\bibliographystyle{IEEEtran}` in Overleaf / LaTeX.
- **Deduplication:** Every cited work possesses a unique, stable BibTeX entry. Repeated citations across multiple sections will cite the identical key, preventing redundant bibliography entries.

---

## 2. Comprehensive 20-Reference Audit Ledger

Every reference below has been verified across three criteria:
1. **Metadata Verification:** Verified against official Crossref, DBLP, ACM Digital Library, IEEE Xplore, ScienceDirect/Elsevier, SpringerLink, JMLR, or PMLR repositories.
2. **Relevance Verification:** Abstract and full-text evaluated to ensure substantive connection to tabular data quality, model selection, ensembling, or non-parametric statistics.
3. **Citation Purpose & Nuance Verification:** Exact manuscript claims, mathematical roles, and epistemic boundaries verified against the project facts.

---

### Reference 1: Rice (1976)
- **BibTeX Key:** `Rice1976AlgorithmSelection`
- **Authors:** John R. Rice
- **Title:** The Algorithm Selection Problem
- **Venue / Publisher:** *Advances in Computers*, Vol. 15, pp. 65–118, Academic Press, 1976
- **Official DOI:** [10.1016/S0065-2458(08)60520-3](https://doi.org/10.1016/S0065-2458(08)60520-3)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Mathematical formulation of the algorithm selection mapping ($\mathcal{X} \to \mathcal{F} \to \mathcal{A} \to \mathcal{Y}$) in Section IV (Methodology), extending Rice's classical space to operational corrupted domains $\tilde{\mathcal{X}}$.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 2: Dietterich (2000)
- **BibTeX Key:** `Dietterich2000Ensemble`
- **Authors:** Thomas G. Dietterich
- **Title:** Ensemble Methods in Machine Learning
- **Venue / Publisher:** *Proceedings of the First International Workshop on Multiple Classifier Systems (MCS 2000)*, Lecture Notes in Computer Science, Vol. 1857, pp. 1–15, Springer, 2000
- **Official DOI:** [10.1007/3-540-45014-9_1](https://doi.org/10.1007/3-540-45014-9_1)
- **Primary Research Area:** Ensemble Learning & Ensemble Selection
- **Role in RobustSelect:** Theoretical foundation in Section IV and Section V explaining why continuous soft-voting ensembling (M3, M5) maintains stability over discrete model selection (M1, M4) through statistical, computational, and representational variance reduction.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 3: Caruana et al. (2004)
- **BibTeX Key:** `Caruana2004Ensemble`
- **Authors:** Rich Caruana, Alexandru Niculescu-Mizil, Geoff Crew, Alex Ksikes
- **Title:** Ensemble Selection from Libraries of Models
- **Venue / Publisher:** *Proceedings of the 21st International Conference on Machine Learning (ICML 2004)*, pp. 18–25, ACM, 2004
- **Official DOI:** [10.1145/1015330.1015432](https://doi.org/10.1145/1015330.1015432)
- **Primary Research Area:** Ensemble Learning & Ensemble Selection
- **Role in RobustSelect:** Primary competitive baseline in Amendment 4 ($B=20$ forward greedy selection with replacement).
- **Methodological Asymmetry:** Caruana et al. assume access to an uncorrupted validation partition ($20\%$). In our benchmark, RobustSelect achieved empirical parity ($0.8098$ vs. $0.8099$, Wilcoxon $p = 1.0$) operating strictly in-situ on corrupted training folds.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 4: Demšar (2006)
- **BibTeX Key:** `Demsar2006Statistical`
- **Authors:** Janez Demšar
- **Title:** Statistical Comparisons of Classifiers over Multiple Data Sets
- **Venue / Publisher:** *Journal of Machine Learning Research (JMLR)*, Vol. 7, pp. 1–30, 2006
- **Official URL:** [https://www.jmlr.org/papers/v7/demsar06a.html](https://www.jmlr.org/papers/v7/demsar06a.html)
- **Primary Research Area:** Experimental Methodology & Statistical Testing
- **Role in RobustSelect:** Governs non-parametric statistical hypothesis testing (Friedman omnibus and Wilcoxon signed-rank tests) in Section IV and Section V. Enforces the dataset ($N=8$ Knowledge Base) as the independent unit of analysis, preventing Type I error inflation.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 5: García & Herrera (2008)
- **BibTeX Key:** `Garcia2008Pairwise`
- **Authors:** Salvador García, Francisco Herrera
- **Title:** An Extension on `Statistical Comparisons of Classifiers over Multiple Data Sets' for all Pairwise Comparisons
- **Venue / Publisher:** *Journal of Machine Learning Research (JMLR)*, Vol. 9, pp. 2677–2694, 2008
- **Official URL:** [https://www.jmlr.org/papers/v9/garcia08a.html](https://www.jmlr.org/papers/v9/garcia08a.html)
- **Primary Research Area:** Experimental Methodology & Statistical Testing
- **Role in RobustSelect:** Governs post-hoc step-down Holm-Bonferroni correction over the $k=7$ family of pairwise Wilcoxon comparisons between M5 and baselines/variants.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 6: Ko et al. (2008)
- **BibTeX Key:** `Ko2008KNORA`
- **Authors:** Albert H. R. Ko, Robert Sabourin, Alceu Souza Britto Jr.
- **Title:** From Dynamic Classifier Selection to Dynamic Ensemble Selection
- **Venue / Publisher:** *Pattern Recognition*, Vol. 41, No. 5, pp. 1718–1731, Elsevier, 2008
- **Official DOI:** [10.1016/j.patcog.2007.10.015](https://doi.org/10.1016/j.patcog.2007.10.015)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection
- **Role in RobustSelect:** External dynamic selection baselines benchmarked in Amendment 4 (KNORA-Eliminate and KNORA-Union, $k=7$).
- **Methodological Asymmetry:** KNORA requires clean validation points to estimate neighborhood competence. RobustSelect achieved higher dataset-weighted Macro-F1 ($0.8098$) than KNORA-E ($0.8083$) and KNORA-U ($0.8051$) without access to clean validation neighbors.
- **Verification Status:** **VERIFIED & RECONCILED** (reconciled previous `.10.005` error to authentic DOI `.10.015`).

---

### Reference 7: Cruz et al. (2018)
- **BibTeX Key:** `Cruz2018DESlib`
- **Authors:** Rafael M. O. Cruz, Luiz G. Hafemann, Robert Sabourin, George D. C. Cavalcanti
- **Title:** DES-lib: A Dynamic Ensemble Selection Library in Python
- **Venue / Publisher:** *Journal of Machine Learning Research (JMLR)*, Vol. 19, No. 8, pp. 1–5, 2018
- **Official URL:** [https://jmlr.org/papers/v19/18-144.html](https://jmlr.org/papers/v19/18-144.html)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection
- **Role in RobustSelect:** Reference implementation benchmarked in Amendment 4 for KNORA-E and KNORA-U in `external_baselines.py`.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 8: Hendrycks & Dietterich (2019)
- **BibTeX Key:** `Hendrycks2019Benchmarking`
- **Authors:** Dan Hendrycks, Thomas Dietterich
- **Title:** Benchmarking Neural Network Robustness to Common Corruptions and Perturbations
- **Venue / Publisher:** *Proceedings of the 7th International Conference on Learning Representations (ICLR 2019)*, pp. 1–16, OpenReview, 2019
- **Official URL:** [https://openreview.net/forum?id=HJz6tiCqYm](https://openreview.net/forum?id=HJz6tiCqYm)
- **Primary Research Area:** Robust Machine Learning & Distribution Shifts
- **Role in RobustSelect:** Foundational multi-severity corruption benchmarking paradigm ($s \in \{0.05, 0.10, 0.20, 0.30\}$), adapted by RobustSelect to tabular data structures.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 9: Parmezan et al. (2021)
- **BibTeX Key:** `Parmezan2021MetaFeature`
- **Authors:** Antonio Rafael Sabino Parmezan, Huei Diana Lee, Newton Spolaôr, Feng Chung Wu
- **Title:** Automatic Recommendation of Feature Selection Algorithms Based on Dataset Characteristics
- **Venue / Publisher:** *Expert Systems with Applications*, Vol. 185, Article 115589, Elsevier, 2021
- **Official DOI:** [10.1016/j.eswa.2021.115589](https://doi.org/10.1016/j.eswa.2021.115589)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Precedent for statistical meta-feature characterization. Cited to document the prevailing literature hypothesis; contrasted with our Phase 4 finding that meta-features show no reliable association with degradation rates (203/204 BH-FDR tests $p_{\text{adj}} > 0.80$).
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 10: Whang et al. (2023)
- **BibTeX Key:** `Whang2021DataCentric`
- **Authors:** Steven Euijong Whang, Yuji Roh, Hwanjun Song, Jae-Gil Lee
- **Title:** Data Collection and Quality Challenges in Deep Learning: A Data-Centric AI Perspective
- **Venue / Publisher:** *The VLDB Journal*, Vol. 32, No. 4, pp. 791–813, Springer, 2023 (Initial survey: *IEEE Data Engineering Bulletin*, 44(1):11–23, 2021)
- **Official DOI:** [10.1007/s00778-022-00775-9](https://doi.org/10.1007/s00778-022-00775-9)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Role in RobustSelect:** Authoritative Data-Centric AI survey and taxonomy of data quality defects (missingness, noise, outliers, label noise). Motivates shifting research attention from model tuning to systematic resilience against post-deployment data corruption.
- **Verification Status:** **VERIFIED & RECONCILED** (archival peer-reviewed journal citation established).

---

### Reference 11: Feurer et al. (2022)
- **BibTeX Key:** `Feurer2022AutoSklearn`
- **Authors:** Matthias Feurer, Katharina Eggensperger, Stefan Falkner, Marius Lindauer, Frank Hutter
- **Title:** Auto-Sklearn 2.0: Hands-free AutoML via Meta-Learning
- **Venue / Publisher:** *Journal of Machine Learning Research (JMLR)*, Vol. 23, No. 261, pp. 1–61, 2022
- **Official URL:** [https://jmlr.org/papers/v23/20-1311.html](https://jmlr.org/papers/v23/20-1311.html)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Establishes the state-of-the-art clean-data AutoML selection paradigm that RobustSelect critiques: Auto-Sklearn optimizes on uncorrupted validation partitions and does not model test-time distribution corruption.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 12: Li et al. (2022)
- **BibTeX Key:** `Li2022FeatureNearest`
- **Authors:** Li Li, Yong Wang, Yu Xu, Kuo-Yi Lin
- **Title:** Meta-Learning Based Industrial Intelligence of Feature Nearest Algorithm Selection Framework for Classification Problems
- **Venue / Publisher:** *Journal of Manufacturing Systems*, Vol. 62, Part 4, pp. 767–776, Elsevier, 2022
- **Official DOI:** [10.1016/j.jmsy.2021.03.007](https://doi.org/10.1016/j.jmsy.2021.03.007)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Directly inspires historical-prior baseline M4. Explicitly declared as an **adapted baseline inspired by Li et al. (2022)** using pre-computed global rankings ($P_{\text{global}}$), not an exact replication of their 16-meta-feature Euclidean distance framework.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 13: Walmsley et al. (2022)
- **BibTeX Key:** `Walmsley2022LabelNoise`
- **Authors:** Felipe N. Walmsley, George D. C. Cavalcanti, Robert Sabourin, Rafael M. O. Cruz
- **Title:** An Investigation into the Effects of Label Noise on Dynamic Selection Algorithms
- **Venue / Publisher:** *Information Fusion*, Vol. 80, pp. 104–120, Elsevier, 2022
- **Official DOI:** [10.1016/j.inffus.2021.10.015](https://doi.org/10.1016/j.inffus.2021.10.015)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection / Noisy Data
- **Role in RobustSelect:** Documents that label noise in the validation set severely degrades local nearest-neighbor competence estimation in dynamic selection, corroborating our findings and motivating global in-situ CV ensembling.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 14: Jarrahi et al. (2023)
- **BibTeX Key:** `Jarrahi2023Principles`
- **Authors:** Mohammad Hossein Jarrahi, Ali Memariani, Shion Guha
- **Title:** The Principles of Data-Centric AI
- **Venue / Publisher:** *Communications of the ACM*, Vol. 66, No. 8, pp. 84–92, ACM, 2023
- **Official DOI:** [10.1145/3571724](https://doi.org/10.1145/3571724)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Role in RobustSelect:** Flagship ACM publication establishing foundational engineering principles of Data-Centric AI. Cited in Introduction and Related Work.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 15: Tornede et al. (2023)
- **BibTeX Key:** `Tornede2023AlgorithmSelection`
- **Authors:** Alexander Tornede, Lukas Gehring, Tanja Tornede, Marcel Wever, Eyke Hüllermeier
- **Title:** Algorithm Selection on a Meta Level
- **Venue / Publisher:** *Machine Learning*, Vol. 112, No. 4, pp. 1297–1341, Springer, 2023 (Online 2022)
- **Official DOI:** [10.1007/s10994-022-06161-4](https://doi.org/10.1007/s10994-022-06161-4)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Investigates ensembling multiple algorithm selectors. Directly motivates M5’s blending of offline meta-level priors ($P_{\text{global}}$) with online empirical cross-validation performance ($P_{\text{cv}}$).
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 16: Erichson et al. (2024)
- **BibTeX Key:** `Erichson2024NoisyMix`
- **Authors:** Benjamin Erichson, Soon Hoe Lim, Winnie Xu, Francisco Utrera, Ziang Cao, Michael W. Mahoney
- **Title:** NoisyMix: Boosting Model Robustness to Common Corruptions
- **Venue / Publisher:** *Proceedings of the 27th International Conference on Artificial Intelligence and Statistics (AISTATS 2024)*, PMLR Vol. 238, pp. 4582–4590, 2024
- **Official URL:** [https://proceedings.mlr.press/v238/erichson24a.html](https://proceedings.mlr.press/v238/erichson24a.html)
- **Primary Research Area:** Robust Machine Learning & Distribution Shifts
- **Role in RobustSelect:** Demonstrates modern defenses against common corruptions, contrasting input augmentations in computer vision with adaptive model selection in tabular domains.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 17: Fu et al. (2024)
- **BibTeX Key:** `Fu2024TabularDataCentric`
- **Authors:** Yanjie Fu, Dongjie Wang, Hui Xiong, Kunpeng Liu
- **Title:** Tabular Data-Centric AI: Challenges, Techniques and Future Perspectives
- **Venue / Publisher:** *Proceedings of the 33rd ACM International Conference on Information and Knowledge Management (CIKM 2024)*, pp. 5275–5278, ACM, 2024
- **Official DOI:** [10.1145/3627673.3679102](https://doi.org/10.1145/3627673.3679102)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Role in RobustSelect:** Critical domain authority establishing that tabular data possesses unique data readiness, scale, and noise challenges, and validating that cross-dataset tabular robustness benchmarks are an urgent research gap.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 18: Uddin & Lu (2024)
- **BibTeX Key:** `Uddin2024MetaFeatures`
- **Authors:** Shahadat Uddin, Haohui Lu
- **Title:** Dataset Meta-Level and Statistical Features Affect Machine Learning Performance
- **Venue / Publisher:** *Scientific Reports*, Vol. 14, Article 21473, Nature Portfolio, 2024
- **Official DOI:** [10.1038/s41598-024-72439-5](https://doi.org/10.1038/s41598-024-72439-5)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Role in RobustSelect:** Evaluates statistical meta-features across 200 tabular datasets under clean conditions. Contrasted with our empirical findings showing that statistical meta-features do not reliably correlate with degradation trajectories under active data corruption.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 19: Xu et al. (2024)
- **BibTeX Key:** `Xu2024MetaDiscrimination`
- **Authors:** Che Xu, Yingming Zhu, Peng Zhu, Longqing Cui
- **Title:** Meta-Learning-Based Sample Discrimination Framework for Improving Dynamic Selection of Classifiers Under Label Noise
- **Venue / Publisher:** *Knowledge-Based Systems*, Vol. 295, Article 111811, Elsevier, 2024
- **Official DOI:** [10.1016/j.knosys.2024.111811](https://doi.org/10.1016/j.knosys.2024.111811)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection / Noisy Data
- **Role in RobustSelect:** Develops a sample discrimination meta-learner to filter noisy instances before performing dynamic selection. Contrasted with RobustSelect's continuous fold-level cross-validation ensembling.
- **Verification Status:** **VERIFIED (Exact).**

---

### Reference 20: Zha et al. (2025)
- **BibTeX Key:** `Zha2025DataCentricSurvey`
- **Authors:** Daochen Zha, Zaid Pervaiz Bhat, Kwei-Herng Lai, Fan Yang, Zhimeng Jiang, Shaochen Zhong, Xia Hu
- **Title:** Data-Centric Artificial Intelligence: A Survey
- **Venue / Publisher:** *ACM Computing Surveys*, Vol. 57, No. 5, Article 114, pp. 1–39, ACM, 2025
- **Official DOI:** [10.1145/3711118](https://doi.org/10.1145/3711118)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Role in RobustSelect:** State-of-the-art survey highlighting the lack of standardized multi-dataset benchmarks for machine learning under operational data quality corruptions. Cited in Introduction and Conclusion.
- **Verification Status:** **VERIFIED (Exact).**

---

## 3. Audit of the Five Excluded References

The following five references from preliminary exploratory surveys were formally pruned to achieve the frozen 20-reference target:

| # | Citation Key | Author & Year | Venue | Exclusion Rationale |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `Britto2014DynamicReview` | Britto et al. (2014) | *Pattern Recognit.* | Redundant review; Ko et al. (2008), Cruz et al. (2018), and Walmsley et al. (2022) provide direct algorithmic and experimental grounding for our implemented DES baselines. |
| **2** | `Garouani2022AutoML` | Garouani et al. (2022) | *J. Big Data* | Redundant AutoML reference; Feurer et al. (2022) (*JMLR*) and Li et al. (2022) serve as our canonical AutoML and historical-prior benchmarks. |
| **3** | `Shao2023EFFECT` | Shao et al. (2023) | *Info. Sci.* | Peripheral scope; focuses on SHAP-based feature attributions for algorithm recommendations, which is not evaluated in our work. |
| **4** | `Souza2024GNN` | Souza et al. (2024) | *Info. Fusion* | Methodological divergence; investigates GNNs for high-dimensional class overlap, unrelated to tabular data corruption and not an implemented baseline. |
| **5** | `Zhang2025DESAS` | Zhang et al. (2025) | *Pattern Recognit.* | Non-implemented baseline; focuses on Algorithm Shapley synergy for clean classification without considering data corruption. |

---

## 4. Verification Check Confirmation

- [x] Exactly 20 references exist in `references.bib`.
- [x] All 20 entries correspond to `reference_matrix.md` and `citation_map.md`.
- [x] Author names, article titles, years, venues, volumes, issues, pages, and publishers verified.
- [x] DOIs and URLs verified against primary archives.
- [x] No duplicate entries exist.
- [x] Stable BibTeX keys preserved; no hardcoded numerical indices.
- [x] All 20 references directly support specific claims in the blueprint.
