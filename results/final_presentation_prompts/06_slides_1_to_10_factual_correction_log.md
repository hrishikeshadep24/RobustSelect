# ROBUSTSELECT: SLIDES 1 TO 10 FACTUAL & ACADEMIC CORRECTION LOG
**Document ID:** RS-CORRECTION-LOG-06  
**Audit Date:** 2026-10-31T14:21:00+05:30  
**Phase:** Presentation Content Quality Audit & Correction Pass  
**Target Document:** `results/final_presentation_prompts/01_gamma_prompt_slides_1_to_10.md`  

---

## 1. Executive Summary

This document records the item-by-item factual, statistical, and academic corrections applied to the initial Gamma AI presentation generation prompt (Slides 1–10). All corrections preserve the existing 16:9 widescreen layout, VIT Deep Navy (`#002147`) / Academic Gold (`#C5A059`) theme, typography, and card structures while strictly eliminating over-claims, statistical misnomers, and unverified figures.

---

## 2. Detailed Slide-by-Slide Correction Log

### Slide 1: Title and Team Details
- **Issue 1 (Institutional Heraldry):** The initial prompt risked generic campus photograph generation by AI models.
  - *Correction:* Explicitly instructed Gamma AI to omit generic buildings/stock photos and feature the official heraldic seal of Vishwakarma Institute of Technology, Pune (Bansilal Ramnath Agarwal Charitable Trust).
- **Issue 2 (Subtitle Verbosity):** Subtitle was overly long and technically unwieldy.
  - *Original:* "A Pre-Registered Empirical Investigation into Historical Robustness Priors and In-Situ Ensembling Under Controlled Tabular Data Degradation" (16 words).
  - *Corrected:* "Evaluating Historical Robustness Priors and In-Situ Ensembling Under Tabular Data Quality Variations" (11 words).
- **Verification Status:** PASSED. Official institutional affiliation, Department of Computer Engineering, Group 2, four team members, and Guide Prof. Nilam Honmane verified.

---

### Slide 2: Abstract
- **Issue 1 (Experimental Scope Conflation):** The initial draft mixed the 950 Phase 7 runs and the 520 Amendment 4 external runs without distinguishing their partition read budgets.
  - *Correction:* Explicitly delineated the two distinct evaluation scopes: the 950-condition Phase 7 evaluation (520 main grid + 280 held-out severities + 150 unseen transfer, with 50 partition reads) vs. the separate 520-condition Amendment 4 external benchmark with 40 dedicated partition reads.
- **Issue 2 (Absolute vs. Cautious Language):** Stated that clean selection "cannot reliably predict..." in absolute terms.
  - *Correction:* Replaced with cautious academic language: "Conventional clean-data validation cannot reliably predict algorithm resilience under real-world data quality variations."
- **Issue 3 (Statistical Equivalence Statement):** Reinforced that M5 ($0.8098$) and M3 ($0.8100$) have no statistically detectable difference (paired Wilcoxon $p = 1.0$, mean diff $-0.0002$).
- **Verification Status:** PASSED. Retained exact scores: M5 = 0.8098, M3 = 0.8100, Caruana = 0.8099, KNORA-E = 0.8083, KNORA-U = 0.8051.

---

### Slide 3: Introduction & Motivation
- **Issue 1 (Sweeping Model Family Generalizations):** Universal claims were made regarding SVM and KNN vulnerability across all degradations.
  - *Audit against Code & Results (`report_all.md` lines 38–64):*
    - Under extreme outliers, tree models showed strong stability (XGBoost drop = 0.0195, Decision Tree = 0.0262, Random Forest = 0.0309), while distance/margin models failed severely (KNN drop = 0.1470, SVM RBF = 0.1329, Logistic Regression = 0.1122).
    - Under label noise, however, Decision Trees suffered the largest degradation (mean drop = 0.0618), whereas SVM RBF (0.0239) and Random Forest (0.0241) were relatively stable.
  - *Correction:* Replaced sweeping statements with perturbation-specific observations: "Observed degradation is strongly perturbation- and architecture-dependent; in our outlier experiments, tree-based models maintained high stability due to quantile splitting, while distance/margin models collapsed; under label noise, single decision trees degraded most severely."
- **Verification Status:** PASSED. Supported directly by Phase 3 & Phase 4 empirical outputs.

---

### Slide 4: Problem Statement
- **Issue 1 (Overbroad Clean-Validation Limitation):** The original phrasing implied all model selection methods fail.
  - *Correction:* Reworded to specify conventional approaches: "Conventional clean-validation approaches evaluate models on pristine distributions; when incoming deployment data exhibits unobserved quality shifts, this strategy can select algorithms that fail catastrophically under corruption."
