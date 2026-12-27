
# Adaptive Model Selection Under Data Quality Variations
## Complete Project Learning Document, Technical Mentor Guide & Codebase Review

**Academic Domain:** Data-Centric AI, Model Robustness, Meta-Learning, Ensemble Learning, Machine Learning  
**Internal Faculty Guide:** Prof. Nilam Honmane  
**Student Authors / Project Team:**
* Hrishikesh Adep
* Abhishek Jadhav
* Adhiraj Patil
* Abhay Gunjal

**Institution:** Department of Computer Engineering  
**Academic Term:** Final Year Capstone Project / Data Science Specialization  
**Repository Name:** RobustSelect  
**Date of Verification:** October 2026  

---

<div style="page-break-after: always;"></div>

# Table of Contents

1. **Chapter 1 — Project Introduction from Zero**
   - 1.1 The Real-World Problem: Clean Labs vs. Dirty Real-World Data
   - 1.2 Title Deconstruction: Word-by-Word Meaning
   - 1.3 Ordinary Model Selection vs. Adaptive Model Selection
   - 1.4 What is Data Quality and Why Does It Matter?
   - 1.5 Why the Same Model Performs Well on One Dataset but Poorly on Another
   - 1.6 Why the Best Model Changes as Data Quality Degrades
   - 1.7 Central Research Question and Sub-Questions (RQ1–RQ6)
   - 1.8 Proposed Research Contribution
   - 1.9 Intended Contribution vs. Proven Findings: Honest Science
   - 1.10 Real-World Industry and Research Applications
   - 1.11 Illustrative Example (Customer Churn) vs. Actual Experimental Benchmark
2. **Chapter 2 — Prerequisites and Essential Terminology**
   - 2.1 Basic Data Science Terminology
   - 2.2 Data Quality & Corruption Terminology
   - 2.3 Machine Learning Foundations
   - 2.4 Advanced Meta-Learning & Ensemble Concepts
   - 2.5 Statistics, Hypothesis Testing, and Multiple Comparison Corrections
3. **Chapter 3 — Complete Project Architecture**
   - 3.1 Repository Directory Tree
   - 3.2 Master Entry Points
   - 3.3 Backend Architecture & Module Breakdown
   - 3.4 Frontend Architecture & Component Structure
   - 3.5 Configuration Single Source of Truth (`experiment.yaml`)
   - 3.6 Storage Layer: Parquet Tables and SQLite DB
   - 3.7 Comprehensive File Responsibility Matrix
4. **Chapter 4 — Complete Execution Workflow**
   - 4.1 End-to-End System Execution Sequence
   - 4.2 Step-by-Step Execution Trace (Stages 1 through 14)
   - 4.3 Data Flow and Lifecycle Architecture
   - 4.4 Implemented Features vs. Planned / Incomplete Work
5. **Chapter 5 — Datasets and Data Preparation**
   - 5.1 Benchmark Datasets (The 8 Knowledge Base Datasets)
   - 5.2 Held-Out Unseen Datasets (Strict Isolation)
   - 5.3 Provenance and Ingestion Pipeline
   - 5.4 Preprocessing Pipeline and Leakage Prevention
   - 5.5 Stratification and Repeated Random Seeds
6. **Chapter 6 — Data-Quality Variation Experiments**
   - 6.1 The Four Controlled Perturbation Types
   - 6.2 Severity Grids and Pollution Modes
   - 6.3 Mathematical Formulations of Corruptions
   - 6.4 The Categorical-Only Zero-Numeric Safety Guard
   - 6.5 Synthetic Perturbations vs. Natural Quality Variations
7. **Chapter 7 — Machine Learning Models and Adaptive Selection**
   - 7.1 The Six Candidate Algorithms: Theory, Strengths, and Weaknesses
   - 7.2 Probability Calibration via Platt Sigmoids
   - 7.3 Model Selection Strategies: M1 through M5
   - 7.4 The Adaptive Hybrid Ensemble Formulation (Linear Shrinkage)
   - 7.5 Temperature Scaling and Weight Bounds
   - 7.6 Nested Leave-One-Dataset-Out (LODO) Optimization
8. **Chapter 8 — Evaluation Metrics and Statistical Analysis**
   - 8.1 Classification Performance Metrics: Why Macro-F1 is Primary
   - 8.2 Degradation and Robustness Metrics
   - 8.3 Non-Parametric Statistical Inference: Friedman Omnibus & Kendall's W
   - 8.4 Post-Hoc Paired Wilcoxon Tests with Holm-Bonferroni Correction
   - 8.5 Spatial Correlation: The Mantel Test with 10,000 Permutations
   - 8.6 Multiple Testing Corrections: Benjamini-Hochberg False Discovery Rate
9. **Chapter 9 — Backend, APIs, and Data Flow**
   - 9.1 FastAPI Framework Design & Asynchronous Concurrency
   - 9.2 Background Jobs and Server-Sent Events (SSE)
   - 9.3 Complete API Route Registry (All 11 Router Files)
   - 9.4 Key Backend Code Excerpts & Explanations
10. **Chapter 10 — Frontend: Every Page Explained**
    - 10.1 Global Shell, Routing, and WCAG AA Accessibility
    - 10.2 Page-by-Page Deep Dive (Pages 1 to 10)
    - 10.3 Component Architecture and State Management
11. **Chapter 11 — Understanding Actual Results**
    - 11.1 Phase 2: Clean Baseline Benchmark Findings
    - 11.2 Phase 3: Robustness Degradation Profiles
    - 11.3 Phase 4: Cross-Dataset Degradation & Meta-Feature Findings
    - 11.4 Phase 5: Bayesian Prior Knowledge Base Evaluation
    - 11.5 Phase 6: Adaptive Hybrid Ensemble Empirical Results
    - 11.6 Phase 7: Sealed Quarantine Status and Generalization
12. **Chapter 12 — Research Literature, Limitations, and Contribution**
    - 12.1 Taxonomy of the 30 Research Papers
    - 12.2 Research Gap Analysis
    - 12.3 What This Project Genuinely Contributes to Data-Centric AI
13. **Chapter 13 — Critical Code Review and Improvement Opportunities**
    - 13.1 Confirmed Codebase Issues (The `statsmodels` Dependency)
    - 13.2 Potential Risks and Experimental Limitations
    - 13.3 Recommended Fixes and Engineering Enhancements
14. **Chapter 14 — Demonstration and Viva Preparation**
    - 14.1 1-Minute Elevator Pitch
    - 14.2 5-Minute Comprehensive Faculty Presentation
    - 14.3 Step-by-Step Live UI Demonstration Script
    - 14.4 40 Comprehensive Viva Questions and Answers
    - 14.5 Master Technical Glossary (A to Z)
    - 14.6 Quick Revision Cheat Sheet
15. **Chapter 15 — Master Study Plan**
    - 15.1 5-Day Study Schedule
    - 15.2 Independent Student Mastery Checklist

---

<div style="page-break-after: always;"></div>

# Chapter 1 — Project Introduction from Zero

### 1.1 The Real-World Problem: Clean Labs vs. Dirty Real-World Data
In standard academic machine learning courses, students are given pristine, pre-packaged datasets such as Iris, Wine, or Titanic. In these artificial environments, preprocessing consists of a simple `dropna()` or `StandardScaler()`, followed by fitting a few models. Whichever model obtains the highest accuracy on a clean hold-out set is declared the "winner" and deployed.

However, once deployed into real-world production systems—such as industrial Internet-of-Things (IoT) sensor networks, hospital patient monitoring, or financial credit evaluation—data is never pristine. It deteriorates continuously:
* Physical sensor hardware suffers electrical degradation, resulting in random Gaussian noise or extreme signal spikes (outliers).
* Network drops, transmission timeouts, and user privacy opt-outs produce large blocks of missing feature values.
* Human annotators making rapid data entry decisions introduce misclassifications into the training ground truth (label noise).

Under these data quality variations, machine learning models do not degrade equally. An algorithm that achieved 96% accuracy on clean benchmark data may catastrophically collapse to 52% under 10% label noise, while a simpler, more rugged model might maintain 88% accuracy. Relying on clean-data validation benchmarks to select models for deployment in uncertain environments is fundamentally flawed. This project directly addresses this gap.

### 1.2 Title Deconstruction: Word-by-Word Meaning
The project is titled: **Adaptive Model Selection Under Data Quality Variations** (internally designated **RobustSelect**).

* **Adaptive:** Dynamic and responsive, rather than static or permanent. The decision mechanism actively adjusts its choices or model combination weights based on the observed data characteristics and corruption state.
* **Model Selection:** The scientific process of choosing the most suitable machine learning algorithm (or calculating the optimal weight distribution across an ensemble of algorithms) for a given prediction problem.
* **Under:** Operating in the presence of, or subjected to.
* **Data Quality Variations:** Controlled, quantifiable deteriorations and shifts in the input data distribution, including missing values, feature measurement noise, extreme outliers, and flipped ground-truth labels across varying degrees of severity.

### 1.3 Ordinary Model Selection vs. Adaptive Model Selection
* **Ordinary (Static) Model Selection:** A data scientist tests five candidate classifiers on a fixed historical training set using clean cross-validation. Algorithm A scores 89%, while Algorithm B scores 86%. Algorithm A is deployed. The system assumes Algorithm A will remain superior indefinitely. If incoming test data develops sensor noise, Algorithm A may drop to 61%, while Algorithm B would have achieved 81%.
* **Adaptive Model Selection:** The system recognizes that algorithm superiority is conditional. By characterizing the dataset and assessing its data quality, the system dynamically recommends the most resilient algorithm or constructs an adaptive hybrid ensemble that shifts weight toward models historically known to withstand those specific data flaws.

### 1.4 What is Data Quality and Why Does It Matter?
Data quality refers to the degree to which a dataset accurately, completely, consistently, and reliably represents the ground-truth phenomenon it measures. In machine learning, data quality is paramount because algorithms have no external common sense; they are purely pattern-extraction engines governed by loss functions. If corrupted features or incorrect targets are supplied, the mathematical optimization process aligns the model to noise rather than signal.

### 1.5 Why the Same Model Performs Well on One Dataset but Poorly on Another
Every machine learning algorithm possesses an intrinsic **inductive bias**—the set of mathematical assumptions it makes to generalize from training instances to unseen queries:
* **Logistic Regression:** Assumes classes are linearly separable in feature space.
* **K-Nearest Neighbors (KNN):** Assumes local spatial proximity reflects class membership under a Euclidean distance metric.
* **Decision Trees & Random Forests:** Assume complex decisions can be approximated by orthogonal recursive binary splits, completely invariant to monotonic feature scaling.
* **Support Vector Machines (SVM RBF):** Assume classes can be separated by a maximal margin hyperplane in an infinite-dimensional reproducing kernel Hilbert space.
* **XGBoost:** Minimizes an exact second-order Taylor approximation of the loss function across regularized gradient-boosted decision trees.

Because different datasets have drastically different dimensionality, feature correlation structures, class balances, and intrinsic geometry, an algorithm whose inductive bias matches Dataset X will fail on Dataset Y.

### 1.6 Why the Best Model Changes as Data Quality Degrades
When data is clean, complex high-capacity models (such as SVMs or gradient-boosted trees) can fit intricate class boundaries. However, different mathematical architectures have distinct failure modes under data corruptions:
* **Distance-based algorithms (KNN):** Extreme outliers distort Euclidean distance calculations. A single feature corrupted by $5\sigma$ will dominate the distance metric, making nearest-neighbor queries meaningless.
* **Linear algorithms (Logistic Regression):** Highly sensitive to extreme feature outliers, which exert massive leverage on the coefficient estimation, but moderately resilient to random missingness once imputed.
* **Tree ensembles (Random Forest, XGBoost):** Completely impervious to monotonic feature scaling and extreme outliers because split points depend only on rank order. Random Forest averages predictions across 100 decorrelated trees, canceling out zero-mean Gaussian feature noise.
* **Single Decision Trees:** Highly vulnerable to label noise because individual leaves can easily be corrupted by a single mislabeled instance, leading to severe overfitting.

Consequently, as corruption severity increases, the ranking of models often undergoes rank inversion: the clean-data winner degrades faster than a more robust competitor.

### 1.7 Central Research Question and Sub-Questions
The overarching research inquiry established in `PROJECT_BRIEF.md` is:

> *"Can knowledge of how machine learning algorithms behave under controlled data-quality variations be used to improve model selection and adaptive ensemble prediction on previously unseen datasets?"*

This inquiry is decomposed into six pre-registered research questions:
* **RQ1 (Differential Degradation):** Do different algorithms show significantly different degradation rates under identical perturbation types and intensities?
* **RQ2 (Dataset Interaction):** Does a perturbation's degradation impact vary systematically with dataset structural and statistical characteristics?
* **RQ3 (Meta-Feature Predictiveness):** Can statistical dataset meta-features predict which algorithms will remain relatively robust?
* **RQ4 (Knowledge Transfer):** Can historical robustness observations from a knowledge base provide useful prior information for an unseen dataset?
* **RQ5 (Adaptive Ensemble Performance):** Does combining historical robustness priors with real-time validation results beat individual models and static ensembles?
* **RQ6 (Generalization):** How well does the adaptive selection strategy generalize to completely unseen datasets and unobserved corruption severities?

### 1.8 Proposed Research Contribution
The project proposes four primary scientific contributions:
1. **A Controlled Tabular Robustness Benchmark:** A standardized, fully reproducible experimental evaluation of 6 classifier families across 8 diverse datasets under 4 corruption types across 4 severity tiers and 5 random seeds (3,120 active perturbation runs).
2. **A Meta-Learning Robustness Knowledge Base:** A structured repository of empirical "stress profiles" capturing algorithm degradation, relative drop, AUC of degradation curves, and rank stability.
3. **An Adaptive Hybrid Ensemble Architecture (Phase 6):** A mathematical shrinkage formulation that balances real-time cross-validation performance against historical Bayesian robustness priors using an adjustable shrinkage factor $lpha$.
4. **An Open-Science Research Platform:** A unified web platform (FastAPI + React) that provides full transparency, enabling practitioners to inspect raw runs, run on-the-fly CSV recommendations, and review verification checklists.

### 1.9 Intended Contribution vs. Proven Findings: Honest Science
In academic research, there is a vital distinction between what an architecture was *hypothesized* to achieve and what the *empirical evidence actually proved*:
* **Hypothesized:** Historical robustness profiles would transfer across datasets, allowing meta-features to predict robust models, and the adaptive hybrid ensemble ($M5$) would statistically outperform standard validation-weighted ensembles ($M3$).
* **Empirical Reality:** The project's rigorous statistical tests revealed that dataset meta-features showed **no correlation** with model degradation (Mantel test $r = -0.2117, p = 0.4239$), and the adaptive ensemble showed **no statistically significant improvement** over a validation-only weighted ensemble (Wilcoxon $p_{	ext{Holm}} = 0.3281$).
* **The True Contribution:** Rather than fabricating success, this project provides a rigorously verified, methodologically airtight negative result that prevents practitioners from relying on flawed meta-feature heuristics, establishing that local validation cross-validation remains the primary discriminative signal.

### 1.10 Real-World Industry and Research Applications
* **IoT and Industrial Sensor Monitoring:** Automated machinery operating under hostile conditions where sensors degrade over time.
* **Healthcare & Clinical Diagnostics:** Electronic Health Record (EHR) systems where different hospitals exhibit varying rates of missing lab tests and reporting noise.
* **Automated Machine Learning (AutoML):** Enhancing systems like Auto-sklearn to consider data quality diagnostics during model pipeline assembly.

### 1.11 Illustrative Example vs. Actual Experimental Benchmark

#### Illustrative Example (Customer Churn Prediction)
> Imagine a dataset with features: `Monthly Charges`, `Tenure Months`, `Age`, and `Support Tickets`, predicting whether a subscriber cancels.
> * **Clean Data:** XGBoost gets 91% F1, Logistic Regression gets 84%, KNN gets 83%.
> * **Sensor / Logging Glitch (Outliers):** A billing software error records some `Monthly Charges` as \$99,999. KNN's Euclidean distances collapse; accuracy plummets to 45%. Logistic Regression shifts its weights; accuracy drops to 62%. XGBoost splits on `Monthly Charges > 120` and treats \$99,999 exactly like \$121; accuracy stays at 89%.
> * **Adaptive Goal:** Detect extreme outliers in the feature distribution, downgrade KNN and Logistic Regression, and upweight XGBoost in the ensemble.

#### Actual Benchmark Implemented in the Codebase
Rather than a toy example, the actual repository executes a rigorous grid across **8 OpenML reference datasets**:
* 6 Numerical: `wine-quality`, `churn`, `glass`, `sonar`, `optdigits`, `banknote`.
* 2 Categorical/Mixed: `mushroom`, `car-evaluation`.
* 2 Strictly Held-Out Unseen Datasets: `adult`, `letter`.

It evaluates 6 distinct scikit-learn and XGBoost algorithms across 4 mathematically defined corruptions under a strict 60/20/20 train/validation/test stratified split protocol.

---

<div style="page-break-after: always;"></div>

# Chapter 2 — Prerequisites and Essential Terminology

To thoroughly understand the code and defend it in an oral examination, you must master the fundamental terminology used throughout the codebase. Every term below includes its definition, an everyday example, its project-specific role, and its exact code location.

---

### 2.1 Basic Data Science Terminology

#### 1. Dataset, Record, Feature, and Target
* **Simple Definition:** A **dataset** is a collection of structured information. A **record** (or row/instance) is an individual observation. A **feature** (or attribute/column $X$) is a measurable property of an observation. The **target** (or label $y$) is the output variable the algorithm attempts to predict.
* **Everyday Example:** In a patient medical table, each row is one patient (**record**). Columns like Blood Pressure and Heart Rate are **features**. Whether the patient has diabetes (Yes/No) is the **target**.
* **Project Role:** The repository evaluates classification datasets where features are processed to predict a discrete class label.
* **Code Reference:** `backend/app/services/dataset_loader.py` in `load_dataset()`.

#### 2. Numerical vs. Categorical Data
* **Simple Definition:** **Numerical data** consists of continuous or discrete numbers where mathematical operations (subtraction, mean) are meaningful. **Categorical data** consists of qualitative labels or discrete categories.
* **Everyday Example:** Temperature in Celsius is numerical; car color (Red, Blue, Silver) is categorical.
* **Project Role:** Crucial for perturbation guards. Corruptions like Gaussian feature noise and numerical outliers are mathematically impossible on categorical text. The codebase enforces a zero-numeric guard for `mushroom` and `car-evaluation`.
* **Code Reference:** `backend/app/models/preprocessing.py` and `backend/app/services/characterization.py`.

#### 3. Classification vs. Regression
* **Simple Definition:** **Classification** predicts a discrete category or class label. **Regression** predicts a continuous numerical quantity.
* **Everyday Example:** Predicting whether an email is Spam or Not Spam is classification; predicting the sale price of a house is regression.
* **Project Role:** All 8 benchmark datasets and both unseen datasets in this project are multiclass or binary **classification** tasks.
* **Code Reference:** `config/experiment.yaml` (`metrics` section specifies Macro-F1).

#### 4. Train, Validation, and Test Splits
* **Simple Definition:** Dividing a dataset into non-overlapping partitions:
  * **Train Split (60%):** Used strictly to fit model parameters and learn patterns.
  * **Validation Split (20%):** Used to tune hyperparameters, measure degradation, and calibrate ensemble weights.
  * **Test Split (20%):** Sealed in quarantine, used solely for final unbiased evaluation.
* **Everyday Example:** Train = textbook exercises; Validation = practice mock exam; Test = the final proctored university board exam.
* **Project Role:** The protocol strictly enforces that test splits are never loaded during training, preprocessing fitting, or alpha selection.
* **Code Reference:** `backend/app/services/splits.py` (`get_dataset_split()`).

#### 5. Data Leakage
* **Simple Definition:** When information from outside the training partition (such as validation or test distributions) inadvertently contaminates the model training process, artificially inflating performance estimates.
* **Everyday Example:** Computing the mean of the entire dataset (including the test set) to impute missing values before splitting. The model "knows" information about test values before testing.
* **Project Role:** Zero-tolerance rule. All scalers and imputers are strictly fitted on `train_df` only and transformed on `val_df` and `test_df`.
* **Code Reference:** `backend/app/models/preprocessing.py` (`fit_transform()` on train, `transform()` on val/test).

#### 6. Generalization
* **Simple Definition:** A model's ability to accurately predict outcomes on completely new, previously unseen data instances that were not present during training.
* **Everyday Example:** A student who truly understands calculus concepts can solve novel exam problems, whereas a student who merely memorized textbook questions fails.
* **Project Role:** Investigated in Phase 7 using the held-out `adult` and `letter` datasets.
* **Code Reference:** `backend/app/services/phase7_eval.py`.

