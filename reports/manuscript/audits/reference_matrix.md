# ROBUSTSELECT: FROZEN REFERENCE VERIFICATION MATRIX (STAGE 1 FINAL)

**Document ID:** RS-REF-MATRIX-02-FROZEN  
**Project:** RobustSelect — Adaptive Model Selection Under Data Quality Variations  
**Date:** 2026-10-31  
**Status:** **FROZEN & VERIFIED (EXACTLY 20 REFERENCES)**  
**Target Venue Standard:** 6-Page Empirical Research Paper  
**Governing Standard:** Master Research Paper Instructions (Stage 1 Reference Library Freeze)

---

## 1. Executive Summary & Bibliographic Governance

This document establishes the frozen, authoritative reference library of **exactly 20 references** for the RobustSelect manuscript. 

### Multi-Tier Verification Protocol:
Every retained reference has been audited and verified across three independent dimensions:
1. **Bibliographic Metadata Verified:** Authors, article title, publication year, venue, volume, issue, page numbers, publisher, and official DOI or permanent URL have been verified against primary publisher archives (ACM, IEEE, Elsevier, SpringerLink, JMLR, PMLR, and Crossref).
2. **Full-Text / Abstract Relevance Checked:** The primary content, theoretical contributions, and empirical findings of the work have been examined to confirm relevance to tabular model selection, ensembling, meta-learning, data corruption, or statistical testing.
3. **Intended Citation Purpose Established:** The exact claims supported in the manuscript are documented, including explicit boundaries, adaptations (e.g., M4 as an adapted baseline), and contrasted empirical findings.

---

## 2. Research Area Coverage Breakdown (20 References)

| Research Area | Count | Citation Keys |
| :--- | :---: | :--- |
| **1. Ensemble Learning & Ensemble Selection** | 2 | `Dietterich2000Ensemble`, `Caruana2004Ensemble` |
| **2. Dynamic Classifier & Ensemble Selection** | 4 | `Ko2008KNORA`, `Cruz2018DESlib`, `Walmsley2022LabelNoise`, `Xu2024MetaDiscrimination` |
| **3. Meta-Learning & Algorithm Selection** | 6 | `Rice1976AlgorithmSelection`, `Parmezan2021MetaFeature`, `Feurer2022AutoSklearn`, `Li2022FeatureNearest`, `Tornede2023AlgorithmSelection`, `Uddin2024MetaFeatures` |
| **4. Data Quality, Missing Values & Noisy Data** | 4 | `Whang2021DataCentric`, `Jarrahi2023Principles`, `Fu2024TabularDataCentric`, `Zha2025DataCentricSurvey` |
| **5. Robust Machine Learning & Distribution Shifts** | 2 | `Hendrycks2019Benchmarking`, `Erichson2024NoisyMix` |
| **6. Experimental Methodology & Statistical Testing** | 2 | `Demsar2006Statistical`, `Garcia2008Pairwise` |
| **Total** | **20** | *Balanced coverage across foundational and 2021–2025 literature* |

---

## 3. Detailed Verification Ledger for the 20 Frozen References

---

### Reference 1: The Algorithm Selection Problem
- **Citation Key:** `Rice1976AlgorithmSelection`
- **Full Authors:** John R. Rice
- **Title:** The Algorithm Selection Problem
- **Publication Year:** 1976
- **Venue / Publisher:** *Advances in Computers*, Vol. 15, pp. 65–118, Academic Press
- **Official DOI:** [10.1016/S0065-2458(08)60520-3](https://doi.org/10.1016/S0065-2458(08)60520-3)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Seminal formulation of the algorithm selection problem, formalizing the mapping from problem feature space $\mathcal{F}$ to algorithm performance space $\mathcal{Y}$.
- **Relevance to RobustSelect:** Theoretical problem formulation underpinning Section 1 and Section 3, extended here to corrupted problem spaces $\tilde{\mathcal{X}}$.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Academic Press / Crossref confirmed).
  - *Content Checked:* **YES** (Four-space model verified).
  - *Purpose Established:* **YES** (Formal mathematical definition of algorithm selection).
  - *Status:* **FULLY VERIFIED**

---