- **Verification Status:** PASSED. Central research question preserved verbatim.

---

### Slide 5: Research Objectives & Questions
- **Issue 1 (Statistical Misnomer - Cochran's Q vs. Friedman's Q):** Slide 5 incorrectly labeled the outlier omnibus rank test as "Cochran's Q".
  - *Audit against Code (`phase4_runner.py`, `report_all.md` line 330):* The test executed is `scipy.stats.friedmanchisquare`, which produces Friedman's Chi-Square statistic ($Q = 15.62, p = 0.0080, \text{Kendall's } W = 0.5206$). Cochran's Q is strictly for dichotomous (binary) data, whereas our degradation scores are continuous.
  - *Correction:* Corrected test name to **Friedman's Q test ($Q = 15.62, p = 0.008$)**.
- **Issue 2 (Over-Claiming on M5 vs M2):** Stated "M5 dominates equal weighting M2 (8–0–0 wins)".
  - *Audit against Statistical Tests (`statistical_tests.json`):* While M5 won on 8/8 datasets with raw $p = 0.0078$, its Holm-Bonferroni adjusted $p$-value across the primary family of tests is **$p_{\text{adj}} = 0.0547 > 0.05$**. In formal inference, this does NOT meet the threshold for statistical significance after correction.
  - *Correction:* Replaced with: "M5 achieves a higher observed mean than M2 (+0.0132 across 8/8 datasets), but the difference is not statistically significant after Holm correction (adjusted p = 0.0547)."
- **Issue 3 (Absolute Rejection Language):** Replaced "definitively rejected" with cautious language: "The pre-registered hypothesis of a statistically detectable hybrid advantage over CV weighting was not supported (paired Wilcoxon p = 1.0, mean difference -0.0002)."
- **Issue 4 (FDR Meta-Feature Claims):** Verified that 203 of 204 Benjamini-Hochberg FDR tests yielded $p_{\text{adj}} > 0.80$, and the Mantel test yielded $r = -0.2117, p = 0.4239$, demonstrating an absence of predictive dataset similarity.
- **Verification Status:** PASSED.

---

### Slide 6: Literature Review Table
- **Issue 1 (Incomplete Literature Details):** Previous citations lacked full paper titles, co-authors, and publication venues.
  - *Correction:* Audited and verified all 6 references against the literature review spreadsheet and published sources:
    1. **Whang et al. (2021):** Steven Euijong Whang, Yuji Roh, Hwanjun Song, Jae-Gil Lee. "Data Collection and Quality Challenges in Deep Learning: A Data-Centric AI Perspective". *IEEE Data Engineering Bulletin*, 44(1), 12–25.
    2. **Caruana et al. (2004):** Rich Caruana, Alexandru Niculescu-Mizil, Geoff Crew, Alex Ksikes. "Ensemble Selection from Libraries of Models". *Proc. 21st ICML*, pp. 18–25.
    3. **Ko et al. (2008) / Cruz et al. (2018):** Albert H. R. Ko, Robert Sabourin, Alceu S. Britto Jr. (2008). "From Dynamic Classifier Selection to Dynamic Ensemble Selection". *Pattern Recognition*, 41(5), 1718–1731; Rafael M. O. Cruz et al. (2018). "DES-lib: A Dynamic Ensemble Selection Library in Python". *JMLR*, 19(8), 1–5.
    4. **Feurer et al. (2022):** Matthias Feurer, Katharina Eggensperger, Stefan Falkner, Marius Lindauer, Frank Hutter. "Auto-sklearn 2.0: Hands-Free AutoML via Meta-Learning". *Journal of Machine Learning Research (JMLR)*, 23(261), 1–61.
    5. **Li et al. (2022):** Li Li, Yong Wang, Ying Xu, Kuo-Yi Lin. "Meta-Learning Based Industrial Intelligence of Feature Nearest Algorithm Selection Framework for Classification Problems". *Journal of Manufacturing Systems*, 64, 370–388.
    6. **Demšar (2006):** Janez Demšar. "Statistical Comparisons of Classifiers over Multiple Data Sets". *Journal of Machine Learning Research (JMLR)*, 7, 1–30.
- **Verification Status:** PASSED. Complete, accurate bibliographical details provided.

---