---

### 2.2 Data Quality & Corruption Terminology

#### 7. Missing Completely At Random (MCAR)
* **Simple Definition:** Missingness where the probability of a data cell being missing is purely random and completely independent of any observable or unobservable variable.
* **Everyday Example:** A lab technician accidentally drops and breaks a random test tube, losing that measurement.
* **Project Role:** One of the four core perturbation operators. Synthetic missingness is injected into the training set at rates of 5%, 10%, 20%, and 30%.
* **Code Reference:** `backend/app/perturb/engine.py` (`apply_missing_mcar()`).

#### 8. Additive Gaussian Feature Noise
* **Simple Definition:** Injecting random values sampled from a normal distribution $\mathcal{N}(0, \sigma^2)$ into continuous numerical features to simulate sensor jitter or measurement error.
* **Everyday Example:** Static interference on a radio transmission adding background hiss to a voice recording.
* **Project Role:** Injected with severity $s \in [0.05, 0.30]$ where standard deviation is scaled to each feature: $\sigma_j = 1.0 	imes 	ext{std}(X_j)$.
* **Code Reference:** `backend/app/perturb/engine.py` (`apply_feature_noise()`).

#### 9. Extreme Outlier Injection
* **Simple Definition:** Replacing valid numerical feature entries with extreme values positioned far into the statistical tails ($\pm 5.0$ standard deviations from the feature mean).
* **Everyday Example:** A human typist enters an employee's weekly work hours as 400 instead of 40.
* **Project Role:** Evaluates algorithm sensitivity to high-leverage points. Distance and margin algorithms (KNN, SVM) suffer catastrophic collapse; tree algorithms remain unaffected.
* **Code Reference:** `backend/app/perturb/engine.py` (`apply_outliers()`).

#### 10. Label Noise (Class Flipping)
* **Simple Definition:** Corrupting the ground-truth target vector by systematically swapping true class labels with randomly chosen incorrect classes in the training data.
* **Everyday Example:** A tired doctor incorrectly categorizes a benign tumor as malignant on 10% of patient records.
* **Project Role:** Severely degrades single Decision Trees ($F1$ drop of 0.0804) while Random Forests demonstrate high resilience ($F1$ drop of 0.0320).
* **Code Reference:** `backend/app/perturb/engine.py` (`apply_label_noise()`).

#### 11. Clean Baseline (Severity 0.0)
* **Simple Definition:** The benchmark performance achieved by algorithms on completely uncorrupted, pristine training data.
* **Everyday Example:** Testing a sports car's top speed on a dry, smooth racetrack before testing it in mud.
* **Project Role:** Established in Phase 2 across 240 experimental runs (8 datasets $	imes$ 6 models $	imes$ 5 seeds) to serve as the ground reference for all degradation calculations.
* **Code Reference:** `backend/app/services/phase2_benchmark.py`.

---

### 2.3 Machine Learning Foundations

#### 12. Inductive Bias
* **Simple Definition:** The fundamental mathematical assumptions and constraints built into an algorithm's design that allow it to generalize beyond training observations.
* **Everyday Example:** Assuming a trend is a straight line versus assuming a trend is an arbitrary wavy curve.
* **Project Role:** Explains why tree models resist outliers while kernel SVMs and KNN do not.
* **Code Reference:** `config/experiment.yaml` (`algorithms` rationale descriptions).

#### 13. Hyperparameters vs. Model Parameters
* **Simple Definition:** **Model parameters** are internal weights learned directly from data during training (e.g., weights $w$ and bias $b$ in Logistic Regression). **Hyperparameters** are structural configuration settings chosen before training begins (e.g., number of trees `n_estimators`, depth `max_depth`).
* **Everyday Example:** The recipe settings (oven temperature, baking time) are hyperparameters; how browned and crisp the bread turns out are parameters.
* **Project Role:** To ensure reproducibility and fair benchmark comparisons, all model hyperparameters are fixed in `config/experiment.yaml`.
* **Code Reference:** `config/experiment.yaml` lines 1–64.

#### 14. Overfitting and Underfitting
* **Simple Definition:** **Underfitting** occurs when a model is too simplistic to capture the underlying pattern (high bias). **Overfitting** occurs when a model memorizes random noise and idiosyncrasies in the training data (high variance), failing on new data.
* **Everyday Example:** Underfitting: memorizing only that all animals have legs. Overfitting: memorizing the exact birthmarks of every dog in your neighborhood and refusing to classify any other dog as a dog.
* **Project Role:** Label noise induces severe overfitting in flexible, unregularized Decision Trees, while regularized XGBoost and averaged Random Forests resist it.
* **Code Reference:** `backend/app/services/phase3_robustness.py`.

---

### 2.4 Advanced Meta-Learning & Ensemble Concepts

#### 15. Meta-Learning ("Learning to Learn")
* **Simple Definition:** A subfield of machine learning where algorithms leverage empirical experience gained across multiple prior learning tasks to improve performance or accelerate learning on a new task.
* **Everyday Example:** An athlete who has mastered tennis, squash, and badminton learns pickleball in 10 minutes because they understand racket mechanics.
* **Project Role:** Phase 4 and Phase 5 construct a meta-learning knowledge base storing algorithm degradation profiles across 8 datasets to predict priors for unseen datasets.
* **Code Reference:** `backend/app/knowledge/builder.py` and `recommender.py`.

#### 16. Dataset Meta-Features
* **Simple Definition:** Measurable structural, statistical, and information-theoretic properties extracted from a dataset to characterize its intrinsic difficulty and geometry.
* **Everyday Example:** Describing a book by its page count, vocabulary richness, average sentence length, and reading grade level.
* **Project Role:** Computes 9 meta-features: number of samples, feature count, percentage numerical, class imbalance ratio, missingness percentage, mean absolute skewness, mean kurtosis, pairwise feature correlation, and landmark difficulty proxy.
* **Code Reference:** `backend/app/services/characterization.py` (`compute_dataset_metafeatures()`).

#### 17. Ensemble Learning and Soft Voting
* **Simple Definition:** **Ensemble learning** combines the predictions of multiple diverse models to produce a single superior prediction. **Soft voting** averages the predicted posterior class probability distributions output by each base model.
* **Everyday Example:** Asking a panel of six specialist physicians for their percentage diagnosis confidence, then calculating a weighted average of their opinions.
* **Project Role:** Phase 6 evaluates five ensemble configurations (M1 through M5) using probability soft voting across all 6 classifiers.
* **Code Reference:** `backend/app/services/phase6_ensemble.py` (`predict_proba()`).

#### 18. Leave-One-Dataset-Out (LODO) Cross-Validation
* **Simple Definition:** An evaluation protocol where an entire dataset is held out as the test subject, while the meta-learning system is trained exclusively on the remaining $N-1$ datasets. This process is repeated $N$ times.
* **Everyday Example:** Testing a medical diagnosis AI on patients from Hospital 8 after training it exclusively on data from Hospitals 1 through 7.
* **Project Role:** Evaluates prior recommendation ($P_{	ext{global}}, P_{	ext{sim}}, P_{	ext{blend}}$) and optimizes ensemble shrinkage $lpha^*$ without data leakage.
* **Code Reference:** `backend/app/knowledge/recommender.py` (`run_lodo_evaluation()`).

---

### 2.5 Statistics, Hypothesis Testing, and Corrections

#### 19. The Friedman Omnibus Test and Kendall's W
* **Simple Definition:** A non-parametric statistical test used to determine whether statistically significant differences exist across multiple paired algorithms evaluated on multiple datasets. **Kendall's W** measures the degree of ranking concordance across datasets (from 0 = complete disagreement to 1 = perfect agreement).
* **Everyday Example:** Six food critics rank 8 different restaurants. The Friedman test checks if certain restaurants are consistently ranked higher than others.
* **Project Role:** Validates whether model performance rankings differ significantly under clean baseline and perturbed conditions.
* **Code Reference:** `backend/app/services/phase2_benchmark.py` and `phase4_analysis.py`.

#### 20. The Wilcoxon Signed-Rank Test
* **Simple Definition:** A non-parametric paired difference test that assesses whether two related algorithms have significantly different median performances across matched datasets.
* **Everyday Example:** Measuring the blood pressure of 8 patients before and after taking a medication to determine if the drug had a real effect.
* **Project Role:** Tests whether Method 5 (Adaptive Ensemble) statistically outperforms Method 3 (CV-Weighted Ensemble) across the 8 datasets.
* **Code Reference:** `backend/app/services/phase6_ensemble.py`.

#### 21. Holm-Bonferroni Multiple Comparison Correction
* **Simple Definition:** A step-down statistical correction applied to family-wise $p$-values when conducting multiple simultaneous hypothesis tests to prevent false discoveries.
* **Everyday Example:** If you roll a 20-sided die once, rolling a 20 is rare ($p=0.05$). If you roll it 20 times, rolling a 20 is almost guaranteed. Multiple comparison correction adjusts the significance threshold to account for repeated attempts.
* **Project Role:** Corrects paired post-hoc Wilcoxon tests comparing Method 5 against M1, M2, M3, and M4.
* **Code Reference:** `backend/app/services/phase6_ensemble.py` (`multipletests(method='holm')`).

#### 22. Benjamini-Hochberg False Discovery Rate (BH-FDR)
* **Simple Definition:** An algorithm that controls the expected proportion of false positive discoveries among all rejected null hypotheses when conducting hundreds of exploratory tests.
* **Everyday Example:** A medical scanner checking 204 different blood biomarkers for disease associations. FDR correction ensures that among all flagged markers, no more than 5% are random noise.
* **Project Role:** Applied in Phase 4 across all 204 univariate meta-feature correlation tests. Exactly 1 of 204 tests survived FDR correction at $q < 0.05$.
* **Code Reference:** `backend/app/services/phase4_analysis.py` line 28 (via `statsmodels.stats.multitest.multipletests`).

#### 23. The Mantel Matrix Permutation Test
* **Simple Definition:** A permutation-based statistical test that evaluates the correlation between two symmetric distance matrices (e.g., dataset meta-feature distance vs. algorithm degradation distance).
* **Everyday Example:** Testing whether geographic distance between cities correlates with linguistic dialect distance.
* **Project Role:** Evaluates whether datasets with similar summary statistics exhibit similar algorithm degradation patterns under perturbations (result: $r = -0.2117, p = 0.4239$, indicating no relationship).
* **Code Reference:** `backend/app/services/phase4_analysis.py` (`run_mantel_test()`).

---


<div style="page-break-after: always;"></div>

# Chapter 3 — Complete Project Architecture

This chapter provides a verified, structural breakdown of the repository. Every directory, entry point, and source file described below was inspected directly on the local disk.

---

### 3.1 Repository Directory Tree

```
c:/Users/hrish/Desktop/3rd year/1st sem/DS/cp/DS_CP/DS_CP/
│
├── main.py                             # Root Unified CLI, Reporting, and Server Entry Point
├── Makefile                            # Developer convenience shortcuts (make dev, make test)
├── package.json                        # Monorepo task runner configuration
├── requirements.txt                     # Backend Python dependencies
├── PROJECT_BRIEF.md                    # Formal specification, research rules, and guidelines
├── README.md                           # Public architecture overview and benchmark summary
│
├── config/                             # Single Source of Truth Configuration
│   ├── experiment.yaml                 # Complete frozen experiment specification (v1.2.0)
│   ├── phase7_plan.hash                # Cryptographic SHA-256 seal of Phase 7 evaluation plan
│   ├── phase7_plan_amendment_1.hash    # Cryptographic hash of Amendment 1
│   └── phase7_plan_amendment_2.hash    # Cryptographic hash of Amendment 2
│
├── backend/                            # FastAPI Python Backend Application
│   ├── app/
│   │   ├── main.py                     # FastAPI application factory and route mounting
│   │   ├── api/v1/
│   │   │   ├── router.py               # Aggregated API v1 route distributor
│   │   │   └── endpoints/              # 11 Modular REST API controllers
│   │   │       ├── datasets.py         # OpenML dataset ingestion & preview
│   │   │       ├── phase1.py           # Experiment configuration review & lock
│   │   │       ├── phase2.py           # Clean baseline benchmarks
│   │   │       ├── phase3.py           # Controlled perturbation experiments
│   │   │       ├── phase4.py           # Cross-dataset degradation & meta-features
│   │   │       ├── phase5.py           # Knowledge base lookup & prior recommendations
│   │   │       ├── phase6.py           # Adaptive hybrid ensemble studio
│   │   │       ├── phase7.py           # Held-out quarantine & generalization
│   │   │       ├── jobs.py             # Background task runner & SSE streaming
│   │   │       ├── research.py         # Research briefs & audit trails
│   │   │       ├── user_datasets.py    # Custom CSV upload & on-the-fly profiling
│   │   │       └── literature.py       # 30-paper taxonomy & citation metadata
│   │   ├── core/
│   │   │   ├── config.py               # Pydantic v2 application settings
│   │   │   ├── database.py             # SQLModel SQLite database engine
│   │   │   └── logging_config.py       # Centralized structured logging
│   │   ├── jobs/
│   │   │   └── runner.py               # Resumable async job worker with SSE progress
│   │   ├── knowledge/                  # Meta-learning and Bayesian Prior engine
│   │   │   ├── builder.py              # Knowledge base Parquet aggregator
│   │   │   ├── recommender.py          # Prior engine ($P_{global}, P_{sim}, P_{blend}$)
│   │   │   ├── unseen_prep.py          # Safe meta-feature profiling for unseen data
│   │   │   └── on_the_fly.py           # Real-time CSV profiler
│   │   ├── models/                     # Data contracts and pipeline transformations
│   │   │   ├── phase1.py               # Pydantic & SQLModel data schemas
│   │   │   └── preprocessing.py        # Strict leakage-free pipeline transformers
│   │   ├── perturb/                    # Controlled Data Degradation Engine
│   │   │   └── engine.py               # Synthetic perturbation operators (MCAR, Noise, Outliers, Labels)
│   │   └── services/                   # Core scientific calculation services
│   │       ├── dataset_loader.py       # OpenML downloader & cache manager
│   │       ├── splits.py               # Stratified 60/20/20 partitioner
│   │       ├── characterization.py     # 9 statistical meta-features & difficulty proxy
│   │       ├── experiment_config.py    # Yaml configuration loader & validator
│   │       ├── phase2_benchmark.py     # Clean baseline evaluation orchestrator
│   │       ├── phase3_robustness.py    # Perturbation grid runner (3,120 runs)
│   │       ├── phase4_analysis.py      # Statistical tests (Mantel, FDR, Friedman)
│   │       ├── phase6_ensemble.py      # Adaptive hybrid ensemble calculator
│   │       ├── phase7_eval.py          # Phase 7 quarantine and evaluation
│   │       └── selection.py            # Dynamic algorithm selection rules
│   └── tests/                          # 116 automated pytest unit & integration tests
│
├── frontend/                           # React 18 + Vite + TypeScript Web Application
│   ├── src/
│   │   ├── App.tsx                     # Top-level React routing and layout shell
│   │   ├── main.tsx                    # React DOM mount
│   │   ├── index.css                   # Tailwind CSS root & research lab design tokens
│   │   ├── pages/                      # 10 Full-Featured Interactive Research Pages
│   │   │   ├── HomePage.tsx            # Pipeline overview & executive findings
│   │   │   ├── DatasetsPage.tsx        # Dataset Explorer & Phase 1 pre-registration
│   │   │   ├── BenchmarkPage.tsx       # Phase 2 clean baseline rankings
│   │   │   ├── RobustnessPage.tsx      # Phase 3 degradation curves & heatmaps
│   │   │   ├── InsightsPage.tsx        # Phase 4 meta-feature correlations & Mantel test
│   │   │   ├── RecommenderPage.tsx     # Phase 5 on-the-fly CSV recommender
│   │   │   ├── EnsemblePage.tsx        # Phase 6 interactive adaptive ensemble studio
│   │   │   ├── EvidencePage.tsx        # Phase 7 integrity checklist & audit log
│   │   │   ├── MethodologyPage.tsx     # Mathematical formulations & research protocol
│   │   │   └── AboutPage.tsx           # Academic credits, team, & disclosures
│   │   ├── components/                 # Reusable UI widgets, layout bars, charts
│   │   ├── lib/                        # Typed API clients & mathematical utilities
│   │   ├── store/                      # Zustand global state management
│   │   └── types/                      # TypeScript interface contracts
│   ├── dist/                           # Compiled production build assets
│   ├── package.json                    # Frontend node dependencies
│   └── vite.config.ts                  # Vite bundler configuration
│
├── data/                               # Dataset Storage Directory
│   ├── raw/                            # Cached OpenML raw Parquet files
│   ├── processed/                      # Standardized, partitioned splits
│   └── cache/                          # Intermediate meta-feature caches
│
├── results/                            # Generated Experimental Artifacts
│   ├── phase2/                         # Clean baseline Parquet tables & JSON summaries
│   ├── phase3/                         # 3,120 perturbation run records (Parquet)
│   ├── phase4/                         # Correlation matrices & degradation tables
│   ├── phase5/                         # Pre-computed knowledge base Parquet (624 rows)
│   ├── phase6/                         # 660-row evaluation grid & calibration NPZ files
│   ├── phase7/                         # Sealed quarantine partitions
│   └── report_all.md                   # Consolidated markdown report across all phases
│
└── scripts/                            # PowerShell & Python Automation Scripts
    ├── dev.ps1                         # Launches unified development web server
    ├── test.ps1                        # Executes the 116 pytest test suite
    ├── check.ps1                       # Runs the 25-point automated integrity verification
    └── build.ps1                       # Compiles TypeScript and builds React bundle
```

---

### 3.2 Master Entry Points

The repository provides two primary entry points depending on whether execution is CLI-driven or browser-driven:

#### 1. Root Master CLI: `main.py`
Located at the workspace root, `main.py` is the operational nerve center. It supports multiple flags:
* `python main.py`: Generates the complete consolidated benchmark report across Phases 1 through 6, executes the automated 25-point integrity checklist, and saves `results/report_all.md`.
* `python main.py --check`: Runs only the 25-point verification checklist and exits with code 0 on PASS, or code 1 on FAIL.
* `python main.py --serve`: Starts the FastAPI backend application on port 8000 while simultaneously mounting and serving the pre-built React frontend single-page application (SPA) from `frontend/dist`.
* `python main.py --recommend <csv_path> --target <target_column>`: Runs an on-the-fly dataset characterization and outputs Bayesian prior model recommendations directly to the console.

#### 2. Backend Application Factory: `backend/app/main.py`
Initializes the FastAPI instance, configures CORS middleware, registers global exception handlers, establishes SQLite database tables via SQLModel, and registers the 11 modular API routers under the `/api/v1` prefix.

---

### 3.3 Backend Architecture & Module Breakdown

The backend is structured into clear architectural layers following clean separation of concerns:
* **`app.core`:** Houses centralized configuration (`config.py`), which loads environment variables and sets defaults; `database.py`, which provides SQLAlchemy/SQLModel session factories; and `logging_config.py`, which standardizes logging format across all services.
* **`app.models`:** Defines data contracts. `phase1.py` contains SQLModel and Pydantic schemas representing experiment states, datasets, and job logs. `preprocessing.py` implements the `StrictPipeline` class, which prevents data leakage by ensuring all transformers are fitted strictly on training data.
* **`app.perturb`:** The synthetic data degradation engine (`engine.py`). Implements deterministic, reproducible data corruption algorithms for missing values, Gaussian feature noise, extreme outliers, and label flips.
* **`app.services`:** Contains the core business and scientific logic:
  * `dataset_loader.py`: Downloads and validates OpenML reference datasets.
  * `splits.py`: Produces deterministic, stratified 60% Train / 20% Validation / 20% Test partitions.
  * `characterization.py`: Computes 9 dataset meta-features and a nearest-neighbor difficulty proxy.
  * `phase2_benchmark.py`: Fits and evaluates candidate models on clean baseline data.
  * `phase3_robustness.py`: Manages the massive 3,120-run perturbation experiment grid.
  * `phase4_analysis.py`: Runs cross-dataset Friedman omnibus tests, Mantel tests, and FDR corrections.
  * `phase6_ensemble.py`: Implements Platt probability calibration, soft voting, and linear shrinkage ensemble weighting.
* **`app.knowledge`:** Houses the meta-learning knowledge base builder, the Leave-One-Dataset-Out (LODO) prior evaluation engine, and safe unseen dataset preparation utilities.
* **`app.jobs`:** Implements `runner.py`, an asynchronous background job worker that tracks progress, streams status updates via Server-Sent Events (SSE), and allows long-running experiments to be monitored in real time without browser timeouts.

---

### 3.4 Frontend Architecture & Component Structure

