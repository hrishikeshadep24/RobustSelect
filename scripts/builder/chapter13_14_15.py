# scripts/builder/chapter13_14_15.py
"""Chapter 13, Chapter 14, and Chapter 15 content."""

CHAPTER_13_14_15 = """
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
  $$p_{\min} = \frac{1}{2^7} = \frac{1}{128} \approx 0.0078125$$
  Consequently, subtle true effect sizes cannot be reliably distinguished from statistical noise, increasing the risk of Type II errors (failing to detect a real improvement).
* **Mitigation:** Future expansions should scale the knowledge base from 8 to 50+ OpenML datasets.

#### 2. Platt Sigmoid Calibration Variance on Small Datasets (`sonar`)
* **Risk:** In Phase 6, Support Vector Machines are calibrated using 3-fold Platt scaling (`CalibratedClassifierCV`) on the training split. On small datasets such as `sonar` ($N=208$, training partition $N_{\text{train}} \approx 124$), each fold contains only $\sim 41$ instances.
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
   *"In Phase 6, we designed an Adaptive Hybrid Ensemble ($M5$). It computes out-of-fold validation scores from 3-fold cross-validation on the corrupted training split, normalizes them via temperature-scaled softmax, and combines them with historical Bayesian robustness priors using an adjustable shrinkage factor $\alpha$. Under an 8-fold Nested Leave-One-Dataset-Out protocol, we evaluated 660 experimental conditions comparing our hybrid approach against four baseline strategies."*

5. **Empirical Results & Academic Honesty (1 min):**
   *"Our empirical findings provide important negative results for Data-Centric AI. First, our Mantel test ($r = -0.2117, p = 0.4239$) proves that dataset summary statistics do not predict degradation behavior. Second, our Wilcoxon signed-rank tests ($p_{\text{Holm}} = 0.3281$) revealed that combining historical priors ($0.8096$ F1) does not statistically outperform validation cross-validation alone ($0.8117$ F1). Rather than concealing this, our platform openly reports these findings, establishing that local validation is the primary driver of performance."*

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
   * Click "Ensemble". Drag the $\alpha$ slider from 0.0 to 1.0.
   * Point to the Wilcoxon significance table below the chart.
   * **Say:** *"In Phase 6, we interactively blend local validation with historical priors. As our Wilcoxon test table proves ($p_{\text{Holm}} = 0.3281$), historical priors do not add significant predictive value over validation cross-validation alone."*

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
   * **A:** Tree split algorithms evaluate single-feature inequalities ($x_j > \theta$), which depend strictly on rank order and are completely invariant to monotonic transformations like standard scaling.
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
    * **A:** $w_i \propto (1 - \alpha) \hat{v}_i + \alpha p_i$, where $\hat{v}_i$ is the temperature-scaled softmax of out-of-fold cross-validation Macro-F1, $p_i$ is the Bayesian robustness prior, and $\alpha \in [0, 1]$ is the shrinkage factor.
22. **Q: What does the shrinkage factor $\alpha$ control?**
    * **A:** $\alpha = 0$ relies $100\%$ on local validation data (Method 3); $\alpha = 1$ relies $100\%$ on historical robustness priors (Method 4); intermediate values represent a Bayesian balance.
23. **Q: How was $\alpha^*$ chosen without data leakage?**
    * **A:** Via Nested Leave-One-Dataset-Out (LODO) optimization: $\alpha^*$ was selected strictly based on the performance across the other 7 datasets, leaving the evaluated dataset completely untouched.
24. **Q: What was the primary conclusion regarding Method 5 vs. Method 3?**
    * **A:** Method 3 (validation-only weighting, $F1 = 0.8117$) marginally outperformed Method 5 ($F1 = 0.8096$). Paired Wilcoxon testing yielded $p_{\text{Holm}} = 0.3281$, proving that historical priors provide no statistically significant benefit over local validation cross-validation.

#### Category F: Statistical Analysis & Hypothesis Testing
25. **Q: Why is Macro-F1 preferred over accuracy?**
    * **A:** Macro-F1 weights all classes equally, preventing majority classes in highly imbalanced datasets (e.g., `wine-quality` with $68:1$ imbalance) from masking complete classification failure on minority classes.
26. **Q: What did the Mantel test evaluate and what was the result?**
    * **A:** It evaluated whether pairwise dataset meta-feature distance correlates with algorithm degradation distance. The result was $r = -0.2117, p = 0.4239$, indicating no statistical relationship.
27. **Q: What is Benjamini-Hochberg FDR and where was it used?**
    * **A:** A multiple-comparison correction controlling false discoveries. Used in Phase 4 across 204 univariate correlation tests; exactly 1 test survived at $q < 0.05$.
28. **Q: What was the only correlation test that survived FDR correction?**
    * **A:** Random Forest degradation under label noise correlates strictly monotonically with class imbalance ratio ($\rho = +1.0000, p_{\text{adj}} = 0.0102$).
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
* **AUC Degradation ($\text{AUC}_{\text{deg}}$):** Normalized area under the performance drop curve across corruption severities; measures cumulative vulnerability.
* **Benjamini-Hochberg (BH) Procedure:** A step-up statistical procedure controlling the False Discovery Rate among multiple hypothesis tests.
* **CalibratedClassifierCV:** Scikit-learn meta-estimator that maps raw classifier outputs into well-calibrated posterior probabilities using Platt scaling or isotonic regression.
* **Data-Centric AI:** An engineering paradigm prioritizing systematic improvement, evaluation, and profiling of dataset quality over model architecture tuning.
* **Data Leakage:** Inadvertent contamination of training data with information from validation or test splits.
* **Friedman Test:** A non-parametric omnibus test comparing three or more paired algorithms across multiple datasets.
* **Holm-Bonferroni Method:** A uniformly more powerful step-down variant of the Bonferroni correction controlling family-wise error rate.
* **Inductive Bias:** The inherent mathematical assumptions made by an algorithm to predict outputs for unobserved inputs.
* **Kendall's Concordance Coefficient ($W$):** A non-parametric statistic measuring ranking agreement across multiple judges or datasets ($0 \le W \le 1$).
* **Leave-One-Dataset-Out (LODO):** A meta-learning evaluation protocol where an entire dataset is held out while the system is trained on all remaining datasets.
* **Macro-Averaged F1 ($F1_{\text{macro}}$):** The unweighted arithmetic mean of F1-scores across all target classes.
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
  * Study the Adaptive Hybrid Ensemble formula: $w_i \propto (1-\alpha)\hat{v}_i + \alpha p_i$.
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
"""
print("Chapter 13, 14, and 15 module ready.")