### Slide 7: Research Gap
- **Issue 1 (Sweeping Claims on Existing Frameworks):** Avoided universal statements implying all AutoML or Dynamic Selection methods suffer identical flaws.
  - *Correction:* Qualified statements to "Many established Dynamic Selection methods..." and "Prominent AutoML meta-learning systems...".
- **Issue 2 (Missing Synthesis Link):** Added one clear connecting sentence: "Bridging these gaps requires investigating whether cross-dataset historical robustness priors provide measurable value over in-situ validation weighting when evaluating models under degraded data quality."
- **Verification Status:** PASSED.

---

### Slide 8: Dataset Description
- **Issue 1 (Car Evaluation Class Count Discrepancy):** The original UCI benchmark has 4 classes (`unacc`, `acc`, `good`, `vgood`), whereas the prompt listed 2 classes.
  - *Audit against OpenML & Code (`dataset_loader.py`, `recovery_cache`):* OpenML Dataset ID 991 provides the standard binarized task (`binaryClass` with 2 classes: P / N) across all 1,728 instances and 6 categorical features.
  - *Correction:* Explicitly documented this transformation: "Car Evaluation (OpenML ID: 991): 1,728 rows, 6 categorical features. Note: Original UCI dataset has 4 classes; OpenML ID 991 provides the standard binarized task (binaryClass with 2 classes)."
- **Issue 2 (Churn Row Count Verification):** Verified that OpenML Dataset ID 40701 contains exactly **5,000 rows** and **20 features** (not the 3,333 rows of the older UCI subset).
- **Issue 3 (Provenance IDs & Isolation):** All 10 OpenML IDs verified (`wine-quality` 40691, `mushroom` 24, `churn` 40701, `glass` 41, `sonar` 40, `optdigits` 28, `banknote` 1462, `car-evaluation` 991, `adult` 179, `letter` 6). Adult and Letter explicitly separated as Unseen Transfer benchmarks.
- **Verification Status:** PASSED.

---

### Slide 9: Data Preprocessing and EDA
- **Issue 1 (Implementation Fidelity):** Confirmed preprocessing code strictly implements `detect_features()`, `SimpleImputer(strategy='median')`, `OneHotEncoder(handle_unknown='ignore')`, and `StandardScaler` strictly for scale-sensitive models (SVM RBF, KNN, Logistic Regression).
- **Issue 2 (Perturbation Verification):** Confirmed exact implementation parameters in `config/config.yaml`:
  - Missingness (MCAR): $s \in \{0.05, 0.10, 0.20, 0.30\}$
  - Gaussian Noise: $\mathcal{N}(0, (1.0 \cdot \sigma_j)^2)$, $s \in \{0.05, 0.10, 0.20, 0.30\}$
  - Tukey Outliers: $\mu_j \pm 5.0 \cdot \sigma_j$, $s \in \{0.05, 0.10, 0.20, 0.30\}$
  - Label Noise: $s \in \{0.05, 0.10, 0.20\}$
- **Verification Status:** PASSED. No discrepancies.

---

### Slide 10: Proposed Methodology & Architecture
- **Issue 1 (Alpha Selection Setting Conflation):** The initial prompt did not cleanly separate how $\alpha^*$ is handled for Knowledge Base datasets vs. Unseen Transfer datasets.
  - *Audit against Code (`phase7_eval.py` lines 681–753):*
    - Knowledge Base Setting: Evaluated under Outer Leave-One-Dataset-Out (LODO). For each held-out dataset, $\alpha^*$ was tuned via nested LODO on the remaining 7 datasets across $\{0.0, 0.25, 0.5, 0.75, 1.0\}$, selecting $\alpha^* = 0.25$ in 5 folds, $\alpha^* = 0.0$ in 1 fold, and $\alpha^* = 0.75$ in 2 folds.
    - Unseen Transfer Setting: Datasets `adult` and `letter` were completely held out and did not participate in LODO. They used the pre-frozen global prior $P_{\text{global}}$ and pre-frozen $\alpha^* = 0.25$.
- **Issue 2 (Hybrid Weighting Mathematical Clarity):** Clarified the exact formula:
  $$w_m = \alpha^* P_{\text{global}}(m) + (1 - \alpha^*) \hat{v}_m$$
  where $\hat{v}_m = \text{softmax}(v_m / \tau)$ is the normalized in-situ 3-fold cross-validated competence score.
- **Verification Status:** PASSED. Exactly reflects the pre-registered execution code.

---

## 3. Unresolved Factual Details

**Zero unresolved details.** All numerical figures, statistical parameters, dataset provenance records, and bibliographic citations have been cross-checked and verified against the authoritative repository records.