The frontend is a modern, responsive Single Page Application (SPA) built using React 18, Vite, and TypeScript.
* **Routing (`App.tsx`):** Utilizes `react-router-dom` with route-level code splitting via `React.lazy()` and `Suspense`. Provides 10 top-level page routes corresponding to the research phases and system utilities.
* **Styling & Design System:** Implemented with Tailwind CSS and CSS variables. Features a calm, information-dense research laboratory theme with WCAG 2.1 AA accessibility compliance, dedicated colorblind-safe model color palettes, and full keyboard navigation.
* **State Management (`src/store/index.ts`):** Utilizes **Zustand** for lightweight, predictable global state management, tracking user theme preferences, sidebar navigation state, active background jobs, and pre-computed demo mode toggles.
* **Data Visualization:** Built using **Recharts** for interactive line charts, radar plots, and bar graphs, supplemented by customized heatmaps with accessible "View as Table" toggle modes.

---

### 3.5 Configuration Single Source of Truth (`config/experiment.yaml`)

In accordance with scientific open-science protocols, the entire experiment is strictly pre-registered and governed by `config/experiment.yaml` (v1.2.0, version hash `acddc2117502`).
* **Why it exists:** Prevents "p-hacking" or post-hoc adjustments. Once locked, hyperparameters, random seeds, split ratios, and metric definitions cannot be manipulated to fabricate positive outcomes.
* **Cryptographic Locks:** The directory contains SHA-256 cryptographic hashes (`phase7_plan.hash`, `phase7_plan_amendment_1.hash`, `phase7_plan_amendment_2.hash`) ensuring that evaluation plans remain immutable.

---

### 3.6 Storage Layer: Parquet Tables and SQLite DB

The project utilizes a hybrid storage architecture tailored for Data Science workloads:
1. **SQLite Database (`backend/app/core/database.py`):** Managed via **SQLModel** (which combines SQLAlchemy and Pydantic). Stores relational application metadata, experiment lock status, custom user uploads, and job execution logs.
2. **Apache Parquet Files (`pyarrow` / `pandas`):** Used to store all large-scale numerical experiment results (e.g., `results/phase3/robustness_runs.parquet` and `results/phase5/knowledge_base.parquet`). Parquet provides high compression, fast columnar filtering, and exact numeric precision preservation without rounding errors.
3. **JSON Files:** Used for cached summary statistics, split index mappings, and fast frontend dashboard consumption.

---

### 3.7 Comprehensive File Responsibility Matrix

| File Path | Core Responsibility | Key Inputs | Primary Outputs | Callers / Dependents | Project Essentiality |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `main.py` | Root CLI, integrity verification & server runner | CLI arguments (`--serve`, `--check`) | Console logs, exit codes, running web server | End user / PowerShell scripts | **Crucial** |
| `config/experiment.yaml` | Pre-registered experiment protocol & hyperparameters | Fixed research configuration | Structured configuration object | All backend services & tests | **Crucial** |
| `backend/app/main.py` | FastAPI application initialization & route mounting | FastAPI framework & middleware | Running HTTP REST API | `main.py`, Uvicorn | **Crucial** |
| `backend/app/core/config.py` | Environment variable validation & application settings | Environment variables / defaults | Pydantic `Settings` instance | All backend modules | **Crucial** |
| `backend/app/core/database.py` | SQLite connection & SQLModel session factory | `sqlite:///./app.db` path | Database sessions | API endpoints, Job runner | **Essential** |
| `backend/app/models/preprocessing.py`| Leakage-free preprocessing pipeline | Raw train/val/test DataFrames | Transformed, scaled feature arrays | Phase 2, Phase 3, Phase 6 | **Crucial** |
| `backend/app/perturb/engine.py` | Synthetic corruption generator (MCAR, Noise, Outliers, Labels) | Feature matrix $X$, labels $y$, severity $s$, seed | Corrupted $X_{	ext{pert}}, y_{	ext{pert}}$, audit log | Phase 3 runner, Unit tests | **Crucial** |
| `backend/app/services/dataset_loader.py` | OpenML dataset ingestion & raw Parquet caching | Dataset name, cache directory | Clean pandas DataFrame, metadata | Phase 1, Phase 2, Phase 3 | **Crucial** |
| `backend/app/services/splits.py` | Stratified 60/20/20 train/val/test splitting | Clean DataFrame, seed, split ratios | Dict of train/val/test row indices | All experimental phases | **Crucial** |
| `backend/app/services/characterization.py`| Computes 9 meta-features & difficulty proxy | Feature matrix $X$, labels $y$ | Meta-feature dictionary | Phase 4 analysis, Prior engine | **Crucial** |
| `backend/app/services/phase2_benchmark.py`| Executes clean baseline benchmarks across 6 models | Raw datasets, split indices, seeds | `baseline.parquet`, Friedman $Q$ | Phase 2 API, `main.py` | **Crucial** |
| `backend/app/services/phase3_robustness.py`| Runs 3,120 controlled perturbation experiments | Perturb engine, candidate models | `robustness_runs.parquet` | Phase 3 API, `main.py` | **Crucial** |
| `backend/app/services/phase4_analysis.py`| Statistical tests (Mantel, Friedman, BH-FDR) | Robustness Parquet, meta-features | Degradation curves, FDR table | Phase 4 API, `main.py` | **Crucial** |
| `backend/app/knowledge/recommender.py`| Bayesian prior recommendation engine | Knowledge base Parquet, target dataset | Model prior probabilities ($P_{	ext{global}}, P_{	ext{sim}}$) | Phase 5 API, Phase 6 ensemble | **Crucial** |
| `backend/app/services/phase6_ensemble.py`| Adaptive hybrid ensemble & Wilcoxon significance | Validation predictions, priors, $lpha$ | 660-row evaluation grid, $p$-values | Phase 6 API, `main.py` | **Crucial** |
| `backend/app/jobs/runner.py` | Asynchronous background execution & SSE progress | Background task coroutines | Real-time event stream, job status | API endpoints, Frontend UI | **Essential** |
| `frontend/src/App.tsx` | Top-level React routing & theme provider | React components, Zustand store | Rendered web application | Browser runtime | **Crucial** |
| `frontend/src/pages/EnsemblePage.tsx`| Interactive Phase 6 Adaptive Ensemble Studio | API endpoints, user slider inputs | Interactive weight charts & tables | User browser | **Crucial** |

---

<div style="page-break-after: always;"></div>

# Chapter 4 — Complete Execution Workflow

This chapter traces the complete end-to-end lifecycle of the project from the instant `python main.py --serve` is executed in PowerShell to the final display of results in the React interface.

---

### 4.1 End-to-End System Execution Sequence

```
[1. User executes main.py --serve]
                 │
                 ▼
[2. Load config/experiment.yaml (Version 1.2.0, verify hash acddc2117502)]
                 │
                 ▼
[3. Mount FastAPI Backend & Serve Built React SPA from frontend/dist on :8000]
                 │
                 ▼
[4. Ingest 8 Knowledge Base Datasets via dataset_loader.py (OpenML Cache)]
                 │
                 ▼
[5. Stratified 60/20/20 Partitioning across 5 Seeds (splits.py)]
                 │
                 ▼
[6. Phase 2 Clean Benchmark: Fit 6 Models on Clean Train -> Score on Val (240 runs)]
                 │
                 ▼
[7. Phase 3 Controlled Perturbations: Inject 4 Flaws x 4 Severities (3,120 runs)]
                 │
                 ▼
[8. Phase 4 Cross-Dataset Analysis: Compute Meta-Features, Mantel Test, BH-FDR]
                 │
                 ▼
[9. Phase 5 Knowledge Base: Aggregate 624 Observations & Compute Bayesian Priors]
                 │
                 ▼
[10. Phase 6 Ensemble Studio: Calibrate SVM, Run Nested LODO Alpha Shrinkage Grid]
                 │
                 ▼
[11. Non-Parametric Significance Testing: Paired Wilcoxon Signed-Rank with Holm]
                 │
                 ▼
[12. Output Parquet & JSON Artifacts Written to results/ Directory]
                 │
                 ▼
[13. FastAPI REST Endpoints & SSE Job Runner Deliver Payload to Frontend]
                 │
                 ▼
[14. React UI Renders Interactive Visualizations, Recommender, & Evidence Badges]
```

---

### 4.2 Step-by-Step Execution Trace

#### Stage 1: Application Startup
The user enters `python main.py --serve` in PowerShell. The script reconfigures standard I/O streams to UTF-8 encoding, appends `backend/` to `sys.path`, and parses CLI flags using `argparse`. If `--serve` is detected, it delegates execution to `serve_app()`, which initializes a Uvicorn ASGI server hosting the FastAPI backend on `http://127.0.0.1:8000`.

#### Stage 2: Configuration Ingestion & Verification
The backend calls `app.services.experiment_config.get_experiment_config()`. The system parses `config/experiment.yaml`, validates its cryptographic schema against `app.models.phase1.ExperimentConfig`, and verifies that the configuration hash matches `acddc2117502`. If any modification to parameters or dataset lists is detected, execution aborts immediately.

#### Stage 3: Dataset Ingestion & Caching
`app.services.dataset_loader.load_dataset()` loads the 8 benchmark datasets (`wine-quality`, `mushroom`, `churn`, `glass`, `sonar`, `optdigits`, `banknote`, `car-evaluation`). It checks `data/raw/` for pre-cached Parquet files. If missing, it downloads them from OpenML, verifies row and column shapes, standardizes feature names, separates numerical from categorical variables, and caches them in Parquet format.

#### Stage 4: Stratified Splitting & Leakage-Free Preprocessing
For each dataset, `app.services.splits.get_dataset_split()` computes deterministic 60% Train, 20% Validation, and 20% Test row partitions across five pre-registered random seeds (`42, 123, 456, 789, 1001`). Preprocessing is handled by `StrictPipeline` in `app.models.preprocessing.py`:
* Categorical features are imputed with the most frequent value and one-hot encoded.
* Numerical features are imputed with the median.
* Scale-sensitive models (Logistic Regression, KNN, SVM) receive standard scaling ($z$-score normalization).
* Tree-based models (Decision Tree, Random Forest, XGBoost) remain unscaled.
* **Crucial Rule:** All transformers are fitted strictly on `train_df`. Validation and test partitions are transformed using the fitted statistics without re-fitting.

#### Stage 5: Phase 2 Clean Baseline Execution
In `app.services.phase2_benchmark.run_benchmark_job()`, all 6 candidate algorithms are fitted on the clean 60% training partition and evaluated on the clean 20% validation split. This generates 240 benchmark records (8 datasets $	imes$ 6 algorithms $	imes$ 5 seeds), recorded in `results/phase2/baseline.parquet`. Macro-F1 scores, accuracy, macro-precision, and macro-recall are computed. Friedman omnibus tests determine whether baseline algorithm differences are statistically significant ($Q = 14.00, p = 0.0156$).

#### Stage 6: Phase 3 Controlled Perturbation Grid
`app.services.phase3_robustness.run_robustness_job()` executes the large-scale stress test:
* For each dataset, seed, perturbation type, and active severity level, `app.perturb.engine` injects synthetic corruption into the training partition only (`pollution_mode=train`).
* The **Zero-Numeric Guard** automatically detects that `mushroom` and `car-evaluation` contain zero numerical features, safely skipping feature noise and outlier injections.
* The 6 models are trained on the corrupted training data and evaluated on the **clean** validation partition.
* Performance drop metrics ($\Delta_{	ext{abs}}, \Delta_{	ext{rel}}$, AUC of degradation, seed stability) are calculated against the Phase 2 clean baseline.
* Exactly 3,120 active perturbation runs are completed and appended to `results/phase3/robustness_runs.parquet`.

#### Stage 7: Phase 4 Cross-Dataset Analysis & Meta-Feature Extraction
`app.services.phase4_analysis.run_phase4_analysis()` computes 9 statistical meta-features for each dataset (imbalance ratio, skewness, kurtosis, correlation, etc.). It performs:
1. **The Mantel Test:** Measures whether pairwise meta-feature Euclidean distance correlates with algorithm degradation distance ($r = -0.2117, p = 0.4239$).
2. **204 Univariate Correlation Tests:** Evaluates Spearman correlations between meta-features and model degradation curves, adjusted via Benjamini-Hochberg FDR. Exactly 1 test achieves significance (Random Forest under label noise vs. imbalance ratio, $ho = 1.0000, p_{	ext{adj}} = 0.0102$).

#### Stage 8: Phase 5 Knowledge Base Assembly & Bayesian Prior Recommendation
`app.knowledge.builder.build_knowledge_base()` aggregates Phase 3 results into 624 structured condition rows across 104 unique experimental conditions, saved in `results/phase5/knowledge_base.parquet`. `app.knowledge.recommender.py` evaluates three prior formulation mechanisms under an 8-fold Nested Leave-One-Dataset-Out (LODO) scheme:
* $P_{	ext{global}}$: Dataset-agnostic historical average robustness.
* $P_{	ext{sim}}$: Similarity-weighted prior using $k=3$ nearest neighbor datasets.
* $P_{	ext{blend}}$: Dynamically blended prior combining $P_{	ext{global}}$ and $P_{	ext{sim}}$ via parameter $\lambda$.

#### Stage 9: Phase 6 Adaptive Hybrid Ensemble Studio
`app.services.phase6_ensemble.run_phase6_ensemble()` executes the ensemble evaluation:
* SVM posterior probabilities are calibrated using 3-fold Platt scaling on the training split.
* Cross-validation validation scores $v_i$ are extracted from 3-fold Stratified CV on the training split.
* Scores are normalized via temperature-scaled softmax ($	au = 0.25$) to obtain validation weights $\hat{v}_i$.
* Linear shrinkage combines validation weights with historical Bayesian priors:
  $$w_{	ext{hybrid}, i} = (1 - lpha) \hat{v}_i + lpha p_i$$
* Evaluates five strategies (M1 through M5) across a 660-condition grid under an outer LODO protocol where $lpha^*$ is chosen strictly on the remaining 7 datasets.

#### Stage 10: Inferential Statistical Significance Testing
The backend executes paired non-parametric Wilcoxon signed-rank tests with Holm-Bonferroni step-down correction comparing Method 5 against M1, M2, M3, and M4 across the 8 datasets. The test confirms that Method 5 ($F1 = 0.8096$) does not statistically outperform Method 3 ($F1 = 0.8117$, Wilcoxon $W = 5.0, p_{	ext{Holm}} = 0.3281$).

#### Stage 11: Result Artifact Serialization
All aggregated tables, correlation matrices, calibration curves, and markdown summaries are atomically written to disk in `results/`, culminating in the generation of `results/report_all.md`.

#### Stage 12: REST API Ingestion & Server-Sent Events
The running FastAPI application serves these artifacts via REST endpoints defined in `app/api/v1/endpoints/`. If a long-running job is triggered by the user, `app/jobs/runner.py` executes it asynchronously and streams live percentage progress updates to the browser via Server-Sent Events (SSE).

#### Stage 13: Frontend SPA Mount & Interactive Presentation
The browser navigates to `http://127.0.0.1:8000`. React loads `App.tsx`, mounts the navigation sidebar, fetches initial experiment state from `/api/v1/phase1/state`, and renders the requested page view. Recharts transforms raw JSON responses into interactive degradation curves, radar charts, and sortable data tables.

---

### 4.3 Implemented Features vs. Planned / Incomplete Work

To maintain complete academic honesty during project evaluation, you must clearly articulate what is fully working versus what was reserved or unexecuted:

#### Fully Implemented & Verified in the Repository:
* Phase 1 Research Foundation & pre-registered protocol locking.
* Phase 2 Clean baseline benchmarks (240 runs, 6 models, 8 datasets, 5 seeds).
* Phase 3 Controlled perturbation experiments (3,120 runs, 4 corruption types, 4 severities).
* Phase 4 Cross-dataset analysis (meta-features, Mantel test, 204 BH-FDR correlation tests).
* Phase 5 Bayesian prior knowledge base (624 rows, 8-fold Nested LODO evaluation).
* Phase 6 Adaptive Hybrid Ensemble (Platt SVM calibration, 660-row grid, Wilcoxon tests).
* Interactive 10-page React research platform with live CSV upload and on-the-fly recommendation.
* Automated 25-point integrity checklist in `main.py --check` (exits 0 on PASS).

#### Planned but Incomplete / Sealed:
* **Phase 7 Held-Out Test Evaluation:** As disclosed in `README.md` and `results/phase7/quarantine/`, final evaluation on the held-out test splits of `adult` and `letter` was **not completed**. A partial run of 820 of 950 conditions was started and sealed into quarantine with SHA-256 hashes without inspecting metrics to maintain zero test leakage. All headline figures in this document reflect validation splits only (`test_read_counter = 0`).

#### Possible Future Improvements:
* Expanding beyond tabular classifiers to evaluate deep neural network tabular architectures (e.g., TabNet, FT-Transformer).
* Incorporating active learning to automatically query clean labels when high label noise is detected.
* Automated hyperparameter optimization (HPO) conditioned on data quality indicators.

---


<div style="page-break-after: always;"></div>

# Chapter 5 — Datasets and Data Preparation

This chapter details the data foundations of the project. It examines the 8 reference benchmark datasets, the 2 held-out unseen evaluation datasets, their provenance, and the strict leakage-prevention preprocessing pipeline implemented in the codebase.

---

### 5.1 Benchmark Datasets (The 8 Knowledge Base Datasets)

The experimental benchmark utilizes 8 standardized classification datasets acquired from the **OpenML** scientific repository and UCI Machine Learning Repository. They were selected to provide diverse sample sizes, feature dimensions, feature types, and class imbalance ratios.

| Dataset Name | OpenML ID | Task Type | Total Samples | Total Features | Numeric Feats | Categorical Feats | Target Classes | Class Imbalance Ratio | Description / Domain |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **wine-quality** | 287 | Multiclass | 1,599 | 11 | 11 (100%) | 0 (0%) | 6 (Scores 3–8) | 68.10 : 1 | Physicochemical red wine tests |
| **mushroom** | 24 | Binary | 8,124 | 22 | 0 (0%) | 22 (100%) | 2 (Edible/Poison) | 1.07 : 1 | Categorical fungal gill traits |
| **churn** | 40701 | Binary | 5,000 | 20 | 16 (80%) | 4 (20%) | 2 (Stay/Leave) | 6.07 : 1 | Customer telecommunication churn |
| **glass** | 41 | Multiclass | 214 | 9 | 9 (100%) | 0 (0%) | 6 (Glass types) | 8.44 : 1 | Forensic chemical oxide analysis |
| **sonar** | 40 | Binary | 208 | 60 | 60 (100%) | 0 (0%) | 2 (Rock/Mine) | 1.14 : 1 | Frequency sonar signals |
| **optdigits** | 28 | Multiclass | 5,620 | 64 | 64 (100%) | 0 (0%) | 10 (Digits 0–9) | 1.03 : 1 | Normalized 8x8 pixel matrices |
| **banknote** | 1462 | Binary | 1,372 | 4 | 4 (100%) | 0 (0%) | 2 (Real/Fake) | 1.25 : 1 | Wavelet transformed banknote images |
| **car-evaluation**| 40975 | Multiclass | 1,728 | 6 | 0 (0%) | 6 (100%) | 4 (Eval ratings) | 2.34 : 1 | Categorical vehicle attributes |

#### Critical Structural Observations:
1. **Dimensional Diversity:** Feature counts range from 4 (`banknote`) to 64 (`optdigits`), while instance counts range from 208 (`sonar`) to 8,124 (`mushroom`).
2. **Feature Modality Contrast:** 6 datasets are strictly numerical ($100\%$ numeric), while 2 datasets (`mushroom` and `car-evaluation`) are strictly categorical ($0\%$ numeric).
3. **Imbalance Spectrum:** Class imbalance ratios range from nearly balanced ($1.03 : 1$ for `optdigits`) to heavily skewed ($68.10 : 1$ for `wine-quality`).

---

### 5.2 Held-Out Unseen Datasets (Strict Isolation)

To evaluate whether meta-learning insights generalize to novel learning problems (Phase 7), two prominent OpenML datasets were designated as **unseen datasets**:

| Dataset Name | OpenML ID | Task Type | Total Samples | Total Features | Target Classes | Class Imbalance | Domain |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **adult** (Census Income)| 1590 | Binary | 48,842 | 14 | 2 ($\le$50K, >50K) | 3.18 : 1 | Demographic census records |
| **letter** (Recognition) | 6 | Multiclass | 20,000 | 16 | 26 (Letters A–Z) | 1.11 : 1 | Black-and-white pixel statistics |