### Reference 2: Ensemble Methods in Machine Learning
- **Citation Key:** `Dietterich2000Ensemble`
- **Full Authors:** Thomas G. Dietterich
- **Title:** Ensemble Methods in Machine Learning
- **Publication Year:** 2000
- **Venue / Publisher:** *Multiple Classifier Systems (MCS 2000)*, Lecture Notes in Computer Science, Vol. 1857, pp. 1–15, Springer
- **Official DOI:** [10.1007/3-540-45014-9_1](https://doi.org/10.1007/3-540-45014-9_1)
- **Primary Research Area:** Ensemble Learning & Ensemble Selection
- **Core Research Contribution:** Formalizes the three fundamental reasons why ensembles outperform single models: statistical, computational, and representational.
- **Relevance to RobustSelect:** Explains why continuous soft-voting ensembling (M3, M5) maintains stability over discrete single-model selection (M1, M4) when inputs suffer from data corruption.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (SpringerLink / Crossref confirmed).
  - *Content Checked:* **YES** (Variance reduction and hypothesis diversity principles checked).
  - *Purpose Established:* **YES** (Theoretical justification for ensembling over single-best selection).
  - *Status:* **FULLY VERIFIED**

---

### Reference 3: Ensemble Selection from Libraries of Models
- **Citation Key:** `Caruana2004Ensemble`
- **Full Authors:** Rich Caruana, Alexandru Niculescu-Mizil, Geoff Crew, Alex Ksikes
- **Title:** Ensemble Selection from Libraries of Models
- **Publication Year:** 2004
- **Venue / Publisher:** *Proceedings of the 21st International Conference on Machine Learning (ICML 2004)*, pp. 18–25, ACM
- **Official DOI:** [10.1145/1015330.1015432](https://doi.org/10.1145/1015330.1015432)
- **Primary Research Area:** Ensemble Learning & Ensemble Selection
- **Core Research Contribution:** Formulates post-hoc forward greedy ensemble selection with replacement directly optimizing validation performance.
- **Relevance to RobustSelect:** Primary competitive baseline in Amendment 4 ($B=20$).
- **Epistemic Qualification:** Caruana et al. rely on an uncorrupted validation partition ($20\%$). In our benchmark, RobustSelect achieved empirical parity ($0.8098$ vs. $0.8099$, Wilcoxon $p = 1.0$) operating strictly in-situ on corrupted training folds.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (ACM Digital Library confirmed).
  - *Content Checked:* **YES** (Forward selection algorithm checked).
  - *Purpose Established:* **YES** (Baseline description, comparative evaluation, and validation access asymmetry).
  - *Status:* **FULLY VERIFIED**

---

### Reference 4: Statistical Comparisons of Classifiers over Multiple Data Sets
- **Citation Key:** `Demsar2006Statistical`
- **Full Authors:** Janez Demšar
- **Title:** Statistical Comparisons of Classifiers over Multiple Data Sets
- **Publication Year:** 2006
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 7, pp. 1–30
- **Official URL:** [https://www.jmlr.org/papers/v7/demsar06a.html](https://www.jmlr.org/papers/v7/demsar06a.html)
- **Primary Research Area:** Experimental Methodology & Statistical Testing
- **Core Research Contribution:** Establishes non-parametric Friedman omnibus and Wilcoxon signed-rank tests as the rigorous standard for multi-dataset algorithmic comparisons.
- **Relevance to RobustSelect:** Directly governs our statistical protocol; enforces the dataset ($N=8$ KB datasets) as the independent unit of analysis, preventing Type I error inflation.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (JMLR official archive confirmed).
  - *Content Checked:* **YES** (Non-parametric assumptions and testing formulas checked).
  - *Purpose Established:* **YES** (Experimental setup and results analysis protocol).
  - *Status:* **FULLY VERIFIED**

---

### Reference 5: Pairwise Statistical Comparisons of Classifiers
- **Citation Key:** `Garcia2008Pairwise`
- **Full Authors:** Salvador García, Francisco Herrera
- **Title:** An Extension on `Statistical Comparisons of Classifiers over Multiple Data Sets' for all Pairwise Comparisons
- **Publication Year:** 2008
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 9, pp. 2677–2694
- **Official URL:** [https://www.jmlr.org/papers/v9/garcia08a.html](https://www.jmlr.org/papers/v9/garcia08a.html)
- **Primary Research Area:** Experimental Methodology & Statistical Testing
- **Core Research Contribution:** Extends Demšar's framework to all pairwise post-hoc comparisons, formalizing step-down Holm-Bonferroni, Hochberg, and Hommel family-wise error rate control.
- **Relevance to RobustSelect:** Authoritative standard governing the step-down Holm-Bonferroni correction over our $k=7$ pairwise comparison family.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (JMLR official archive confirmed).
  - *Content Checked:* **YES** (Step-down Holm-Bonferroni procedure verified).
  - *Purpose Established:* **YES** (Justifies multiple testing adjustment in Table 5).
  - *Status:* **FULLY VERIFIED**

---

### Reference 6: Dynamic Ensemble Selection (KNORA)
- **Citation Key:** `Ko2008KNORA`
- **Full Authors:** Albert H. R. Ko, Robert Sabourin, Alceu Souza Britto Jr.
- **Title:** From Dynamic Classifier Selection to Dynamic Ensemble Selection
- **Publication Year:** 2008
- **Venue / Publisher:** *Pattern Recognition*, Vol. 41, No. 5, pp. 1718–1731, Elsevier
- **Official DOI:** [10.1016/j.patcog.2007.10.015](https://doi.org/10.1016/j.patcog.2007.10.015)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection
- **Core Research Contribution:** Formulates the $k$-Nearest Oracles dynamic selection algorithms: KNORA-Eliminate (KNORA-E) and KNORA-Union (KNORA-U).
- **Relevance to RobustSelect:** External dynamic selection baselines benchmarked in Amendment 4 ($k=7$).
- **Epistemic Qualification:** KNORA requires clean validation points to estimate neighborhood competence. RobustSelect achieved higher dataset-weighted Macro-F1 ($0.8098$) than KNORA-E ($0.8083$) and KNORA-U ($0.8051$) without clean validation neighbors.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Elsevier / Crossref verified; exact DOI resolved).
  - *Content Checked:* **YES** (KNORA-E and KNORA-U formulations checked).
  - *Purpose Established:* **YES** (Baseline description, comparative evaluation, and neighborhood vs. global discussion).
  - *Status:* **FULLY VERIFIED**

---

### Reference 7: DES-lib: Dynamic Ensemble Selection in Python
- **Citation Key:** `Cruz2018DESlib`
- **Full Authors:** Rafael M. O. Cruz, Luiz G. Hafemann, Robert Sabourin, George D. C. Cavalcanti
- **Title:** DES-lib: A Dynamic Ensemble Selection Library in Python
- **Publication Year:** 2018
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 19, No. 8, pp. 1–5
- **Official URL:** [https://jmlr.org/papers/v19/18-144.html](https://jmlr.org/papers/v19/18-144.html)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection
- **Core Research Contribution:** Canonical open-source reference library for dynamic classifier and ensemble selection algorithms in Python.
- **Relevance to RobustSelect:** Reference implementation for KNORA-E and KNORA-U in `external_baselines.py`.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (JMLR official archive confirmed).
  - *Content Checked:* **YES** (API and algorithmic mechanics checked).
  - *Purpose Established:* **YES** (Experimental baseline documentation).
  - *Status:* **FULLY VERIFIED**

---

### Reference 8: Benchmarking Robustness to Common Corruptions
- **Citation Key:** `Hendrycks2019Benchmarking`
- **Full Authors:** Dan Hendrycks, Thomas Dietterich
- **Title:** Benchmarking Neural Network Robustness to Common Corruptions and Perturbations
- **Publication Year:** 2019
- **Venue:** *Proceedings of the 7th International Conference on Learning Representations (ICLR 2019)*, pp. 1–16
- **Official URL:** [https://openreview.net/forum?id=HJz6tiCqYm](https://openreview.net/forum?id=HJz6tiCqYm)
- **Primary Research Area:** Robust Machine Learning & Distribution Shifts
- **Core Research Contribution:** Foundational methodology for evaluating model robustness across discrete, multi-severity synthetic corruption grids.
- **Relevance to RobustSelect:** Adapted by RobustSelect to tabular data across 4 corruption types and severities $s \in \{0.05, 0.10, 0.20, 0.30\}$.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (OpenReview confirmed).
  - *Content Checked:* **YES** (Multi-severity evaluation framework checked).
  - *Purpose Established:* **YES** (Threat model, perturbation design, and severity grid).
  - *Status:* **FULLY VERIFIED**

---

### Reference 9: Automatic Recommendation of Feature Selection Algorithms
- **Citation Key:** `Parmezan2021MetaFeature`
- **Full Authors:** Antonio Rafael Sabino Parmezan, Huei Diana Lee, Newton Spolaôr, Feng Chung Wu
- **Title:** Automatic Recommendation of Feature Selection Algorithms Based on Dataset Characteristics
- **Publication Year:** 2021
- **Venue / Publisher:** *Expert Systems with Applications*, Vol. 185, Article 115589, Elsevier
- **Official DOI:** [10.1016/j.eswa.2021.115589](https://doi.org/10.1016/j.eswa.2021.115589)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Demonstrates tabular meta-feature extraction for algorithm recommendation across 213 clean benchmark datasets.
- **Relevance to RobustSelect:** Documents the standard hypothesis that meta-features predict algorithm suitability.
- **Contrasted Finding:** Contrasts with our Phase 4 empirical audit: standard meta-features do not reliably correlate with degradation profiles under active data corruption (203/204 Benjamini-Hochberg FDR tests yielded $p_{\text{adj}} > 0.80$).
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Elsevier / Crossref confirmed).
  - *Content Checked:* **YES** (Meta-feature sets reviewed).
  - *Purpose Established:* **YES** (Related work on meta-features and contrasting evidence in Discussion).
  - *Status:* **FULLY VERIFIED**

---

### Reference 10: Data Collection and Quality Challenges
- **Citation Key:** `Whang2021DataCentric`
- **Full Authors:** Steven Euijong Whang, Yuji Roh, Hwanjun Song, Jae-Gil Lee
- **Title:** Data Collection and Quality Challenges in Deep Learning: A Data-Centric AI Perspective
- **Publication Year:** 2023 (Initial survey 2021)
- **Venue / Publisher:** *The VLDB Journal*, Vol. 32, No. 4, pp. 791–813, Springer (Initial version in *IEEE Data Engineering Bulletin*, 44(1):11–23, March 2021)
- **Official DOI:** [10.1007/s00778-022-00775-9](https://doi.org/10.1007/s00778-022-00775-9)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Core Research Contribution:** Comprehensive survey defining the Data-Centric AI paradigm and cataloging data quality impairments (missing values, noise, outliers, label noise) as primary drivers of model failure.
- **Relevance to RobustSelect:** Motivates shifting focus from clean-validation model tuning to systematic resilience against post-deployment data corruption.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (SpringerLink / Crossref confirmed; journal version authoritative).
  - *Content Checked:* **YES** (Taxonomy of dirty data matches our perturbation operators).
  - *Purpose Established:* **YES** (Introduction motivation, problem definition, and concluding scope).
  - *Status:* **FULLY VERIFIED**

---

### Reference 11: Auto-Sklearn 2.0: Hands-free AutoML via Meta-Learning
- **Citation Key:** `Feurer2022AutoSklearn`
- **Full Authors:** Matthias Feurer, Katharina Eggensperger, Stefan Falkner, Marius Lindauer, Frank Hutter
- **Title:** Auto-Sklearn 2.0: Hands-free AutoML via Meta-Learning
- **Publication Year:** 2022
- **Venue:** *Journal of Machine Learning Research (JMLR)*, Vol. 23, No. 261, pp. 1–61
- **Official URL:** [https://jmlr.org/papers/v23/20-1311.html](https://jmlr.org/papers/v23/20-1311.html)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Establishes state-of-the-art AutoML combining meta-learning warm-starts with post-hoc greedy ensemble selection on clean validation data.
- **Relevance to RobustSelect:** Represents the conventional clean-data AutoML selection paradigm that RobustSelect critiques.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (JMLR official archive confirmed).
  - *Content Checked:* **YES** (Post-hoc ensembling and clean-validation assumptions checked).
  - *Purpose Established:* **YES** (State-of-the-art AutoML baseline framing in Introduction and Related Work).
  - *Status:* **FULLY VERIFIED**

---

### Reference 12: Feature Nearest Algorithm Selection Framework
- **Citation Key:** `Li2022FeatureNearest`
- **Full Authors:** Li Li, Yong Wang, Yu Xu, Kuo-Yi Lin
- **Title:** Meta-Learning Based Industrial Intelligence of Feature Nearest Algorithm Selection Framework for Classification Problems
- **Publication Year:** 2022
- **Venue / Publisher:** *Journal of Manufacturing Systems*, Vol. 62, Part 4, pp. 767–776, Elsevier
- **Official DOI:** [10.1016/j.jmsy.2021.03.007](https://doi.org/10.1016/j.jmsy.2021.03.007)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Recommends top-performing classification algorithms using dataset similarity and historical performance.
- **Relevance to RobustSelect:** Directly inspires historical-prior baseline M4.
- **Epistemic Qualification:** The manuscript explicitly declares M4 as an **adapted implementation inspired by Li et al. (2022)**, using our pre-computed global prior ($P_{\text{global}}$) rather than an exact replication of their 16-meta-feature Euclidean distance matching.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Elsevier / Crossref confirmed).
  - *Content Checked:* **YES** (Distance-based algorithm recommendation examined).
  - *Purpose Established:* **YES** (Baseline M4 formalization and adaptation disclosure).
  - *Status:* **FULLY VERIFIED**

---

### Reference 13: Effects of Label Noise on Dynamic Selection Algorithms
- **Citation Key:** `Walmsley2022LabelNoise`
- **Full Authors:** Felipe N. Walmsley, George D. C. Cavalcanti, Robert Sabourin, Rafael M. O. Cruz
- **Title:** An Investigation into the Effects of Label Noise on Dynamic Selection Algorithms
- **Publication Year:** 2022
- **Venue / Publisher:** *Information Fusion*, Vol. 80, pp. 104–120, Elsevier
- **Official DOI:** [10.1016/j.inffus.2021.10.015](https://doi.org/10.1016/j.inffus.2021.10.015)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection / Noisy Data
- **Core Research Contribution:** Demonstrates experimentally that label noise in the validation set corrupts nearest-neighbor competence graphs and causes catastrophic failure in dynamic selection.
- **Relevance to RobustSelect:** Corroborates our findings: local neighborhood selection fails under noise, whereas global in-situ cross-validation weighting maintains robustness.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Elsevier / Crossref confirmed).
  - *Content Checked:* **YES** (Label noise experiments in DES analyzed).
  - *Purpose Established:* **YES** (Motivates why in-situ ensembling avoids local neighborhood estimation).
  - *Status:* **FULLY VERIFIED**

---

### Reference 14: The Principles of Data-Centric AI
- **Citation Key:** `Jarrahi2023Principles`
- **Full Authors:** Mohammad Hossein Jarrahi, Ali Memariani, Shion Guha
- **Title:** The Principles of Data-Centric AI
- **Publication Year:** 2023
- **Venue / Publisher:** *Communications of the ACM*, Vol. 66, No. 8, pp. 84–92, ACM
- **Official DOI:** [10.1145/3571724](https://doi.org/10.1145/3571724)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Core Research Contribution:** Establishes foundational engineering principles and lifecycle management for the Data-Centric AI paradigm.
- **Relevance to RobustSelect:** Conceptual framing for treating operational data quality variations as primary determinants in machine learning design.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (ACM Digital Library / Crossref confirmed).
  - *Content Checked:* **YES** (Core principles analyzed).
  - *Purpose Established:* **YES** (Introduction conceptual framing and Data-Centric AI survey).
  - *Status:* **FULLY VERIFIED**

---

### Reference 15: Algorithm Selection on a Meta Level
- **Citation Key:** `Tornede2023AlgorithmSelection`
- **Full Authors:** Alexander Tornede, Lukas Gehring, Tanja Tornede, Marcel Wever, Eyke Hüllermeier
- **Title:** Algorithm Selection on a Meta Level
- **Publication Year:** 2023 (Online 2022)
- **Venue / Publisher:** *Machine Learning*, Vol. 112, No. 4, pp. 1297–1341, Springer
- **Official DOI:** [10.1007/s10994-022-06161-4](https://doi.org/10.1007/s10994-022-06161-4)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Demonstrates that ensembling multiple algorithm selectors yields more robust choices than relying on a single selection heuristic.
- **Relevance to RobustSelect:** Directly aligns with M5’s design: combining historical meta-level priors ($P_{\text{global}}$) with in-situ cross-validation performance ($P_{\text{cv}}$).
- **Verification Tier:**
  - *Metadata Verified:* **YES** (SpringerLink / Crossref confirmed).
  - *Content Checked:* **YES** (Ensemble of selectors concept verified).
  - *Purpose Established:* **YES** (Motivation for hybrid prior-CV blending in Method M5).
  - *Status:* **FULLY VERIFIED**

---

### Reference 16: NoisyMix: Boosting Model Robustness to Common Corruptions
- **Citation Key:** `Erichson2024NoisyMix`
- **Full Authors:** Benjamin Erichson, Soon Hoe Lim, Winnie Xu, Francisco Utrera, Ziang Cao, Michael W. Mahoney
- **Title:** NoisyMix: Boosting Model Robustness to Common Corruptions
- **Publication Year:** 2024
- **Venue / Publisher:** *Proceedings of the 27th International Conference on Artificial Intelligence and Statistics (AISTATS 2024)*, PMLR Vol. 238, pp. 4582–4590
- **Official URL:** [https://proceedings.mlr.press/v238/erichson24a.html](https://proceedings.mlr.press/v238/erichson24a.html)
- **Primary Research Area:** Robust Machine Learning & Distribution Shifts
- **Core Research Contribution:** State-of-the-art methodology evaluating and mitigating model degradation under common corruptions.
- **Relevance to RobustSelect:** Illustrates current research on common corruptions, contrasting vision augmentations with tabular adaptive ensembling.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (PMLR official proceedings confirmed).
  - *Content Checked:* **YES** (Corruption mitigation methodology examined).
  - *Purpose Established:* **YES** (Related work on modern corruption defense strategies).
  - *Status:* **FULLY VERIFIED**

---

### Reference 17: Tabular Data-Centric AI: Challenges and Future Perspectives
- **Citation Key:** `Fu2024TabularDataCentric`
- **Full Authors:** Yanjie Fu, Dongjie Wang, Hui Xiong, Kunpeng Liu
- **Title:** Tabular Data-Centric AI: Challenges, Techniques and Future Perspectives
- **Publication Year:** 2024
- **Venue / Publisher:** *Proceedings of the 33rd ACM International Conference on Information and Knowledge Management (CIKM 2024)*, pp. 5275–5278, ACM
- **Official DOI:** [10.1145/3627673.3679102](https://doi.org/10.1145/3627673.3679102)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Core Research Contribution:** Domain-specific survey identifying critical challenges in tabular data readiness, feature-instance interactions, and the lack of standardized cross-dataset robustness benchmarks.
- **Relevance to RobustSelect:** Provides direct, peer-reviewed domain authority for our tabular focus, addressing the specific benchmark gap highlighted by Fu et al.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (ACM Digital Library / Crossref confirmed).
  - *Content Checked:* **YES** (Tabular data quality challenges and research gaps match our problem scope).
  - *Purpose Established:* **YES** (Problem formulation, motivation, and research gap).
  - *Status:* **FULLY VERIFIED**

---

### Reference 18: Dataset Meta-Features and ML Performance
- **Citation Key:** `Uddin2024MetaFeatures`
- **Full Authors:** Shahadat Uddin, Haohui Lu
- **Title:** Dataset Meta-Level and Statistical Features Affect Machine Learning Performance
- **Publication Year:** 2024
- **Venue / Publisher:** *Scientific Reports*, Vol. 14, Article 21473, Nature Portfolio
- **Official DOI:** [10.1038/s41598-024-72439-5](https://doi.org/10.1038/s41598-024-72439-5)
- **Primary Research Area:** Meta-Learning & Algorithm Selection
- **Core Research Contribution:** Evaluates statistical meta-features across 200 tabular datasets under clean conditions.
- **Relevance to RobustSelect:** Precedent for analyzing statistical meta-features in tabular data.
- **Contrasted Finding:** Contrasts directly with our findings: statistical meta-features fail to predict algorithm degradation trajectories when datasets undergo active corruption.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Nature Scientific Reports / Crossref confirmed).
  - *Content Checked:* **YES** (Statistical meta-feature correlations analyzed).
  - *Purpose Established:* **YES** (Related work on dataset characterization and discussion of negative correlation findings).
  - *Status:* **FULLY VERIFIED**

---

### Reference 19: Sample Discrimination for Dynamic Selection Under Noise
- **Citation Key:** `Xu2024MetaDiscrimination`
- **Full Authors:** Che Xu, Yingming Zhu, Peng Zhu, Longqing Cui
- **Title:** Meta-Learning-Based Sample Discrimination Framework for Improving Dynamic Selection of Classifiers Under Label Noise
- **Publication Year:** 2024
- **Venue / Publisher:** *Knowledge-Based Systems*, Vol. 295, Article 111811, Elsevier
- **Official DOI:** [10.1016/j.knosys.2024.111811](https://doi.org/10.1016/j.knosys.2024.111811)
- **Primary Research Area:** Dynamic Classifier & Ensemble Selection / Noisy Data
- **Core Research Contribution:** Develops a sample discrimination framework to identify and filter noisy instances before performing dynamic ensemble selection.
- **Relevance to RobustSelect:** Direct alternative paradigm: Xu et al. attempt to clean local competence neighborhoods, whereas RobustSelect aggregates continuous evidence across cross-validation folds.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (Elsevier / Crossref confirmed).
  - *Content Checked:* **YES** (Sample discrimination methodology reviewed).
  - *Purpose Established:* **YES** (Related work and Discussion comparing local neighborhood purification vs. continuous global weighting).
  - *Status:* **FULLY VERIFIED**

---

### Reference 20: Data-Centric Artificial Intelligence: A Survey
- **Citation Key:** `Zha2025DataCentricSurvey`
- **Full Authors:** Daochen Zha, Zaid Pervaiz Bhat, Kwei-Herng Lai, Fan Yang, Zhimeng Jiang, Shaochen Zhong, Xia Hu
- **Title:** Data-Centric Artificial Intelligence: A Survey
- **Publication Year:** 2025
- **Venue / Publisher:** *ACM Computing Surveys*, Vol. 57, No. 5, Article 114, pp. 1–39, ACM
- **Official DOI:** [10.1145/3711118](https://doi.org/10.1145/3711118)
- **Primary Research Area:** Data Quality, Missing Values & Noisy Data
- **Core Research Contribution:** Comprehensive survey across the complete data lifecycle in AI, highlighting the absence of unified multi-dataset benchmarks for model evaluation under synthetic and natural corruptions.
- **Relevance to RobustSelect:** Authoritative recent survey supporting our claim that multi-dataset benchmarking under operational corruptions represents a major open research gap.
- **Verification Tier:**
  - *Metadata Verified:* **YES** (ACM Computing Surveys / Crossref confirmed).
  - *Content Checked:* **YES** (Taxonomy and open research gaps verified).
  - *Purpose Established:* **YES** (Introduction motivation, Related Work survey, and Conclusion).
  - *Status:* **FULLY VERIFIED**

---

## 4. Audit of Excluded References (Exactly 5 Excluded)

To meet the strict requirement of **exactly 20 references**, the following five references were removed after systematic evaluation against our selection criteria:

| # | Citation Key | Primary Author & Year | Venue | Primary Reason for Exclusion |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `Britto2014DynamicReview` | Britto et al. (2014) | *Pattern Recognit.* | **Redundant Literature Review.** While seminal, dynamic selection principles and algorithms are already directly covered by Ko et al. (2008) (algorithmic definition of KNORA-E and KNORA-U implemented in our code), Cruz et al. (2018) (DES-lib reference library), and Walmsley et al. (2022) (noise fragility in DES). Retaining all four created unnecessary duplication. |
| **2** | `Garouani2022AutoML` | Garouani et al. (2022) | *J. Big Data* | **Redundant AutoML Baseline Coverage.** Focuses on big data industrial algorithm configuration. AutoML meta-learning and algorithm selection are more authoritatively established by Feurer et al. (2022) (*JMLR*, Auto-sklearn 2.0) and Li et al. (2022) (source of M4 prior baseline). |
| **3** | `Shao2023EFFECT` | Shao et al. (2023) | *Info. Sci.* | **Peripheral Scope (Explainability / SHAP Focus).** Focuses on causal intervention and SHAP-based feature attributions for algorithm recommendations. RobustSelect does not employ SHAP explanations, making this paper peripheral to our core ensembling and corruption benchmarks. |
| **4** | `Souza2024GNN` | Souza et al. (2024) | *Info. Fusion* | **Methodological Divergence.** Proposes complex graph neural network classifiers to resolve class overlap in high-dimensional feature spaces. Not an implemented baseline in our experiments, nor does it address tabular data corruption (missingness, Gaussian noise, Tukey outliers, label flips). |
| **5** | `Zhang2025DESAS` | Zhang et al. (2025) | *Pattern Recognit.* | **Non-Implemented Baseline.** Proposes Algorithm Shapley values to evaluate classifier interaction in clean classification. While relevant to general ensembling, it is not an implemented baseline and does not address data quality degradation. Retaining Caruana (2004) and Dietterich (2000) provides sufficient, focused coverage of ensemble selection and weighting. |

---

## 5. Summary Verification Status Table (Frozen 20 References)

| # | Citation Key | Venue & Year | Primary Research Area | Metadata Verified | Content Checked | Purpose Established | Status |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: | :---: |
| 1 | `Rice1976AlgorithmSelection` | *Adv. Comput.* (1976) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 2 | `Dietterich2000Ensemble` | *MCS* (2000) | Ensemble Learning & Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 3 | `Caruana2004Ensemble` | *ICML* (2004) | Ensemble Learning & Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 4 | `Demsar2006Statistical` | *JMLR* (2006) | Methodology & Statistics | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 5 | `Garcia2008Pairwise` | *JMLR* (2008) | Methodology & Statistics | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 6 | `Ko2008KNORA` | *Pattern Recognit.* (2008) | Dynamic Classifier & Ensemble | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 7 | `Cruz2018DESlib` | *JMLR* (2018) | Dynamic Classifier & Ensemble | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 8 | `Hendrycks2019Benchmarking` | *ICLR* (2019) | Robust ML & Dist. Shifts | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 9 | `Parmezan2021MetaFeature` | *ESWA* (2021) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 10 | `Whang2021DataCentric` | *VLDB J.* (2023) | Data Quality & Noisy Data | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 11 | `Feurer2022AutoSklearn` | *JMLR* (2022) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 12 | `Li2022FeatureNearest` | *J. Manuf. Syst.* (2022) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 13 | `Walmsley2022LabelNoise` | *Info. Fusion* (2022) | Dynamic Classifier & Noise | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 14 | `Jarrahi2023Principles` | *CACM* (2023) | Data Quality & Noisy Data | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 15 | `Tornede2023AlgorithmSelection` | *Mach. Learn.* (2023) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 16 | `Erichson2024NoisyMix` | *AISTATS* (2024) | Robust ML & Dist. Shifts | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 17 | `Fu2024TabularDataCentric` | *ACM CIKM* (2024) | Data Quality & Noisy Data | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 18 | `Uddin2024MetaFeatures` | *Sci. Rep.* (2024) | Meta-Learning & Alg. Selection | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 19 | `Xu2024MetaDiscrimination` | *KBS* (2024) | Dynamic Classifier & Noise | Yes | Yes | Yes | **FROZEN & VERIFIED** |
| 20 | `Zha2025DataCentricSurvey` | *ACM CSUR* (2025) | Data Quality & Noisy Data | Yes | Yes | Yes | **FROZEN & VERIFIED** |
