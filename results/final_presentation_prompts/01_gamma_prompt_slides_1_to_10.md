# GAMMA AI PROMPT 1: SLIDES 1 TO 10 (FACTUAL & ACADEMIC CORRECTION PASS)
**Target Generation:** Slides 1 to 10 of 15 (Part 1 of Final College Project Presentation)  
**Project:** RobustSelect – Adaptive Model Selection Under Data Quality Variations  
**Institute:** Vishwakarma Institute of Technology (VIT), Pune  
**Department:** Department of Computer Engineering (Academic Year 2026–27)  
**Pass Status:** AUDITED & FACTUALLY VERIFIED AGAINST FROZEN RESULTS & LITERATURE  

---

```text
Create a highly professional, academic, 16:9 widescreen engineering presentation containing EXACTLY 10 SLIDES (Slides 1 to 10 of a 15-slide final B.Tech project presentation).

CRITICAL DESIGN & BRANDING SPECIFICATIONS:
- Visual Identity & Style:
  * Formal, academic, technical, and mathematically rigorous.
  * DO NOT use generic stock campus photos, skyscrapers, random technology graphics, or neon AI imagery.
  * Use clean white card containers (#FFFFFF) with subtle 1px slate borders (#E2E8F0) over a minimal canvas (#F8FAFC).
- Color Palette:
  * Primary / Institutional: Deep VIT Navy (#002147) for headers, title banners, and primary structural elements.
  * Secondary Accent: Academic Warm Gold (#C5A059) for callouts, key metrics, and subtle emphasis.
  * Tertiary Accent: Academic Crimson Maroon (#800000) for failure cases, outlier breakdowns, and limitations.
  * Canvas Background: Clean Crisp Minimalist Canvas (#F8FAFC).
  * Text Colors: Deep Charcoal Slate (#0F172A) for body text; Muted Slate (#475569) for subtitles and metadata.
- Typography: Clean, high-legibility sans-serif (Inter / Plus Jakarta Sans / Arial), bold titles (26-30pt), section titles (18-20pt), card headers (14-16pt), body text (12-14pt).
- Header & Footer Framing (Enforced on EVERY slide):
  * Top Institutional Header: "Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering"
  * Top Right: Official Vishwakarma Institute of Technology (VIT) Pune institutional heraldic seal/logo.
  * Bottom Footer: Left: "B.Tech Final Year Project — Group 2 (2026–27) | Guide: Prof. Nilam Honmane" | Center: "RobustSelect: Adaptive Model Selection Under Data Quality Variations" | Right: "Slide X of 15" (Numbered Slide 1 of 15 through Slide 10 of 15).
- Structure: Follow the exact slide outline below. Do not add intro/agenda slides. Every slide must be rich in concrete facts, tables, and architectural diagrams.

================================================================================
SLIDE 1: TITLE AND TEAM DETAILS
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 1 of 15
- Layout: Formal Academic Title Deck with prominent Navy & Gold framing, official VIT Pune crest/logo, and two structured cards for Project Team and Faculty Mentorship.
- Title: RobustSelect: Adaptive Model Selection Under Data Quality Variations
- Subtitle: Evaluating Historical Robustness Priors and In-Situ Ensembling Under Tabular Data Quality Variations
- Institutional Affiliation:
  * Vishwakarma Institute of Technology (VIT), Pune
  * Department of Computer Engineering
  * Final Year B.Tech Capstone Project | Academic Year: 2026–27 | Project Group: Group 2
- Branding Note: Display the official heraldic seal of Vishwakarma Institute of Technology, Pune (Bansilal Ramnath Agarwal Charitable Trust). Do not substitute generic campus photographs.
- Team Members Card (Group 2):
  1. Abhay Raju Gunjal
  2. Abhishek Eknath Jadhav
  3. Hrishikesh Sanjay Adep
  4. Adhiraj Rajesh Patil
- Project Guide Card:
  * Internal Guide: Prof. Nilam Honmane
  * Assistant Professor, Department of Computer Engineering, VIT Pune

================================================================================
SLIDE 2: ABSTRACT
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 2 of 15
- Slide Title: Executive Abstract & Core Empirical Findings
- Layout: 3-column structured executive card layout (The Core Dilemma, The RobustSelect Framework, Authoritative Empirical Findings).
- Card 1: The Core Dilemma (Clean-Validation Limits)
  * Conventional clean-data validation cannot reliably predict algorithm resilience under real-world data quality variations.
  * When test distributions undergo unobserved quality degradation, static single-model selection can lock in vulnerable classifiers.
- Card 2: The RobustSelect Framework
  * Investigates whether an offline cross-dataset historical robustness prior (P_global) derived from meta-learning, combined with in-situ validation-based model weighting (w = alpha * P_global + (1 - alpha) * v_hat), can improve model selection under controlled data-quality variations.
  * Experimental Scope: Evaluation comprises 950 Phase 7 conditions (520 main grid + 280 held-out severities + 150 unseen transfer) and a separate 520-condition Amendment 4 external benchmark with 40 dedicated partition reads.
- Card 3: Authoritative Empirical Findings (Exact Reported Scores)
  * M5 RobustSelect Hybrid: 0.8098 dataset-weighted Macro-F1.
  * M3 CV-Weighted Ensemble: 0.8100 dataset-weighted Macro-F1.
  * Caruana Greedy Selection (2004): 0.8099 dataset-weighted Macro-F1.
  * KNORA-E / KNORA-U (Ko et al., 2008): 0.8083 / 0.8051 dataset-weighted Macro-F1.
  * Empirical Verdict: Paired Wilcoxon test yields p = 1.0 (mean difference -0.0002); there is no statistically detectable difference between M5 and M3. In-situ cross-validation provides the primary discriminative signal.
  * Competitive Parity: RobustSelect matches Caruana Greedy Selection and outperforms dynamic selection (KNORA-U) without requiring a clean validation oracle.

================================================================================
SLIDE 3: INTRODUCTION AND MOTIVATION
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 3 of 15
- Slide Title: Introduction & Research Motivation
- Layout: Split layout — Left: Technical Motivation & Vulnerability Landscape; Right: Visual Flow Diagram of Data Corruption Impact.
- Context & Reality of Real-World Data:
  * Real-world tabular machine learning pipelines (medical diagnosis, industrial sensors, financial fraud, telecom) frequently violate pristine laboratory assumptions.
  * Data collection and transmission introduce systematic missingness (MCAR), sensor noise (Gaussian jitter), measurement outliers (Tukey extreme artifacts), and labeling errors (class flips).
- Heterogeneous Algorithm Sensitivity:
  * Observed degradation is strongly perturbation- and architecture-dependent; no single model family is universally robust across all corruption types.
  * In extreme outlier experiments, tree-based models (Random Forest, XGBoost) maintained high stability (mean drops < 0.031) due to quantile-based feature splitting thresholds.
  * In contrast, distance- and margin-based models (KNN, calibrated RBF-SVM) suffered severe degradation under unscaled outliers (mean drops > 0.13), as extreme feature shifts distort Euclidean metrics.
  * Under label noise, single decision trees degraded most severely (mean drop 0.0618), whereas ensemble trees and margin models exhibited greater stability (mean drops approx 0.024).
- Visual Workflow Diagram (Clean -> Degraded -> Adaptive):
  [Pristine Raw Data] -> [Controlled In-Situ Perturbation: Missingness | Noise | Outliers | Label Flips] -> [Heterogeneous Algorithm Degradation: Outlier Collapse in KNN/SVM vs Tree Stability] -> [Research Objective: Adaptive In-Situ Ensembling via Historical Priors].

================================================================================
SLIDE 4: PROBLEM STATEMENT
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 4 of 15
- Slide Title: Problem Formulation & Central Research Question
- Layout: Central prominent Callout Box for the Core Question, flanked by 3 Challenge Cards.
- Central Research Question (Golden Navy Callout):
  "Can historical cross-dataset robustness information, combined with current validation-based model weighting, improve model selection under controlled data-quality variations?"
- Challenge 1: Clean Validation Inadequacy
  * Conventional clean-validation approaches evaluate models on pristine distributions; when incoming deployment data exhibits unobserved quality shifts, this strategy can select algorithms that fail catastrophically under corruption.
- Challenge 2: In-Situ Noise Amplification
  * In realistic deployments lacking a clean validation oracle, practitioners must estimate model competence strictly from corrupted in-situ training data, making validation scores noisy and unstable.
- Challenge 3: Prior Transferability Under Domain Shifts
  * Cross-dataset transfer assumes historical robustness rankings remain concordant across domains; whether meta-features and historical rankings provide genuine predictive power under corruption remains an open empirical question.

================================================================================
SLIDE 5: RESEARCH OBJECTIVES AND QUESTIONS
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 5 of 15
- Slide Title: Research Objectives & Hypothesis Testing Framework
- Layout: 2x3 Grid of Formal Research Questions (RQ1–RQ6) with a bottom Pre-Registered Hypothesis vs. Outcome comparison banner.
- RQ1 (Algorithm Fragility): Do different model families exhibit statistically distinguishable degradation profiles under identical perturbations? -> [Status: Supported under outliers via Friedman test: Q = 15.62, p = 0.008, Kendall's W = 0.52].
- RQ2 (Dataset Sensitivity): Does a perturbation's degradation severity scale with dataset characteristics (feature dimensionality, imbalance ratio)? -> [Status: Supported; degradation magnitude strongly correlates with feature count and baseline difficulty].
- RQ3 (Meta-Feature Predictability): Can statistical meta-features predict algorithm degradation? -> [Status: Inconclusive; 203 of 204 Benjamini-Hochberg FDR tests yield p_adj > 0.80; Mantel test r = -0.2117, p = 0.4239, showing absence of predictive dataset similarity].
- RQ4 (Historical Prior Utility): Can cross-dataset robustness observations provide useful model-selection guidance for unseen datasets? -> [Status: Global prior P_global provides a viable baseline, but dataset similarity weighting adds zero value].
- RQ5 (Hybrid Adaptive Weighting): Does blending historical robustness priors with in-situ CV scores outperform static single models and equal-weight voting? -> [Status: M5 achieves a higher observed mean than M2 (+0.0132 across 8/8 datasets), but the difference is not statistically significant after Holm correction (adjusted p = 0.0547); M5 achieves parity with CV-weighted M3 (0.8098 vs 0.8100, p = 1.0)].
- RQ6 (Out-of-Distribution Generalization): How well does the hybrid ensemble transfer to unseen datasets (Adult, Letter) and held-out severities (15%, 25%)? -> [Status: Confirms in-situ CV remains the primary discriminative driver across domains].
- Bottom Banner (Pre-Registered Hypothesis vs. Outcome):
  * Original Hypothesis: Historical robustness priors will provide a statistically significant performance boost over validation-only ensembling under severe corruption.
  * Observed Scientific Outcome: The pre-registered hypothesis of a statistically detectable hybrid advantage over CV weighting was not supported (paired Wilcoxon p = 1.0, mean difference -0.0002).

================================================================================
SLIDE 6: LITERATURE REVIEW
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 6 of 15
- Slide Title: Theoretical Foundations & Literature Review
- Layout: Structured, readable 6-row academic comparison table with Navy header (#002147), alternating row shading, and precise citations.
- Table Columns: Sr. | Author & Year | Research Topic / Paper Title | Methodology Used | Key Findings | Research Gap & Limitations
- Row 1:
  * 1 | Whang, Roh, Song, & Lee (2021) | Data Collection and Quality Challenges in Deep Learning: A Data-Centric AI Perspective (IEEE Data Eng. Bull., 44(1)) | Taxonomy of data collection, validation, cleaning, and robust training | Model architecture alone cannot compensate for dirty data; systematic data quality is essential | Conceptual survey; lacks experimental multi-dataset robustness benchmarks.
- Row 2:
  * 2 | Caruana, Niculescu-Mizil, Crew, & Ksikes (2004) | Ensemble Selection from Libraries of Models (Proc. 21st ICML, pp. 18–25) | Forward stepwise greedy model selection with replacement (B=20) | Outperforms single models by post-hoc optimization on validation data | Requires pristine validation data; completely ignores cross-dataset historical priors.
- Row 3:
  * 3 | Ko, Sabourin, & Britto (2008) / Cruz et al. (2018) | Dynamic Classifier & Ensemble Selection (Pattern Recognit., 41(5) / JMLR, 19(8)) | Local competence estimation on k=7 validation neighbors (KNORA-E & KNORA-U) | Instance-level dynamic selection exploits local classifier expertise | Highly vulnerable to feature outliers and label noise; assumes clean validation oracle.
- Row 4:
  * 4 | Feurer, Eggensperger, Falkner, Lindauer, & Hutter (2022) | Auto-sklearn 2.0: Hands-Free AutoML via Meta-Learning (JMLR, 23(261)) | Meta-learning priors combined with post-hoc greedy ensembling | Meta-learning warm-starts AutoML and substantially accelerates search | Focuses on clean pipeline discovery; does not model robustness under controlled data corruptions.
- Row 5:
  * 5 | Li, Wang, Xu, & Lin (2022) | Meta-Learning Based Industrial Intelligence Algorithm Selection (J. Manuf. Syst., 64) | Meta-features across 34 datasets to recommend classification models | Dataset similarity provides useful prior information for algorithm selection | Evaluates clean benchmarks only; does not model perturbation-response or ensembling.
- Row 6:
  * 6 | Demšar (2006) | Statistical Comparisons of Classifiers over Multiple Data Sets (JMLR, 7) | Non-parametric Friedman omnibus & post-hoc Wilcoxon signed-rank tests | Establishes standard methodology for comparing classifiers across multiple datasets | Methodological evaluation framework, not an adaptive model-selection system.

================================================================================
SLIDE 7: RESEARCH GAP
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 7 of 15
- Slide Title: Identification of Critical Research Gaps
- Layout: 4 structured Cards mapping Literature Limitations to the RobustSelect Investigation, anchored by a bottom synthesis sentence.
- Gap 1: The Data-Centric Empirical Void
  * While data-centric AI literature (Whang et al., Zha et al.) emphasizes data quality conceptually, there is a lack of multi-dataset empirical benchmarks evaluating how model-selection algorithms respond to controlled corruptions.
- Gap 2: Clean-Validation Reliance in Dynamic Selection
  * Many established Dynamic Selection methods (KNORA-E, KNORA-U) assume an uncorrupted validation set (DSEL) for nearest-neighbor competence queries; corrupted inputs can compromise distance-based competence metrics.
- Gap 3: AutoML Robustness Blind Spot
  * Prominent AutoML meta-learning systems (Auto-sklearn, Auto-CASH) build meta-learning priors solely on clean datasets, focusing on pipeline search rather than resilience under data degradation.
- Gap 4: Untested Value of Robustness Priors vs. In-Situ Weighting
  * It remained uninvestigated whether offline cross-dataset robustness experience provides genuine incremental value over continuous in-situ validation weighting (M3) when both operate under data quality degradation.
- Synthesis Connection (Bottom Golden Box):
  * "Bridging these gaps requires investigating whether cross-dataset historical robustness priors provide measurable value over in-situ validation weighting when evaluating models under degraded data quality."

================================================================================
SLIDE 8: DATASET DESCRIPTION
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 8 of 15
- Slide Title: Experimental Dataset Benchmark Suite (10 OpenML Datasets)
- Layout: 2-section display — Left: 8 Knowledge Base Datasets (520 Conditions); Right: 2 Isolated Unseen Transfer Datasets (150 Conditions) + Categorical Guard Documentation.
- Knowledge Base Datasets (Used for Historical Prior Construction):
  1. Wine Quality (Red): 1,599 rows, 11 numeric features, 6 classes (class), OpenML ID: 40691, Industrial Chemistry.
  2. Mushroom: 8,124 rows, 22 categorical features, 2 classes (class), OpenML ID: 24, Biology / Nature.
  3. Churn: 5,000 rows, 20 mixed features, 2 classes (class), OpenML ID: 40701, Consumer Telecom. (Verified full OpenML instance count).
  4. Glass Identification: 214 rows, 9 numeric features, 6 classes (Type), OpenML ID: 41, Forensic Material.
  5. Sonar (Mines vs Rocks): 208 rows, 60 numeric features, 2 classes (Class), OpenML ID: 40, Signal / Sensor.
  6. Optdigits: 5,620 rows, 64 numeric features, 10 classes (class), OpenML ID: 28, Digit Recognition.
  7. Banknote Authentication: 1,372 rows, 4 numeric features, 2 classes (Class), OpenML ID: 1462, Security / Finance.
  8. Car Evaluation: 1,728 rows, 6 categorical features, 2 classes (binaryClass), OpenML ID: 991, Automotive. (Note: Original UCI dataset has 4 classes; OpenML ID 991 provides the standard binarized task).
- Unseen Transfer Datasets (Strictly Quarantined for Generalization Testing):
  9. Adult (Census Income): 48,842 rows, 14 mixed features, 2 classes (__target__), OpenML ID: 179, Social / Finance.
  10. Letter Recognition: 20,000 rows, 16 numeric features, 26 classes (class), OpenML ID: 6, Visual OCR.
- Structural Categorical-Only Guard:
  * Mushroom and Car Evaluation contain purely discrete nominal categories. Continuous Gaussian noise and Tukey outlier scaling are structurally inapplicable; attempting arithmetic perturbation on discrete strings is mathematically invalid.
  * Guard enforced: Evaluated strictly under Missingness (MCAR) and Label Noise (35 runs each, vs 75 runs for numeric datasets).

================================================================================
SLIDE 9: DATA PREPROCESSING AND EDA
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 9 of 15
- Slide Title: Data Preprocessing Pipeline & Controlled Perturbation Engine
- Layout: 2-column technical layout — Left: Automated Preprocessing Architecture; Right: The 4 Controlled Perturbation Families.
- Preprocessing & Anti-Leakage Protocol:
  * Automated Type Detection: detect_features() identifies numerical vs. categorical columns across heterogeneous tables.
  * Imputation Strategy: SimpleImputer(strategy='median') for numeric features; OneHotEncoder(handle_unknown='ignore') for categorical features.
  * Feature Scaling: StandardScaler applied strictly to scale-sensitive algorithms (SVM RBF, KNN, Logistic Regression); tree models receive raw unscaled features.
  * Leakage Firewall: Preprocessors are fit strictly on the corrupted training split (X_train); validation and test sets are transformed using the training parameters.
- The 4 Controlled Data-Quality Perturbations (Injected into X_train ONLY):
  1. Missing Values (MCAR): Fraction s in {0.05, 0.10, 0.20, 0.30} of feature cells replaced by NaN completely at random.
  2. Feature Noise (Gaussian): Additive Gaussian noise N(0, (1.0 * std_j)^2) injected into fraction s in {0.05, 0.10, 0.20, 0.30} of numeric cells.
  3. Extreme Outliers: Fraction s in {0.05, 0.10, 0.20, 0.30} of numeric values replaced by mu_j +/- 5.0 * std_j with randomized directional sign.
  4. Label Noise: Fraction s in {0.05, 0.10, 0.20} of training ground-truth labels flipped to uniform random alternative classes.

================================================================================
SLIDE 10: PROPOSED METHODOLOGY AND ARCHITECTURE
- Header: Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering
- Slide Number: Slide 10 of 15
- Slide Title: RobustSelect End-to-End System Architecture
- Layout: Full-width horizontal architecture diagram showing the 8 pipeline stages, followed by the Model Selection Matrix (M1–M5, Oracle, Prior) and Alpha Selection Protocol.
- System Architecture Diagram (Horizontal Workflow):
  [Raw OpenML Dataset] -> [Stratified Partition: 60% Train, 20% Val, 20% Test] -> [In-Situ Perturbation Engine (Train Only)] -> [Base Model Training Pool (K=6: RF, XGB, SVM, KNN, LogReg, DT)] -> [In-Situ 3-Fold Stratified CV on Train -> Competence Vector v_hat] + [Historical Knowledge Base (Meta-Features -> P_global)] -> [Hybrid Convex Blending: w = alpha* P_global + (1 - alpha*) v_hat] -> [Ensemble Probability Aggregation] -> [Quarantined Test Split Evaluation -> Macro-F1].
- Evaluated Model Selection Strategies:
  * M1 (Best Single Model): Discrete selection via in-situ 3-fold CV Macro-F1 (argmax_m v_i).
  * M2 (Equal Weight Ensemble): Uniform convex combination (w_m = 1/6 for all m).
  * M3 (CV-Weighted Ensemble): Continuous softmax weighting over in-situ 3-fold CV scores (alpha = 0.0).
  * M4 (Historical Prior Selection): Discrete selection of model with highest global historical prior P_global (inspired by Li et al., 2022).
  * M5 (RobustSelect Hybrid Adaptive): Linear convex combination: w_m = alpha* * P_global(m) + (1 - alpha*) * v_hat_m, where v_hat_m = softmax(v_m / tau).
  * Ref: Oracle Upper Bound: Test split cheating upper bound (argmax_m test Macro-F1); theoretical ceiling.
  * Ref: Prior-Only Ensemble: Pure historical prior weighting without in-situ CV (alpha = 1.0).
- Alpha Tuning & Setting Differentiation:
  * Knowledge Base Setting: Outer Leave-One-Dataset-Out (LODO) cross-validation; alpha* was tuned across {0.0, 0.25, 0.5, 0.75, 1.0} on the remaining 7 datasets (selected alpha* = 0.25 in 5 folds, alpha* = 0.0 in 1 fold, alpha* = 0.75 in 2 folds).
  * Unseen Transfer Setting: Evaluated using pre-frozen global alpha* = 0.25 and global prior P_global fit across all 8 Knowledge Base datasets.
```