#### Strict Isolation Protocol (Enforced in Code & Tests):
As mandated by `PROJECT_BRIEF.md` and verified by `scripts/verify_isolation_lifecycle.py`:
* The unseen datasets are **strictly prohibited** from entering the Phase 4 cross-dataset analysis or the Phase 5 Bayesian Knowledge Base.
* Zero models were trained on `adult` or `letter` during Phases 1 through 6.
* An automated test (`test_unseen_isolation()`) scans all results directories and fails the build if any artifact contains references to these datasets.

---

### 5.3 Provenance and Ingestion Pipeline

The dataset ingestion pipeline is implemented in `backend/app/services/dataset_loader.py`:
1. **Network Ingestion:** If a dataset is not present locally, `openml.datasets.get_dataset()` fetches the raw metadata and ARFF/Parquet payload from OpenML using its pre-registered ID.
2. **Local Caching:** The raw payload is immediately converted to an immutable Parquet archive in `data/raw/<dataset_name>.parquet`. Subsequent executions load from local disk with zero network overhead.
3. **Data Cleaning:** Target variables are validated and encoded into consecutive integers $0, 1, \dots, K-1$. Column names are stripped of non-alphanumeric whitespace. Missing values represented by strings (e.g., `"?"`, `"NA"`, `"None"`) are coerced to standard IEEE floating-point `NaN`.

---

### 5.4 Preprocessing Pipeline and Leakage Prevention

Data leakage is the most prevalent methodological flaw in published machine learning research. In this repository, data leakage is strictly eliminated through the `StrictPipeline` class in `backend/app/models/preprocessing.py`.

```python
# Conceptual excerpt from backend/app/models/preprocessing.py
class StrictPipeline:
    def __init__(self, numeric_features, categorical_features, needs_scaling):
        self.num_cols = numeric_features
        self.cat_cols = categorical_features
        self.needs_scaling = needs_scaling
        
        # Transformers
        self.num_imputer = SimpleImputer(strategy="median")
        self.cat_imputer = SimpleImputer(strategy="most_frequent")
        self.encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.scaler = StandardScaler() if needs_scaling else None

    def fit_transform(self, X_train):
        # 1. Fit imputers strictly on training data
        X_num = self.num_imputer.fit_transform(X_train[self.num_cols]) if self.num_cols else np.empty((len(X_train), 0))
        X_cat = self.cat_imputer.fit_transform(X_train[self.cat_cols]) if self.cat_cols else np.empty((len(X_train), 0))
        
        # 2. Fit encoder strictly on training data
        X_cat_enc = self.encoder.fit_transform(X_cat) if self.cat_cols else np.empty((len(X_train), 0))
        
        # 3. Concatenate
        X_comb = np.hstack([X_num, X_cat_enc])
        
        # 4. Fit scaler strictly on training data (if required)
        if self.scaler:
            X_comb = self.scaler.fit_transform(X_comb)
            
        return X_comb

    def transform(self, X_eval):
        # Transform evaluation data using FROZEN statistics from training data
        X_num = self.num_imputer.transform(X_eval[self.num_cols]) if self.num_cols else np.empty((len(X_eval), 0))
        X_cat = self.cat_imputer.transform(X_eval[self.cat_cols]) if self.cat_cols else np.empty((len(X_eval), 0))
        X_cat_enc = self.encoder.transform(X_cat) if self.cat_cols else np.empty((len(X_eval), 0))
        X_comb = np.hstack([X_num, X_cat_enc])
        if self.scaler:
            X_comb = self.scaler.transform(X_comb)
        return X_comb
```

#### Preprocessing Rules Applied:
* **Numerical Imputation:** Missing values are imputed with the column **median** calculated exclusively from the training split. The median is chosen over the mean because it is resistant to extreme outliers.
* **Categorical Imputation & Encoding:** Categorical values are imputed with the **most frequent** training category, then transformed using **One-Hot Encoding**. Unseen categories in validation/test are safely ignored (`handle_unknown="ignore"`).
* **Feature Scaling:** Scale-sensitive algorithms (Logistic Regression, KNN, and SVM) receive **StandardScaler** ($z$-score standardization: $rac{x - \mu}{\sigma}$). Tree algorithms (Decision Tree, Random Forest, XGBoost) remain unscaled to preserve original feature thresholds.

---

### 5.5 Stratification and Repeated Random Seeds

To prevent partitioning bias, dataset splitting is governed by `backend/app/services/splits.py`:
* **Partition Ratios:** Each dataset is divided into **60% Train**, **20% Validation**, and **20% Test**.
* **Stratification:** Class label distributions are strictly preserved across all three partitions using scikit-learn's `StratifiedShuffleSplit`. This prevents rare minority classes from being excluded from validation or test splits.
* **Five Repeated Seeds:** To account for stochastic variance in dataset splitting, every experiment is repeated across five pre-registered random seeds:
  $$	ext{Seed Grid} = [42, 123, 456, 789, 1001]$$
  All reported metrics represent averages across these 5 independent splits.

---

<div style="page-break-after: always;"></div>

# Chapter 6 — Data-Quality Variation Experiments

This chapter examines the synthetic perturbation engine. It explains how data degradation is mathematically formulated, how corruption severity is controlled, and how strict scientific reproducibility is preserved.

---

### 6.1 The Four Controlled Perturbation Types

The corruption engine (`backend/app/perturb/engine.py`) implements four distinct data quality flaws representing the most common real-world failure modes:

```
                      ┌────────────────────────────────────────┐
                      │    Controlled Perturbation Engine      │
                      └────────────────────────────────────────┘
                                           │
         ┌──────────────────┬──────────────┴─────┬──────────────────┐
         ▼                  ▼                    ▼                  ▼
┌──────────────────┐ ┌──────────────┐ ┌────────────────────┐ ┌──────────────────┐
│ 1. Missing MCAR  │ │ 2. Gaussian  │ │ 3. Extreme         │ │ 4. Label Noise   │
│    (Empty Cells) │ │    Noise     │ │    Outliers        │ │    (Class Flip)  │
└──────────────────┘ └──────────────┘ └────────────────────┘ └──────────────────┘
```

#### 1. Missing Completely at Random (MCAR)
* **Real-World Cause:** Network dropouts, sensor transmission failures, or user refusal to answer survey questions.
* **Mechanism:** A fraction $s$ of all feature cells (both numerical and categorical) across the training matrix is selected uniformly at random and replaced with `NaN`.
* **Formula:** For each cell $(i, j) \in X_{	ext{train}}$:
  $$P(X_{i, j} = 	ext{NaN}) = s, \quad s \in \{0.05, 0.10, 0.20, 0.30\}$$

#### 2. Additive Gaussian Feature Noise
* **Real-World Cause:** Sensor hardware thermal noise, electromagnetic interference, or analogue-to-digital converter jitter.
* **Mechanism:** A fraction $s$ of all numerical cells in the training matrix is randomly selected. A zero-mean Gaussian perturbation is added, scaled by the empirical standard deviation of that specific feature column:
  $$X_{i, j}^{	ext{perturbed}} = X_{i, j} + \epsilon, \quad \epsilon \sim \mathcal{N}\left(0, (\sigma_{	ext{noise}} \cdot 	ext{std}(X_j))^2ight)$$
  where $\sigma_{	ext{noise}} = 1.0$.

#### 3. Extreme Outlier Injection
* **Real-World Cause:** Sensor power surges, decimal point displacement during human entry, or instrumentation saturation.
* **Mechanism:** A fraction $s$ of numerical cells is replaced by high-leverage points positioned $5.0$ standard deviations from the feature mean, with a randomly chosen sign:
  $$X_{i, j}^{	ext{perturbed}} = 	ext{mean}(X_j) \pm \left(k_{	ext{outlier}} \cdot 	ext{std}(X_j)ight), \quad k_{	ext{outlier}} = 5.0, \quad 	ext{sign} \in \{-1, +1\}$$

#### 4. Label Noise (Class Flipping)
* **Real-World Cause:** Annotator fatigue, subjective or ambiguous diagnostic guidelines, or malicious data poisoning.
* **Mechanism:** A fraction $s$ of target training labels $y_{	ext{train}}$ is randomly selected. The true class $y_i$ is replaced with an alternative class chosen uniformly at random from the remaining classes:
  $$y_i^{	ext{perturbed}} \sim 	ext{Uniform}(\mathcal{Y} \setminus \{y_i\}), \quad s \in \{0.05, 0.10, 0.20\}$$

---

### 6.2 Severity Grids and Pollution Modes

#### Active Severity Tiers:
* **Main Perturbations (Missing, Noise, Outliers):** $s \in \{0.05, 0.10, 0.20, 0.30\}$ ($5\%, 10\%, 20\%, 30\%$ corruption).
* **Label Noise:** $s \in \{0.05, 0.10, 0.20\}$ ($5\%, 10\%, 20\%$ class flipping). Severity $0.30$ is omitted because flipping $>20\%$ in multi-class datasets induces catastrophic label collapse.
* **Clean Baseline:** $s = 0.00$ results originate directly from Phase 2.
* **Held-Out Severities:** $s \in \{0.15, 0.25\}$ are strictly reserved for Phase 7 generalization testing.

#### Pollution Mode: Train-Only (`pollution_mode=train`)
A cornerstone of the experimental protocol is that **perturbations are applied exclusively to the training partition**. Validation and test partitions remain completely clean.
* **Scientific Rationale:** Models must learn from imperfect, corrupted training data, but their performance must be judged on clean ground truth. If test data were also corrupted, a model that simply predicted the corrupted noise pattern would appear falsely accurate.

---

### 6.3 The Categorical-Only Zero-Numeric Safety Guard

A critical engineering safeguard in `backend/app/services/phase3_robustness.py` is the **Zero-Numeric Guard**:
* Two benchmark datasets—`mushroom` and `car-evaluation`—consist entirely of discrete categorical features ($0$ numerical columns).
* Adding Gaussian noise or computing $\mu \pm 5\sigma$ on categorical text strings is mathematically undefined.
* Rather than silently failing or injecting invalid values, the runner detects `numeric_cols == 0`, logs a `zero_numeric_guard` notice, and marks those runs as `N/A`.
* Consequently:
  * Missing MCAR and Label Noise are evaluated on all **8 datasets**.
  * Feature Noise and Outlier Injection are evaluated on the **6 numerical datasets**.
* Verified by checklist: Exactly 0 invalid runs were executed, and ranks sum perfectly to theoretical expectations.

---

### 6.4 Synthetic Perturbations vs. Natural Quality Variations

During your project defense, examiners may ask: *"Why did you use synthetic noise instead of naturally noisy datasets?"* You must explain the methodological trade-offs:

| Attribute | Synthetic Perturbation (Used in This Project) | Natural Real-World Data Quality Flaws |
| :--- | :--- | :--- |
| **Control & Precision** | **Exact:** We control the precise percentage ($5\%, 10\%$, etc.) and noise distribution. | **Unknown:** We cannot measure exact real-world noise percentages without ground truth. |
| **Causal Attribution** | **High:** We isolate the single variable that changed (e.g., only outliers changed; sample size and features remained identical). | **Low:** Confounded by multiple simultaneous variables (imbalance, missingness, domain shifts). |
| **Baseline Reference** | **Perfect:** We have the exact clean baseline ($s=0.0$) from the identical data split to compute true degradation $\Delta$. | **None:** Real-world dirty data rarely has an identical, perfectly cleaned counterpart. |
| **Realism** | **Approximation:** Real-world noise may exhibit non-linear or feature-correlated patterns not captured by MCAR or Gaussian distributions. | **Complete:** Captures the full messy complexity of natural operational environments. |

---


<div style="page-break-after: always;"></div>

# Chapter 7 — Machine Learning Models and Adaptive Selection

This chapter inspects the machine learning algorithms evaluated in the benchmark, their theoretical characteristics, probability calibration, and the mathematical formulation of the Phase 6 Adaptive Hybrid Ensemble.

---

### 7.1 The Six Candidate Algorithms

Six representative classification algorithms spanning diverse mathematical paradigms were selected. All hyperparameters are fixed in `config/experiment.yaml` to ensure reproducibility.

```
                           ┌───────────────────────────┐
                           │   6 Candidate Classifiers │
                           └─────────────┬─────────────┘
                                         │
        ┌──────────────┬─────────────────┼────────────────┬──────────────┬──────────────┐
        ▼              ▼                 ▼                ▼              ▼              ▼
┌──────────────┐┌──────────────┐┌────────────────┐┌──────────────┐┌────────────┐┌──────────────┐
│  1. Logistic ││    2. KNN    ││  3. Decision   ││  4. Random   ││  5. SVM    ││  6. XGBoost  │
│  Regression  ││  (Instance) ││     Tree       ││    Forest    ││   (RBF)    ││  (Boosting)  │
└──────────────┘└──────────────┘└────────────────┘└──────────────┘└────────────┘└──────────────┘
```

#### 1. Logistic Regression (`sklearn.linear_model.LogisticRegression`)
* **Paradigm:** Linear parametric model with L2 regularization.
* **Hyperparameters:** `C=1.0`, `solver='lbfgs'`, `max_iter=500`, `random_state=42`. Needs standard scaling.
* **Theoretical Strengths:** Highly interpretable, convex loss function with guaranteed convergence, fast training, performs well on linearly separable data.
* **Empirical Vulnerabilities:** Fragile under non-linear class boundaries and high-leverage numerical outliers ($F1$ drop of $0.1122$).

#### 2. K-Nearest Neighbors (`sklearn.neighbors.KNeighborsClassifier`)
* **Paradigm:** Non-parametric, instance-based memory learner.
* **Hyperparameters:** `n_neighbors=5`, `metric='euclidean'`, `weights='uniform'`. Needs standard scaling.
* **Theoretical Strengths:** Makes zero assumptions about class boundary geometry; learns complex multimodal distributions given sufficient clean data.
* **Empirical Vulnerabilities:** Suffers from the curse of dimensionality; catastrophically collapses under extreme numerical outliers ($F1$ drop of $0.1470$) because a single corrupted feature distorts Euclidean distances.

#### 3. Decision Tree (`sklearn.tree.DecisionTreeClassifier`)
* **Paradigm:** Non-parametric recursive binary partitioning tree.
* **Hyperparameters:** `max_depth=10`, `min_samples_split=5`, `random_state=42`. No scaling required.
* **Theoretical Strengths:** Completely invariant to monotonic feature scaling and extreme outliers; highly interpretable logical rules.
* **Empirical Vulnerabilities:** High variance; catastrophic collapse under training label noise ($F1$ drop of $0.0618$) because unpruned leaves memorize mislabeled instances.

#### 4. Random Forest (`sklearn.ensemble.RandomForestClassifier`)
* **Paradigm:** Bagged ensemble of 100 decorrelated decision trees.
* **Hyperparameters:** `n_estimators=100`, `max_depth=None`, `min_samples_split=2`, `random_state=42`, `n_jobs=-1`. No scaling required.
* **Theoretical Strengths:** Combines bootstrapping and feature bagging to reduce variance without increasing bias. Averages out zero-mean Gaussian feature noise and resists label noise ($F1$ drop of only $0.0241$).
* **Empirical Vulnerabilities:** Computationally more expensive than single trees; outputs uncalibrated probability estimates near 0 and 1.

#### 5. Support Vector Machine (`sklearn.svm.SVC`)
* **Paradigm:** Maximum-margin hyperplane classifier with non-linear Radial Basis Function (RBF) kernel.
* **Hyperparameters:** `C=1.0`, `kernel='rbf'`, `gamma='scale'`, `probability=True`, `random_state=42`. Needs standard scaling.
* **Theoretical Strengths:** Effective in high-dimensional feature spaces; guaranteed global optimum via quadratic programming.
* **Empirical Vulnerabilities:** Severe degradation under extreme outliers ($F1$ drop of $0.1329$); high computational complexity $\mathcal{O}(N^3)$; uncalibrated margin distances require Platt scaling.

#### 6. XGBoost (`xgboost.XGBClassifier`)
* **Paradigm:** Regularized gradient boosted decision trees.
* **Hyperparameters:** `n_estimators=100`, `max_depth=6`, `learning_rate=0.1`, `subsample=0.8`, `colsample_bytree=0.8`, `eval_metric='mlogloss'`, `random_state=42`, `n_jobs=-1`. No scaling required.
* **Theoretical Strengths:** State-of-the-art tabular accuracy; incorporates L1 and L2 tree leaf regularization to resist overfitting; impervious to outliers. Clean baseline winner (mean rank 2.25).
* **Empirical Vulnerabilities:** Requires careful parameter management to avoid over-optimizing to corrupt training sets.

---

### 7.2 Probability Calibration via Platt Sigmoids

In Phase 6, the ensemble combines predictions by soft-voting posterior class probabilities $P(y = k \mid x)$. However, standard Support Vector Machines output uncalibrated margin distances rather than true probabilities.

To resolve this without data leakage, `backend/app/services/phase6_ensemble.py` applies **Platt Scaling**:
* Uses `CalibratedClassifierCV(method='sigmoid', cv=3)` fitted strictly on the perturbed **training split**.
* Fits a logistic sigmoid mapping margin distances to calibrated probabilities:
  $$P(y = 1 \mid f(x)) = rac{1}{1 + \exp(A \cdot f(x) + B)}$$
* *Observation on Sonar:* The calibration table reveals that on small datasets like `sonar` ($N=208$), 3-fold Platt calibration can suffer from high estimation variance, dropping SVM macro-F1 from $0.7709$ to $0.5265$. This is documented in the project limitations.

---

### 7.3 Model Selection Strategies: M1 through M5

Phase 6 systematically compares five distinct decision and weighting mechanisms across 660 experimental conditions:

| Method ID | Method Name | Selection / Weighting Logic | Historical Robustness Role |
| :--- | :--- | :--- | :--- |
| **M1** | **Best Single (CV)** | Winner-takes-all: Selects the single algorithm with the highest cross-validation score $v$ on the training split. | None ($100\%$ local validation) |
| **M2** | **Equal Weight** | Uniform voting ensemble: $w_i = rac{1}{K} = rac{1}{6}$ for all models. | Agnostic benchmark |
| **M3** | **CV-Weighted ($lpha=0$)** | Softmax-weighted ensemble based purely on local 3-fold CV scores: $w_i \propto \hat{v}_i$. | Local validation only |
| **M4** | **Historical Prior ($lpha=1$)** | Ensemble weighted purely by pre-computed Bayesian robustness priors: $w_i \propto p_i$. | Historical prior only |
| **M5** | **Adaptive Hybrid Ensemble** | Linear shrinkage combining local CV weights and historical Bayesian priors: $w_i \propto (1 - lpha) \hat{v}_i + lpha p_i$. | Balanced Hybrid ($lpha \in [0, 1]$) |

---

### 7.4 The Adaptive Hybrid Ensemble Formulation

The primary mathematical innovation of the project is the **Adaptive Hybrid Ensemble (Method 5)**, implemented in `backend/app/services/phase6_ensemble.py`:

#### 1. Validation Performance Vector ($v$)
For each candidate model $i \in \{1, \dots, K\}$, out-of-fold macro-F1 scores $v_i$ are computed via 3-fold Stratified Cross-Validation strictly within the corrupted training split:
$$v = [v_1, v_2, \dots, v_K]$$

#### 2. Min-Max Normalization & Temperature-Scaled Softmax
To sharpen the discriminative signal, $v$ is normalized to $[0, 1]$ and scaled by a temperature hyperparameter $	au = 0.25$:
$$z_i = rac{v_i - \min(v)}{\max(v) - \min(v) + \epsilon}$$
$$\hat{v}_i = rac{\exp(z_i / 	au)}{\sum_{j=1}^K \exp(z_j / 	au)}$$
*Safety Fallback:* If score spread is negligible ($\max(v) - \min(v) < 0.01$), the system falls back to a uniform distribution $\hat{v}_i = rac{1}{K}$ to prevent amplifying numerical noise.

#### 3. Linear Shrinkage Formulation
The final hybrid ensemble weight $w_i$ combines the validation weight $\hat{v}_i$ with the pre-computed historical Bayesian robustness prior $p_i$ via shrinkage parameter $lpha \in [0, 1]$:
$$w_i = (1 - lpha) \hat{v}_i + lpha p_i$$
$$\sum_{i=1}^K w_i = 1.0, \quad w_i \ge 0$$
* **$lpha = 0.0$:** Reverts exactly to Method 3 (local cross-validation only).
* **$lpha = 1.0$:** Reverts exactly to Method 4 (historical robustness prior only).
* **$0 < lpha < 1$:** Represents the Bayesian hybrid belief update.

#### 4. Soft Voting Inference
For any evaluation query instance $x$, the ensemble outputs a weighted posterior probability vector:
$$P(y = c \mid x) = \sum_{i=1}^K w_i \cdot P_i(y = c \mid x)$$
$$\hat{y} = rg\max_{c} P(y = c \mid x)$$

---

### 7.5 Nested Leave-One-Dataset-Out (LODO) $lpha^*$ Optimization

A vital question is: *"How is the shrinkage factor $lpha$ selected without peeking at the test dataset?"*

The repository implements a **Nested Leave-One-Dataset-Out (LODO)** optimization protocol:
1. When evaluating held-out Dataset $D_{	ext{eval}}$, it is completely removed from the knowledge base.
2. The candidate grid $lpha \in \{0.0, 0.25, 0.5, 0.75, 1.0\}$ is evaluated across the remaining 7 datasets.
3. The optimal $lpha^*$ that maximizes mean validation Macro-F1 across the other 7 datasets is selected.
4. That frozen $lpha^*$ is applied to evaluate Dataset $D_{	ext{eval}}$.

#### Empirical LODO $lpha^*$ Choices:
Across the 8 outer LODO folds, the nested optimization selected:
* $lpha^* = 0.00$ in **1 fold** (`glass`)
* $lpha^* = 0.25$ in **5 folds** (`wine-quality`, `mushroom`, `sonar`, `optdigits`, `banknote`)
* $lpha^* = 0.75$ in **2 folds** (`churn`, `car-evaluation`)

---

<div style="page-break-after: always;"></div>

# Chapter 8 — Evaluation Metrics and Statistical Analysis

This chapter documents all performance metrics, degradation formulas, and inferential statistical hypothesis tests implemented in the codebase.

---

### 8.1 Classification Performance Metrics

#### Why Macro-F1 is the Primary Metric
Standard accuracy is misleading in real-world benchmarks due to class imbalance. In `wine-quality`, the majority class represents $68	imes$ more samples than minority classes. A trivial model predicting only the majority class would achieve high accuracy but zero utility.

Therefore, **Macro-Averaged F1-Score ($F1_{	ext{macro}}$)** is pre-registered as the primary metric:
* For each class $k \in \{1, \dots, K\}$:
  $$	ext{Precision}_k = rac{	ext{TP}_k}{	ext{TP}_k + 	ext{FP}_k}, \quad 	ext{Recall}_k = rac{	ext{TP}_k}{	ext{TP}_k + 	ext{FN}_k}$$
  $$F1_k = rac{2 \cdot 	ext{Precision}_k \cdot 	ext{Recall}_k}{	ext{Precision}_k + 	ext{Recall}_k}$$
* Macro-F1 gives equal weight to every class regardless of sample frequency:
  $$F1_{	ext{macro}} = rac{1}{K} \sum_{k=1}^K F1_k$$

---

### 8.2 Degradation and Robustness Metrics

In Phase 3 and Phase 4, algorithm stability is quantified using four formal robustness metrics:

#### 1. Absolute Performance Drop ($\Delta_{	ext{abs}}$)
Measures raw degradation from the clean baseline:
$$\Delta_{	ext{abs}} = F1_{	ext{clean}} - F1_{	ext{perturbed}}$$

#### 2. Relative Performance Drop ($\Delta_{	ext{rel}}$)
Normalizes drop by baseline performance, enabling scale-free comparison across diverse datasets:
$$\Delta_{	ext{rel}} = rac{F1_{	ext{clean}} - F1_{	ext{perturbed}}}{F1_{	ext{clean}}}$$

#### 3. Area Under the Degradation Curve ($	ext{AUC}_{	ext{deg}}$)
Integrates performance drop across the severity continuum $s \in [0.0, 0.30]$ using trapezoidal approximation:
$$	ext{AUC}_{	ext{deg}} = rac{1}{s_{\max} \cdot \Delta_{\max}} \int_0^{s_{\max}} \Delta(s) \, ds$$
Higher values indicate greater cumulative vulnerability to increasing corruption.

#### 4. Stability ($\sigma_{\Delta}$)
The standard deviation of performance drops across severity levels:
$$\sigma_{\Delta} = 	ext{std}\left(\left[\Delta(s=0.05), \Delta(s=0.10), \Delta(s=0.20), \Delta(s=0.30)ight]ight)$$
Low stability values indicate an algorithm that degrades gracefully and predictably rather than suffering sudden catastrophic collapse.

---

### 8.3 Non-Parametric Statistical Inference: Friedman & Kendall's W

Parametric tests (such as paired $t$-tests or ANOVA) assume normal distributions and equal variances, assumptions routinely violated by machine learning benchmark metrics across heterogeneous datasets. Following Demšar's (2006) foundational benchmark recommendations, this project uses **non-parametric rank-based statistical tests**.

#### The Friedman Omnibus Test
Tests the null hypothesis that all $K=6$ candidate algorithms perform equivalently across $N$ independent dataset blocks:
* Average rank of algorithm $j$: $R_j = rac{1}{N} \sum_{i=1}^N r_i^j$
* Test statistic:
  $$\chi_F^2 = rac{12N}{K(K + 1)} \left[ \sum_{j=1}^K R_j^2 - rac{K(K + 1)^2}{4} ight]$$
* **Dataset-Level Findings (Inferential, 1 block per dataset):**
  * *Outliers ($N=6$):* $\chi_F^2 = 15.62, p = 0.0080$ (Statistically significant differentiation).
  * *Label Noise ($N=8$):* $\chi_F^2 = 10.86, p = 0.0543$ (Inconclusive after correction).
  * *Feature Noise ($N=6$):* $\chi_F^2 = 5.71, p = 0.3350$ (Inconclusive).
  * *Missing MCAR ($N=8$):* $\chi_F^2 = 2.80, p = 0.7302$ (Inconclusive).

#### Kendall's Concordance Coefficient ($W$)
Measures the agreement of model rankings across datasets ($0 = 	ext{no agreement}, 1 = 	ext{unanimous agreement}$):
$$W = rac{\chi_F^2}{N(K - 1)}$$
* Outlier concordance is moderate ($W = 0.5206$), while missing MCAR shows near-zero concordance ($W = 0.0701$).

---

### 8.4 Post-Hoc Paired Wilcoxon Tests with Holm-Bonferroni Correction

When an omnibus test rejects the null hypothesis, post-hoc paired comparisons identify which specific algorithms differ significantly.

#### The Wilcoxon Signed-Rank Test
For two matched algorithms across $N=8$ datasets, computes differences $d_i = 	ext{Score}_{A, i} - 	ext{Score}_{B, i}$, ranks absolute differences $|d_i|$, and sums the ranks of positive differences ($W^+$) and negative differences ($W^-$):
$$W = \min(W^+, W^-)$$

#### Holm-Bonferroni Step-Down Correction
Controls family-wise error rate across $M$ simultaneous hypothesis tests:
1. Sort raw $p$-values in ascending order: $p_{(1)} \le p_{(2)} \le \dots \le p_{(M)}$.
2. Compare each $p_{(k)}$ against adjusted threshold $lpha_{	ext{adj}} = rac{lpha}{M - k + 1}$.
3. Stop at the first index where $p_{(k)} > lpha_{	ext{adj}}$. Reject all previous null hypotheses.

#### Empirical Phase 6 Significance Table (Method 5 vs. Baselines):
```
Comparison             | M5 Mean | Base   | Diff    | Wilcoxon W | Raw p  | Holm p | Verdict
-----------------------|---------|--------|---------|------------|--------|--------|-------------
M5 vs M1 (Best Single) | 0.8096  | 0.7898 | +0.0198 |       6.00 | 0.1094 | 0.3281 | Inconclusive
M5 vs M2 (Equal Weight)| 0.8096  | 0.8023 | +0.0073 |       3.00 | 0.0391 | 0.1562 | Inconclusive
M5 vs M3 (CV-Weighted) | 0.8096  | 0.8117 | -0.0021 |       5.00 | 0.1562 | 0.3281 | Inconclusive
M5 vs M4 (Prior Only)  | 0.8096  | 0.7978 | +0.0117 |      16.00 | 0.8438 | 0.8438 | Inconclusive
```
*Conclusion:* While Method 5 beats Equal-Weight on 7 of 8 datasets and Best Single on 6 of 8 datasets, none of the pairwise differences survive Holm-Bonferroni correction ($p_{	ext{Holm}} > 0.05$). Method 3 (CV-Weighted) achieves a marginally higher mean ($0.8117$ vs $0.8096$).

---

### 8.5 Spatial Correlation: The Mantel Test with 10,000 Permutations

In Phase 4, the **Mantel Test** tests the foundational meta-learning hypothesis: *"Do datasets with similar summary statistics exhibit similar algorithm degradation profiles?"*
* **Matrix A:** Pairwise Euclidean distances between standardized dataset meta-feature vectors.
* **Matrix B:** Pairwise Euclidean distances between algorithm degradation vectors.
* **Permutation Test:** Computes Pearson correlation $r$, then randomly permutes rows and columns of Matrix B across 10,000 iterations to generate an empirical null distribution.
* **Result:** $r = -0.2117$, two-tailed permutation $p = 0.4239$.
* **Scientific Interpretation:** $p \gg 0.05$. There is **no statistical evidence** that dataset similarity in summary statistics translates to similarity in algorithm degradation behavior.

---

### 8.6 Multiple Testing Corrections: Benjamini-Hochberg FDR

In Phase 4, 204 univariate Spearman correlation tests were performed across combinations of 6 algorithms, 4 perturbations, and 9 meta-features.

To prevent declaring false positive associations, `backend/app/services/phase4_analysis.py` imports `multipletests` from `statsmodels.stats.multitest` and applies **Benjamini-Hochberg False Discovery Rate (FDR)** at $q = 0.05$:
$$p_{(i)} \le rac{i}{204} \cdot q$$
* **Result:** Exactly **1 of 204 tests** met nominal significance: Random Forest under label noise vs. class imbalance ratio ($ho = 1.0000, p_{	ext{adj}} = 0.0102$).
* **Academic Caveat:** In accordance with rigorous scientific reporting, this single hit is flagged as exploratory and correlational; 203 of 204 tests showed no relationship ($p_{	ext{adj}} > 0.80$).

---


<div style="page-break-after: always;"></div>

# Chapter 9 — Backend, APIs, and Data Flow

This chapter examines the FastAPI backend implementation, asynchronous request lifecycle, long-running job streaming, and provides a complete registry of all 11 REST API endpoint controllers.

---

### 9.1 FastAPI Framework Design & Asynchronous Concurrency

The backend is built with **FastAPI**, an asynchronous, high-performance web framework for Python 3.11+ based on Starlette and Pydantic v2.

#### Key Architectural Strengths Utilized:
1. **Automatic Data Validation:** Request payloads and query parameters are strictly validated against Pydantic schemas before executing endpoint logic. If an invalid parameter (such as a negative severity or nonexistent algorithm) is received, FastAPI returns a standardized HTTP 422 Unprocessable Entity response with exact error locations.
2. **Asynchronous Non-Blocking Execution:** Uses Python's native `async`/`await` event loop, enabling the server to handle concurrent user interactions while computationally intensive machine learning jobs run in background thread pools (`asyncio.to_thread` or ProcessPoolExecutor).
3. **Automatic OpenAPI / Swagger Documentation:** Automatically generates interactive API documentation accessible at `http://127.0.0.1:8000/docs`.

---

### 9.2 Background Jobs and Server-Sent Events (SSE)

Large-scale Data Science benchmarks cannot execute within a standard HTTP request-response cycle without causing browser timeouts. The repository resolves this using a custom asynchronous job architecture (`backend/app/jobs/runner.py`):

```
[Browser Client]               [FastAPI Endpoint]              [Job Runner Worker]
       │                               │                                │
       │─── POST /api/v1/phaseX/run ──>│                                │
       │                               │─── Spawn Async Job Task ──────>│
       │<── Return {"job_id": "..."} ──│                                │ (Executes 3,120 runs)
       │                                                                │
       │─── GET /api/v1/jobs/stream ──>│                                │
       │    (SSE Connection)           │<── Yield Progress (e.g., 42%) ──│
       │<── SSE: data: {"pct": 42} ────│                                │
       │                               │<── Job Completed (100%) ───────│
       │<── SSE: event: complete ──────│                                │
```

* **Job Runner (`app.jobs.runner`):** Tracks background execution status (`pending`, `running`, `completed`, `failed`), logs exceptions, and calculates elapsed time and ETA.
* **Server-Sent Events (`sse-starlette`):** The client establishes a persistent HTTP connection to `/api/v1/jobs/{job_id}/stream`. The server pushes text/event-stream chunks whenever progress updates occur, driving live progress bars and toast notifications in the React UI without polling loops.

---

### 9.3 Complete API Route Registry

Below is the verified registry of all REST endpoints implemented across the 11 controller files in `backend/app/api/v1/endpoints/`:

| API Endpoint | HTTP Method | Router File | Purpose | Input / Payload | Primary Output | Backend Service Function |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `/api/v1/datasets` | `GET` | `datasets.py` | Lists all 8 benchmark datasets | Query: `task_type` | Array of dataset metadata | `dataset_loader.list_datasets()` |
| `/api/v1/datasets/{name}/preview` | `GET` | `datasets.py` | Returns sample rows & column stats | Path: `name` | Head rows, dtypes, nulls | `dataset_loader.get_preview()` |
| `/api/v1/phase1/state` | `GET` | `phase1.py` | Returns current config lock state | None | Lock timestamp, hash | `experiment_config.get_state()` |
| `/api/v1/phase1/lock` | `POST` | `phase1.py` | Locks configuration permanently | None | Lock confirmation | `experiment_config.lock_config()` |
| `/api/v1/phase2/results` | `GET` | `phase2.py` | Fetches clean baseline benchmark | Query: `metric` | Rankings, F1 scores, Friedman | `phase2_benchmark.load_results()` |
| `/api/v1/phase2/run` | `POST` | `phase2.py` | Triggers Phase 2 benchmark run | Background job | Job ID | `phase2_benchmark.run_job()` |
| `/api/v1/phase3/results` | `GET` | `phase3.py` | Fetches perturbation runs | Query: `perturbation` | Parquet aggregations, drops | `phase3_robustness.load_results()` |
| `/api/v1/phase3/run` | `POST` | `phase3.py` | Triggers 3,120 perturbation runs | Background job | Job ID | `phase3_robustness.run_job()` |
| `/api/v1/phase4/analysis` | `GET` | `phase4.py` | Cross-dataset & meta-features | None | Mantel test, FDR table, PCA | `phase4_analysis.load_analysis()` |
| `/api/v1/phase5/recommend` | `POST` | `phase5.py` | Recommends priors for dataset | JSON: dataset or meta-features | Prior probabilities ($P_{	ext{global}}, P_{	ext{sim}}$)| `recommender.recommend()` |
| `/api/v1/phase5/lodo` | `GET` | `phase5.py` | Nested LODO prior evaluation | None | Spearman $ho$, Wilcoxon $p$ | `recommender.get_lodo_results()` |
| `/api/v1/phase6/results` | `GET` | `phase6.py` | 660-row ensemble evaluation grid | Query: `dataset, alpha` | Method comparisons, Wilcoxon | `phase6_ensemble.load_results()` |
| `/api/v1/phase6/interactive`| `POST` | `phase6.py` | Live ensemble weight simulation | JSON: `v_cv, prior, alpha` | Computed weights & predictions | `phase6_ensemble.simulate()` |
| `/api/v1/phase7/status` | `GET` | `phase7.py` | Phase 7 quarantine status | None | SHA256 hashes, read count = 0 | `phase7_eval.get_status()` |
| `/api/v1/jobs` | `GET` | `jobs.py` | Lists recent background jobs | None | Array of active/recent jobs | `runner.list_jobs()` |
| `/api/v1/jobs/{id}/stream`| `GET` | `jobs.py` | Live SSE progress event stream | Path: `id` | SSE text/event-stream chunks | `runner.stream_job()` |
| `/api/v1/user-datasets/upload`| `POST` | `user_datasets.py`| Ingests user-uploaded custom CSV | Multipart form: CSV file | Uploaded dataset metadata & ID | `user_datasets.save_upload()` |
| `/api/v1/user-datasets/{id}/characterize`| `GET` | `user_datasets.py`| Computes meta-features on user CSV | Path: `id` | 9 statistical meta-features | `characterization.profile()` |
| `/api/v1/research/audit` | `GET` | `research.py` | Full cryptographic provenance | None | Commit hash, locked hashes | `research.get_audit_trail()` |
| `/api/v1/literature` | `GET` | `literature.py` | Returns 30-paper survey taxonomy | Query: `category` | Array of structured paper notes | `literature.get_papers()` |

---

<div style="page-break-after: always;"></div>

# Chapter 10 — Frontend: Every Page Explained

The React frontend single-page application is structured into 10 dedicated pages. Below is an exhaustive deep-dive into each page.

---

### 10.1 Global Shell & Navigation

* **Sidebar Navigation:** Displays the application logo, the sequential 7-phase stepper with status indicators (Locked, Not Started, Running, Complete), and quick navigation links to Methodology, Literature, and Settings.
* **TopBar:** Includes breadcrumb navigation, active background job progress pill, a dark/light theme toggle, and keyboard command palette trigger (`Cmd/Ctrl+K`).
* **WCAG 2.1 AA Accessibility:** Features an invisible "Skip to main content" link, visible focus rings, colorblind-safe charts, and "View as Table" data modes.

---

### 10.2 Page-by-Page Deep Dive

```
                                  ┌───────────────────────────┐
                                  │      React Router /       │
                                  │       App Navigation      │
                                  └─────────────┬─────────────┘
                                                │
       ┌──────────────┬────────────────┬────────┴───────┬────────────────┬──────────────┐
       ▼              ▼                ▼                ▼                ▼              ▼
┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐
│  / (Home)    ││  /datasets   ││  /benchmark  ││  /robustness ││  /insights   ││ /recommender │
└──────────────┘└──────────────┘└──────────────┘└──────────────┘└──────────────┘└──────────────┘
       │              │                │                │                │              │
       ▼              ▼                ▼                ▼                ▼              ▼
┌──────────────┐┌──────────────┐┌──────────────┐┌──────────────┐
│  /ensemble   ││  /evidence   ││   /method    ││    /about    │
└──────────────┘└──────────────┘└──────────────┘└──────────────┘
```

---

### Page 1: HomePage (`/`)
* **1. Purpose:** High-level executive dashboard introducing the project pipeline, research questions, and headline empirical findings.
* **2. What I See:**
  * Top banner: Project title and quick-status badges (Validation Complete, 25-Point Checklist Passed).
  * Interactive Pipeline Diagram: Visualizing the 7 research phases from Data Foundation to Held-Out Evaluation.
  * Headline Findings Grid: Summary cards for Findings F1 through F7 with evidence strength tags (Mixed, Inconclusive, Weak).
  * Stat Cards: 8 Datasets, 6 Models, 3,360 Total Benchmark Runs, 0 Test Leakage Reads.
* **3. What the User Does:** Clicks phase nodes in the pipeline diagram to navigate to specific phase pages, or toggles "Demo Mode" to preview cached results.
* **4. What Happens Internally:** On mount, triggers `GET /api/v1/phase1/state` and `GET /api/v1/research/audit` to populate status rings and verification hashes.
* **5. Output Interpretation:** Establishes the scientific context immediately, confirming that the system is fully auditable.
* **6. Walkthrough:** Open `/`, observe that all 7 phases are mapped out, verify that headline findings openly disclose inconclusive results.
* **7. Script for Guide:** *"Prof. Honmane, this is the master research dashboard of RobustSelect. It shows our complete 7-phase research pipeline and immediately presents our core findings with full scientific honesty."*
* **8. Viva Q&As:**
  * *Q: Why are headline findings labeled Inconclusive?* A: Because our empirical tests proved that historical meta-features do not reliably transfer predictive power to unseen datasets.
  * *Q: What does the pipeline diagram show?* A: The strict sequential lifecycle from clean baseline benchmarking to controlled perturbations, prior engine, and hybrid ensemble.
  * *Q: What does Demo Mode do?* A: Allows instant interactive UI inspection using pre-cached JSON results without re-running 3,000+ experiments.

---

### Page 2: DatasetsPage (`/datasets` or `/phase/1`)
* **1. Purpose:** Dataset studio and Phase 1 pre-registration review.
* **2. What I See:**
  * Four tabs: Research Brief, Literature Explorer, Dataset Studio, and Review & Lock.
  * In Dataset Studio: Data table listing all 8 benchmark datasets and 2 unseen datasets.
  * Preview Modal: Sample rows, column data types, missing value percentages, and class distributions.
  * Lock Banner: Indicates that `config/experiment.yaml` is cryptographically locked.
* **3. What the User Does:** Switches between tabs, selects a dataset (e.g., `wine-quality`) to inspect its raw features, and reviews the pre-registered protocol.
* **4. What Happens Internally:** Calls `GET /api/v1/datasets` and `GET /api/v1/datasets/{name}/preview`.
* **5. Output Interpretation:** Verifies dataset provenance, ensuring that all 8 benchmark datasets are real OpenML data with zero synthetic datasets in the locked configuration.
* **6. Walkthrough:** Click "Dataset Studio", click "Preview" on `mushroom`, observe that all 22 features are categorical strings, and note that the Zero-Numeric guard applies here.
* **7. Script for Guide:** *"Here in Phase 1, we inspect our 8 benchmark datasets and 2 held-out unseen datasets. All parameters are pre-registered and cryptographically locked to prevent p-hacking."*
* **8. Viva Q&As:**
  * *Q: Why are `adult` and `letter` listed separately?* A: They are strictly held-out unseen datasets used only to test generalization in Phase 7.
  * *Q: How is data leakage prevented during dataset preview?* A: Previews show raw data only; all scaling and imputation statistics are fitted strictly during execution within training splits.
  * *Q: What is the purpose of the Review & Lock tab?* A: It records the immutable Git commit hash and YAML configuration hash.

---

### Page 3: BenchmarkPage (`/benchmark` or `/phase/2`)
* **1. Purpose:** Displays Phase 2 clean baseline model benchmarks.
* **2. What I See:**
  * Headline Leaderboard: Model rankings on clean data (XGBoost rank 2.25, Random Forest 2.31, SVM 3.12, Decision Tree 4.19, KNN 4.19, Logistic Regression 4.94).
  * Grouped Bar Chart: Validation Macro-F1 across all 8 datasets.
  * Omnibus Statistics Banner: Friedman Chi-Square $Q = 14.00, p = 0.0156$ (Significant).
* **3. What the User Does:** Filters by dataset or metric (Accuracy, Precision, Recall, F1), or triggers a benchmark re-run.
* **4. What Happens Internally:** Calls `GET /api/v1/phase2/results`. If re-run is clicked, sends `POST /api/v1/phase2/run` and opens the SSE job drawer.
* **5. Output Interpretation:** Confirms that tree ensembles (XGBoost, Random Forest) lead on clean data, but all 6 models exhibit statistically distinct baseline capabilities.
* **6. Walkthrough:** Select `wine-quality`; observe that Random Forest achieves 0.82 F1 while Decision Tree achieves 0.78. Notice the Friedman test confirms overall significance.
* **7. Script for Guide:** *"Phase 2 establishes our clean baseline across 240 experimental runs. XGBoost and Random Forest lead, but notice that the Friedman test confirms our candidate models possess statistically distinct baseline performance profiles."*
* **8. Viva Q&As:**
  * *Q: How many total runs make up Phase 2?* A: Exactly 240 runs: 8 datasets $	imes$ 6 algorithms $	imes$ 5 random seeds.
  * *Q: Why is the Friedman test used instead of ANOVA?* A: Because performance metrics across heterogeneous datasets violate normality and variance homogeneity assumptions.
  * *Q: What does a mean rank of 2.25 mean for XGBoost?* A: When models are ranked 1 to 6 on each dataset, XGBoost's average position was 2.25, winning 2.7 fractional first places.

---

### Page 4: RobustnessPage (`/robustness` or `/phase/3`)
* **1. Purpose:** Displays the results of the 3,120 controlled perturbation stress tests.
* **2. What I See:**
  * Perturbation Selector: Tabs for Missing MCAR, Feature Noise, Outliers, and Label Noise.
  * Degradation Curves (Recharts): Line chart plotting Macro-F1 degradation against severity level ($s \in [0.0, 0.30]$).
  * Stability Heatmap: Color-coded grid showing relative drop and AUC degradation per model $	imes$ dataset.
  * Zero-Numeric Notice: Clear banner explaining that `mushroom` and `car-evaluation` are excluded from noise/outlier tests.
* **3. What the User Does:** Switches between corruption types, selects specific datasets, toggles between Relative Drop and Absolute Drop, and hovers over data points to inspect exact drop values.
* **4. What Happens Internally:** Calls `GET /api/v1/phase3/results?perturbation=...`.
* **5. Output Interpretation:** Demonstrates that under extreme outliers, KNN and SVM collapse catastrophically ($F1$ drop $>0.21$), while Decision Tree and XGBoost remain completely flat ($F1$ drop $<0.04$).
* **6. Walkthrough:** Select "Outliers", observe how the orange line (SVM) and amber line (KNN) plummet as severity increases from 0.05 to 0.30, while green (Random Forest) and pink (XGBoost) degrade gracefully.
* **7. Script for Guide:** *"In Phase 3, we subject models to controlled corruptions. Notice this striking finding: under extreme numerical outliers, KNN and SVM collapse completely because Euclidean distances distort, while tree models remain virtually immune."*
* **8. Viva Q&As:**
  * *Q: Why does KNN collapse under outliers?* A: KNN relies on Euclidean distance. A single feature distorted by $5\sigma$ dominates the distance metric, making neighbor queries meaningless.
  * *Q: Why are Decision Trees immune to outliers?* A: Decision tree split rules rely strictly on rank order ($x_j > 	ext{threshold}$), completely ignoring numerical magnitude.
  * *Q: Where were perturbations applied?* A: Strictly to the training split; validation and test splits remained completely clean.

---

### Page 5: InsightsPage (`/insights` or `/phase/4`)
* **1. Purpose:** Cross-dataset robustness analysis, meta-feature exploration, and statistical hypothesis testing.
* **2. What I See:**
  * Meta-Features Table: 9 summary statistics computed across all 8 benchmark datasets.
  * 2D PCA Projection: Visualizing dataset proximities in meta-feature space (PC1 = 46.4%, PC2 = 21.7%).
  * Mantel Test Card: $r = -0.2117, p = 0.4239$, prominently displaying an **Honesty Warning Badge**.
  * 204 Univariate Tests Table: Sortable table with permutation $p$-values and Benjamini-Hochberg adjusted $q$-values.
* **3. What the User Does:** Sorts the FDR table by adjusted $p$-value, inspects the single significant hit (Random Forest under label noise vs. imbalance ratio), and reviews the Mantel test sensitivity analysis.
* **4. What Happens Internally:** Calls `GET /api/v1/phase4/analysis`.
* **5. Output Interpretation:** Shows that dataset summary statistics **do not** predict algorithm degradation behavior (Mantel $p > 0.40$), disproving the naive meta-learning hypothesis.
* **6. Walkthrough:** Open the page, point out the Mantel test result, show that only 1 of 204 correlation tests survived FDR correction, and explain the Leave-One-Dataset-Out sensitivity check.
* **7. Script for Guide:** *"Phase 4 investigates whether dataset characteristics can predict model degradation. The Mantel test yielded $r = -0.2117, p = 0.4239$. This proves that datasets with similar summary statistics do not exhibit similar robustness profiles."*
* **8. Viva Q&As:**
  * *Q: What does the Mantel test measure?* A: It measures the correlation between the pairwise meta-feature distance matrix and the pairwise algorithm degradation distance matrix.
  * *Q: Why is Benjamini-Hochberg correction necessary?* A: Because testing 204 hypotheses at $lpha=0.05$ would produce approximately 10 false positive discoveries by pure random chance.
  * *Q: What was the only test that survived FDR?* A: Random Forest degradation under label noise correlates monotonically with class imbalance ratio ($ho = 1.0000, p_{	ext{adj}} = 0.0102$).

---

### Page 6: RecommenderPage (`/recommender` or `/phase/5`)
* **1. Purpose:** On-the-fly model prior recommendation for custom user datasets and Phase 5 knowledge base inspection.
* **2. What I See:**
  * Drag-and-Drop CSV Upload Box: Accepts any custom tabular CSV.
  * Target Column Selector Dropdown: Populated dynamically after file parsing.
  * Prior Recommendation Radar / Bar Chart: Displays recommended model weights under $P_{	ext{global}}, P_{	ext{sim}}$, and $P_{	ext{blend}}$.
  * Nearest Neighbor Cards: Shows the 3 most similar benchmark datasets with Euclidean distance and weight.
* **3. What the User Does:** Uploads a CSV (e.g., `valid_sample.csv`), selects the target column, and views the generated Bayesian prior weights.
* **4. What Happens Internally:** Sends `POST /api/v1/user-datasets/upload`, calls `characterization.profile()`, queries the knowledge base, and returns prior distributions.
* **5. Output Interpretation:** Provides an actionable prior distribution over candidate models based on dataset geometry and historical robustness profiles.
* **6. Walkthrough:** Upload a test CSV, select the target, observe the system extract 9 meta-features, identify nearest benchmark datasets, and output recommended model weights.
* **7. Script for Guide:** *"Phase 5 turns our research knowledge base into an operational tool. A user can upload any new CSV; the engine characterizes its meta-features and outputs recommended Bayesian model priors."*
* **8. Viva Q&As:**
  * *Q: What is the difference between $P_{	ext{global}}$ and $P_{	ext{sim}}$?* A: $P_{	ext{global}}$ is the average historical robustness across all datasets; $P_{	ext{sim}}$ weights historical profiles by distance to the 3 nearest neighbor datasets.
  * *Q: Did $P_{	ext{sim}}$ outperform $P_{	ext{global}}$ in evaluation?* A: No, Nested LODO evaluation showed $P_{	ext{sim}}$ achieved $ho = 0.1884$ vs $P_{	ext{global}} = 0.1306$, but the Wilcoxon test yielded $p_{	ext{Holm}} = 0.7500$ (no significant difference).
  * *Q: Why is confidence capped at Low?* A: Because our empirical tests proved that nearest-neighbor similarity does not reliably improve recommendation quality over a global average.

---

### Page 7: EnsemblePage (`/ensemble` or `/phase/6`)
* **1. Purpose:** Interactive studio for the Phase 6 Adaptive Hybrid Ensemble and empirical comparison across Methods M1 through M5.
* **2. What I See:**
  * Interactive Shrinkage Slider ($lpha \in [0.0, 1.0]$): Dynamically shifts weight between local CV ($lpha=0$) and historical prior ($lpha=1$).
  * Dynamic Weight Allocation Chart: Stacked bar chart showing model weights updating in real time.
  * 660-Row Evaluation Grid: Filterable table comparing M1 (Best Single), M2 (Equal Weight), M3 (CV-Weighted), M4 (Prior Only), and M5 (Adaptive Hybrid).
  * Inferential Wilcoxon Results Banner: Displays $W = 5.0, p_{	ext{raw}} = 0.1562, p_{	ext{Holm}} = 0.3281$ for M5 vs. M3.
* **3. What the User Does:** Adjusts the $lpha$ slider to observe weight redistribution; filters conditions by perturbation or severity level.
* **4. What Happens Internally:** Calls `GET /api/v1/phase6/results`. Interactive slider triggers client-side linear shrinkage re-calculation via `frontend/src/lib/weights.ts`.
* **5. Output Interpretation:** Directly proves that while M5 achieves high validation F1 ($0.8096$), it does not outperform CV-weighted ensemble M3 ($0.8117$), demonstrating that local validation is the primary driver of performance.
* **6. Walkthrough:** Drag $lpha$ from 0.0 to 1.0; observe how model weights transition from validation-driven to prior-driven. Review the Wilcoxon table confirming the pre-registered verdict.
* **7. Script for Guide:** *"This is Phase 6, our Adaptive Ensemble Studio. We combine real-time cross-validation with historical Bayesian priors using shrinkage factor $lpha$. As shown in our Wilcoxon test table, combining priors provides no statistically significant gain over validation weighting alone."*
* **8. Viva Q&As:**
  * *Q: What formula governs the ensemble weights?* A: $w_i \propto (1 - lpha) \hat{v}_i + lpha p_i$, where $\hat{v}$ is temperature-scaled softmax of validation scores and $p$ is the Bayesian prior.
  * *Q: What was the frozen $lpha^*$ chosen by Nested LODO?* A: $lpha^* = 0.25$ in 5 folds, $lpha^* = 0.75$ in 2 folds, and $lpha^* = 0.0$ in 1 fold.
  * *Q: Why does Method 3 beat Method 5?* A: Because local out-of-fold cross-validation on the actual corrupted data captures dataset-specific nuances that historical cross-dataset priors cannot predict.

---

### Page 8: EvidencePage (`/evidence` or `/phase/7`)
* **1. Purpose:** Cryptographic audit trail, 25-point automated verification checklist, and Phase 7 quarantine disclosures.
* **2. What I See:**
  * Automated Checklist Grid: 25 green `[PASS]` badges confirming data parity, zero test leakage, and mathematical constraints.
  * SHA-256 Hash Seals: Displays hashes for Phase 7 plan, amendments, and configuration version `acddc2117502`.
  * Quarantine Disclosure Banner: Transparently states that Phase 7 test evaluation was not completed and remains sealed in quarantine with `test_read_counter = 0`.
* **3. What the User Does:** Reviews audit records, verifies SHA-256 checksums, and clicks "Run Verification Checklist" to execute live verification.
* **4. What Happens Internally:** Calls `GET /api/v1/research/audit` and `GET /api/v1/phase7/status`.
* **5. Output Interpretation:** Provides ironclad proof of academic integrity and zero data leakage.
* **6. Walkthrough:** Point out the 25 passed checklist assertions, show that `test_read_counter` is strictly 0, and review the Git commit provenance.
* **7. Script for Guide:** *"Phase 7 provides our cryptographic evidence and integrity checklist. Every single assertion—from zero test leakage to rank sum correctness—is verified by automated tests."*
* **8. Viva Q&As:**
  * *Q: What does `test_read_counter = 0` signify?* A: It guarantees that test partition files were never loaded or inspected during any model training or weight selection phase.
  * *Q: Why are Phase 7 test runs sealed in quarantine?* A: A partial run was initiated but sealed without metric inspection to prevent post-hoc bias. All headline figures are validation-only.
  * *Q: What do the SHA-256 hashes prove?* A: They prove that our experimental plan and configuration were frozen before results were computed and have not been altered.

---

### Page 9: MethodologyPage (`/method`)
* **1. Purpose:** Comprehensive technical documentation detailing mathematical formulations, algorithms, and experimental protocols.
* **2. What I See:**
  * Structured documentation sections: Inductive Bias, Perturbation Mathematics, Probability Calibration, Linear Shrinkage, Non-Parametric Statistics, and Leakage Guards.
  * LaTeX mathematical formula blocks and algorithm pseudocode.
* **3. What the User Does:** Reads detailed explanations of formulas, copies LaTeX equations, and inspects algorithmic definitions.
* **4. What Happens Internally:** Static client-side rendering with KaTeX mathematical typography.
* **5. Output Interpretation:** Serves as the interactive mathematical reference manual for the platform.
* **6. Walkthrough:** Scroll to the Linear Shrinkage section; show the mathematical formulation connecting temperature scaling to hybrid weights.
* **7. Script for Guide:** *"The Methodology page documents all mathematical formulas, non-parametric statistical tests, and leakage prevention protocols implemented across our platform."*
* **8. Viva Q&As:**
  * *Q: Why is temperature scaling ($	au = 0.25$) used on validation scores?* A: To prevent uniform weight distributions by sharpening the contrast between high-performing and low-performing models.
  * *Q: How is the Zero-Numeric guard formulated?* A: Datasets with zero numerical features bypass continuous perturbations and are logged as N/A.
  * *Q: What is the benefit of KaTeX rendering?* A: It ensures mathematical formulas match standard scientific literature standards.

---

### Page 10: AboutPage (`/about`)
* **1. Purpose:** Academic credits, project background, team disclosures, and literature references.
* **2. What I See:**
  * Project Title & Student Team Credits: Hrishikesh Adep, Abhishek Jadhav, Adhiraj Patil, Abhay Gunjal.
  * Faculty Supervision Credit: Prof. Nilam Honmane.
  * AI-Assistance Academic Disclosure: Transparent disclosure that Claude Code and Antigravity were used for test suite generation, CSS refactoring, and documentation drafting.
  * Literature Survey Link: Button navigating to the 30-paper literature explorer.
* **3. What the User Does:** Reviews team roles, inspects AI transparency disclosures, and explores cited literature papers.
* **4. What Happens Internally:** Calls `GET /api/v1/literature` to load paper metadata.
* **5. Output Interpretation:** Complies fully with institutional ethics and academic transparency standards.
* **6. Walkthrough:** Open the page, point out the supervisor and team credits, and highlight the ethical AI-assistance disclosure.
* **7. Script for Guide:** *"This page provides our team credits under the guidance of Prof. Nilam Honmane, along with our transparent academic disclosure of development tools."*
* **8. Viva Q&As:**
  * *Q: How was AI assistance utilized?* A: For writing unit test suites, refactoring Tailwind CSS components, and drafting documentation templates. All empirical data, statistical tests, and interpretations were independently verified.
  * *Q: How many papers are surveyed?* A: Exactly 30 peer-reviewed papers spanning 7 research categories.
  * *Q: Where can faculty review the literature taxonomy?* A: On this page and via the Literature Explorer tab in Phase 1.

---


<div style="page-break-after: always;"></div>

# Chapter 11 — Understanding Actual Results

This chapter walks through the empirical findings produced by the benchmark. All numbers, rankings, $p$-values, and test statistics quoted below are extracted directly from `results/report_all.md` and underlying Parquet tables.

---

### 11.1 Phase 2: Clean Baseline Benchmark Findings

Across the 240 clean baseline runs (8 datasets $	imes$ 6 models $	imes$ 5 seeds), algorithms exhibited statistically distinct baseline performance profiles:

| Algorithm | Mean Rank (Clean) | Fractional Wins | Mean Validation Macro-F1 | Empirical Baseline Role |
| :--- | :--- | :--- | :--- | :--- |
| **XGBoost** | **2.25** | **2.7** | **0.8272** | Top baseline performer |
| **Random Forest** | **2.31** | **2.2** | **0.8231** | Close second baseline |
| **SVM (RBF)** | **3.12** | **1.7** | **0.7927** | Solid non-linear baseline |
| **Decision Tree** | **4.19** | **0.2** | **0.7873** | Moderate single-tree baseline |
| **KNN** | **4.19** | **1.2** | **0.7567** | Moderate instance baseline |
| **Logistic Regression**| **4.94** | **0.2** | **0.7569** | Linear baseline |

#### Inferential Friedman Omnibus Test:
* Chi-Square $\chi_F^2 = 14.00, 	ext{df} = 5, p = 0.0156$.
* Because $p < 0.05$, we reject the null hypothesis of equal baseline performance. Tree ensembles (XGBoost, Random Forest) significantly outperform linear and distance-based baselines on clean tabular data.
* Sum of mean ranks equals $21.00$ and total wins sum to $8.0$, confirming exact mathematical consistency across the 8 datasets.

---

### 11.2 Phase 3: Robustness Degradation Profiles

The 3,120 active perturbation runs revealed that algorithm degradation is strictly dependent on the mathematical type of corruption introduced:

| Perturbation Type | Best Performing Algorithm | Mean Relative Drop | Worst Performing Algorithm | Mean Relative Drop | Key Mathematical Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Extreme Outliers** | **XGBoost** | **0.0285** | **KNN** | **0.2179** | Distance metric distortion in KNN; tree rank-order invariance |
| **Label Noise** | **Random Forest** | **0.0320** | **Decision Tree** | **0.0804** | Single trees overfit noisy labels; bagging cancels out mislabeled leaves |
| **Feature Noise** | **XGBoost** | **0.0090** | **KNN** | **0.0338** | Gaussian noise blurs local instance boundaries |
| **Missing MCAR** | **Logistic Regression** | **0.0136** | **Decision Tree** | **0.0345** | Median imputation restores linear trends effectively |

#### Striking Contrast: Outliers vs. Distance & Margin Models
Under $30\%$ outlier injection:
* **KNN** Macro-F1 degrades by an average of **$0.1470$ absolute ($0.2179$ relative)**.
* **SVM (RBF)** degrades by **$0.1329$ absolute ($0.2141$ relative)**.
* In contrast, **XGBoost** degrades by only **$0.0195$ absolute ($0.0285$ relative)**, and **Decision Tree** degrades by only **$0.0262$ absolute ($0.0458$ relative)**.
* *Post-Hoc Significance:* 7 algorithm pairs are statistically distinguishable under outliers (KNN vs Decision Tree, KNN vs Random Forest, KNN vs XGBoost, SVM vs Decision Tree, SVM vs Random Forest, SVM vs XGBoost, and Logistic Regression vs XGBoost; all $p_{	ext{adj}} < 0.05$).

---

### 11.3 Phase 4: Cross-Dataset Degradation & Meta-Feature Findings

Phase 4 evaluated whether historical degradation patterns correlate across datasets and whether dataset meta-features can predict robust algorithms.

#### Finding 1: Concordance is Perturbation-Dependent
* **Outlier Concordance:** Kendall's $W = 0.5206, Q = 15.62, p = 0.0080$ (Significant). Outlier robustness rankings transfer reliably across datasets.
* **Label Noise Concordance:** Kendall's $W = 0.2714, Q = 10.86, p = 0.0543$ (Inconclusive after Holm correction, $p_{	ext{Holm}} = 0.1629$).
* **Feature Noise Concordance:** Kendall's $W = 0.1905, Q = 5.71, p = 0.3350$ (Inconclusive).
* **Missing MCAR Concordance:** Kendall's $W = 0.0701, Q = 2.80, p = 0.7302$ (Inconclusive).
* *Conclusion:* There is **no universal robustness ranking**. Algorithm robustness must be evaluated conditionally per perturbation type.

#### Finding 2: Disproving the Similarity Hypothesis (The Mantel Test)
* **Hypothesis:** Datasets that are close to each other in meta-feature space will exhibit similar algorithm degradation profiles.
* **Test Result:** Two-tailed permutation test across 10,000 permutations yielded **$r = -0.2117, p = 0.4239$**.
* **Sensitivity Check:** Across an alternative unstandardized distance formulation, $r = -0.4034, p = 0.1564$.
* *Conclusion:* In both formulations, $p > 0.15$. There is **no statistical evidence** that dataset summary statistics predict algorithm degradation behavior under stress.

#### Finding 3: The Single FDR Hit
Across 204 univariate correlation tests corrected via Benjamini-Hochberg FDR at $q=0.05$, exactly **one test** met statistical significance:
* **Random Forest degradation under label noise vs. class imbalance ratio:** $ho = +1.0000, p_{	ext{perm}} = 0.0001, p_{	ext{adj}} = 0.0102$.
* Leave-One-Dataset-Out sensitivity testing confirmed that $ho$ remained exactly $1.0000$ across all 8 folds, even when the most extreme dataset (`wine-quality`, imbalance $68.10$) was dropped ($p = 0.0004$).
* *Scientific Verdict:* Flagged as exploratory and correlational. 203 of 204 tests showed no relationship ($p_{	ext{adj}} > 0.80$).

---

### 11.4 Phase 5: Bayesian Prior Knowledge Base Evaluation

Phase 5 evaluated whether pre-computed historical robustness profiles provide useful priors for a new dataset under an 8-fold Nested Leave-One-Dataset-Out (LODO) protocol:

| Prior Recommendation Formulation | Mean Spearman $ho$ | Mean Kendall $	au$ | Top-1 Accuracy | Top-2 Accuracy | Wilcoxon $p_{	ext{Holm}}$ vs. $P_{	ext{global}}$ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Random Guessing (Theoretical)** | $0.0000$ | $0.0000$ | $16.7\%$ | $33.3\%$ | — |
| **$P_{	ext{global}}$ (Dataset-Agnostic Average)**| **$+0.1306$** | **$+0.0881$** | **$14.3\%$** | **$35.7\%$** | Ground Reference |
| **$P_{	ext{sim}}$ ($k=3$ Nearest Neighbors)** | **$+0.1884$** | **$+0.1398$** | **$28.6\%$** | **$35.7\%$** | $p = 0.7500$ (Inconclusive) |
| **$P_{	ext{blend}}$ (Nested LODO $\lambda^*$)** | **$+0.1898$** | **$+0.1262$** | **$21.4\%$** | **$39.3\%$** | $p = 0.7500$ (Inconclusive) |
| **Oracle Upper Bound (Actual Ranking)** | $+1.0000$ | $+1.0000$ | $100.0\%$ | $100.0\%$ | — |

* **Empirical Verdict:** While $P_{	ext{sim}}$ and $P_{	ext{blend}}$ achieve slightly higher mean Spearman correlations ($+0.1884$ and $+0.1898$) than global prior $P_{	ext{global}}$ ($+0.1306$), they won only 5 of 8 folds. Under the pre-registered decision rule (requiring $\ge 6/8$ fold wins and $p < 0.05$), the Wilcoxon test yielded $p_{	ext{Holm}} = 0.7500$.
* *Conclusion:* There is **no evidence that dataset similarity weighting improves upon a global historical average prior**.

---

### 11.5 Phase 6: Adaptive Hybrid Ensemble Empirical Results

Phase 6 evaluated whether combining historical Bayesian priors with real-time validation cross-validation via linear shrinkage ($M5$) outperforms standard baselines across all 660 experimental conditions:

| Method ID | Method Description | Unweighted Mean Macro-F1 (660 Conditions) | Wins vs. M5 | Ties vs. M5 | Losses vs. M5 | Paired Wilcoxon $W$ | Raw $p$-value | Holm-Adjusted $p$-value | Scientific Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** | **Best Single (CV)** | 0.7898 | 2 | 0 | 6 | 6.00 | 0.1094 | 0.3281 | Inconclusive |
| **M2** | **Equal Weight** | 0.8023 | 1 | 0 | 7 | 3.00 | 0.0391 | 0.1562 | Inconclusive |
| **M3** | **CV-Weighted ($lpha=0$)** | **0.8117** | **5** | **1** | **2** | **5.00** | **0.1562** | **0.3281** | **Inconclusive** |
| **M4** | **Historical Prior ($lpha=1$)**| 0.7978 | 4 | 0 | 4 | 16.00 | 0.8438 | 0.8438 | Inconclusive |
| **M5** | **Adaptive Hybrid ($lpha^*$)**| **0.8096** | — | — | — | — | — | — | Pre-registered Hybrid |

#### Secondary Comparison: Perturbed-Only Conditions (520 Conditions, Severity $>0$):
* **M3 (CV-Weighted):** $0.8088$
* **M5 (Adaptive Hybrid):** $0.8062$
* **M2 (Equal Weight):** $0.7955$
* **M1 (Best Single CV):** $0.7870$
* **M4 (Historical Prior):** $0.7926$

#### Critical Research Findings (F5, F6, F7):
1. **F5 (Adaptive Ensemble vs. Baselines):** Method 5 ($0.8096$) outperforms Best Single ($0.7898$) on 6 of 8 datasets and Equal Weight ($0.8023$) on 7 of 8 datasets. However, after Holm-Bonferroni correction, neither difference achieves statistical significance ($p_{	ext{Holm}} = 0.3281$ and $0.1562$).
2. **F6 (Value of Historical Prior):** Method 3 (local cross-validation only, $lpha=0$) achieves a marginally higher Macro-F1 ($0.8117$) than Method 5 ($0.8096$, difference of $-0.0021$, Wilcoxon $W = 5.0, p_{	ext{Holm}} = 0.3281$). This proves that **local cross-validation on corrupted training data provides the primary discriminative signal**; historical priors do not add significant predictive value.
3. **F7 (Profile-Informed vs. Agnostic Priors):** When provided with ground-truth corruption types, the profile-informed ensemble achieved $0.8113$ vs. $0.8096$ for the agnostic ensemble (a negligible difference of $+0.0017$).

---

### 11.6 Phase 7: Sealed Quarantine Status and Generalization

In strict accordance with the mandatory disclosures in `README.md` and `results/phase7/quarantine/`:
* **Test Evaluation Not Completed:** A partial evaluation of 820 of 950 conditions was initiated and sealed in quarantine with SHA-256 hashes (`phase7_plan.hash`).
* **Zero Metric Inspection:** No test split performance metric was unblinded or inspected.
* **Integrity Guard:** The test loader guard counter remained strictly `test_read_counter = 0`.
* All headline findings in this project represent **validation split evaluations**.

---

<div style="page-break-after: always;"></div>

# Chapter 12 — Research Literature, Limitations, and Contribution

This chapter reviews the 30 foundational research papers embedded in `backend/app/api/v1/endpoints/literature.py`, analyzes research gaps, and details how this project addresses them.

---

### 12.1 Taxonomy of the 30 Research Papers

The project literature survey spans 30 peer-reviewed papers categorized into 7 thematic domains:
1. **Data Quality & Preprocessing (P01–P05):** Taxonomies of real-world flaws, imputation pipelines, and label/feature noise formalizations.
2. **Robustness of Classification Algorithms (P06–P10):** Studies examining the noise tolerance of Random Forests, SVM margin stability, and regularized XGBoost.
3. **Meta-Learning & Algorithm Selection (P11–P14):** Foundational frameworks from Rice (1976) to modern AutoML and meta-feature taxonomies.
4. **Ensemble Methods (P15–P18):** Theoretical error bounds of bagging, boosting, stacking, and dynamic classifier selection.
5. **Knowledge Bases & Transfer Learning (P19–P21):** Case-based reasoning and structured knowledge bases for model recommendation.
6. **Benchmark Methodology (P22–P25):** Statistical hygiene, non-parametric testing (Demšar, 2006), and leakage prevention.
7. **Related Systems & AutoML (P26–P30):** Auto-WEKA, Auto-sklearn, FLAML, and TPOT.

---

### 12.2 Research Gap Analysis & Project Response Matrix

Below is the comparative synthesis mapping literature gaps to our experimental design:

| Paper ID & Citation | Key Finding / Main Work | Reported Limitation / Research Gap | How This Project Goes Beyond | Experimental Evaluation Method |
| :--- | :--- | :--- | :--- | :--- |
| **P01** (Data Quality Survey, 2021) | Taxonomy of ML data quality problems | Does not systematically quantify degradation across algorithms | Quantifies degradation across 6 model families and 4 corruption types with controlled severity | 3,120 active runs; absolute & relative drop curves |
| **P03** (Systematic Noise Study, 2019) | Noise injection framework for label & feature noise | Evaluated only 3 algorithms across 5 small datasets | Expands to 6 distinct algorithm families across 8 diverse benchmark datasets | Repeated 5-seed grid; stratified 60/20/20 splits |
| **P06** (RF Label Noise, 2021) | RF theoretical noise tolerance mechanisms | Evaluated label noise only; excluded missingness and outliers | Full 4-perturbation taxonomy applied across all 6 model families | Direct comparison of RF vs. DT vs. XGBoost under outliers & noise |
| **P08** (Robustness Meta-Analysis, 2022) | Correlated dataset properties with robustness | Built no operational meta-learning or ensemble component | Constructs an empirical knowledge base and adaptive hybrid ensemble engine | Phase 5 Bayesian prior engine & Phase 6 shrinkage ensemble |
| **P11** (Meta-Learning Survey, 2022) | Survey of meta-learning for algorithm selection | Treats data quality as static; ignores dynamic data degradation | Treats corruption type and severity as first-class meta-features | Condition-aware prior recommendations ($P_{	ext{global}}, P_{	ext{sim}}$) |
| **P12** (Rice to AutoML, 2019) | Theoretical algorithm selection frameworks | Assumes static algorithm selection; no dynamic re-weighting | Dynamic condition-aware soft-voting ensemble re-weighting | Linear shrinkage formulation $w_i \propto (1-lpha)\hat{v}_i + lpha p_i$ |
| **P15** (Ensemble Survey, 2021) | Comprehensive review of ensemble architectures | Disconnected from data quality and robustness considerations | Directly conditions ensemble member weights on data quality resilience | Evaluates M1 through M5 across 660 conditions |
| **P19** (AutoML Knowledge Bases, 2021) | Knowledge bases for AutoML warm-starting | General AutoML; lacks perturbation-specific stress structures | Structured knowledge base explicitly tracking severity and drop | 624 condition rows in Parquet format |
| **P22** (Benchmark Critique, 2020) | Statistical flaws in published ML benchmarks | Does not address perturbation or stress-testing protocols | Implements pre-registered configuration, frozen hashes, and zero test leakage | 25-point automated verification checklist in `main.py` |
| **P24** (Statistical Testing, 2019) | Recommends non-parametric tests (Demšar, 2006) | Did not evaluate repeated seed variance in hierarchical benchmarks | Implements Friedman omnibus, Kendall's W, and Holm-corrected Wilcoxon tests | Multi-level significance testing with bootstrap CIs |
| **P27** (Auto-sklearn, 2019) | SOTA AutoML via Bayesian optimization & meta-learning | Meta-features ignore data corruption and data quality state | Compares general meta-features against condition-specific robustness profiles | Mantel test disproving meta-feature correlation |

---

### 12.3 What This Project Genuinely Contributes to Data-Centric AI

In contemporary machine learning literature, negative and inconclusive results are severely under-reported due to publication bias. This project makes three crucial contributions:
1. **Debunking the Meta-Feature Heuristic:** Practitioners frequently assume that calculating summary statistics (skewness, kurtosis, correlation) allows automated systems to select robust models. Our Mantel test ($r = -0.2117, p = 0.4239$) proves empirically that summary statistics do not correlate with model degradation behavior.
2. **Establishing the Primacy of Local Validation:** We demonstrate that an ensemble weighted by 3-fold cross-validation on the corrupted training data ($M3, F1 = 0.8117$) marginally outperforms complex Bayesian historical prior weighting ($M5, F1 = 0.8096$). Local validation captures dataset-specific nuances that cross-dataset historical profiles cannot.
3. **A Reusable, Leakage-Free Benchmark Framework:** Providing an open-source, fully auditable platform where researchers can stress-test new tabular classifiers under reproducible, standardized corruptions.

---


<div style="page-break-after: always;"></div>

# Chapter 13 — Critical Code Review and Improvement Opportunities

As an objective technical mentor and reviewer, this chapter provides a rigorous assessment of the codebase, categorizing findings into confirmed bugs, potential experimental risks, and recommended engineering improvements.

---

### 13.1 Confirmed Codebase Issues

#### 1. The Missing `statsmodels` Dependency in `requirements.txt`
* **Evidence:** In `backend/app/services/phase4_analysis.py` (line 28) and `backend/tests/test_phase4_analysis.py` (line 19), the code executes:
  ```python
  from statsmodels.stats.multitest import multipletests
  ```
  However, `requirements.txt` contains only:
  ```
  fastapi, sqlmodel, uvicorn, sse-starlette, aiofiles, pydantic,
  pydantic-settings, PyYAML, pandas, numpy, scikit-learn, scipy,
  pyarrow, openml, xgboost, python-multipart, pytest, pytest-asyncio, httpx
  ```
* **Impact:** In a fresh environment where a user runs `pip install -r requirements.txt`, executing `python main.py --serve` or running Phase 4 analysis immediately crashes with:
  ```
  ModuleNotFoundError: No module named 'statsmodels'
  ```
* **Root Cause:** In `PROJECT_BRIEF.md` (section 3), `statsmodels` was explicitly listed in the tech stack specification, but the developer inadvertently omitted it when compiling `requirements.txt`.
* **Recommended Fix (Do not apply without user authorization):** Append `statsmodels>=0.14.0` to `requirements.txt`.

---

### 13.2 Potential Risks and Experimental Limitations

#### 1. Low Statistical Power Due to Small Dataset Sample Size ($N=8$)
* **Risk:** Non-parametric Wilcoxon signed-rank tests evaluated across $N=8$ benchmark datasets possess limited statistical power. The minimum possible two-sided $p$-value achievable with 8 non-zero signed ranks is:
  $$p_{\min} = rac{1}{2^7} = rac{1}{128} pprox 0.0078125$$
  Consequently, subtle true effect sizes cannot be reliably distinguished from statistical noise, increasing the risk of Type II errors (failing to detect a real improvement).
* **Mitigation:** Future expansions should scale the knowledge base from 8 to 50+ OpenML datasets.

#### 2. Platt Sigmoid Calibration Variance on Small Datasets (`sonar`)
* **Risk:** In Phase 6, Support Vector Machines are calibrated using 3-fold Platt scaling (`CalibratedClassifierCV`) on the training split. On small datasets such as `sonar` ($N=208$, training partition $N_{	ext{train}} pprox 124$), each fold contains only $\sim 41$ instances.
* **Empirical Anomaly:** Table 1 in Phase 6 reveals that calibrated SVM Macro-F1 on `sonar` collapsed from $0.7709$ to $0.5265$ (a massive drop of $-0.2444$), whereas uncalibrated hard-label F1 remained high. Logistic parameter estimation on small, noisy validation folds can severely distort posterior probabilities.
* **Recommendation:** Implement Isotonic Regression or non-parametric Venn-Abers calibration for datasets with $N < 500$.

#### 3. Reliance on Synthetic Noise vs. Natural Corruptions
* **Risk:** The project models data degradation using synthetic operators (MCAR missingness, additive Gaussian noise, extreme outliers, random class flips). While mathematically precise, real-world data corruptions often feature non-random patterns, such as Missing Not At Random (MNAR) or heteroscedastic noise.
* **Defense:** Synthetic perturbations are essential to establish controlled, reproducible causality with known ground-truth baselines.

---

### 13.3 Recommended Fixes and Future Enhancements

| Finding Classification | Specific Issue / Area | Concrete Recommended Action | Priority |
| :--- | :--- | :--- | :--- |
| **Confirmed Problem** | Missing dependency | Add `statsmodels>=0.14.0` to `requirements.txt` | **High** |
| **Potential Risk** | Small sample size ($N=8$) | Expand benchmark to 30+ OpenML tabular datasets | **Medium** |
| **Potential Risk** | Small-fold SVM calibration | Add sample size check before applying 3-fold Platt scaling | **Medium** |
| **Recommended Improvement** | Dataset shift types | Add covariate shift and concept drift simulation operators | **Low** |
| **Future Enhancement** | Tabular deep learning | Benchmark TabNet and FT-Transformer against XGBoost | **Low** |

---

<div style="page-break-after: always;"></div>

# Chapter 14 — Demonstration and Viva Preparation

This chapter provides comprehensive, professional preparation materials for your final project demonstration and faculty oral examination.

---

### 14.1 One-Minute Elevator Pitch

> *"Good morning, Prof. Honmane and committee members. In real-world applications, machine learning data is rarely pristine—it suffers from missing values, sensor noise, outliers, and mislabeled instances. When data degrades, the model that was best on clean benchmark data often collapses, while a more rugged model holds its ground.*
> 
> *Our project, **Adaptive Model Selection Under Data Quality Variations**, investigates whether historical knowledge of how algorithms degrade can be used to dynamically select or weight models on new datasets. We built a standardized benchmark evaluating 6 candidate algorithms across 8 datasets, 4 perturbation types, and 4 severity levels over 3,360 experimental runs.*
> 
> *Our primary scientific contribution is a rigorous, honest empirical benchmark: we demonstrated that tree ensembles maintain high robustness against outliers while distance models collapse, disproved the common assumption that dataset summary statistics predict model degradation (Mantel $p = 0.4239$), and established that real-time cross-validation on corrupted data provides a more reliable weighting signal than historical priors."*

---

### 14.2 Five-Minute Comprehensive Presentation Script

1. **Problem Motivation (1 min):**
   *"In academic machine learning, model selection is typically conducted on clean datasets. However, once deployed into production—such as industrial IoT or healthcare—data quality deteriorates. Different mathematical algorithms have different failure modes: a single extreme outlier can destroy K-Nearest Neighbors because Euclidean distances distort, but leaves Decision Trees unaffected because split points depend only on rank order. Selecting a single static model based on clean data is fundamentally unreliable."*

2. **Research Questions & Pre-Registration (1 min):**
   *"We formulated six pre-registered research questions centered on whether algorithm degradation patterns can be captured in a meta-learning knowledge base and transferred to new datasets. All parameters, datasets, random seeds, and split ratios were pre-registered and cryptographically locked in `config/experiment.yaml` to ensure complete scientific integrity and prevent post-hoc bias."*

3. **Experimental Methodology (1 min):**
   *"We evaluated 6 classifier families: Logistic Regression, KNN, Decision Tree, Random Forest, RBF SVM, and XGBoost across 8 OpenML reference datasets. In Phase 2, we established clean baselines across 240 runs. In Phase 3, we injected 4 controlled corruptions—Missing Completely at Random, Gaussian Feature Noise, Extreme Outlier Injection, and Label Flipping—across 4 severity levels and 5 random seeds, completing 3,120 active perturbation runs. Crucially, perturbations were applied strictly to training splits, while validation and test splits remained clean."*

4. **The Adaptive Hybrid Ensemble (1 min):**
   *"In Phase 6, we designed an Adaptive Hybrid Ensemble ($M5$). It computes out-of-fold validation scores from 3-fold cross-validation on the corrupted training split, normalizes them via temperature-scaled softmax, and combines them with historical Bayesian robustness priors using an adjustable shrinkage factor $lpha$. Under an 8-fold Nested Leave-One-Dataset-Out protocol, we evaluated 660 experimental conditions comparing our hybrid approach against four baseline strategies."*

5. **Empirical Results & Academic Honesty (1 min):**
   *"Our empirical findings provide important negative results for Data-Centric AI. First, our Mantel test ($r = -0.2117, p = 0.4239$) proves that dataset summary statistics do not predict degradation behavior. Second, our Wilcoxon signed-rank tests ($p_{	ext{Holm}} = 0.3281$) revealed that combining historical priors ($0.8096$ F1) does not statistically outperform validation cross-validation alone ($0.8117$ F1). Rather than concealing this, our platform openly reports these findings, establishing that local validation is the primary driver of performance."*

---

### 14.3 Complete Frontend Demonstration Script

Follow this exact click-by-click sequence during your live presentation:

1. **Step 1: Application Startup**
   * Open PowerShell and run: `python main.py --serve`
   * Open the browser to `http://127.0.0.1:8000`.
   * **Say:** *"We are launching our unified research platform, which serves our FastAPI backend and React frontend on a single port."*

2. **Step 2: HomePage (`/`)**
   * Point to the pipeline stepper and headline findings badges.
   * **Say:** *"This is our master overview. Notice that our findings are tagged with evidence strength. Finding F4 is marked Inconclusive and Finding F3 is marked Correlational, reflecting our commitment to honest reporting."*

3. **Step 3: DatasetsPage (`/datasets`)**
   * Click "Datasets" in the sidebar. Click the "Dataset Studio" tab.
   * Click "Preview" on `wine-quality` (numeric) and `mushroom` (categorical).
   * **Say:** *"Here in Phase 1, we inspect our 8 benchmark datasets. Notice that `mushroom` has 0 numerical columns; our runner enforces an automated Zero-Numeric Guard that safely bypasses continuous noise for this dataset."*

4. **Step 4: RobustnessPage (`/robustness`)**
   * Click "Robustness" in the sidebar. Click the "Outliers" perturbation tab.
   * Select `wine-quality` and hover over the curves.
   * **Say:** *"In Phase 3, we observe how models degrade. Under extreme outliers, notice how KNN (amber) and SVM (orange) collapse sharply, while Random Forest (green) and XGBoost (pink) remain completely stable."*

5. **Step 5: InsightsPage (`/insights`)**
   * Click "Insights" in the sidebar. Point to the Mantel test card.
   * **Say:** *"Phase 4 tests whether dataset meta-features predict degradation. Our Mantel test yielded $r = -0.2117, p = 0.4239$, disproving the hypothesis that similar datasets degrade similarly."*

6. **Step 6: RecommenderPage (`/recommender`)**
   * Click "Recommender". Upload `scratch/valid_sample.csv` and select `target`.
   * **Say:** *"A user can upload any new CSV. The system extracts its meta-features in real time and queries our knowledge base to output recommended model weights."*

7. **Step 7: EnsemblePage (`/ensemble`)**
   * Click "Ensemble". Drag the $lpha$ slider from 0.0 to 1.0.
   * Point to the Wilcoxon significance table below the chart.
   * **Say:** *"In Phase 6, we interactively blend local validation with historical priors. As our Wilcoxon test table proves ($p_{	ext{Holm}} = 0.3281$), historical priors do not add significant predictive value over validation cross-validation alone."*

8. **Step 8: EvidencePage (`/evidence`)**
   * Click "Evidence". Point to the 25 green `[PASS]` badges and `test_read_counter = 0`.
   * **Say:** *"Finally, Phase 7 provides our cryptographic audit trail and automated 25-point integrity checklist, confirming zero test data leakage."*

---

### 14.4 40 Comprehensive Viva Questions and Answers

#### Category A: Project Motivation & Research Problem
1. **Q: What is the core problem your project investigates?**
   * **A:** Traditional model selection relies on clean benchmark data. In reality, data deteriorates in production. We investigate how different algorithms degrade under controlled data quality variations and whether historical robustness knowledge can guide model selection.
2. **Q: What does 'Adaptive Model Selection' mean?**
   * **A:** Dynamically adjusting algorithm choice or ensemble weights based on observed dataset characteristics and corruption conditions, rather than deploying one fixed model permanently.
3. **Q: Why is this work classified as Data-Centric AI?**
   * **A:** Model-centric AI holds data fixed and iterates on complex architectures. Data-centric AI systematically varies and evaluates data quality as the primary experimental variable.
4. **Q: Why not just clean the data instead of changing the model?**
   * **A:** In automated pipelines and IoT systems, data cleaning (e.g., imputation or outlier removal) is imperfect and can introduce synthetic bias. Using intrinsically robust models provides essential fault tolerance.

#### Category B: Datasets & Preprocessing
5. **Q: Why did you choose these specific 8 benchmark datasets?**
   * **A:** To provide diverse sample sizes (208 to 8,124), feature counts (4 to 64), feature types (strictly numeric to strictly categorical), and class imbalance ratios (1.03 to 68.1).
6. **Q: What are the two unseen datasets and how were they handled?**
   * **A:** `adult` and `letter`. They were strictly quarantined and never loaded during training, meta-feature correlation testing, or prior knowledge base construction.
7. **Q: How did you strictly prevent data leakage during preprocessing?**
   * **A:** All imputers, one-hot encoders, and standard scalers were fitted exclusively on the 60% training partition, and then used to transform validation and test partitions.
8. **Q: Why are Decision Trees and Random Forests left unscaled?**
   * **A:** Tree split algorithms evaluate single-feature inequalities ($x_j > 	heta$), which depend strictly on rank order and are completely invariant to monotonic transformations like standard scaling.
9. **Q: Why was median imputation chosen over mean imputation?**
   * **A:** The median is robust to extreme outliers, whereas the sample mean is heavily distorted by extreme values.

#### Category C: Perturbation Engine
10. **Q: What are the 4 controlled perturbations implemented?**
    * **A:** Missing Completely at Random (MCAR), Additive Gaussian Feature Noise, Extreme Outlier Injection ($\pm 5\sigma$), and Label Flipping.
11. **Q: Why was pollution applied only to the training set?**
    * **A:** Models must learn from corrupted training data, but their generalization capability must be judged against clean ground truth. Corrupting the test set would reward models that predict noise patterns.
12. **Q: What is the Zero-Numeric Guard?**
    * **A:** An automated check that skips Gaussian noise and outlier injections on purely categorical datasets (`mushroom`, `car-evaluation`) where numerical operations are mathematically undefined.
13. **Q: Why is label noise capped at 20% while others reach 30%?**
    * **A:** In multiclass classification, randomly flipping $>20\%$ of training labels destroys the class boundary structure and leads to severe label collapse.
14. **Q: How is perturbation reproducibility guaranteed?**
    * **A:** Every perturbation uses a unique, deterministic random seed based on `(dataset, perturbation, severity, repeat_seed)`, and all modified cell indices are recorded in an audit log.

#### Category D: Machine Learning Algorithms
15. **Q: Why do K-Nearest Neighbors and SVM collapse under extreme outliers?**
    * **A:** Both rely on geometric distance. A single outlier positioned $5\sigma$ away drastically inflates Euclidean distances, corrupting nearest-neighbor sets and pushing SVM margin hyperplanes off course.
16. **Q: Why are Random Forests highly resilient to label noise?**
    * **A:** Random Forest averages predictions across 100 decorrelated trees. Random label flips affect only isolated leaves in a small fraction of bootstrap trees; ensemble averaging cancels out these localized errors.
17. **Q: Why did single Decision Trees collapse under label noise?**
    * **A:** An individual tree without ensemble averaging attempts to fit every training instance, creating isolated branches that memorize mislabeled instances.
18. **Q: What algorithm performed best on clean baseline data?**
    * **A:** XGBoost achieved the best mean rank ($2.25$) and highest mean validation Macro-F1 ($0.8272$), closely followed by Random Forest ($2.31$, $0.8231$).
19. **Q: What is Platt Scaling and why was it applied to SVM?**
    * **A:** Standard SVM outputs uncalibrated margin distances. Platt scaling fits a logistic sigmoid via 3-fold cross-validation on the training set to produce calibrated posterior class probabilities required for soft voting.

#### Category E: Adaptive Selection & Ensembles
20. **Q: What are the 5 model selection strategies compared in Phase 6?**
    * **A:** M1 (Best Single by CV), M2 (Equal Weight Ensemble), M3 (CV-Weighted Ensemble), M4 (Prior-Only Ensemble), and M5 (Adaptive Hybrid Ensemble).
21. **Q: Explain the mathematical formula for the Adaptive Hybrid Ensemble (M5).**
    * **A:** $w_i \propto (1 - lpha) \hat{v}_i + lpha p_i$, where $\hat{v}_i$ is the temperature-scaled softmax of out-of-fold cross-validation Macro-F1, $p_i$ is the Bayesian robustness prior, and $lpha \in [0, 1]$ is the shrinkage factor.
22. **Q: What does the shrinkage factor $lpha$ control?**
    * **A:** $lpha = 0$ relies $100\%$ on local validation data (Method 3); $lpha = 1$ relies $100\%$ on historical robustness priors (Method 4); intermediate values represent a Bayesian balance.
23. **Q: How was $lpha^*$ chosen without data leakage?**
    * **A:** Via Nested Leave-One-Dataset-Out (LODO) optimization: $lpha^*$ was selected strictly based on the performance across the other 7 datasets, leaving the evaluated dataset completely untouched.
24. **Q: What was the primary conclusion regarding Method 5 vs. Method 3?**
    * **A:** Method 3 (validation-only weighting, $F1 = 0.8117$) marginally outperformed Method 5 ($F1 = 0.8096$). Paired Wilcoxon testing yielded $p_{	ext{Holm}} = 0.3281$, proving that historical priors provide no statistically significant benefit over local validation cross-validation.

#### Category F: Statistical Analysis & Hypothesis Testing
25. **Q: Why is Macro-F1 preferred over accuracy?**
    * **A:** Macro-F1 weights all classes equally, preventing majority classes in highly imbalanced datasets (e.g., `wine-quality` with $68:1$ imbalance) from masking complete classification failure on minority classes.
26. **Q: What did the Mantel test evaluate and what was the result?**
    * **A:** It evaluated whether pairwise dataset meta-feature distance correlates with algorithm degradation distance. The result was $r = -0.2117, p = 0.4239$, indicating no statistical relationship.
27. **Q: What is Benjamini-Hochberg FDR and where was it used?**
    * **A:** A multiple-comparison correction controlling false discoveries. Used in Phase 4 across 204 univariate correlation tests; exactly 1 test survived at $q < 0.05$.
28. **Q: What was the only correlation test that survived FDR correction?**
    * **A:** Random Forest degradation under label noise correlates strictly monotonically with class imbalance ratio ($ho = +1.0000, p_{	ext{adj}} = 0.0102$).
29. **Q: Why did you use the Wilcoxon signed-rank test instead of a paired $t$-test?**
    * **A:** Performance differences across distinct datasets violate normality assumptions; the non-parametric Wilcoxon test relies only on rank order.
30. **Q: Why is Holm-Bonferroni correction necessary for post-hoc tests?**
    * **A:** When testing multiple pairwise hypotheses simultaneously, the probability of at least one false positive increases rapidly. Holm-Bonferroni step-down correction controls the family-wise error rate.

#### Category G: Software Architecture & Engineering
31. **Q: How is the backend organized?**
    * **A:** Built with FastAPI, structured into `core` (settings, database), `models` (Pydantic/SQLModel schemas), `services` (scientific benchmark logic), `perturb` (corruption engine), and `api/v1` (11 endpoint controllers).
32. **Q: Why does the system use Parquet files alongside SQLite?**
    * **A:** SQLite stores relational metadata and application logs; Parquet provides high-performance columnar storage and exact numerical precision for massive experiment arrays (e.g., 3,120 runs).
33. **Q: How does the system handle long-running experiment execution without browser timeouts?**
    * **A:** An asynchronous job runner (`runner.py`) executes jobs in background threads and streams live percentage progress updates to the browser via Server-Sent Events (SSE).
34. **Q: What technology powers the frontend?**
    * **A:** React 18, Vite, TypeScript (strict mode), Tailwind CSS, Recharts for data visualization, and Zustand for global state management.

#### Category H: Defending Negative Findings & Academic Integrity
35. **Q: Your proposed adaptive ensemble did not beat validation weighting. Is your project a failure?**
    * **A:** Absolutely not. In scientific research, a rigorously verified negative result that disproves flawed assumptions is just as valuable as a positive result. We proved that historical meta-features do not reliably transfer and that local validation cross-validation is the primary driver of performance.
36. **Q: How do you know your results are not the product of a coding bug?**
    * **A:** Our codebase includes 116 automated pytest tests and an automated 25-point verification checklist (`main.py --check`) verifying rank sums, exact cell counts, data parity, and zero test leakage.
37. **Q: Why did you not unblind and evaluate the Phase 7 test split?**
    * **A:** To maintain strict scientific integrity. When partial runs were executed, they were sealed in quarantine with SHA-256 hashes without inspecting metrics to ensure zero post-hoc parameter manipulation.
38. **Q: What was the cause of the `ModuleNotFoundError: No module named 'statsmodels'` error?**
    * **A:** `statsmodels` was imported in `phase4_analysis.py` for `multipletests`, but was inadvertently omitted from `requirements.txt`.
39. **Q: What are the primary limitations of this benchmark?**
    * **A:** Small sample size ($N=8$ datasets) limiting Wilcoxon statistical power, reliance on synthetic rather than natural corruptions, and 3-fold Platt calibration instability on small datasets.
40. **Q: What are the top directions for future work?**
    * **A:** Expanding the knowledge base to 50+ datasets, testing tabular deep learning models (TabNet), and incorporating active learning to selectively query clean labels when high label noise is detected.

---

### 14.5 Master Technical Glossary (A to Z)

* **Adaptive Model Selection:** Dynamically choosing or weighting algorithms based on observed data quality and statistical properties.
* **AUC Degradation ($	ext{AUC}_{	ext{deg}}$):** Normalized area under the performance drop curve across corruption severities; measures cumulative vulnerability.
* **Benjamini-Hochberg (BH) Procedure:** A step-up statistical procedure controlling the False Discovery Rate among multiple hypothesis tests.
* **CalibratedClassifierCV:** Scikit-learn meta-estimator that maps raw classifier outputs into well-calibrated posterior probabilities using Platt scaling or isotonic regression.
* **Data-Centric AI:** An engineering paradigm prioritizing systematic improvement, evaluation, and profiling of dataset quality over model architecture tuning.
* **Data Leakage:** Inadvertent contamination of training data with information from validation or test splits.
* **Friedman Test:** A non-parametric omnibus test comparing three or more paired algorithms across multiple datasets.
* **Holm-Bonferroni Method:** A uniformly more powerful step-down variant of the Bonferroni correction controlling family-wise error rate.
* **Inductive Bias:** The inherent mathematical assumptions made by an algorithm to predict outputs for unobserved inputs.
* **Kendall's Concordance Coefficient ($W$):** A non-parametric statistic measuring ranking agreement across multiple judges or datasets ($0 \le W \le 1$).
* **Leave-One-Dataset-Out (LODO):** A meta-learning evaluation protocol where an entire dataset is held out while the system is trained on all remaining datasets.
* **Macro-Averaged F1 ($F1_{	ext{macro}}$):** The unweighted arithmetic mean of F1-scores across all target classes.
* **Mantel Test:** A permutation test calculating correlation between two distance matrices.
* **Missing Completely at Random (MCAR):** Missingness whose probability is entirely independent of observed or unobserved variables.
* **Platt Scaling:** Logistic regression fitted on classifier decision margins to produce calibrated class probabilities.
* **Soft Voting:** An ensemble technique that averages predicted posterior class probabilities across base classifiers.
* **StrictPipeline:** Custom preprocessor that guarantees transformers are fitted strictly on training data.
* **Wilcoxon Signed-Rank Test:** A non-parametric paired difference test comparing two related algorithms across matched datasets.
* **Zero-Numeric Guard:** Safety check that skips continuous noise and outlier injections on purely categorical datasets.

---

### 14.6 Quick Revision Cheat Sheet

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       ROBUSTSELECT REVISION CHEAT SHEET                     │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. RESEARCH CORE:                                                           │
│    * Title: Adaptive Model Selection Under Data Quality Variations          │
│    * Domain: Data-Centric AI, Robustness, Meta-Learning, Ensembles          │
│    * Core Question: Can historical robustness guide model selection?        │
├─────────────────────────────────────────────────────────────────────────────┤
│ 2. BENCHMARK FOUNDATION:                                                    │
│    * 8 KB Datasets: wine-quality, mushroom, churn, glass, sonar, optdigits, │
│                     banknote, car-evaluation (6 numeric, 2 categorical)     │
│    * 2 Unseen Datasets: adult, letter (strictly held out in quarantine)     │
│    * 6 Models: Logistic Regression, KNN, Decision Tree, Random Forest,      │
│                SVM (RBF), XGBoost                                           │
│    * 4 Perturbations: Missing MCAR, Gaussian Noise, Outliers, Label Noise   │
│    * 5 Seeds: [42, 123, 456, 789, 1001] | Split: 60% Train / 20% Val / 20% │
├─────────────────────────────────────────────────────────────────────────────┤
│ 3. PRIMARY EMPIRICAL FINDINGS:                                              │
│    * Clean Winner: XGBoost (Rank 2.25, F1 0.8272) > Random Forest (2.31)    │
│    * Outliers: Trees immune (drop < 0.04); KNN & SVM collapse (drop > 0.21) │
│    * Label Noise: Random Forest most robust (0.032); Decision Tree collapses│
│    * Meta-Features: Mantel test r = -0.2117, p = 0.4239 (NO correlation!)   │
│    * Single FDR Hit: RF label noise vs. imbalance ratio (rho=1.0, p=0.0102) │
│    * Prior LODO: P_sim (0.1884) does NOT beat P_global (0.1306, p=0.7500)   │
│    * Ensemble F5 vs M3: M3 CV-only (0.8117) marginally beats M5 (0.8096,    │
│      Wilcoxon W=5.0, p_Holm=0.3281 -> INCONCLUSIVE)                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ 4. ARCHITECTURE & CODE:                                                     │
│    * main.py --serve: Starts FastAPI backend + React frontend on :8000      │
│    * main.py --check: Runs 25-point automated verification checklist        │
│    * Missing Package: statsmodels was missing from requirements.txt         │
│    * Test Leakage: Strictly 0 (test_read_counter = 0, headline = val only)  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

<div style="page-break-after: always;"></div>

# Chapter 15 — Master Study Plan

To prepare thoroughly and independently for your presentation and viva, follow this 5-day structured revision schedule.

---

### 15.1 5-Day Study Schedule

* **Day 1: Theoretical Foundations & Motivation (Chapters 1 & 2)**
  * Review the customer churn illustrative example.
  * Master the definitions of inductive bias, MCAR, and non-parametric statistics.
  * Practice explaining why KNN collapses under outliers while Decision Trees do not.
* **Day 2: Architecture & Workflow (Chapters 3 & 4)**
  * Study the repository tree and review the File Responsibility Matrix.
  * Trace the 14-stage execution sequence from startup to UI rendering.
  * Memorize what `main.py --serve` and `main.py --check` do.
* **Day 3: Datasets & Perturbations (Chapters 5 & 6)**
  * Memorize the 8 benchmark datasets and the 2 categorical-only datasets.
  * Understand the Zero-Numeric Guard and why perturbations apply to train splits only.
  * Review how data leakage is strictly prevented via `StrictPipeline`.
* **Day 4: Models, Metrics & Results (Chapters 7, 8, & 11)**
  * Study the Adaptive Hybrid Ensemble formula: $w_i \propto (1-lpha)\hat{v}_i + lpha p_i$.
  * Understand the Friedman test ($Q=14.00$) and the Mantel test ($r=-0.2117, p=0.4239$).
  * Practice explaining why Method 3 ($0.8117$) marginally beats Method 5 ($0.8096$).
* **Day 5: Viva Preparation & Live Demo Practice (Chapters 10, 13, & 14)**
  * Practice the 1-minute elevator pitch and 5-minute presentation out loud.
  * Step through all 10 frontend pages in your browser following the demonstration script.
  * Test yourself on the 40 viva questions and answers.

---

### 15.2 Independent Student Mastery Checklist

Before entering your project defense, verify that you can answer "YES" to all of the following:

- [ ] I can explain what "Adaptive Model Selection Under Data Quality Variations" means without reading notes.
- [ ] I can list all 6 candidate algorithms and explain their vulnerability to outliers and label noise.
- [ ] I can name the 8 benchmark datasets and identify which 2 have zero numerical features.
- [ ] I can explain why Macro-F1 is the primary metric instead of accuracy.
- [ ] I can write down the linear shrinkage formula used in Phase 6 from memory.
- [ ] I can explain the Mantel test result ($r = -0.2117, p = 0.4239$) and what it disproved.
- [ ] I can explain why Method 5 did not statistically beat Method 3, and why this is an honest scientific finding.
- [ ] I can demonstrate every page of the web application live without assistance.
- [ ] I can explain why `test_read_counter = 0` guarantees zero test data leakage.
- [ ] I can explain the `statsmodels` dependency issue and where it appears in `phase4_analysis.py`.

---
