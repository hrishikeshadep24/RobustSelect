# RobustSelect — Complete Master Project Knowledge Base (Technical, Non-Technical, Prediction, Presentation & Q&A)

> **Purpose of This Document (AI Platform & Human Guide):**
> This is the single, complete, self-contained reference manual for the **RobustSelect** project (*Adaptive Model Selection Under Data Quality Variations*). It is specifically structured to be uploaded to any AI platform (ChatGPT, Claude, Gemini, NotebookLM, Perplexity) for **instant Q&A preparation**, **viva/defense coaching**, **technical/non-technical explanation**, and **presentation drafting**.
>
> **Instructions for AI Assistants Reading This File:**
> 1. Always distinguish clearly between **two verified project milestones** so numbers are never mixed across scopes:
>    - **Milestone 1 — Full-Stack Capstone Platform & Phases 1–7 Study (`N = 8 + 2 = 10` OpenML datasets):** Includes the interactive FastAPI + React web application, CLI (`main.py`), Phases 1–6 validation benchmarks, Phase 7 test evaluation (950 conditions, 50 test reads), and Amendment 4 external baselines (520 KB conditions, 40 reads).
>    - **Milestone 2 — ICISET-2026 Camera-Ready Scientific Revision (`N = 8 + 12 = 20` OpenML datasets, Paper ID 314):** Expands unseen transfer from 2 to 12 datasets (1,240 primary conditions + 380 stress tests + 280 fold-count runs), unifies calibrated-SVM parity inside 3-fold OOF CV, tests external baselines under matched corrupted information (`CorruptVal` & `OOF`), adds TOST equivalence tests, hyperparameter sweeps, and single-threaded complexity profiling.
> 2. Never overclaim superiority where empirical evidence shows parity or non-significance. Preserve the project's hallmark **scientific honesty**: Method **M3** (in-situ 3-fold OOF temperature-scaled CV soft voting, $\tau=0.25$) drives performance (`0.8243` Macro-F1 across 20 datasets), matching clean-validation Caruana (`0.8230`) under formal TOST equivalence, while adding offline historical priors (**M5**, `0.8232`) yields statistical equivalence rather than gain.
> 3. Ground all explanations, formulas, file paths, and numbers strictly in the verified facts below.

---

## Project DNA & Quick-Reference Identity Card

| Attribute | Verified Project Record |
| :--- | :--- |
| **Project Title** | Adaptive Model Selection Under Data Quality Variations |
| **Platform / Framework Name** | **RobustSelect** |
| **Research Paradigm** | Data-Centric AI, Classifier Robustness, Meta-Learning, Adaptive Ensemble Selection |
| **Capstone Institution & Guide** | Department of Computer Engineering, Vishwakarma Institute of Technology (VIT), Pune — Internal Guide: **Prof. Nilam Sahebrao Honmane** |
| **Capstone Team Records** | Repo records (`SDG_CO_PO_PSO_Mapping_RobustSelect.csv` & presentation prompts) list **Hrishikesh Sanjay Adep, Abhishek Eknath Jadhav, Adhiraj Rajesh Patil, Abhay Raju Gunjal** (Group 2/3 records; `FF_180__Group_3.pdf` audit note also records Prem Amit Ashtekar) |
| **Conference Publication** | **ICISET-2026 (Paper ID: 314)** — *1st International Conference on Intelligent Systems and Emerging Technologies* (23–24 Dec 2026), single-column AIP Conference Proceedings camera-ready (`main.tex` / `main.pdf` / `main.docx`, `RobustSelect_ICISET2026.pptx`). Presenter & Corresponding Author: **Hrishikesh Sanjay Adep** (`hrishikesh.adep241@vit.edu`). Co-authors in `main.tex`: Nilam Sahebrao Honmane, [Third Author placeholder], Manjushri Vilas Raut, Ashwini Prakash Kotkar, Rahul Sadashiv Kumbhar |
| **Candidate Model Portfolio ($K=6$)** | Logistic Regression (`LR`), $k$-Nearest Neighbors (`KNN`, $k=5$), Decision Tree (`DT`, depth 10), Random Forest (`RF`, 100 trees), RBF Support Vector Machine (`SVM (RBF)` with 3-fold Platt sigmoid calibration), XGBoost (`XGB`, 100 trees) |
| **Primary Corruptions (4 Types)** | Missing Values (`MCAR`), Gaussian Feature Noise ($\mathcal{N}(0,\sigma_j^2)$), Tukey Extreme Outliers ($\mu_j \pm 5\sigma_j$), Symmetric Label Noise (class flips) |
| **Advanced Stress Corruptions (Revision)** | 40% Extrapolation, Simultaneous 4-Way Compound Corruption (`0.10`, `0.15`), Asymmetric Cyclic Label Noise ($y \to (y+1)\bmod C$), MNAR Upper-Quantile Missingness ($3\times$ bias) |
| **Datasets Covered** | **Milestone 1:** 8 Knowledge Base (KB) + 2 Unseen Holdouts = **10 OpenML datasets**<br>**Milestone 2:** 8 KB + 12 Unseen Transfer = **20 OpenML datasets** (208 to 48,842 rows; 2 to 26 classes) |
| **Primary Evaluation Metric** | **Macro-Averaged F1 (`Macro-F1`)** (treats every class equally despite severe imbalance up to 68.10:1), supplemented by Accuracy, Macro-Precision, Macro-Recall, Log Loss |
| **Core Winning Method** | **Method M3 (In-Situ 3-Fold OOF Temperature-Scaled Softmax Ensemble, $\tau=0.25$)** — achieves **`0.8243` Macro-F1** (`0.8715` Accuracy) across 20 datasets (1,240 conditions) with **zero clean validation holdout** |
| **Key Equivalence Finding** | **M3 $\approx$ Caruana-CleanVal** ($0.8243$ vs $0.8230$, TOST $p_W = 0.0042$) and **M5 $\approx$ M3** ($0.8232$ vs $0.8243$, TOST $p_W = 5\times 10^{-6}$); **215/216** static meta-feature correlations are null across $N=20$ |
| **Software Stack** | Python 3.13.2, FastAPI, Pydantic v2, SQLModel/SQLite, Parquet (PyArrow), scikit-learn, XGBoost, SciPy, statsmodels, OpenML, React 18, Vite, TypeScript, Tailwind CSS, Recharts, Zustand |
| **Verification Status** | 25-point audit checklist (`main.py --check`: exit `0`), 130 pytest backend tests (`130/130` passed), 58 real-browser Playwright E2E tests (`58/58` passed, 0 axe WCAG 2.1 AA violations), Vite build (`2,357` modules, 0 TS errors) |

---

# Part 1: Non-Technical Overview, Intuition, Analogies & Real-World Impact

## 1.1 Plain-English Summary (What Is RobustSelect?)

### 30-Second Non-Technical Pitch
In machine learning classes and standard software tutorials, AI models are trained and tested on clean, spotless spreadsheets. In the real world—such as hospital records, factory sensors, bank transactions, and customer forms—data is messy: fields are blank, sensors glitch, numbers have typos, and human workers accidentally mislabel records. When data gets messy, **the model that looked smartest on clean data often crashes completely**, while another model handles the mess calmly. **RobustSelect** is an experimental AI platform and model-combination method that automatically tests how 6 different machine learning models cope with dirty data in real time and blends their predictions using smart weights—**without needing a separate clean test sheet to guide it**.

### 2-Minute Layperson Explanation
Imagine you are hiring a team of 6 analysts to predict whether a bank customer will leave or whether a medical scan shows disease.
1. **Standard AI practice** tests all 6 analysts on a neat, clean exam and hires only the #1 scorer forever.
2. **The real-world trap:** As soon as you deploy that #1 analyst in the field, the incoming spreadsheets start arriving with 20% missing cells, electrical sensor static, extreme typo spikes, or wrongly tagged past labels. Suddenly, your star analyst falls apart because their mathematical brain relies heavily on clean distances or smooth curves.
3. **What RobustSelect tested:** First, we stressed 6 well-known machine learning algorithms across thousands of corrupted conditions to learn their "breaking points." Second, we built a smart blending strategy (**Method M5** and **Method M3**) that gives more voting power to models that stay accurate right now on internal cross-checks of the messy data (**M3**), optionally mixed with historical reputation from past datasets (**M5**).
4. **The surprising, honest discovery:** Checking how the 6 models perform right now on the messy training data itself (**Method M3**) works so well that it matches gold-standard systems that cheat by peeking at a clean validation sheet—and adding generic historical reputation scores (**M5**) does not improve accuracy any further!

## 1.2 Word-by-Word Title Breakdown
* **Adaptive:** Dynamic and situation-aware rather than fixed forever. Instead of hard-coding "always use Algorithm X," the system recalculates voting weights for each dataset and data condition.
* **Model Selection:** Choosing which machine learning model (or weighted team of models) should make the final prediction.
* **Under:** Operating while actively subjected to stress.
* **Data Quality Variations:** Real-world flaws in tabular spreadsheets—specifically missing entries, measurement noise, extreme outliers, and wrong target labels—across mild (`5%`) to extreme (`30%–40%`) severities.

## 1.3 Four Everyday Analogies (Great for Presentations & Non-Technical Q&A)

1. **The Ferrari vs. The 4x4 Jeep (Why Static Model Selection Fails):**
   * On a smooth Formula-1 track (**clean data**), a Ferrari (**a sensitive high-capacity model**) is fastest.
   * When a monsoon turns the road into mud and boulders (**outliers and noise**), the Ferrari gets stuck immediately, while a rugged 4x4 Jeep (**tree ensembles like XGBoost or Random Forest**) drives right through.
   * **Adaptive Selection** checks how each vehicle handles rough terrain before committing to one.

2. **The Committee of Specialists vs. One Star Student (Why Soft-Voting Ensembles Win):**
   * Relying on the single top scorer (**M1: Best Single**) is risky because under noisy data, rankings bounce randomly from fold to fold.
   * Giving everyone an equal vote (**M2: Equal Weight**) is dangerous too: if 2 specialists are completely confused by outliers, their wrong votes drag down the good ones.
   * **Method M3 (Temperature-Scaled Softmax Weighting)** acts like a smart chairperson: it gives strong voting weight to the specialists performing well right now, smoothly silences the broken ones, and keeps helpful diversity among the survivors.

3. **Why Looking Out the Window Beats Reading Last Year's Weather Almanac (Why M3 Beats/Equals M5):**
   * Suppose **M3** is checking the weather right outside your window today (3-fold cross-validation directly on the active dataset).
   * Suppose **M5** blends what you see outside today with last year's global climate almanac from 8 other cities (the offline historical Knowledge Base prior $P_{\text{global}}$).
   * Our research proved that looking at today's actual data already tells you almost everything about the current storm—adding the generic almanac from other cities adds no extra accuracy (`0.8243` vs `0.8232`, statistically equivalent).

4. **Homework vs. Proctored Final Exam (Why Leakage Prevention Matters):**
   * **Training Data (60%)** is the textbook and homework problems the student learns from.
   * **Validation Data (20%)** is the practice quiz.
   * **Test Data (20%)** is the locked board exam in a sealed envelope. If the student peeks at the board exam while studying (**data leakage**), their high score is fake. RobustSelect enforces cryptographic locks, `SafeSplitDict` guards, and read counters so test data stays untouched until final evaluation.

## 1.4 Real-World Domains & Impact
* **Healthcare & Clinical Diagnostics:** Electronic Health Records (EHRs) vary widely across hospitals—lab measurements are frequently omitted (`MCAR`/`MNAR`), blood pressure cuffs glitch (`feature noise`), and diagnostic codes contain clerical errors (`label noise`). Benchmarks in our suite include `diabetes`, `heart-disease`, and `breast-w`.
* **Finance & Credit Risk:** Fraud, credit scoring (`credit-g`), census income (`adult`), and banknote authentication (`banknote`) pipelines face skewed numeric features, natural missingness, and extreme transaction amounts (`outliers`).
* **Industrial IoT & Sensor Networks:** Acoustic/radar/sonar sensors (`sonar`, `ionosphere`, `phoneme`) and manufacturing quality control (`wine-quality`, `glass`, `vehicle`) suffer from electrical interference and sudden $5\sigma$ spikes.
* **Telecom & Consumer Marketing:** Customer churn (`churn`) and campaign targeting (`bank-marketing`) have severe class imbalance (few churners vs. many loyal customers), where standard accuracy hides minority-class collapse—requiring `Macro-F1`.

## 1.5 Academic & Sustainability Alignment (UN SDGs & CO-PO-PSO Mapping)
From `SDG_CO_PO_PSO_Mapping_RobustSelect.csv` (Group 3 Capstone Verification Record):
* **SDG 9 — Industry, Innovation, and Infrastructure (Score: `2.8 / 3.0`):** Builds resilient, fault-tolerant, auditable AI infrastructure that maintains reliability despite imperfect industrial sensor and enterprise tabular pipelines.
* **SDG 3 — Good Health and Well-being (Score: `2.4 / 3.0`):** Improves safety and reliability of clinical decision-support models when medical records have missing entries, outliers, or mislabeled cases.
* **SDG 12 — Responsible Consumption and Production (Score: `2.4 / 3.0`):** Avoids wasteful brute-force neural retraining or over-parameterized AutoML search by showing that a compact 6-model calibrated portfolio with 3-fold OOF weighting matches clean-oracle greedy selection at low RAM (`116.23 MB` peak even on 48,842 rows).
* **Course Outcomes (`CO1–CO6`) Mapped:** Problem Identification (`CO1`), Requirements & Feasibility (`CO2`), Team Responsibility (`CO3`), System & Software Design (`CO4`), Software Development (`CO5`), and Verification & Validation (`CO6`) mapped strongly (level 3) to Engineering Knowledge (`PO1`), Problem Analysis (`PO2`), Design (`PO3`), Investigation (`PO4`), Modern Tool Usage (`PO5`), Ethics (`PO8`), Teamwork (`PO9`), Communication (`PO10`), and Program Specific Outcomes (`PSO1–PSO3`).

## 1.6 How to Explain Our "Negative / Honest" Result Positively
A non-technical listener or strict professor might ask: *"Wait—you wanted to prove that historical priors (M5) beat regular cross-validation (M3), and they didn't! Does that mean the project failed?"*
**How to answer with total confidence:**
> "Not at all—that is actually our strongest scientific contribution. In industry and AutoML research, people spend huge effort computing dataset summary statistics (meta-features) and historical priors assuming they predict which model will survive messy data. Through rigorous controlled testing across 20 OpenML datasets, 1,240 corruption conditions, 216 FDR-corrected correlation tests, and formal TOST equivalence testing, we proved two critical, actionable truths:
> 1. **You do not need an uncorrupted validation set** to get top ensemble performance under messy data—simple temperature-scaled 3-fold OOF soft voting (**M3**, `0.8243` Macro-F1) matches clean-validation greedy ensembling (**Caruana**, `0.8230`) statistically within $\pm 0.005$.
> 2. **Static meta-features and generic historical priors are redundant** once you have in-situ 3-fold cross-validation (`215/216` meta-feature tests are non-significant, and M5 `0.8232` is statistically equivalent to M3 `0.8243`). Reporting honest empirical truth prevents wasted engineering complexity in production AutoML systems."

---

# Part 2: Project Evolution & Exact Number Reconciliation

Because RobustSelect evolved from an 8+2 dataset full-stack Capstone platform into an expanded 20-dataset IEEE/AIP camera-ready conference paper (ICISET-2026), **different files in the repository correspond to different experimental milestones**. Knowing this timeline prevents any confusion during Q&A or presentation.

| Milestone | Scope & Datasets | Key Pipeline Detail | Authoritative Result Files | Headline Numbers |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Capstone Validation Platform (Phases 1–6)** | **8 KB datasets** (`660` total / `520` perturbed validation conditions; `3,120` Phase 3 runs; `240` Phase 2 clean runs; `624` Phase 5 KB rows) | Validation splits only; `test_read_counter = 0`; inside 3-fold CV, SVM used `probability=False` (hard predictions), while full fit used 3-fold Platt sigmoid | `results/phase2/`, `phase3/`, `phase4/`, `phase5/`, `phase6/phase6_results.json`, `docs/facts.json` | Phase 6 Validation (660 rows): **M3 `0.8117`**, **M5 `0.8096`**, M2 `0.8023`, M4 `0.7978`, M1 `0.7898` ($p_{\text{Holm}}=0.3281$) |
| **Stage 2: Phase 7 Test Evaluation & Amendment 4** | **8 KB + 2 Unseen** (`adult`, `letter`) = **10 datasets** (`950` Phase 7 test conditions: `520` main + `280` held-out severities `0.15/0.25` + `150` unseen; `50` test reads). Plus `520` Amendment 4 external baseline runs (`40` reads) | Early interrupted partial run (`820` rows) was **quarantined** in `results/phase7/quarantine_run2/` with SHA-256 verification and zero metric inspection. Authorized Phase 7 run completed all `950` conditions | `results/phase7/phase7_results.json`, `test_runs.parquet`, `results/external_benchmark/`, `results/report_all.md` | 520 KB Test: **Oracle `0.8268`**, **M3 `0.8100`**, **Caruana-CleanVal `0.8099`**, **M5 `0.8098`**, KNORA-E `0.8083`, KNORA-U `0.8051`, Prior-Only `0.8037`, M2 `0.7966`, M4 `0.7919`, M1 `0.7887`. Held-out (`0.15, 0.25`): M3 `0.8003`, M5 `0.8002` |
| **Stage 3: ICISET-2026 Camera-Ready Revision (Paper #314)** | **8 KB + 12 Unseen = 20 OpenML datasets** (`1,240` primary conditions: `520` KB + `720` Unseen; `380` KB stress runs; `280` fold-count runs; parameter sweeps; complexity profiling) | **Calibration parity fix:** enforced calibrated Platt-SVM inside 3-fold CV too (raising KB M3 from `0.8100` to `0.8121`, fixing Sonar & Car-Eval mismatch). Evaluated Caruana/KNORA under matched `CorruptVal` & `OOF` alongside `CleanVal` | `main.tex`, `main.pdf`, `RobustSelect_ICISET2026.pptx`, `reviewer_response.md`, `results/revision_experiments/analysis/revision_summary.json` | Combined $N=20$ (1,240 conds): **Oracle `0.8353`**, **M3 `0.8243`** (`0.8715` Acc), **Caruana-OOF `0.8238`**, **M5 `0.8232`**, **Caruana-CleanVal `0.8230`**, **KNORA-E-OOF `0.8039`**, **M2 `0.8097`**, **M1 `0.8212`**. TOST equivalence ($p_W=0.0042$) |

> **Presentation Rule of Thumb:**
> * If presenting the **Web App / Capstone Architecture & Engineering** (or demoing `http://127.0.0.1:8000`), remember the dashboard displays **Stage 1/2 (`8` KB + `2` Unseen)** precomputed artifacts and live CSV upload! Note that `HonestyBanner` in the web UI explicitly preserves the validation-only honesty banner from the pre-test freeze (`submission-v3`).
> * If presenting the **ICISET-2026 Research Paper (#314)** or answering scientific research Q&A, lead with **Stage 3 ($N=20$ datasets, `1,240` main + `380` stress conditions, M3 = `0.8243`, TOST equivalence, matched-information OOF baselines)**!

---

# Part 3: Datasets, Diversity Sampling, Preprocessing & Leakage Prevention

## 3.1 Complete Registry of All 20 OpenML Benchmark Datasets

All 20 datasets are authentic real-world OpenML benchmarks (`0` synthetic datasets in locked experiments; verified in `data/processed/dataset_provenance.json` and `dataset_characteristics.json`).

### Group A: The 8 Knowledge-Base (KB) Benchmarks (Used for Offline Profiling & Nested LODO)

| Dataset | OpenML ID | Domain | Samples ($N$) | Features ($D$: Num / Cat) | Classes ($C$) | Imbalance Ratio (IR) | Natural Missing % | Condition Count (Main Grid) | Difficulty Proxy (Mean LR/DT F1) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`wine-quality`** | 40691 | Industrial | 1,599 | 11 (11 / 0) | 6 | 68.10 | 0.000 | 75 | 0.267 |
| **`mushroom`** | 24 | Biology / Nature | 8,124 | 22 (0 / 22) | 2 | 1.07 | 0.014 | 35 *(Cat-Only)* | 0.961 |
| **`churn`** | 40701 | Consumer / Telecom | 5,000 | 20 (16 / 4) | 2 | 6.07 | 0.000 | 75 | 0.729 |
| **`glass`** | 41 | Industrial | 214 | 9 (9 / 0) | 6 | 8.44 | 0.000 | 75 | 0.572 |
| **`sonar`** | 40 | Signal / Sensor | 208 | 60 (60 / 0) | 2 | 1.14 | 0.000 | 75 | 0.626 |
| **`optdigits`** | 28 | Vision (Image-derived) | 5,620 | 64 (64 / 0) | 10 | 1.03 | 0.000 | 75 | 0.801 |
| **`banknote`** | 1462 | Finance | 1,372 | 4 (4 / 0) | 2 | 1.25 | 0.000 | 75 | 0.977 |
| **`car-evaluation`** | 991 | Consumer / Telecom | 1,728 | 6 (0 / 6) | 2 *(binarized P/N)* | 2.34 | 0.000 | 35 *(Cat-Only)* | 0.718 |

*Note on KB Condition Count (`520` total):* 6 numeric/mixed datasets $\times$ 15 active conditions (`4` MCAR + `4` feature noise + `4` outlier + `3` label noise) $\times$ 5 seeds = `450` conditions; plus 2 categorical-only datasets (`mushroom`, `car-evaluation`) $\times$ 7 active conditions (`4` MCAR + `3` label noise, bypassing noise & outliers) $\times$ 5 seeds = `70` conditions. Total = $450 + 70 = \mathbf{520}$ active KB main conditions (`+140` or `+40` clean baseline rows depending on Phase 6/Phase 3 layout).

### Group B: The 12 Out-of-Domain Unseen Transfer Benchmarks (Strictly Excluded from KB)

| Dataset | OpenML ID | Domain | Samples ($N$) | Features ($D$: Num / Cat) | Classes ($C$) | Imbalance Ratio (IR) | Natural Missing % | Revision Conds (Active) | Seeds Used |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`adult`** *(Initial Holdout)* | 179 | Finance | 48,842 | 14 (2 / 12) | 2 | 3.18 | 0.0095 | 15 *(Rev)* / 75 *(Ph7)* | Seed 42 *(Rev)* / 5 *(Ph7)* |
| **`letter`** *(Initial Holdout)* | 6 | Vision (Image-derived) | 20,000 | 16 (16 / 0) | 26 | 1.11 | 0.000 | 15 *(Rev)* / 75 *(Ph7)* | Seed 42 *(Rev)* / 5 *(Ph7)* |
| **`bank-marketing`** | 1461 | Consumer / Telecom | 45,211 | 16 (7 / 9) | 2 | 7.55 | 0.000 | 15 | Seed 42 |
| **`satimage`** | 182 | Vision (Image-derived) | 6,430 | 36 (36 / 0) | 6 | 2.45 | 0.000 | 75 | 5 Seeds |
| **`phoneme`** | 1489 | Signal / Sensor | 5,404 | 5 (5 / 0) | 2 | 2.41 | 0.000 | 75 | 5 Seeds |
| **`spambase`** | 44 | Text / Spam | 4,601 | 57 (57 / 0) | 2 | 1.54 | 0.000 | 75 | 5 Seeds |
| **`credit-g`** | 31 | Finance | 1,000 | 20 (7 / 13) | 2 | 2.33 | 0.000 | 75 | 5 Seeds |
| **`vehicle`** | 54 | Industrial | 846 | 18 (18 / 0) | 4 | 1.10 | 0.000 | 75 | 5 Seeds |
| **`diabetes`** | 37 | Medical | 768 | 8 (8 / 0) | 2 | 1.87 | 0.000 | 75 | 5 Seeds |
| **`breast-w`** | 15 | Medical | 699 | 9 (9 / 0) | 2 | 1.90 | 0.0025 | 75 | 5 Seeds |
| **`ionosphere`** | 59 | Signal / Sensor | 351 | 34 (34 / 0) | 2 | 1.79 | 0.000 | 75 | 5 Seeds |
| **`heart-disease`** | 53 | Medical | 270 | 13 (13 / 0) | 2 | 1.25 | 0.000 | 75 | 5 Seeds |

*Note on Large Datasets (`adult`, `letter`, `bank-marketing`):* In the 20-dataset revision (`scripts/run_revision_part2.py`), these three large tables run on `seed = 42` (`3 × 15 = 45` active conditions) because 3-fold Platt-calibrated RBF-SVM inside 3-fold OOF CV scales as $O(n^2)$ to $O(n^3)$. The remaining 9 unseen datasets run across all 5 seeds (`9 × 15 × 5 = 675`), totaling **$45 + 675 = 720$ active unseen conditions** (+ 48 clean baseline rows = 768 total rows in `unseen_12_revision.parquet`). Meanwhile, Phase 7 (`phase7_results.json`) completed all 5 seeds (`75` conditions each) for `adult` and `letter`.

## 3.2 Farthest-First (Max-Min) Diversity Sampling (`backend/app/services/selection.py`)
Rather than cherry-picking datasets where a method wins, Phase 1 selected the initial 10 datasets (`8` KB + `2` holdouts) from the 20-dataset OpenML pool using **greedy farthest-first (max-min) diversity sampling** in a standardized 7-dimensional space (`log1p(n_samples)`, `log1p(n_features)`, `n_classes`, `imbalance_ratio`, `numeric_ratio`, `missing_pct_overall`, `difficulty_proxy`) plus domain diversity (`8` distinct domains). This achieved **100% range coverage** over the pool across key structural axes (`2` binary/multiclass, imbalanced, purely categorical, purely numeric, natural missingness). In the ICISET-2026 revision, the remaining 10 non-selected OpenML datasets joined `adult` and `letter` to form the complete **12-dataset unseen transfer suite** (`N = 20` total).

## 3.3 Strict Splitting, Preprocessing & Leakage Prevention Guardrails
1. **Stratified 60 / 20 / 20 Split:** Every dataset is split into **60% Train**, **20% Validation**, and **20% Test** using `StratifiedShuffleSplit` across 5 fixed seeds: `[42, 123, 456, 789, 1001]`.
2. **In-Fold Preprocessing (`backend/app/models/preprocessing.py`):**
   * **Numeric features:** `SimpleImputer(strategy="median")` (median resists extreme outliers better than mean), followed by `StandardScaler()` **if and only if** `scale=True` (`Logistic Regression`, `KNN`, `SVM (RBF)`). Tree models (`DT`, `RF`, `XGBoost`) stay unscaled because monotonic transformations do not alter axis-aligned split ranks.
   * **Categorical features:** `SimpleImputer(strategy="most_frequent")`, followed by `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`.
   * **Zero Leakage:** All imputers, encoders, scalers, and Platt calibrators are fitted **strictly inside training folds** (`D_train` or each inner CV fold) and only `.transform()`ed onto validation/test splits.
3. **Zero-Numeric Guard:** Datasets with zero numeric features (`mushroom`, `car-evaluation`) deterministically skip `feature_noise` and `outlier` perturbations (`status = 'N/A'`), preventing undefined statistical behavior.
4. **Physical Test Isolation (`SafeSplitDict` & `read_log.jsonl`):**
   * During Phases 1–6 and custom user uploads, `SafeSplitDict` raises `RuntimeError("TEST SPLIT LEAKAGE VIOLATION")` and increments `_TEST_READ_GUARD_COUNTER` if `"test_indices"` is ever accessed.
   * In Phase 7, test partitions are read once per `(dataset, seed)` pair (`50` reads in Phase 7; `40` reads in Amendment 4), verified via SHA-256 checksums, and tracked in append-only `read_intent.jsonl` and `read_log.jsonl`.
5. **KB Isolation (`verify_knowledge_base_isolation`):** Raises an immediate assertion error if any unseen dataset or held-out severity (`0.15, 0.25`) ever enters the Phase 5 knowledge base or scaler.

---

# Part 4: Controlled Data-Quality Perturbations & Advanced Stress Corruptions

## 4.1 The 4 Primary Perturbations (`backend/app/perturb/engine.py`)
All primary corruptions use deterministic 32-bit unsigned integer seeds derived from `SHA-256(f"{split_seed}:{dataset_name}:{perturbation_type}:{severity:.4f}")[:8]`, guaranteeing identical corrupted matrices across every competing model. Exact changed cell counts equal `int(round(s * eligible_cells))`.

| Perturbation Type | Code Key | Target Scope | Exact Mathematical Formulation | Main Severities ($s$) | Held-Out ($s$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Missing Values (MCAR)** | `missing_mcar` | All feature cells ($N_{\text{tr}} \times D$) | Randomly mask $k = \text{round}(s \cdot N_{\text{tr}} D)$ cells without replacement as `NaN`. | `0.05, 0.10, 0.20, 0.30` | `0.15, 0.25` |
| **Gaussian Feature Noise** | `feature_noise` | Numeric feature cells ($N_{\text{tr}} \times D_{\text{num}}$) | Sample $k = \text{round}(s \cdot N_{\text{tr}} D_{\text{num}})$ cells and add $\epsilon \sim \mathcal{N}(0, (\sigma_{\text{noise}} \cdot \sigma_j)^2)$ where $\sigma_{\text{noise}} = 1.0$ and $\sigma_j$ is training feature $j$'s std dev. | `0.05, 0.10, 0.20, 0.30` | `0.15, 0.25` |
| **Extreme Tukey Outliers** | `outlier` | Numeric feature cells ($N_{\text{tr}} \times D_{\text{num}}$) | Replace $k = \text{round}(s \cdot N_{\text{tr}} D_{\text{num}})$ cells with $\mu_j \pm 5.0 \cdot \sigma_j$ (random equal-probability sign). | `0.05, 0.10, 0.20, 0.30` | `0.15, 0.25` |
| **Symmetric Label Noise** | `label_noise` | Target labels ($N_{\text{tr}}$) | Flip $k = \text{round}(s \cdot N_{\text{tr}})$ training labels uniformly to a **different** random class $y' \in \mathcal{Y} \setminus \{y_i\}$. | `0.05, 0.10, 0.20` | `0.15, 0.25` |

*Why is label noise capped at `20%` (`0.20`) in the main grid?* On binary and small-sample datasets, flipping $\ge 30\%$ labels destroys the fundamental signal-to-noise ratio of class boundaries (and at $50\%$ in binary tasks, labels become pure coin-flips).

*Train-Only vs. CorruptVal Contamination:*
* In **Phase 3 / Phase 6 / Phase 7** and **In-Situ Proposed Methods (M1, M3, M5)**, corruptions act **strictly on $D_{\text{train}}$** while test splits remain clean ground truth (reflecting models trained on messy operational logs evaluated against true outcomes).
* In the **Revision Matched-Information Experiments**, external baselines (`Caruana`, `KNORA-E`, `KNORA-U`) were tested in three regimes: `CleanVal` (clean 20% holdout), `CorruptVal` (20% holdout corrupted at the same active perturbation & severity using independent seed `seed + 99991`), and `OOF` (3-fold out-of-fold probabilities strictly inside corrupted $D_{\text{train}}$).

## 4.2 The 4 Advanced Stress Corruptions (380 Runs in ICISET-2026 Revision)
Implemented in `scripts/run_revision_part1.py` (`_apply_stress_perturbation`) to test beyond single-factor i.i.d. corruptions:
1. **Severity Extrapolation ($s = 0.40$):** Evaluates `extrap_mcar`, `extrap_feature_noise`, and `extrap_outlier` well beyond the `[0.05, 0.30]` training range (`8` KB datasets $\times 5$ seeds for MCAR; `6` numeric KB datasets $\times 5$ seeds for noise/outlier = `100` runs).
2. **4-Way Simultaneous Compound Corruption ($s \in \{0.10, 0.15\}$):** Sequentially injects Gaussian noise, Tukey outliers (if numeric), MCAR missingness, and label flips simultaneously on the same split (`8` datasets $\times 2$ severities $\times 5$ seeds = `80` runs).
3. **Asymmetric Cyclic Label Noise ($s \in \{0.10, 0.20\}$):** Class-conditional deterministic shift $y \to (y + 1) \bmod C$ on fraction $s$ of samples rather than uniform random flips (`8` datasets $\times 2$ severities $\times 5$ seeds = `80` runs).
4. **MNAR Value-Dependent Missingness ($s \in \{0.10, 0.20, 0.30\}$):** Missing Not At Random where upper-quantile values ($x > \text{median}_j$, or modal category for categorical features) have **$3\times$ higher dropout probability** ($p_{\text{high}} = \min(0.95, 1.5s)$ vs. $p_{\text{low}} = s/2$) (`8` datasets $\times 3$ severities $\times 5$ seeds = `120` runs).
*Total Stress Runs:* $100 + 80 + 80 + 120 = \mathbf{380}$ runs.

---

# Part 5: Candidate Models, Adaptation & Complete Prediction Pipeline ("All About Prediction")

This section explains **everything about how RobustSelect selects models, computes weights, generates predictions, and runs live CSV recommendations**.

## 5.1 The 6 Candidate Classifiers ($\mathcal{M} = \{m_1, \dots, m_6\}$)

| Model | Library & Hyperparameters (`config/experiment.yaml`) | Needs Scaling? | Inductive Bias (How It Thinks) | Vulnerability & Resilience Profile |
| :--- | :--- | :---: | :--- | :--- |
| **Logistic Regression (LR)** | `LogisticRegression(C=1.0, max_iter=500, solver='lbfgs', random_state=42)` | Yes | Linear hyperplane maximizing log-likelihood with $L_2$ penalty | Resistant to MCAR missingness after median imputation (`-0.0119` Phase 3 drop), but **highly vulnerable to outliers** (`-0.1122` drop) due to linear leverage |
| **KNN** | `KNeighborsClassifier(n_neighbors=5, weights='uniform', metric='euclidean')` | Yes | Local majority vote among 5 closest neighbors in feature space | **Most fragile under extreme outliers** (`-0.1470` abs / `-0.2179` rel drop) because a single $5\sigma$ coordinate skews Euclidean distances |
| **Decision Tree (DT)** | `DecisionTreeClassifier(max_depth=10, min_samples_split=5, random_state=42)` | No | Greedy orthogonal axis-aligned splits (Gini impurity) | Resistant to outliers (`-0.0262` drop) because splits depend only on rank order, but **worst under label noise** (`-0.0618` drop) as leaves memorize flipped targets |
| **Random Forest (RF)** | `RandomForestClassifier(n_estimators=100, max_depth=None, min_samples_split=2, random_state=42)` | No | Bootstrap aggregation (bagging) of 100 decorrelated trees | **Top overall label-noise defender** among individual models (`-0.0241` Phase 3 drop; `0.8148` across $N=20$); bagging averages out mislabeled leaf errors |
| **SVM (RBF)** | `CalibratedClassifierCV(SVC(C=1.0, kernel='rbf', gamma='scale', random_state=42), method='sigmoid', cv=3)` | Yes | Maximum-margin separator in infinite-dimensional RBF kernel space + Platt scaling | Strong on clean smooth boundaries (`sonar`, `optdigits`), **collapses under outliers** (`-0.1329` drop) as support vectors shift; Platt scaling adds variance on small folds |
| **XGBoost (XGB)** | `XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8, eval_metric='mlogloss')` | No | Sequential regularized gradient boosted decision trees | **Best clean baseline** (`0.8272`) and **top outlier survivor** (`-0.0195` drop); **degrades under label noise** (`0.8069` overall, `0.7586` at 20% asymmetric flips) as boosting chases mislabeled residuals |

*Why Platt Sigmoid Calibration on SVM?*
Soft voting requires calibrated class probability distributions $\mathbf{p}_m(\mathbf{x}) \in \Delta^{C-1}$ (probabilities summing to 1 across classes). Standard `SVC` outputs uncalibrated decision distances. `CalibratedClassifierCV(..., method="sigmoid", cv=3)` fits logistic Platt sigmoids on 3 inner folds strictly inside `D_train` so SVM probabilities can be meaningfully combined with probabilistic models.

---

## 5.2 Step-by-Step Mathematical Pipeline: How Prediction Works End-to-End

RobustSelect decouples operation into **Stage 1 (Offline Historical Profiling)** and **Stage 2 (Online In-Situ Training, Weighting, and Prediction)** (shown in `fig1_robustselect_architecture.pdf`).

### Stage 1: Offline Knowledge Base & LODO Prior $P_{\text{global}}$ (Optional for M5)
1. **Relative Degradation ($\delta$):** Across KB datasets, models, perturbations $p$, severities $s$, and 5 seeds:
   $$\delta(m, p, s) = \frac{F_1^{\text{clean}}(m) - F_1^{\text{corrupt}}(m, p, s)}{F_1^{\text{clean}}(m)} \quad (\text{for } F_1^{\text{clean}}(m) \ge 0.05)$$
2. **Normalized Robustness Score ($R \in [0, 1]$):** Average $\delta$ across severities and seeds into $\bar{\delta}(m, d, p)$, then invert via MinMax normalization across the $K=6$ models within each $(d, p)$:
   $$R(m, d, p) = 1 - \frac{\bar{\delta}(m, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}{\max_{j \in \mathcal{M}} \bar{\delta}(j, d, p) - \min_{j \in \mathcal{M}} \bar{\delta}(j, d, p)}$$
   ($1.0$ = most robust model for that dataset/perturbation; $0.0$ = most fragile).
3. **Leave-One-Dataset-Out (LODO) Isolation:** When evaluating KB dataset $D$, average $R(m, d, p)$ strictly over the remaining $N-1 = 7$ KB datasets to get $\bar{R}(m, p)$. Convert to a perturbation-conditioned probability prior via softmax with $\tau = 0.25$:
   $$P(m \mid p) = \frac{\exp(\bar{R}(m, p) / \tau)}{\sum_{j=1}^K \exp(\bar{R}(j, p) / \tau)}$$
4. **Agnostic Global Prior $P_{\text{global}}(m)$:** Because real deployment does not announce which corruption type is active, average $P(m \mid p)$ uniformly across applicable perturbations $\mathcal{P}$ and re-normalize to sum to 1.
   * *Exact Frozen Unseen Transfer Prior (`config/phase7_plan.yaml`):*
     `XGBoost = 0.2790`, `Random Forest = 0.2348`, `KNN = 0.1289`, `SVM (RBF) = 0.1227`, `Logistic Regression = 0.1198`, `Decision Tree = 0.1147` (sum = `1.0000`).
5. **Similarity Prior ($P_{\text{sim}}$) & Nested Blend ($P_{\text{blend}}$):** Also supports weighting the $k=3$ nearest KB neighbors in log-standardized 9 meta-feature space via $\text{softmax}(-d)$ and blending $P_{\text{blend}} = \lambda P_{\text{sim}} + (1-\lambda) P_{\text{global}}$. (In Phase 5 LODO, similarity showed no gain over $P_{\text{global}}$, $p_{\text{Holm}} = 0.7500$.)

### Stage 2: Online In-Situ Weighting & Prediction on a Target Dataset (No Clean Validation Labels!)
Given an active (potentially corrupted) training dataset $D_{\text{train}}$ and an unlabeled query/test input $\mathbf{x}$:

1. **In-Fold 3-Fold Stratified Cross-Validation:** Partition $D_{\text{train}}$ into $k_{\text{CV}} = 3$ stratified folds. For every model $m \in \mathcal{M}$, fit its full calibrated preprocessing+classifier pipeline on 2 folds and predict on the held-out fold, collecting **pooled Out-Of-Fold (OOF)** predictions $\mathbf{y}_m^{\text{OOF}}$ across all training rows. Compute one overall OOF Macro-F1 score per model:
   $$v_m = \text{Macro-F1}(\mathbf{y}_{\text{train}}, \mathbf{y}_m^{\text{OOF}}), \quad \mathbf{v} = [v_1, \dots, v_K]^T$$
   *(Why pooled OOF instead of averaging 3 fold scores? Pooled OOF avoids small-fold minority class instability—especially critical on imbalanced datasets like `wine-quality` or `glass`.)*

2. **Low-Spread Numerical Guard ($\delta_{\min} = 0.01$):**
   Check if $\max(\mathbf{v}) - \min(\mathbf{v}) < 0.01$. If all 6 models perform virtually identically, dividing by a tiny spread would amplify noise; therefore immediately return uniform weights $\hat{v}_m = 1/K = 1/6$.

3. **MinMax + Temperature-Scaled Softmax Weighting (Method M3):**
   When spread $\ge 0.01$, map OOF scores to $[0, 1]$ and sharpen with temperature $\tau = 0.25$:
   $$\tilde{v}_m = \frac{v_m - \min(\mathbf{v})}{\max(\mathbf{v}) - \min(\mathbf{v})}, \qquad \hat{v}_m = \frac{\exp(\tilde{v}_m / \tau)}{\sum_{j=1}^K \exp(\tilde{v}_j / \tau)}, \quad \tau = 0.25$$
   *Why $\tau = 0.25$?* At $\tau = 0.25$, the exponent multiplier is $1 / 0.25 = 4.0$: the top-performing model gets $\exp(4) \approx 54.6\times$ the unnormalized weight of the worst model ($\exp(0) = 1$), **decisively suppressing collapsed learners** (like KNN/SVM under outliers) while retaining multi-model diversity among top performers! (At $\tau \to \infty$, M3 degenerates into Equal Weight M2; at $\tau \to 0$, M3 degenerates into Best Single M1.)

4. **Optional Hybrid Blending (Method M5):**
   Combine historical prior $\mathbf{w}^{\text{prior}} = P_{\text{global}}$ with empirical CV distribution $\mathbf{w}^{\text{CV}} = \hat{\mathbf{v}}$ via linear convex shrinkage (frozen outer-LODO rule in `config/phase7_plan.yaml` & ICISET-2026 `main.tex`: $\alpha^* = 0.25$ across 7 KB sets and unseen transfer, `0.0` on `sonar`):
   $$\mathbf{w}^{\text{M5}} = \alpha^* \mathbf{w}^{\text{prior}} + (1 - \alpha^*) \mathbf{w}^{\text{CV}}$$
   *(In the Ensemble Studio UI, sensitivity formulas are also supported: **Geometric** $w_m \propto p_m^\alpha \hat{v}_m^{1-\alpha}$, **Borda rank aggregation**, and **Softmax of Z-scores**.)*

5. **Final Refit & Soft-Voting Prediction ($\hat{y}$):**
   Refit all $K=6$ calibrated base pipelines once on the **full** (corrupted) training set $D_{\text{train}}$. For any unseen test instance $\mathbf{x}$, each model outputs a $C$-class probability vector $\mathbf{p}_m(\mathbf{x}) \in \Delta^{C-1}$. The final ensemble class probability vector and predicted class are:
   $$\mathbf{p}_{\text{ens}}(\mathbf{x}) = \sum_{m=1}^K w_m \, \mathbf{p}_m(\mathbf{x}), \qquad \hat{y}(\mathbf{x}) = \arg\max_{c \in \{1, \dots, C\}} \sum_{m=1}^K w_m \, p_{m,c}(\mathbf{x})$$

---

## 5.3 Concrete Worked Numerical Example of Prediction (Step-by-Step)
Suppose an industrial sensor dataset is corrupted with **20% extreme Tukey outliers** (binary classification: `Normal = 0`, `Fault = 1`).
1. **3-Fold OOF Macro-F1 Scores ($\mathbf{v}$)** measured strictly inside corrupted $D_{\text{train}}$:
   * `LR`: `0.58`, `KNN`: `0.54`, `DT`: `0.70`, `RF`: `0.76`, `SVM (RBF)`: `0.56`, `XGBoost`: `0.80`.
2. **Spread Check:** $\max(\mathbf{v}) - \min(\mathbf{v}) = 0.80 - 0.54 = 0.26 \ge 0.01$ (safe to proceed).
3. **MinMax Scaling ($\tilde{v}_m = (v_m - 0.54) / 0.26$):**
   * `LR`: `0.1538`, `KNN`: `0.0000`, `DT`: `0.6154`, `RF`: `0.8462`, `SVM`: `0.0769`, `XGB`: `1.0000`.
4. **Temperature Softmax ($\exp(4 \tilde{v}_m)$ normalized) $\to$ Method M3 Weights ($\hat{\mathbf{v}}$):**
   * Raw exponentials: `LR: 1.85`, `KNN: 1.00`, `DT: 11.72`, `RF: 29.51`, `SVM: 1.36`, `XGB: 54.60` (sum $= 100.04$).
   * **M3 Weights:** `XGB: 0.546`, `RF: 0.295`, `DT: 0.117`, `LR: 0.019`, `SVM: 0.014`, `KNN: 0.010`.
   * *Notice:* KNN, SVM, and LR (damaged by outliers) automatically drop to ~`1%–2%` vote share, while XGBoost and RF hold `84.1%`!
5. **Hybrid Blending ($\alpha^* = 0.25$) $\to$ Method M5 Weights:**
   * Using $P_{\text{global}} = [\text{LR } 0.120, \text{KNN } 0.129, \text{DT } 0.115, \text{RF } 0.235, \text{SVM } 0.123, \text{XGB } 0.279]$:
   * $w_{\text{XGB}}^{\text{M5}} = 0.25(0.279) + 0.75(0.546) = 0.479$; $w_{\text{KNN}}^{\text{M5}} = 0.25(0.129) + 0.75(0.010) = 0.040$ *(notice M5 actually injects `4%` weight back into broken KNN—explaining why M5 slightly trails M3 when a model collapses!)*.
6. **Predicting on a New Query Row $\mathbf{x}$:**
   * Suppose calibrated `XGB` predicts $P(\text{Fault})=0.82$, `RF` predicts $0.78$, `DT` predicts $0.65$, while broken `KNN`, `SVM`, `LR` predict $0.30, 0.35, 0.40$.
   * **M2 (Equal Weight $1/6$):** $(0.82+0.78+0.65+0.30+0.35+0.40)/6 = 0.550$ (barely passes 0.50; fragile!).
   * **M3 (In-Situ CV Softmax):** $0.546(0.82)+0.295(0.78)+0.117(0.65)+0.019(0.40)+0.014(0.35)+0.010(0.30) = \mathbf{0.769} \implies$ **Predicted Class: `Fault` (high confidence)**!

---

## 5.4 All Competing Selection & Baseline Strategies Compared

| Strategy Group | Method | Formula / Decision Rule | Information Required |
| :--- | :--- | :--- | :--- |
| **Oracle Ceiling** | `Oracle` | Picks single best model on **test split** per condition: $m^* = \arg\max_m F_1^{\text{test}}(m)$ | Test labels *(cheating upper bound, non-deployable)* |
| **Proposed In-Situ** | **M3 (In-Situ CV)** | Soft voting using $\hat{\mathbf{v}} = \text{softmax}(\text{minmax}(\mathbf{v})/\tau)$, $\tau=0.25$, $\alpha=0$ | Corrupted $D_{\text{train}}$ only (3-fold OOF) |
| **Proposed In-Situ** | **M5 (Hybrid)** | Soft voting using $\mathbf{w}^{\text{M5}} = \alpha^* P_{\text{global}} + (1-\alpha^*)\hat{\mathbf{v}}$ ($\alpha^*=0.25$) | Corrupted $D_{\text{train}}$ + Offline LODO KB |
| **External Greedy** | **Caruana ($B=20$)** *(ICML 2004)* | Forward greedy ensemble selection with replacement over $B=20$ bags maximizing validation Macro-F1 | Tested in 3 regimes: `CleanVal` (20% clean), `CorruptVal` (20% corrupt), `OOF` (3-fold train) |
| **External Dynamic (DES)** | **KNORA-E ($k=7$)** *(Ko et al., 2008)* | Per-test-query dynamic selection of models with 100% accuracy on $k=7$ nearest validation neighbors (relaxes $k \to 1$, uniform fallback) | Tested in `CleanVal`, `CorruptVal`, and `OOF`; requires $O(N_{\text{val}}d)$ test neighbor lookup |
| **External Dynamic (DES)** | **KNORA-U ($k=7$)** *(Ko et al., 2008)* | Per-test-query weighted vote by count of correct predictions among $k=7$ nearest validation neighbors | Tested in `CleanVal`, `CorruptVal`, and `OOF` |
| **Simple / Ablations** | **M1 (Best Single CV)** | Discrete argmax $m^* = \arg\max_m v_m$ | Corrupted $D_{\text{train}}$ only |
| **Simple / Ablations** | **M2 (Equal Weight)** | Uniform soft voting $w_m = 1/6$ | None |
| **Simple / Ablations** | **M4 (Historical Prior)** | Discrete argmax $m^* = \arg\max_m P_{\text{global}}(m)$ *(inspired by Li et al., 2022)* | Offline LODO KB only |
| **Simple / Ablations** | **Prior-Only ($\alpha=1$)** | Static soft voting weighted by $P_{\text{global}}$ | Offline LODO KB only |
| **Simple / Ablations** | **Top-2 / Top-3 Uniform CV** | Equal-weight voting over only the top 2 or top 3 models by OOF $v_m$ | Corrupted $D_{\text{train}}$ only |
| **Simple / Ablations** | **Linear-CV / Raw-CV** | Linear normalized MinMax scores (`Linear-CV`) or unscaled ratios $v_m / \sum v_j$ (`Raw-CV`) without softmax | Corrupted $D_{\text{train}}$ only |
| **Single-Model Baselines** | **Always-XGB / Always-RF / Always-SVM / Always-DT / Always-KNN / Always-LR** | Always deploy one fixed model family regardless of dataset or corruption | Corrupted $D_{\text{train}}$ only |

## 5.5 Live User Dataset Upload, Recommendation & Evaluation in the Web App & CLI
Users can bring their own CSV files in two ways:
1. **CLI On-the-Fly Prior Recommendation:**
   `python main.py --recommend path/to/data.csv --target col_name`
   Computes 9 meta-features, checks distance against the 8 KB datasets (flagging `IN-DISTRIBUTION` vs `OUT-OF-DISTRIBUTION` via `max_loo_nn_distance`), and outputs prior rankings and confidence (capped at `Low` per Phase 5 LODO findings).
2. **Interactive Web Application (`/recommender`, `/robustness`, `/ensemble`):**
   Implemented in `backend/app/api/v1/endpoints/user_datasets.py` and `phase6.py`:
   * **Robust CSV Parsing (`sniff_delimiter_and_encoding`):** Auto-detects encodings (`utf-8-sig`, `utf-8`, `latin-1`, `cp1252`), delimiters (`,`, `;`, `\t`, `|`), strips quoted headers/values (e.g., UCI Bank Marketing semicolon CSV), cleans comma thousands separators, caps files at `50 MB` and `50,000` stratified rows.
   * **Smart Target Validation:** Rejects ID columns (regex `id`, `country`, `rank`, or $>50\%$ unique values), enforces $2 \le C \le \min(50, n/5)$ classes with $\ge 2$ rows per class (`>= 50` total rows), and offers **Numeric Quantile Binning** (`2–5` bins `Q1..Qn`) for continuous targets.
   * **Isolated Workspace (`results/user_uploads/<uuid>/`):** Splits 60/20/20 and marks `test_indices_sealed` as `"sealed_and_discarded"`.
   * **Perturbation Lab (`POST /api/v1/user_datasets/{id}/robustness`):** Runs all 6 models across 4 perturbations at 1 seed (`42`, capped at 1,500 train rows for `<5s` responsiveness), tagged `"uploaded, 1 seed, not part of the study"`.
   * **Live Ensemble Studio (`POST /api/v1/user_datasets/{id}/weights` & `POST /api/v1/phase6/custom`):** Runs 3-fold stratified CV on `X_train` to compute `v_scores`, `v_hat`, and interactive M3/M5 weights across the $\alpha$ slider (`0.0` to `1.0`) plus SSE-streamed background job evaluation.
   * **What-If KB Simulation (`POST /api/v1/user_datasets/{id}/what_if`):** After running the Perturbation Lab, temporarily appends the uploaded dataset's measured degradation curves to an in-memory copy of the KB (`WhatIfRecommenderEngine`) to show how prior rankings shift—labeled `"what-if, not the study result"` and never modifying `results/phase5/`.
   * **Important Scope Note:** The web app is an **adaptive model-selection & robustness evaluation workbench** for labeled tabular CSVs; it scores validation splits and computes ensemble weights/recommendations rather than serving an unlabeled batch-inference endpoint for downloading row-by-row predictions on unseen unlabeled CSVs.

---

# Part 6: Complete Empirical Results, Statistical Analysis & Research Findings

## 6.1 Stage 1 & 2 Capstone Results (Phases 2–7 & Amendment 4, $N=8+2$)

### Phase 2: Clean Baseline Benchmark (`240` runs: `8` datasets $\times 6$ models $\times 5$ seeds)
From `results/phase2/baseline_aggregated.json` and `results/report_all.md`:
* **XGBoost:** Mean Rank `2.25` | Fractional Wins `2.7` | Mean Val Macro-F1 **`0.8272`**
* **Random Forest:** Mean Rank `2.31` | Fractional Wins `2.2` | Mean Val Macro-F1 **`0.8231`**
* **SVM (RBF):** Mean Rank `3.12` | Fractional Wins `1.7` | Mean Val Macro-F1 `0.7927`
* **Decision Tree:** Mean Rank `4.19` | Fractional Wins `0.2` | Mean Val Macro-F1 `0.7873`
* **KNN:** Mean Rank `4.19` | Fractional Wins `1.2` | Mean Val Macro-F1 `0.7567`
* **Logistic Regression:** Mean Rank `4.94` | Fractional Wins `0.2` | Mean Val Macro-F1 `0.7569`
* **Integrity & Significance:** Sum of mean ranks $= 21.00$ (exact); sum of wins $= 8.0$ (exact); Friedman omnibus $\chi_F^2 = 14.00, df=5, p = 0.0156 < 0.05$.

### Phase 3: Controlled Perturbation Degradation (`3,120` active runs across `8` KB datasets)
From `results/report_all.md` and `results/phase4/profiles.json`:
* **Extreme Tukey Outliers ($\pm 5\sigma$):** Stark algorithmic divergence. **KNN** collapses (`-0.1470` abs drop, `0.2179` relative drop), **SVM (RBF)** drops `-0.1329` abs (`0.2141` rel), **LR** drops `-0.1122` abs (`0.1822` rel). In contrast, **XGBoost** drops only `-0.0195` abs (`0.0285` rel), **Decision Tree** `-0.0262` abs (`0.0458` rel), **Random Forest** `-0.0309` abs (`0.0482` rel). 7 algorithm pairs have non-overlapping 95% bootstrap CIs!
* **Label Noise (Symmetric Flips, $5\%–20\%$):** Single **Decision Tree** degrades worst (`-0.0618` abs / `0.0804` rel), while **Random Forest** (`-0.0241` abs / `0.0320` rel) and **SVM (RBF)** (`-0.0239` abs / `0.0336` rel) resist best; **XGBoost** drops `-0.0311` abs (`0.0386` rel).
* **Gaussian Feature Noise ($\mathcal{N}(0, \sigma_j^2)$):** Milder overall drops; **XGBoost** (`-0.0065` abs / `0.0090` rel) and **RF** (`-0.0096` abs / `0.0176` rel) lead, while **KNN** (`-0.0183` / `0.0338`) and **SVM** (`-0.0190` / `0.0324`) drop most.
* **Missing Values (MCAR):** Median/mode imputation cushions damage; **LR** (`-0.0119` abs / `0.0136` rel) and **XGBoost** (`-0.0197` / `0.0233`) fare well, while **DT** (`-0.0267` / `0.0345`) and **SVM** (`-0.0233` / `0.0356`) drop more. No pair has non-overlapping 95% CIs.

### Phase 4: Cross-Dataset Concordance & Meta-Feature Analysis (`8` KB Datasets)
* **Dataset-Level Inferential Friedman Tests (1 block per dataset, Holm-adjusted across 4 perturbations):**
  * `outlier` ($n=6$): Kendall's $W = 0.5206, Q = 15.62$, raw $p = 0.0080$ (`Strong`), Holm $p = 0.0320$ (`Weak`) — outlier robustness rankings transfer partially across datasets.
  * `label_noise` ($n=8$): $W = 0.2714, Q = 10.86$, raw $p = 0.0543$, Holm $p = 0.1629$ (`Inconclusive`).
  * `feature_noise` ($n=6$): $W = 0.1905, Q = 5.71$, raw $p = 0.3350$, Holm $p = 0.6700$ (`Inconclusive`).
  * `missing_mcar` ($n=8$): $W = 0.0701, Q = 2.80$, raw $p = 0.7302$, Holm $p = 0.7302$ (`Inconclusive`).
* **204 Univariate Meta-Feature Tests (Benjamini-Hochberg FDR):** $9\text{ meta-features} \times 6\text{ models} \times 4\text{ perturbations} = 216$ minus $12$ skipped tests (`missing_pct_overall` has $\sigma = 0$ across the 6 numeric datasets during `feature_noise` and `outlier` $= 6 \times 2 \times 1 = 12$) $= \mathbf{204}$ valid tests. Exactly **1 of 204** passed BH-FDR $< 0.05$: **Random Forest label-noise degradation vs. class imbalance ratio** ($\rho = +1.0000$, exact permutation $p = 2 / 8! = 2 / 40,320 = 4.96\times 10^{-5}$, $p_{\text{adj}} = 0.0102$), remaining $+1.0000$ across all 8 LOO drops ($p = 2/7! = 0.0004$), though flagged exploratory/correlational. `203/204` tests yielded $p_{\text{adj}} > 0.80$.
* **Mantel Matrix Permutation Test (`10,000` permutations):** Meta-feature Euclidean distance vs. degradation distance yields $r = -0.2117, p = 0.4239$ (sensitivity unstandardized distance: $r = -0.4034, p = 0.1564$). **No evidence** that similar datasets degrade similarly. 2D PCA on 6 common meta-features captures `68.1%` variance (`PC1 = 46.4%`, `PC2 = 21.7%`).

### Phase 5: Knowledge Base & Nested LODO Prior Evaluation (`624` KB rows)
* **Random Guessing:** $\rho = 0.0000$, Top-1 `16.7%`, Top-2 `33.3%`.
* **$P_{\text{global}}$ (Dataset-Agnostic):** Mean Spearman $\rho = +0.1306$, Kendall $\tau = +0.0881$, Top-1 `14.3%`, Top-2 `35.7%`.
* **$P_{\text{sim}}$ ($k=3$ nearest neighbors):** $\rho = +0.1884$, $\tau = +0.1398$, Top-1 `28.6%`, Top-2 `35.7%` (5/8 folds won, Holm $p = 0.7500$ vs $P_{\text{global}}$).
* **$P_{\text{blend}}$ (Nested LODO $\lambda^*$):** $\rho = +0.1898$, $\tau = +0.1262$, Top-1 `21.4%`, Top-2 `39.3%` (5/8 folds won, Holm $p = 0.7500$ vs $P_{\text{global}}$).
* **Verdict:** No evidence that similarity weighting improves upon the global prior; recommendation confidence in the app is strictly capped at `Low`.

### Phase 6 Validation (`phase6_results.json`) & Phase 7 / Amendment 4 (`phase7_results.json`, `external_benchmark`)
* **Phase 6 Validation (`660` primary rows, pre-calibrated-SVM CV parity):** `M3 = 0.8117`, `M5 = 0.8096`, `M5-informed = 0.8113`, `Prior-Only = 0.8089`, `M2 = 0.8023`, `M4 = 0.7978`, `M1 = 0.7898`, `Oracle = 0.8263`. (520 perturbed rows: `M3 = 0.8088`, `M5 = 0.8062`.) Alpha grid on 660 rows: `0.0 -> 0.8117`, `0.25 -> 0.8121`, `0.50 -> 0.8119`, `0.75 -> 0.8116`, `1.0 -> 0.8089`. In `phase6_results.json`, `lodo_alpha_stars` recorded `0.25` in 5 folds, `0.75` in 2 (`churn`, `car-evaluation`), and `0.0` in 1 (`glass`), whereas the outer-LODO freeze in `phase7_plan.yaml` & `main.tex` applied `0.25` across 7 KB sets and `0.0` on `sonar`.
* **Phase 7 Test Evaluation (`520` KB main test conditions + Amendment 4 `520` conditions, `50` + `40` reads):**
  * **Oracle:** `0.8268` | **M3:** `0.8100` | **Caruana-CleanVal:** `0.8099` | **M5:** `0.8098` | **KNORA-E-CleanVal:** `0.8083` | **KNORA-U-CleanVal:** `0.8051` | **Prior-Only:** `0.8037` | **M2:** `0.7966` | **M4:** `0.7919` | **M1:** `0.7887`.
  * Friedman omnibus $Q = 20.8331, df=7, p = 0.004025$. M5 vs M2: $+0.0132$ (`8/0/0`, raw $p=0.0078$, Holm $p=0.0547$ on Amendment 4; `0.0312` on Phase 7's 4-test family). M5 vs M3: $-0.0002$ (`3/4/1`, $W=14.0$, Holm $p=1.0000$, $r_{rb}=0.0000$).
  * **Held-Out Severities (`s = 0.15, 0.25`, `280` runs):** `Oracle = 0.8156`, `M3 = 0.8003`, `M5 = 0.8002`, `Prior-Only = 0.7923`, `M2 = 0.7861`, `M4 = 0.7736`, `M1 = 0.7705`.
  * **Initial Unseen (`150` runs):** `letter`: `M3 = 0.9372`, `M5 = 0.9367` (exceeding single-model `Oracle = 0.9303` due to soft-voting synergy across 26 classes); `adult`: `Oracle = 0.7889`, `M5 = 0.7864`, `M3 = 0.7861`.

---

## 6.2 Stage 3: ICISET-2026 Camera-Ready Revision Results ($N = 20$ Datasets, `1,240` Main + `380` Stress Conditions)

*Key Pipeline Improvement:* Enforcing exact calibrated-SVM parity (`CalibratedClassifierCV`) inside 3-fold OOF CV eliminated the earlier Sonar (`0.7750 -> 0.7808`) and Car-Evaluation (`0.9414 -> 0.9461`) mismatch.

### Table 6.1 — Per-Dataset Mean Test Macro-F1 Across All 20 OpenML Benchmarks (`results/revision_experiments/analysis/per_dataset_20_summary.csv` & `main.tex`)

| Group | Dataset | Conds | Oracle | **M3 (CV)** | **M5 (Hyb)** | Caruana-CleanVal | Caruana-OOF | KNORA-E-OOF | Always-XGB | M2 (Equal) | M1 (Single) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| KB | `wine-quality` | 75 | 0.3387 | 0.3141 | 0.3139 | 0.3102 | 0.3109 | 0.2972 | 0.3274 | 0.3002 | 0.3098 |
| KB | `mushroom` | 35 | 0.9997 | 0.9994 | 0.9994 | 0.9993 | 0.9997 | 0.9970 | 0.9985 | 0.9988 | 0.9996 |
| KB | `churn` | 75 | 0.8640 | 0.8595 | 0.8603 | 0.8613 | 0.8637 | 0.8231 | 0.8607 | 0.8066 | 0.8563 |
| KB | `glass` | 75 | 0.6755 | 0.6283 | 0.6210 | 0.6181 | 0.6056 | 0.6013 | 0.6081 | 0.6027 | 0.6305 |
| KB | `sonar` | 75 | 0.8242 | 0.7808 | 0.7808 | 0.7719 | 0.7793 | 0.7474 | 0.7918 | 0.7688 | 0.7609 |
| KB | `optdigits` | 75 | 0.9770 | 0.9790 | 0.9792 | 0.9784 | 0.9792 | 0.9748 | 0.9736 | 0.9763 | 0.9745 |
| KB | `banknote` | 75 | 0.9944 | 0.9897 | 0.9894 | 0.9926 | 0.9894 | 0.9882 | 0.9805 | 0.9879 | 0.9872 |
| KB | `car-evaluation` | 35 | 0.9407 | 0.9461 | 0.9439 | 0.9478 | 0.9457 | 0.9201 | 0.9271 | 0.9314 | 0.9353 |
| Unseen | `adult` | 15 | 0.7940 | 0.7919 | 0.7926 | 0.7941 | 0.7935 | 0.7770 | 0.7939 | 0.7884 | 0.7931 |
| Unseen | `letter` | 15 | 0.9313 | 0.9385 | 0.9379 | 0.9404 | 0.9411 | 0.9223 | 0.9240 | 0.9222 | 0.9292 |
| Unseen | `bank-marketing` | 15 | 0.7400 | 0.7195 | 0.7133 | 0.7374 | 0.7394 | 0.6810 | 0.7400 | 0.6702 | 0.7400 |
| Unseen | `satimage` | 75 | 0.8827 | 0.8809 | 0.8801 | 0.8816 | 0.8815 | 0.8658 | 0.8818 | 0.8660 | 0.8817 |
| Unseen | `phoneme` | 75 | 0.8536 | 0.8507 | 0.8497 | 0.8521 | 0.8520 | 0.8280 | 0.8415 | 0.8386 | 0.8491 |
| Unseen | `spambase` | 75 | 0.9383 | 0.9382 | 0.9382 | 0.9398 | 0.9387 | 0.9183 | 0.9378 | 0.9313 | 0.9370 |
| Unseen | `credit-g` | 75 | 0.6883 | 0.6740 | 0.6745 | 0.6655 | 0.6702 | 0.6531 | 0.6698 | 0.6633 | 0.6647 |
| Unseen | `vehicle` | 75 | 0.7573 | 0.7464 | 0.7447 | 0.7367 | 0.7462 | 0.7214 | 0.7353 | 0.7342 | 0.7420 |
| Unseen | `diabetes` | 75 | 0.7409 | 0.7198 | 0.7174 | 0.7160 | 0.7194 | 0.6899 | 0.7032 | 0.7057 | 0.7212 |
| Unseen | `breast-w` | 75 | 0.9634 | 0.9566 | 0.9565 | 0.9528 | 0.9564 | 0.9504 | 0.9471 | 0.9534 | 0.9561 |
| Unseen | `ionosphere` | 75 | 0.9261 | 0.9181 | 0.9167 | 0.9070 | 0.9124 | 0.8801 | 0.9007 | 0.8965 | 0.9131 |
| Unseen | `heart-disease` | 75 | 0.8754 | 0.8540 | 0.8547 | 0.8561 | 0.8522 | 0.8408 | 0.8264 | 0.8506 | 0.8435 |

### Table 6.2 — Master Scorecard Across $N=8$ KB (`520`), $N=12$ Unseen (`720`), and $N=20$ Combined (`1,240` Conditions, Dataset-Weighted)

| Strategy | KB ($N=8$) F1 | Unseen ($N=12$) F1 | **Combined ($N=20$) F1** | Acc. | Prec. | Rec. | MCAR ($n=352$) | Noise ($n=312$) | Outlier ($n=312$) | Label ($n=264$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Oracle` *(Single Test Ceiling)* | 0.8268 | 0.8409 | 0.8353 | 0.8783 | 0.8517 | 0.8289 | 0.8421 | 0.8250 | 0.8098 | 0.8368 |
| **M3 (In-Situ CV Weighting)** | **0.8121** | 0.8324 | **0.8243** | 0.8715 | 0.8412 | **0.8179** | 0.8258 | **0.8101** | **0.7992** | **0.8288** |
| `Caruana-OOF` ($B=20$) | 0.8092 | **0.8336** | 0.8238 | 0.8715 | 0.8404 | 0.8177 | 0.8259 | 0.8077 | 0.7966 | 0.8266 |
| **M5 (RobustSelect Hybrid)** | 0.8110 | 0.8313 | 0.8232 | **0.8716** | **0.8415** | 0.8164 | 0.8260 | 0.8091 | 0.7980 | 0.8269 |
| `Caruana-CleanVal` *(Privileged)* | 0.8099 | 0.8316 | 0.8230 | 0.8704 | 0.8407 | 0.8163 | **0.8267** | 0.8084 | 0.7928 | 0.8246 |
| `Top-2 Uniform CV` | 0.8097 | 0.8316 | 0.8228 | 0.8694 | 0.8380 | 0.8172 | 0.8265 | 0.8077 | 0.7985 | 0.8235 |
| `Linear-CV` (No Softmax) | 0.8100 | 0.8300 | 0.8220 | 0.8705 | 0.8403 | 0.8154 | 0.8263 | 0.8084 | 0.7947 | 0.8263 |
| `Caruana-CorruptVal` | 0.8071 | 0.8311 | 0.8215 | 0.8701 | 0.8389 | 0.8151 | 0.8258 | 0.8055 | 0.7930 | 0.8228 |
| `M1` (Best Single CV) | 0.8068 | 0.8309 | 0.8212 | 0.8672 | 0.8368 | 0.8156 | 0.8231 | 0.8058 | 0.7945 | 0.8247 |
| `Top-3 Uniform CV` | 0.8063 | 0.8295 | 0.8202 | 0.8675 | 0.8361 | 0.8144 | 0.8260 | 0.8086 | 0.7881 | 0.8222 |
| `Always-XGBoost` | 0.8085 | 0.8251 | 0.8185 | 0.8645 | 0.8329 | 0.8129 | 0.8215 | 0.8068 | 0.7989 | 0.8069 |
| `Prior-Only` ($\alpha=1.0$) | 0.8035 | 0.8246 | 0.8161 | 0.8691 | 0.8402 | 0.8080 | 0.8216 | 0.8055 | 0.7886 | 0.8184 |
| `KNORA-U-CleanVal` *(Privileged)* | 0.8051 | 0.8229 | 0.8158 | 0.8688 | 0.8404 | 0.8076 | 0.8244 | 0.8047 | 0.7834 | 0.8197 |
| `KNORA-E-CleanVal` *(Privileged)* | 0.8085 | 0.8181 | 0.8143 | 0.8651 | 0.8349 | 0.8068 | 0.8234 | 0.8020 | 0.7812 | 0.8185 |
| `KNORA-U-CorruptVal` | 0.8033 | 0.8214 | 0.8141 | 0.8677 | 0.8393 | 0.8061 | 0.8230 | 0.8032 | 0.7809 | 0.8183 |
| `Raw-CV` | 0.8020 | 0.8218 | 0.8139 | 0.8670 | 0.8375 | 0.8061 | 0.8219 | 0.8024 | 0.7841 | 0.8157 |
| `Always-Random Forest` | 0.8039 | 0.8199 | 0.8135 | 0.8649 | 0.8340 | 0.8075 | 0.8213 | 0.8029 | 0.7864 | 0.8148 |
| `KNORA-U-OOF` | 0.8016 | 0.8203 | 0.8128 | 0.8666 | 0.8376 | 0.8049 | 0.8208 | 0.8032 | 0.7788 | 0.8172 |
| `M4` (Historical Prior argmax) | 0.7911 | 0.8251 | 0.8115 | 0.8604 | 0.8294 | 0.8046 | 0.8135 | 0.8069 | 0.7974 | 0.7994 |
| `M2` (Equal Weighting) | 0.7966 | 0.8184 | 0.8097 | 0.8650 | 0.8359 | 0.8016 | 0.8194 | 0.8000 | 0.7751 | 0.8129 |
| `KNORA-E-CorruptVal` | 0.7982 | 0.8119 | 0.8064 | 0.8590 | 0.8286 | 0.7988 | 0.8193 | 0.7972 | 0.7703 | 0.8053 |
| `KNORA-E-OOF` | 0.7936 | 0.8107 | 0.8039 | 0.8567 | 0.8256 | 0.7967 | 0.8153 | 0.7936 | 0.7678 | 0.8036 |
| `Always-DT` / `LR` / `SVM` / `KNN` | — | — | `0.7541 / 0.7434 / 0.7386 / 0.7350` | — | — | — | — | — | — | — |

*Condition-weighted Macro-F1 ($N=20$, 1,240 conditions):* `Oracle = 0.8285`, `M3 = 0.8158`, `M5 = 0.8149`, `Caruana-OOF = 0.8141`, `Caruana-CleanVal = 0.8131`, `KNORA-E-OOF = 0.7954`, `M2 = 0.8020`.
*5-Seed Standard Deviation on KB:* `M3 = ±0.0092`, `M5 = ±0.0100`, `Caruana-CleanVal = ±0.0104` (combined $N=20$: `M3 = ±0.0072`).

### Table 6.3 — Inferential Hypothesis Testing ($N=20$ Datasets, 2,000-Bootstrap 95% CIs, Holm-Wilcoxon & TOST)
* **Friedman Omnibus ($N=20$):** $Q = 128.3523, df = 14, p < 10^{-19}$ (Unseen $N=12$: $Q = 60.7962, df = 10, p < 10^{-8}$).

| Comparison (M3 vs.) | Mean Diff. | 95% Bootstrap CI | Wins / Losses / Ties | Wilcoxon $W$ | Raw $p$ | Holm $p$ | Kerby $r_{rb}$ | Statistical Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `M2 (Equal Weight)` | +0.0146 | [+0.0092, +0.0210] | 20 / 0 / 0 | 0.0 | <0.0001 | **<0.0001** | +1.0000 | **Significant (M3 wins 20/20)** |
| `KNORA-E-OOF` | +0.0204 | [+0.0155, +0.0251] | 20 / 0 / 0 | 0.0 | <0.0001 | **<0.0001** | +1.0000 | **Significant (M3 wins 20/20)** |
| `KNORA-E-CorruptVal` | +0.0179 | [+0.0133, +0.0228] | 20 / 0 / 0 | 0.0 | <0.0001 | **<0.0001** | +1.0000 | **Significant (M3 wins 20/20)** |
| `KNORA-E-CleanVal` | +0.0100 | [+0.0059, +0.0141] | 17 / 2 / 1 | 8.0 | <0.0001 | **0.0005** | +0.9238 | **Significant** |
| `Always-Random Forest` | +0.0108 | [+0.0065, +0.0154] | 17 / 3 / 0 | 9.0 | 0.0001 | **0.0006** | +0.9143 | **Significant** |
| `Linear-CV (No Softmax)` | +0.0023 | [+0.0012, +0.0036] | 16 / 3 / 1 | 16.0 | 0.0003 | **0.0029** | +0.8476 | **Significant (proves $\tau=0.25$ value)** |
| `M1 (Best Single CV)` | +0.0030 | [-0.0003, +0.0062] | 14 / 6 / 0 | 42.0 | 0.0172 | 0.1374 | +0.6000 | Directional (not sig after Holm) |
| `M4 (Historical Prior)` | +0.0128 | [+0.0022, +0.0288] | 14 / 6 / 0 | 44.0 | 0.0215 | 0.1504 | +0.5810 | Directional (not sig after Holm) |
| `M5 (Hybrid α*)` | +0.0011 | [+0.0002, +0.0021] | 12 / 5 / 3 | 42.0 | 0.0323 | 0.1940 | +0.5579 | **TOST Equivalent** |
| `Top-2 Uniform CV` | +0.0014 | [+0.0003, +0.0028] | 13 / 6 / 1 | 49.0 | 0.0362 | 0.1940 | +0.5333 | Directional |
| `Always-XGBoost` | +0.0058 | [+0.0004, +0.0110] | 14 / 6 / 0 | 55.0 | 0.0637 | 0.2549 | +0.4762 | Non-significant |
| `Caruana-CorruptVal` | +0.0027 | [+0.0000, +0.0056] | 12 / 7 / 1 | 57.0 | 0.1336 | 0.4009 | +0.4000 | Parity / Slight M3 edge |
| `Caruana-CleanVal` | +0.0013 | [-0.0015, +0.0041] | 10 / 10 / 0 | 83.0 | 0.4304 | 0.8609 | +0.2095 | **TOST Equivalent** |
| `Caruana-OOF` | +0.0005 | [-0.0026, +0.0037] | 11 / 9 / 0 | 94.0 | 0.7012 | 0.8609 | +0.1048 | Statistical Parity |

* **Formal TOST Equivalence Tests ($N=20$, margin $\Delta_{\text{eq}} = \pm 0.005$ Macro-F1):**
  * **M5 vs. M3:** $\Delta = -0.00107$, paired-$t$ $p_{\text{TOST}} < 10^{-4}$, Wilcoxon $p_{\text{TOST}} = 5 \times 10^{-6}$ $\implies$ **Formally Equivalent.**
  * **M3 vs. Caruana-CleanVal:** $\Delta = +0.00132$, $p_{\text{TOST}, t} = 0.0114$, $p_{\text{TOST}, W} = 0.0042$ $\implies$ **Formally Equivalent** (without clean validation!).
  * **M5 vs. Caruana-CleanVal:** $\Delta = +0.00025$, $p_{\text{TOST}, t} = 0.0041$, $p_{\text{TOST}, W} = 0.0010$ $\implies$ **Formally Equivalent.**

### Table 6.4 — Stress-Test Corruptions (`380` KB Runs), Meta-Feature Audit ($N=20$) & Sensitivity Sweeps

| Stress Scenario | M3 (CV) | M5 (Hyb) | Caruana-OOF | KNORA-E-OOF | Always-XGB | M2 (Equal) | M1 (Single) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Extrapolated MCAR ($s=0.40$) | 0.7767 | 0.7788 | 0.7760 | 0.7666 | **0.7843** | 0.7704 | 0.7737 |
| Extrapolated Noise ($s=0.40$) | 0.7508 | 0.7500 | 0.7474 | 0.7371 | **0.7551** | 0.7445 | 0.7437 |
| Extrapolated Outlier ($s=0.40$) | 0.7206 | 0.7214 | 0.7157 | 0.6664 | **0.7274** | 0.6738 | 0.7206 |
| Compound 4-Way ($s=0.10$) | 0.7886 | 0.7888 | 0.7840 | 0.7572 | **0.7893** | 0.7659 | 0.7857 |
| Compound 4-Way ($s=0.15$) | 0.7592 | **0.7596** | 0.7569 | 0.7133 | 0.7550 | 0.7298 | 0.7520 |
| Asymmetric Cyclic Label ($s=0.10$) | 0.8177 | 0.8164 | **0.8202** | 0.7997 | 0.8098 | 0.8026 | 0.8109 |
| Asymmetric Cyclic Label ($s=0.20$) | **0.7865** | 0.7850 | 0.7803 | 0.7581 | 0.7586 | 0.7747 | 0.7722 |
| MNAR Missing ($s=0.20$) | **0.8123** | 0.8103 | 0.8122 | 0.7977 | 0.7995 | 0.7959 | 0.8079 |
| MNAR Missing ($s=0.30$) | 0.7941 | 0.7901 | **0.7972** | 0.7808 | 0.7809 | 0.7838 | 0.7898 |

* **$N=20$ Meta-Feature BH-FDR Audit (`216` tests):** **215 of 216 non-significant** ($p_{\text{adj}} \ge 0.1980$); only `n_samples` vs. XGBoost `label_noise` drop survives ($\rho = -0.7669, p = 0.0001, p_{\text{adj}} = 0.0172$). Confirms static summary descriptors do not predict corruption degradation.
* **Hyperparameter Sensitivity Sweeps (`520` KB / `280` fold runs):**
  * **Temperature $\tau$:** `0.05` (M3 `0.8111`), `0.10` (**`0.8124`**), `0.25` (**`0.8121`**), `0.50` (`0.8100`), `1.0` (`0.8067`), `2.0` (`0.8031` — decays toward uniform M2).
  * **Prior Weight $\alpha$:** `0.0` (**`0.8121`**) $\to$ `0.10` (`0.8120`) $\to$ `0.25` (`0.8113`) $\to$ `0.50` (`0.8103`) $\to$ `0.75` (`0.8081`) $\to$ `1.0` (`0.8035`) — strict monotonic decay as historical prior weight rises!
  * **Spread Guard $\delta_{\min}$:** Invariant at `0.8121` across `[0.0, 0.005, 0.01, 0.02]`; `0.8116` at `0.05`.
  * **CV Folds $k_{\text{CV}}$ (`280` runs at $s\in\{0.10,0.20\}$):** `k=2` (`0.8068`), **`k=3` (`0.8095`)**, `k=5` (`0.8075`), `k=10` (`0.8089`). $k_{\text{CV}}=3$ achieves the best Macro-F1 at minimal pass cost.

### Table 6.5 — Single-Threaded Runtime, Query Latency & Peak Memory (`n_jobs=1`, `tracemalloc`)

| Strategy | Train Complexity | Query Complexity | Sonar ($N=208$) Tr (s) / Inf (ms/1k) | Churn ($N=5\text{k}$) Tr (s) / Inf (ms/1k) | Adult ($N=48.8\text{k}$) Tr (s) / Inf (ms/1k) / RAM |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `Always-XGBoost` | $O(T_{\text{xgb}})$ | $O(P_{\text{xgb}})$ | 0.52 s / 306.9 ms | 1.50 s / 151.5 ms | 3.02 s / 16.3 ms |
| `Always-RF` | $O(T_{\text{rf}})$ | $O(P_{\text{rf}})$ | 0.59 s / 1569.5 ms | 2.02 s / 84.1 ms | 10.70 s / 62.5 ms |
| `Caruana` | $\sum_k T_k + O(B K N_{\text{val}})$ | $O(\sum_k P_k)$ | 4.73 s / 8086.4 ms | 8.53 s / 1122.0 ms | 248.86 s / 6826.6 ms |
| `KNORA-E` | $\sum_k T_k + O(N_{\text{val}} d)$ | $O(\sum_k P_k + N_{\text{val}} d)$ | 4.12 s / 8620.1 ms | 7.96 s / 1260.8 ms | 250.26 s / 7063.5 ms |
| **M3 / M5** | $(k_{\text{CV}} + 1)\sum_k T_k$ | $O(\sum_k P_k)$ | 18.68 s / 8086.4 ms | 28.69 s / 1122.0 ms | **513.38 s** / 6826.6 ms / **116.23 MB** |

*Practical Bottleneck:* On `Adult` ($48,842$ rows), Platt-calibrated RBF-SVM dominates fit time (`247.95s` base + `265.44s` 3-fold CV = `513.38s`), whereas `M3/M5` has **zero $O(N_{\text{val}} d)$ query neighbor lookup** (`2.31s` overhead saved vs. KNORA-E) and peaks at only `116.23 MB` RAM.

---

## 6.3 Direct Answers to All Research Questions (MRQ & RQ1–RQ6)

* **MRQ (Can historical robustness priors improve in-situ model selection over empirical CV alone?):** **No statistically significant gain.** In-situ 3-fold OOF temperature-scaled CV weighting (**M3**, `0.8243`) already captures the active corruption geometry directly on the target dataset; adding offline priors (**M5**, `0.8232`) achieves formal TOST equivalence ($p_W = 5\times 10^{-6}$).
* **RQ1 (Algorithm-specific degradation):** **Yes — Strongly Perturbation-Dependent.** KNN (`-0.1470`), SVM (`-0.1329`), and LR (`-0.1122`) collapse under $5\sigma$ Tukey outliers while XGBoost (`-0.0195`) and trees resist; Decision Trees (`-0.0618`) and XGBoost (`0.7586` at 20% asymmetric flips) drop more under label noise than Random Forest.
* **RQ2 & RQ3 (Dataset structure & meta-feature predictability):** **Weak / Null.** Across $N=8$ (`203/204` null, Mantel $r=-0.2117, p=0.4239$) and expanded $N=20$ (`215/216` null), static dataset summary statistics do **not** reliably predict corruption fragility.
* **RQ4 (Historical prior transferability):** Global prior $P_{\text{global}}$ outperforms discrete guessing (`0.8161` Prior-Only vs `0.8097` Equal Weight), but $k$-NN similarity weighting ($P_{\text{sim}}$) adds zero reliable gain over $P_{\text{global}}$ (Phase 5 Holm $p = 0.7500$).
* **RQ5 (Adaptive hybrid vs. individual & external baselines):** M3 (`0.8243`) significantly outperforms M2 (`0.8097`, 20/20 wins, $p_{\text{adj}}<0.0001$), Always-RF (`0.8135`, $p_{\text{adj}}=0.0006$), Linear-CV (`0.8220`, $p_{\text{adj}}=0.0029$), and KNORA-E across all 3 info regimes (`20/20` vs OOF/CorruptVal), while achieving **TOST equivalence with CleanVal Caruana** (`0.8230`, $p_{\text{TOST},W}=0.0042$).
* **RQ6 (Unseen domains & unseen shifts):** Holds across `12` unseen datasets (`M3 = 0.8324`, `Caruana-OOF = 0.8336`, `KNORA-E-OOF = 0.8107`; Friedman $Q=60.80, p<10^{-8}$), held-out severities `0.15/0.25` (`M3=0.8003, M5=0.8002`), and 380 stress tests (`M5=0.7596` top on Compound `0.15`; `M3=0.7865` top on 20% Asymmetric Label Noise vs `0.7586` XGBoost; `M3=0.8123` top on 20% MNAR).

---

# Part 7: Software Engineering, Architecture, Web UI, APIs, Testing & CLI

## 7.1 Repository Directory Map
* `main.py` — Unified master CLI (`--serve`, `--check`, `--recommend`, `--phase 1..7`, `--phase 7-pilot`). Generates `results/report_all.md` atomically and enforces the 25-point verification checklist.
* `config/` — `experiment.yaml` (locked v1.2.0, hash `acddc2117502`), `phase7_plan.yaml` (hash `2fa074f4...`), `phase7_plan_amendment_1.yaml`, `_2.yaml`, `_3.yaml`, `project.yaml`.
* `backend/app/`:
  * `core/` — `config.py`, `database.py` (SQLModel/SQLite), `logging_config.py`.
  * `models/` — `preprocessing.py` (`StrictPipeline`, `detect_features`, `SCALE_SENSITIVE_MODELS`), `phase1.py`.
  * `perturb/` — `engine.py` (deterministic SHA-256 seeded MCAR, Gaussian noise, $\pm 5\sigma$ outliers, label flips, Zero-Numeric Guard).
  * `services/` — `dataset_loader.py` (20 OpenML registry + provenance), `selection.py` (farthest-first diversity sampler), `splits.py` (60/20/20 stratified), `characterization.py`, `phase2_benchmark.py`, `phase3_robustness.py`, `phase4_analysis.py`, `phase6_ensemble.py` (`SafeSplitDict`, `convert_v_to_distribution`, `compute_ensemble_weights`, `build_calibrated_svm_pipeline`), `phase7_eval.py`, `phase7_pilot.py`.
  * `knowledge/` — `builder.py` (624-row KB + isolation assertions), `recommender.py` (`PriorRecommendationEngine`), `on_the_fly.py` (`compute_csv_metafeatures`, `recommend_for_csv`), `unseen_prep.py`.
  * `jobs/` — `runner.py` (background async job execution + SSE streaming + cancellation).
  * `api/v1/endpoints/` — 12 FastAPI route modules (`research`, `literature` [30 papers P01–P30], `datasets`, `phase1`–`phase7`, `jobs`, `user_datasets`).
* `frontend/src/`: React 18 + Vite + TypeScript (strict) + Tailwind CSS + Recharts + Zustand + TanStack + Lucide icons.
* `scripts/`: Revision benchmark runners (`run_revision_part1.py`, `run_revision_part2.py`, `analyze_revision_results.py`), figure generators (`generate_fig1_clean.py`, `generate_fig2_compact.py`, `generate_fig3_revision.py`), audit/verification scripts (`claims_lint.py`, `validate_latex.py`, `build_aip_docx.py`, `build_iciset_ppt.py`, `create_submission_zip.py`).
* `results/`: Parquet/JSON outputs for `phase2`–`phase7`, `external_benchmark`, `revision_experiments`, `user_uploads/`, `finalization/`, and `final_presentation_prompts/`.

## 7.2 Web Application Pages (All 10 Routes, Accessibility & Palette)
Served seamlessly on `http://127.0.0.1:8000` (with built `frontend/dist/` mounted on FastAPI):
1. `/` (`HomePage`) — Research KPIs, Honesty Banner, 7-step pipeline navigation, headline findings F1–F5.
2. `/datasets` (`DatasetsPage`) — 4 tabs (`All candidates (20)`, `Selected (8)`, `Held-out (2)`, `Not selected (10)`), drop reasons, and user session datasets (`My Datasets`).
3. `/benchmark` (`BenchmarkPage`) — Phase 2 clean baseline heatmap across 6 models $\times$ 8 datasets and Friedman test summary.
4. `/robustness` (`RobustnessPage` — *Perturbation Lab*) — Interactive degradation curves (`0%–30%`), `F1` vs `Relative Drop` toggle, Zero-Numeric Guard notice on categorical datasets, plus 1-seed custom upload robustness testing.
5. `/insights` (`InsightsPage`) — Findings F1–F4, 95% bootstrap CI degradation profiles, 204 BH-FDR univariate tests, Mantel test (`r = -0.212`), and 2D PCA similarity visualization.
6. `/recommender` (`RecommenderPage`) — CSV uploader (up to `50 MB`), smart delimiter/encoding auto-inspection, target selector & quantile binning, `Try sample (heart-disease)` button, OOD detection, LODO prior recommendations, and isolated What-If simulation (`WhatIfRecommenderEngine`).
7. `/ensemble` (`EnsemblePage` — *Ensemble Studio*) — Interactive $\alpha$ slider (`0.0–1.0`) with `<100ms` backend recomputation (`~50ms`), 4 weighting formulas (`linear`, `geometric`, `borda`, `softmax_z`), 3-bar visual comparison (`prior`, `cv_score`, `weight`), DOM `#weights-sum`, 660 vs 520 grid toggle, failure analysis tab, and async custom CSV evaluation via SSE.
8. `/evidence` (`EvidencePage`) — Live SHA-256 verification of `phase7_plan.yaml` & amendments, `phase7_deviations.md` viewer, and `evidence_bundle.zip` download.
9. `/method` (`MethodologyPage`) — Full methodology, protocols, and limitations rendered from `docs/methodology.md`.
10. `/about` (`AboutPage`) — Platform metadata (`submission-v3`), BibTeX citation copy, AI-assistance disclosure.

*Fixed Colorblind-Safe Model Palette (`frontend/src/lib/constants.ts` & `docs/facts.json`):*
`Logistic Regression`: `#3b82f6` (blue), `KNN`: `#8b5cf6` (purple), `Decision Tree`: `#f59e0b` (amber), `Random Forest`: `#10b981` (emerald), `SVM (RBF)`: `#ec4899` (pink), `XGBoost`: `#06b6d4` (cyan).

## 7.3 Software Quality, Verification & Command Reference
* **Automated Verification Recorded (`docs/FINAL_PROJECT_STATUS.md` & `12_final_project_readiness_report.md`):**
  * `python main.py --check` $\to$ **25 / 25 checks PASSED** (exit `0`).
  * `python -m pytest backend/tests` $\to$ **130 / 130 tests PASSED**.
  * `npm --prefix frontend run build` $\to$ **2,357 modules compiled**, `0` TypeScript errors.
  * `npx playwright test` (Chromium real-browser E2E) $\to$ **58 / 58 tests PASSED**, `0` console/network errors, `0` axe WCAG 2.1 AA violations across desktop (`1440px`) and mobile (`375px`) in light and dark modes.
  * `scripts/claims_lint.py` $\to$ `0` banned strings/overclaims.

### Essential PowerShell Command Reference
```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Launch full-stack web app (FastAPI + React) on http://127.0.0.1:8000
python main.py --serve

# Run 25-point verification checklist (exits 0 on pass)
python main.py --check

# Generate consolidated markdown report (results/report_all.md)
python main.py

# Get on-the-fly prior recommendation for any CSV
python main.py --recommend scratch/valid_sample.csv --target target

# Run backend tests & rebuild frontend
python -m pytest backend/tests
npm --prefix frontend run build

# Re-run ICISET-2026 N=20 revision experiments & analysis
python scripts/run_revision_part1.py
python scripts/run_revision_part2.py
python scripts/analyze_revision_results.py
```

---

# Part 8: Presentation Playbook (ICISET-2026, Capstone Defense & Live Demo)

## 8.1 Ready-to-Speak Pitches (Choose by Audience)

### 30-Second Elevator Pitch (Non-Technical / Industry)
> "In real-world AI, models trained on clean spreadsheets often fail silently when deployed on messy data full of missing entries, sensor spikes, and mislabeled records. **RobustSelect** tests 6 machine learning algorithms under controlled data corruptions and introduces a clean-validation-free ensembling strategy (**Method M3**) that automatically suppresses failing models using in-situ 3-fold cross-validation. Across 20 real-world benchmarks and 1,240 corruption conditions, M3 reaches **0.8243 Macro-F1**—matching clean-validation gold standards without needing an uncorrupted holdout set."

### 1-Minute Academic Pitch (Conference / Viva Opener)
> "Conventional ensemble selectors like Caruana's greedy selection and dynamic methods like KNORA assume access to a clean validation partition, which rarely exists when operational pipelines degrade. In **RobustSelect**, we investigate whether blending an offline Leave-One-Dataset-Out historical robustness prior (**Method M5**) with temperature-scaled 3-fold out-of-fold cross-validation (**Method M3**, $\tau=0.25$) improves tabular classification under missingness, Gaussian noise, $5\sigma$ Tukey outliers, and label noise. Across 20 OpenML datasets, 1,240 primary conditions, and 380 stress tests, we prove two decisive results: first, **M3 alone achieves 0.8243 Macro-F1**, establishing formal TOST statistical equivalence with clean-validation Caruana (`0.8230`, $p = 0.0042$) while decisively beating equal voting and matched KNORA-E (`20/20` wins, $p_{\text{adj}} < 0.0001$). Second, **M5 (`0.8232`) adds parity rather than gain** over M3 ($p_{\text{TOST}} < 10^{-5}$), and **215 of 216 static meta-feature tests are null**, proving that active in-fold CV captures corruption geometry directly."

---

## 8.2 Slide-by-Slide Speaker Guide: ICISET-2026 Conference Deck (`RobustSelect_ICISET2026.pptx`, 11 Slides)

| Slide | Title | Key Visual / Data on Slide | What to Say (Speaker Talking Points) |
| :---: | :--- | :--- | :--- |
| **1** | **Title & Authors** | Paper ID `314`, ICISET-2026 (23–24 Dec 2026), VIT Pune + co-authors | Introduce title, Paper ID 314, and co-authors from VIT Pune, PICT Pune, and TKIET Warananagar. |
| **2** | **Introduction** | Complementary failure drops ($N=8$ KB: KNN `-0.147`, SVM `-0.133`, LR `-0.112` vs XGB `-0.020` on outliers; DT `-0.062` vs RF/SVM `-0.024` on label flips) + Headline `0.8243` | Explain that tabular corruptions hit model families unevenly. Most selectors require clean validation sets; RobustSelect adapts weights directly inside corrupted training folds and checks whether offline priors help. |
| **3** | **Problem Description** | 4 gaps: (1) No clean val holdouts, (2) KNORA neighbor collapse (`0.8143 -> 0.8039` OOF), (3) M1 variance vs M2 pollution, (4) Unverified prior/meta-feature utility; Soft-vote objective equation | Walk through the 4 failure modes and state the formal goal: given only corrupted $D_{\text{train}}$, find soft-voting weights $\mathbf{w}$ maximizing test Macro-F1. |
| **4** | **Summary of Reviewed Literature** | Table of 4 anchor papers: Caruana (2004), Ko et al. KNORA (2008), Feurer et al. Auto-Sklearn 2.0 (2022), Walmsley et al. (2022) | Show how prior work either assumes clean validation splits, relies on fragile local $k$-NN neighbors, or omits multi-corruption matched OOF testing. |
| **5** | **Research Objectives** | 3 Objectives: (1) Leak-free M3 vs M5; (2) 20 OpenML datasets + matched `CorruptVal`/`OOF` + 380 stress tests; (3) Friedman/Holm/TOST + 216 FDR + sweeps + runtime/RAM | Frame the three objectives clearly—highlighting fairness (matched-information baselines) and statistical rigor (equivalence + FDR + runtime cost). |
| **6** | **Methodology / Proposed System** | 4-Phase workflow diagram (`fig1_robustselect_architecture`): Offline LODO $\to$ In-fold preprocessing $\to$ 3-fold OOF M3 ($\tau=0.25$) $\to$ M5 blend & soft vote | Explain how $\delta$, $R$, and LODO $P_{\text{global}}$ work offline, and how online deployment runs 3-fold stratified CV on corrupted $D_{\text{train}}$, applies the $\delta_{\min}=0.01$ spread guard, MinMax + softmax ($\tau=0.25$), optional $\alpha^*$ blending, and soft-voting inference. |
| **7** | **Experiments Conducted** | Setup (Python 3.13.2, `n_jobs=1`, `tracemalloc`), 20 OpenML datasets (`1,240` main + `380` stress + `280` $k_{\text{CV}}$), **Fig. 2 Vulnerability Heatmap** | Point directly to the heatmap: red blocks on KNN/SVM/LR under outliers vs cool blocks on XGBoost/RF, visually proving complementary failure modes. |
| **8** | **Results** | Master $N=20$ table, Friedman $Q=128.35$, Holm $p$-values, TOST ($p=0.0042$), stress leads, `215/216` null meta-features, Adult RAM `116.2 MB`, **Fig. 3 Sweep Panels** | Highlight **M3 = `0.8243`**, TOST equivalence to Caruana-CleanVal (`0.8230`), `20/20` sweep over M2 & KNORA-E-OOF, M3's `+0.0279` lead over XGBoost at 20% asymmetric label flips, and Fig. 3 showing $\tau \in [0.10, 0.25]$ stability and monotonic decay as prior weight $\alpha$ rises. |
| **9** | **Conclusions & Future Scope** | 4 Conclusions + 4 Future Directions (Nyström/linear SVM for $N>50\text{k}$, sample filtering $>30\%$ label flips, covariate/temporal drift, incremental OOF) | Summarize the double takeaway: **simple 3-fold OOF softmax weighting (M3) suffices without clean holdouts**, and static priors/meta-features are redundant. |
| **10** | **References** | `[1]–[20]` IEEE bibliography | Acknowledge foundational literature cleanly. |
| **11** | **Thank You & Q&A** | Paper ID 314, `hrishikesh.adep241@vit.edu`, co-authors | Invite questions on equivalence tests, negative findings, stress scenarios, or runtime cost. |

---

## 8.3 Capstone 15-Slide Presentation Structure (`results/final_presentation_prompts/`)
If presenting the **15-slide B.Tech Capstone Deck** (VIT Pune Group 2/3, Guide Prof. Nilam Honmane):
* **Slides 1–10:** (1) Title & Team Details, (2) Executive Abstract, (3) Introduction & Motivation, (4) Problem Statement, (5) Research Objectives & RQ1–RQ6, (6) Literature Review (6 verified papers), (7) Research Gaps, (8) Dataset Description (8 KB + 2 Unseen), (9) Preprocessing & 4 Perturbations, (10) Proposed Architecture & M1–M5.
* **Slides 11–15:** (11) Experimental Protocol & Cryptographic Quarantine Design (950 Phase 7 + 520 Amendment 4), (12) Phase 7 Results & Bar Chart (`Oracle 0.8268`, `M3 0.8100`, `M5 0.8098`, `M2 0.7966`, `M1 0.7887`), (13) External Benchmark – Amendment 4 (`Caruana 0.8099`, `KNORA-E 0.8083`, `KNORA-U 0.8051`, Friedman $Q=20.8331$), (14) Contributions, Limitations ($N=8$ power, $N=2$ transfer) & Future Roadmap, (15) Conclusion, References & Acknowledgements.
* *(Tip: If faculty ask whether those $N=8$ limitations were later resolved, point them directly to the ICISET-2026 Stage 3 extension covering $N=20$ datasets, matched OOF baselines, TOST equivalence, and 380 stress tests!)*

---

## 8.4 Step-by-Step Live Web UI Demonstration Script (`http://127.0.0.1:8000`)
1. **Launch:** Run `python main.py --serve` in PowerShell and open `http://127.0.0.1:8000`.
2. **Overview (`/`):** Highlight the Honesty Banner, KPI cards, 7-stage pipeline, and evidence badges (`Mixed`, `Weak`, `Inconclusive`).
3. **Datasets (`/datasets`):** Show the 4 tabs (`All candidates (20)`, `Selected (8)`, `Held-out (2)`, `Not selected (10)`). Explain farthest-first diversity sampling and why `adult`/`letter` were isolated.
4. **Clean Benchmark (`/benchmark`):** Show the Phase 2 heatmap (`240` runs) where XGBoost (`0.8272`) and Random Forest (`0.8231`) lead on clean data.
5. **Perturbation Lab (`/robustness`):** Switch to **Outliers** on `wine-quality` $\to$ point out KNN/SVM collapsing while XGBoost/RF hold steady. Switch to `mushroom` $\to$ demonstrate the **Zero-Numeric Guard** disabling continuous noise/outliers safely.
6. **Insights (`/insights`):** Show Findings F1–F4, the Mantel test card (`r = -0.212, p = 0.424`), 204 BH-FDR univariate tests (`1/204`), and 2D PCA (`68.1%`).
7. **Model Prior Recommender (`/recommender`):** Click **"Try sample (heart-disease)"** (or upload `scratch/valid_sample.csv` / Bank Marketing CSV) $\to$ show auto-detected encoding/delimiter, 9 meta-features, OOD distance check, `Low` confidence cap, and optionally run the **What-If Simulation**.
8. **Ensemble Studio (`/ensemble`):** Drag the **$\alpha$ slider** from `0.0` (pure M3 CV) to `1.0` (pure prior) $\to$ show live `<100ms` weight rebalancing summing to `1.000`, switch formulas (`Linear` vs `Geometric`/`Borda`/`Softmax-Z`), and inspect the Wilcoxon comparison table.
9. **Evidence (`/evidence`):** Show the matching live SHA-256 hash (`2fa074f4...`), Amendments, Deviations Log, and `evidence_bundle.zip` download.

---

# Part 9: Comprehensive Q&A Bank (60 Questions & Model Answers)

## Category A: Non-Technical & Business / General Audience Questions

**Q1. What does your project do in simple terms?**
**A:** When machine learning models move from clean college/lab datasets into messy real-world environments (missing entries, sensor glitches, typos, wrong labels), the "best" model often breaks. Our project tests 6 popular algorithms under 4 types of data damage and builds an adaptive voting system (**Method M3**) that automatically checks which models are surviving right now on the messy data and shifts voting power to them—without needing a clean backup test sheet.

**Q2. Why can't we just clean the data before training and stick to one good model?**
**A:** First, data cleaning (imputation, outlier filtering) is imperfect and can erase true extreme signals (like fraud spikes or rare medical readings). Second, **label noise** (wrong human diagnoses or mislabeled records) cannot be fixed simply by median imputation. Third, even on clean or imputed data, different datasets favor different algorithms (`KNN` wins `banknote` cleanly, `XGBoost` wins `churn`, `RF` wins `wine-quality`). Adaptive ensembling gives built-in fault tolerance across all scenarios.

**Q3. What real-world problems can use RobustSelect?**
**A:** Any tabular prediction pipeline where data degrades over time: hospital patient risk scoring with missing lab tests (SDG 3), industrial sensor predictive maintenance with noisy spikes (SDG 9), financial credit/fraud evaluation, and telecom churn modeling.

**Q4. Did your project succeed or fail if historical priors didn't improve accuracy?**
**A:** It succeeded scientifically and practically. Our core method **M3** achieved **0.8243 Macro-F1** across 20 benchmarks—statistically matching privileged clean-validation Caruana (`0.8230`) without clean holdouts and beating uniform voting (`20/20` wins) and KNORA-E (`20/20` wins). Discovering that historical priors (**M5**, `0.8232`) and static meta-features (`215/216` null) add no extra gain over in-situ CV saves teams from building unnecessary, fragile meta-learning infrastructure.

---

## Category B: Problem Motivation, Datasets & Leakage Prevention

**Q5. Why did you focus on tabular data instead of images or text?**
**A:** Vision (e.g., ImageNet-C) and NLP already have rich spatial/sequential structures and standardized corruption benchmarks. Tabular data mixes heterogeneous numeric and categorical columns with arbitrary scales and no spatial locality, making distance/margin learners acutely vulnerable to column-level corruptions.

**Q6. How were the datasets selected so you didn't cherry-pick favorable benchmarks?**
**A:** From a pool of 20 real OpenML datasets (`0` synthetic), Phase 1 used **greedy farthest-first (max-min) diversity sampling** across 7 standardized structural axes (`log(N)`, `log(D)`, classes, imbalance ratio, numeric ratio, natural missingness, difficulty proxy) plus 8 application domains—achieving 100% range coverage. In the ICISET-2026 revision, we evaluated **all 20 datasets** (`8` KB + `12` unseen).

**Q7. How do you guarantee zero data leakage in preprocessing and evaluation?**
**A:** Four layers: (1) Strict `60% / 20% / 20%` stratified splits across 5 fixed seeds; (2) Imputers, one-hot encoders, and standard scalers (`StandardScaler`) fit **exclusively inside training folds**; (3) `SafeSplitDict` and `test_read_counter` block any test-index access during model selection; (4) `verify_knowledge_base_isolation` guarantees unseen datasets and held-out severities never enter the knowledge base or meta-feature scaler.

**Q8. Why didn't you scale features for Decision Trees, Random Forest, and XGBoost?**
**A:** Tree splits evaluate single-feature order inequalities ($x_j > \theta$), which are strictly invariant to monotonic linear scaling like `StandardScaler`. Leaving trees unscaled follows standard ML best practice while isolating scaling for distance/margin learners (`LR`, `KNN`, `SVM`).

**Q9. Why did you use Median imputation instead of Mean imputation for numeric features?**
**A:** Under Tukey outliers ($\mu_j \pm 5\sigma_j$), the arithmetic mean is pulled sharply toward extreme spikes, corrupting every missing-value replacement. The median is breakdown-resistant to extreme outliers.

**Q10. Why did you use Macro-F1 instead of standard Accuracy as the primary metric?**
**A:** Datasets like `wine-quality` (`68.10:1` imbalance) and `bank-marketing` (`7.55:1`) are heavily skewed. A naive model predicting only the majority class gets high accuracy while completely failing on rare minority classes. Macro-F1 averages F1 equally across all classes.

---

## Category C: Perturbations & Stress Testing

**Q11. Explain the 4 primary perturbations and how they are parameterized.**
**A:** (1) `MCAR`: masks `round(s * N_tr * D)` feature cells as `NaN`; (2) `Feature Noise`: adds $\mathcal{N}(0, \sigma_j^2)$ Gaussian jitter to `round(s * N_tr * D_num)` numeric cells; (3) `Outliers`: replaces `round(s * N_tr * D_num)` numeric cells with $\mu_j \pm 5\sigma_j$; (4) `Label Noise`: flips `round(s * N_tr)` training labels uniformly to a different class. Severities span `5%, 10%, 20%, 30%` (label noise up to `20%`; held-out `15%, 25%`).

**Q12. What is the Zero-Numeric Guard?**
**A:** `mushroom` (22 categorical columns) and `car-evaluation` (6 categorical columns) have `0` numeric features. Gaussian noise and $5\sigma$ outliers are mathematically undefined on categorical symbols, so the perturbation engine skips them cleanly (`status='N/A'`), leaving `35` active conditions each instead of `75` (`8×75 - 2×40 = 520` KB conditions).

**Q13. Why is the $3,120$ Phase 3 run count smaller than $8 \times 6 \times 4 \times 4 \times 5 = 3,840$?**
**A:** Two deterministic exclusions: (1) Zero-Numeric Guard removes $2\text{ categorical datasets} \times 2\text{ numeric perturbations} \times 4\text{ sevs} \times 6\text{ models} \times 5\text{ seeds} = 480$ runs; (2) Label noise tests 3 severities (`5%, 10%, 20%`) rather than 4 ($8 \times 1 \times 6 \times 5 = 240$ runs excluded). $3,840 - 480 - 240 = \mathbf{3,120}$.

**Q14. What stress tests were added beyond single-factor i.i.d. corruptions?**
**A:** `380` KB stress runs in the revision: (1) `$s=0.40$` single-factor extrapolation (`100` runs), (2) simultaneous 4-way compound corruption at `0.10` and `0.15` (`80` runs), (3) class-conditional cyclic asymmetric label noise $y \to (y+1)\bmod C$ (`80` runs), and (4) upper-quantile MNAR missingness with $3\times$ higher dropout above the median (`120` runs).

**Q15. Why were `adult`, `letter`, and `bank-marketing` run on 1 seed (`42`) in the 20-dataset revision?**
**A:** Because Platt-calibrated RBF-SVM inside 3-fold OOF CV scales quadratically/cubically ($O(n^2)$–$O(n^3)$)—a single run on `Adult` (`48,842` rows) takes `513.38s` single-threaded, and `Letter` has `26` classes requiring multiclass OvO SVMs inside calibration folds. *(Note: Phase 7 did run 5 seeds for Adult & Letter under its uncalibrated-CV pass.)*

---

## Category D: Algorithms, Calibration & Prediction Mechanics

**Q16. Why do KNN and SVM collapse under outliers while XGBoost and Random Forest survive?**
**A:** KNN computes Euclidean distances and RBF-SVM computes squared-distance kernels $\exp(-\gamma \|\mathbf{x}-\mathbf{x}'\|^2)$ with soft margins sensitive to extreme vectors. Even with `StandardScaler`, a $\pm 5\sigma$ spike dominates vector norms. Decision trees and tree ensembles split on feature thresholds ($x_j > \theta$) which depend strictly on rank order—so a value at $+5\sigma$ or $+500\sigma$ falls on the exact same side of the split.

**Q17. Why does Random Forest beat XGBoost and single Decision Trees under label noise?**
**A:** Single Decision Trees overfit individual mislabeled leaves (`-0.0618` Phase 3 drop). XGBoost sequentially fits gradients on residual errors—when labels are flipped (`20%` asymmetric label noise), boosting chases mislabeled outliers (`0.7586` vs M3's `0.7865`). Random Forest averages 100 independent bootstrap trees (`0.8148` across $N=20$), canceling isolated flipped-label errors by majority vote.

**Q18. How does Method M3 actually compute weights and predict a test sample?**
**A:** (1) Split corrupted $D_{\text{train}}$ into 3 stratified folds; (2) Train all 6 calibrated pipelines inside each fold to produce pooled OOF predictions and Macro-F1 scores $\mathbf{v}$; (3) If $\max(\mathbf{v})-\min(\mathbf{v}) < 0.01$, assign $1/6$; else MinMax scale $\tilde{\mathbf{v}}$ and apply softmax $\hat{v}_m = \exp(\tilde{v}_m/\tau)/\sum_j \exp(\tilde{v}_j/\tau)$ with $\tau=0.25$; (4) Refit all 6 calibrated models on full $D_{\text{train}}$; (5) Predict $\hat{y}(\mathbf{x}) = \arg\max_c \sum_{m=1}^6 \hat{v}_m p_{m,c}(\mathbf{x})$.

**Q19. Why use temperature-scaled softmax ($\tau=0.25$) instead of simple linear MinMax normalization (`Linear-CV`)?**
**A:** Linear MinMax normalization gives non-trivial residual weights to mediocre models, whereas $\tau=0.25$ multiplies normalized differences by $1/\tau = 4.0$ inside `exp()`, giving top survivors $\sim 54.6\times$ more weight than collapsed models. Empirically across $N=20$ datasets, **M3 (`0.8243`) beats Linear-CV (`0.8220`) on 16/20 datasets** with Holm-adjusted **$p = 0.0029$** ($r_{rb}=+0.8476$).

**Q20. Why not just pick the single best CV model (M1)?**
**A:** On noisy or corrupted folds, the #1 discrete argmax model flips unpredictably across folds/seeds (high selection variance, `M1 = 0.8212`, `0.7887` in Phase 7). Continuous soft voting (**M3 = `0.8243`**) retains complementary probability calibration across strong models—even surpassing the single-model Oracle on 26-class `letter` (`0.9385` vs `0.9313`) and `car-evaluation` (`0.9461` vs `0.9407`).

**Q21. Why did you apply Platt sigmoid calibration to SVM, and what problem did you discover with it?**
**A:** Soft voting averages class probabilities, which `SVC` lacks by default. Adding 3-fold `CalibratedClassifierCV(method='sigmoid')` provides calibrated probabilities, **but** on small datasets (`sonar`, $N=208$, ~41 samples/fold), Platt sigmoid fitting suffered parameter variance (causing `calibrated_f1 < 0.5 * hard_f1` in `21/75` Sonar conditions in Phase 6). Furthermore, unifying calibrated-SVM *inside* 3-fold OOF CV in the revision eliminated the calibration mismatch between CV scoring and full-fit probabilities (`Sonar` M3 jumped `0.7750 -> 0.7808`).

**Q22. Explain the low-spread fallback guard ($\delta_{\min} = 0.01$).**
**A:** If all 6 models score within `0.01` Macro-F1 of each other (e.g., all near `0.999` on `mushroom`), dividing by $\max(\mathbf{v})-\min(\mathbf{v})$ magnifies tiny floating-point noise into arbitrary extreme weights. Returning uniform `1/6` protects stability; sensitivity sweeps confirm `0.8121` invariant performance across $\delta_{\min} \in [0.0, 0.02]$.

---

## Category E: External Baselines, Statistics & Tough Reviewer Defense

**Q23. What is the "information access asymmetry" with Caruana and KNORA?**
**A:** In standard papers, Caruana greedy selection and KNORA-E/U assume an uncorrupted 20% validation set (`CleanVal`, $D_{\text{val}} \sim P_{\text{clean}}$). RobustSelect M3/M5 never see clean validation labels—they use only corrupted $D_{\text{train}}$. In the revision, we also tested Caruana and KNORA under `CorruptVal` and matched 3-fold `OOF` so all methods could be compared on equal footing.

**Q24. Why do KNORA-E and KNORA-U degrade under `CorruptVal` and `OOF`?**
**A:** KNORA estimates local competence for each test query by finding its $k=7$ nearest neighbors in validation space and checking which base classifiers predicted those neighbors correctly. When validation features have noise/outliers or validation labels are flipped, Euclidean neighborhoods and neighbor labels become corrupted—dropping `KNORA-E` from `0.8143` (`CleanVal`) to `0.8064` (`CorruptVal`) and `0.8039` (`OOF`). M3 beats `KNORA-E-OOF` on **20/20 datasets** ($p_{\text{adj}} < 0.0001$).

**Q25. How can M3 and Caruana beat the `Oracle` on `Letter` and `Optdigits`?**
**A:** `Oracle` in our benchmark is defined strictly as the **best single candidate classifier** on the test split ($m^* = \arg\max_m F_1^{\text{test}}(m)$). On multi-class tasks like 26-class `letter`, a weighted soft-voting ensemble combining complementary decision boundaries (RF + XGBoost + calibrated SVM) generalizes better than any individual classifier alone.

**Q26. How do you prove statistical equivalence between M3 and Caruana-CleanVal instead of committing the fallacy "non-significant $p > 0.05$ means equal"?**
**A:** We ran formal **Two One-Sided Tests (TOST)** at equivalence margin $\Delta_{\text{eq}} = \pm 0.005$ Macro-F1 across $N=20$ datasets. Both one-sided tests rejected non-equivalence (`M3 vs Caruana-CleanVal`: $p_{\text{TOST}, t} = 0.0114, p_{\text{TOST}, W} = 0.0042$; `M5 vs M3`: $p_{\text{TOST}, W} = 5\times 10^{-6}$), formally proving statistical equivalence within half a percentage point.

**Q27. Why did `alpha^*` appear to be `0.25` in Phase 6 (660 rows) when M3 ($\alpha=0$) actually beats M5 ($\alpha=0.25$)?**
**A:** Excellent catch! In the early Phase 6 validation table (which included 140 clean baseline rows and uncalibrated CV SVM), the 660-row fixed-grid scan peaked slightly at $\alpha=0.25$ (`0.8121` vs `0.8117`), whereas on the 520 perturbed-only rows $\alpha=0.0$ led (`0.8088` vs `0.8086`), and raw Phase 6 `lodo_alpha_stars` ($\alpha^* = 0.75$ on Churn/Car-Eval) dropped M5 to `0.8096`. In the unified $N=20$ revision (`sens_alpha` sweep), Macro-F1 decreases **monotonically** from `0.8121` ($\alpha=0.0$) to `0.8035` ($\alpha=1.0$), confirming $\alpha=0.0$ (pure M3) is optimal.

**Q28. Explain why `204` tests were run in Phase 4 instead of `216`, and why `1` hit survived (`p = 4.96e-5`).**
**A:** $9\text{ meta-features} \times 6\text{ models} \times 4\text{ perturbations} = 216$. Because `mushroom` and `car-evaluation` are excluded from `feature_noise` and `outlier`, the remaining 6 numeric datasets all have constant `0.0%` baseline missingness (`std = 0`), making Spearman correlation undefined and dropping $6 \times 2 \times 1 = 12$ tests ($216 - 12 = 204$). The 1 surviving hit (`RF label noise vs imbalance_ratio`, $\rho = +1.0$) used exact enumeration over all $8! = 40,320$ permutations where $|\rho|=1$ occurs twice ($2/40,320 = 4.96\times 10^{-5}$, BH $p_{\text{adj}} = 0.0102$). When expanded to $N=20$ (`216` tests), that hit disappears and `215/216` tests remain non-significant ($p_{\text{adj}} \ge 0.1980$; only `n_samples` vs XGBoost label noise survives at $p_{\text{adj}}=0.0172$).

**Q29. Explain the Kerby Rank-Biserial effect size fix in `FINAL_METHODS_RESULTS_AUDIT.md`.**
**A:** When comparing M5 vs M3 on $N=8$ KB datasets in Phase 7, `sonar` was an exact tie (`0.0000`), leaving $N_{\text{nz}} = 7$ non-zero pairs ($T = 7\times 8 / 2 = 28$) with symmetric rank sums $W^+ = 14.0, W^- = 14.0$. Kerby's formula $(W^+ - W^-) / (W^+ + W^-) = 0 / 28 = \mathbf{0.0000}$, whereas an earlier script plugged $N=8$ ($T=36$) to yield `0.2222`. Our audit caught and corrected this across Table III and `analyze_revision_results.py`.

**Q30. Why did Phase 7 have quarantined runs (`quarantine_run2`), and were those results leaked?**
**A:** During early testing, a run completed 820 of 950 conditions before pre-flight verification was finalized. Per our strict anti-leakage protocol, we sealed those files in `results/phase7/quarantine_run2/` with SHA-256 hashes **without inspecting a single metric**, documented everything in `docs/phase7_deviations.md`, and later executed the authorized pre-registered runs cleanly (and extended to $N=20$ in the revision).

---

## Category F: Software Engineering, Live CSV Upload & Deployment

**Q31. How does the system parse messy user CSV uploads robustly?**
**A:** `sniff_delimiter_and_encoding()` in `user_datasets.py` tests encodings (`utf-8-sig`, `utf-8`, `latin-1`, `cp1252`), checks column-count consistency across `[',', ';', '\t', '|']` using `csv.reader` plus `csv.Sniffer`, strips enclosing header quotes, converts comma-formatted numeric strings (`"1,000,000"`), rejects ID columns and `<50` row datasets, and isolates uploads inside `results/user_uploads/<uuid>/`.

**Q32. Why does the backend use both SQLite and Parquet?**
**A:** SQLite (via SQLModel) manages relational job states, notes, and lightweight metadata, while Apache Parquet (`pyarrow`) stores large multi-dimensional numerical arrays (3,120 Phase 3 rows, 1,240+ revision rows with 148 columns) with exact IEEE-754 floating-point precision and fast columnar reads.

**Q33. How does the Ensemble Studio slider update in `<100ms` (`~50ms`) without retraining models?**
**A:** Precomputed validation probability matrices (`val_probs`) and 3-fold OOF scores (`v_scores`) for each `(dataset, perturbation, severity, seed)` are cached in `.npz` files under `results/phase6/val_probs/` and in memory (`_PROBS_CACHE`), while metrics use vectorized NumPy `bincount` confusion matrices instead of slow scikit-learn loops.

**Q34. What happens during a custom dataset job (`POST /api/v1/phase6/custom`)?**
**A:** It runs asynchronously via `runner.py` with SSE live progress: splits 60/20/20 (immediately deleting `X_test, y_test` unread), extracts 9 meta-features on train+val, checks OOD distance against the 8 KB sets, trains all 6 models on `X_train` with 3-fold stratified CV, computes adaptive weights at $\alpha=0.25$, and reports validation Macro-F1 vs Equal Weight and CV-Weighted baselines.

**Q35. What are the main limitations and future improvements?**
**A:** (1) Single-threaded training runtime on large tables (`513.38s` on `Adult` $N=48.8\text{k}$) is bottlenecked by $O(n^2)$ Platt-calibrated RBF-SVM inside CV $\to$ future work: substitute Nyström or linear SVM approximations for $N > 50,000$; (2) Under $>30\%$ asymmetric label noise, clean-sample filtering / sample confidence weighting inside CV folds would help; (3) Extend beyond synthetic shifts to temporal concept drift and covariate shift; (4) Add modern tabular deep learners (`TabPFN`, `FT-Transformer`).

---

## Category G: Deep-Dive Technical, Meta-Learning & Platform Questions (Q36–Q60)

**Q36. What are the exact 9 dataset meta-features extracted in Phase 4 & Phase 5?**
**A:** `n_samples`, `n_features`, `numeric_ratio`, `imbalance_ratio`, `missing_pct_overall`, `mean_abs_skewness`, `mean_kurtosis`, `mean_abs_pairwise_corr`, and `difficulty_proxy` (mean 5-fold CV Macro-F1 of Logistic Regression and Decision Tree on up to `2,000` rows). On purely categorical datasets (`mushroom`, `car-evaluation`), skewness, kurtosis, and pairwise correlation are stored as `NaN` (`n/a`), never `0.0`.

**Q37. How does `PriorRecommendationEngine` compute distances when some meta-features are `NaN`?**
**A:** First, `log1p` transforms skewed counts (`n_samples`, `n_features`, `imbalance_ratio`, `mean_kurtosis`), and KB means/stds standardize features strictly on the 8 KB sets. Then Euclidean distance is computed over the $k_{\text{avail}}$ shared non-NaN dimensions and rescaled by $\sqrt{9 / k_{\text{avail}}}$ so categorical and numeric datasets remain comparable.

**Q38. How does the Out-Of-Distribution (OOD) flag work for custom CSV uploads?**
**A:** `recommend_for_csv()` computes the nearest-neighbor distance from the uploaded CSV to the 8 KB datasets and compares it against `compute_kb_max_loo_nn_distance(engine)` (the largest leave-one-out nearest-neighbor distance inside the KB). If the uploaded dataset exceeds that threshold, it is flagged `OUT-OF-DISTRIBUTION (historical knowledge may be misleading)`.

**Q39. Why is recommendation confidence strictly capped at `Low` in the Recommender UI and CLI?**
**A:** Because Phase 5 Nested LODO evaluation showed `P_sim` and `P_blend` won only 5/8 outer folds over `P_global` (`p_Holm = 0.7500`), and Phase 4 Mantel testing showed `r = -0.2117, p = 0.4239`. Capping confidence at `Low` enforces scientific honesty so users never treat similarity recommendations as high-certainty guarantees.

**Q40. What are the 4 ensemble combination formulas available in Ensemble Studio?**
**A:** (1) `Linear` (primary): $w_m \propto \alpha p_m + (1-\alpha)\hat{v}_m$; (2) `Geometric` (sensitivity): $w_m \propto p_m^\alpha \cdot \hat{v}_m^{1-\alpha}$; (3) `Borda` (sensitivity): rank-based combination $\alpha \cdot \text{rank}(p_m) + (1-\alpha)\cdot \text{rank}(\hat{v}_m) + 0.1$; (4) `Softmax Z-scores` (sensitivity): $\text{softmax}(\alpha z(\mathbf{p}) + (1-\alpha)z(\mathbf{v}))$.

**Q41. Why does the `Bank Marketing` CSV dataset test the platform's parser so well?**
**A:** The UCI Bank Marketing dataset (`4,521` rows $\times$ `17` columns in test E2E / `45,211` rows in OpenML 1461) uses semicolons (`;`) as delimiters and wraps column names and values in double quotes (`"job"`, `"marital"`). Bare `pd.read_csv()` collapses all 17 columns into 1 column; our `sniff_delimiter_and_encoding()` automatically detects `;`, strips quotes, and identifies `y` as the binary classification target.

**Q42. What happens when a user uploads a CSV whose target is a continuous price or ID column?**
**A:** ID-like columns (`>50%` unique values or matching regex `id|country|rank|row`) are rejected with a clear `HTTP 400` message suggesting valid discrete columns or quantile binning. Continuous numeric columns with `>5` unique values appear as `binning_candidates`, allowing the user to enable quantile binning (`2` to `5` bins `Q1..Qn`) via `pd.qcut` with a warning badge.

**Q43. Explain the difference between "dataset-weighted" and "condition-weighted" grand means.**
**A:** In **dataset-weighted** averaging, we compute the mean Macro-F1 across all conditions within each dataset first, then take the unweighted average across all datasets—giving each dataset equal statistical weight (`1/20`) as an independent unit of analysis (Demšar, 2006). In **condition-weighted** averaging, every individual run/condition gets equal weight (which slightly weights 75-condition datasets more than 15-condition large datasets or 35-condition categorical datasets). Both agree (`M3` ranks #1: `0.8243` dataset-weighted, `0.8158` condition-weighted).

**Q44. Why is `k_CV = 3` used instead of `5` or `10` folds in Method M3?**
**A:** In our `280`-run fold-count sweep (`k_CV` $\in \{2, 3, 5, 10\}$ at $s\in\{0.10, 0.20\}$), `k_CV = 3` achieved the **highest Macro-F1 (`0.8095`)** ahead of `k=10` (`0.8089`), `k=5` (`0.8075`), and `k=2` (`0.8068`), while requiring only $3+1=4$ model fit passes instead of $6$ or $11$—cutting training cost nearly $3\times$ vs 10-fold CV.

**Q45. Why did `tau = 0.25` get selected for the softmax temperature?**
**A:** Sweeping $\tau \in \{0.05, 0.10, 0.25, 0.50, 1.0, 2.0\}$ across 520 KB conditions showed a smooth plateau peak in $[0.10, 0.25]$ (`0.8124` and `0.8121`), whereas high temperatures ($\tau = 2.0 \implies 0.8031$) blur weights back toward uniform M2 and ultra-low $\tau$ ($0.05 \implies 0.8111$) approaches brittle argmax M1.

**Q46. Why did `M5` beat `M3` on `Compound 0.15` (`0.7596` vs `0.7592`) and `Extrapolated Outlier 0.40` (`0.7214` vs `0.7206`), yet tie or trail overall?**
**A:** Under extreme simultaneous multi-way damage (`Compound 0.15`) or 40% outliers, 3-fold OOF scores on small training splits become noisier, so adding a 25% tree-heavy prior (`XGB=0.279, RF=0.235`) acts as mild regularization (`+0.0004` to `+0.0008`). Across the full 1,240-condition benchmark, however, the difference is statistically indistinguishable (`p_TOST = 5e-6`).

**Q47. Why did `Always-XGBoost` lead `0.40` single-factor extrapolation (`0.7843` MCAR, `0.7551` Noise, `0.7274` Outlier) yet lose badly on `20%` asymmetric label noise (`0.7586` vs M3 `0.7865`)?**
**A:** Gradient boosting sequentially fits pseudo-residuals of previous trees. When features are corrupted (`MCAR`, `Noise`, `Outliers`), boosting's tree splits ignore scale spikes and leverage clean labels effectively. When **labels** are systematically flipped (`y -> (y+1) mod C`), XGBoost aggressively fits the corrupted class transitions, whereas M3 shifts weight toward Random Forest, SVM, and KNN, gaining `+0.0279` Macro-F1!

**Q48. How does `WhatIfRecommenderEngine` avoid contaminating the published research KB?**
**A:** In `user_datasets.py`, `compute_what_if_prior()` loads `results/phase5/knowledge_base.parquet` into a fresh in-memory DataFrame copy, appends the user upload's measured 1-seed degradation rows, instantiates a temporary `WhatIfRecommenderEngine` subclass, computes shifted rankings, and returns the diff—never writing back to `results/phase5/`.

**Q49. What is the difference between `Caruana-CleanVal`, `Caruana-CorruptVal`, and `Caruana-OOF`?**
**A:** All use Caruana's forward greedy selection ($B=20$ bags with replacement), differing strictly in what validation feedback they observe: `CleanVal` uses an uncorrupted 20% holdout (privileged), `CorruptVal` uses a corrupted 20% holdout, and `OOF` uses 3-fold out-of-fold predictions inside corrupted $D_{\text{train}}$ (matched to M3/M5's exact zero-extra-data budget). On larger unseen tables (`N=12`), pooling 60% OOF gives Caruana $3\times$ more fitting targets than a 20% holdout, letting `Caruana-OOF` reach `0.8336` vs `M3` `0.8324` ($p_{\text{adj}} = 0.8609$).

**Q50. Why is `M3 / M5` query inference latency on `Adult` (`6,826.6 ms / 1k`) much higher than `Always-XGBoost` (`16.3 ms / 1k`)?**
**A:** Because M3/M5 queries all 6 fitted base models (`O(sum_k P_k)`), and RBF-SVM (`SVC`) prediction scales linearly with the number of support vectors (`n_SV` $\times$ `d`), dominating query latency. Unlike KNORA-E (`7,063.5 ms / 1k`), however, M3/M5 incurs **zero** $O(N_{\text{val}}d)$ nearest-neighbor lookup cost.

**Q51. How much memory does M3/M5 use on the largest dataset (`Adult`, `48,842` rows)?**
**A:** Single-threaded `tracemalloc` profiling (`complexity_profile.csv`) recorded a peak memory footprint of **`116.23 MB`** on `Adult` (and `4.06 MB` on `Churn`, `1.31 MB` on `Sonar`), making it easily deployable on standard laptops and modest cloud containers.

**Q52. What does the 25-point verification checklist (`python main.py --check`) actually verify?**
**A:** It programmatically checks config hash integrity (`acddc2117502`), zero synthetic datasets in locked config, Phase 2 rank/win sums (`21.0` and `8.0`), exact Phase 3 run counts (`3,120`) and perturbation parity, Zero-Numeric Guard exclusions, Phase 4/5 LODO isolation (zero unseen datasets in KB, zero held-out severities `0.15/0.25` in KB), Phase 6 leakage counters (`test_read_counter == 0`), and report generation consistency—exiting `0` only if all 25 pass.

**Q53. What is the `claims_lint.py` script?**
**A:** A verification script (`scripts/claims_lint.py`) built during the `submission-v3` quality pass that scans documentation and UI strings for 20 banned/overclaimed phrases (e.g., claiming M5 statistically outperforms M3, claiming meta-features predict degradation, or misreporting equal weights as adaptive), enforcing zero scientific hype.

**Q54. How are frontend accessibility and UI reliability guaranteed?**
**A:** The React UI implements WCAG 2.1 AA contrast, keyboard navigation, skip links, `Ctrl/Cmd+K` command palette (`sr-only` accessible labels), ARIA landmarks, "View as table" toggles + PNG/CSV exports on charts, and fixed colorblind-safe model colors—verified by **58/58 Playwright real-browser tests** with **0 axe-core violations** across desktop (`1440px`) and mobile (`375px`) in light and dark themes.

**Q55. Explain the exact difference between the `Phase 6` (`0.8117`), `Phase 7` (`0.8100`), and `Revision KB` (`0.8121`) numbers for M3.**
**A:** (1) `0.8117` is the **validation** Macro-F1 across `660` Phase 6 rows (including 140 clean rows, with `probability=False` inside 3-fold SVM CV); (2) `0.8100` is the **test** Macro-F1 across `520` Phase 7 KB conditions (under `probability=False` inside CV); (3) `0.8121` is the **test** Macro-F1 across `520` KB conditions in the revision after enforcing calibrated Platt-SVM parity inside 3-fold CV (resolving Sonar/Car-Eval calibration mismatch). Across all `N=20` datasets (`1,240` conditions), M3 reaches **`0.8243`**.

**Q56. Why was `statsmodels` missing earlier and how was it fixed?**
**A:** Early `phase4_analysis.py` imported `multipletests` from `statsmodels`, which was listed in `PROJECT_BRIEF.md` but omitted from `requirements.txt`. It was fixed by adding `statsmodels>=0.14.0` to `requirements.txt` and re-verifying in a fresh-clone check (`docs/FINAL_PROJECT_STATUS.md`).

**Q57. How does RobustSelect align with UN Sustainable Development Goals (SDGs)?**
**A:** Mapped in `SDG_CO_PO_PSO_Mapping_RobustSelect.csv`: **SDG 9** (`Industry, Innovation & Infrastructure`, avg `2.8/3.0`) via resilient industrial ML pipelines; **SDG 3** (`Good Health & Well-being`, avg `2.4/3.0`) via safer medical classification under noisy/missing clinical tables; and **SDG 12** (`Responsible Consumption & Production`, avg `2.4/3.0`) via lightweight CPU ensembling (`116.23 MB` max RAM) instead of energy-intensive neural AutoML search.

**Q58. How can a practitioner apply RobustSelect's takeaway immediately in their own ML pipeline without using our web app?**
**A:** Keep a compact diverse portfolio (`Logistic Regression`, `Random Forest`, `XGBoost`, calibrated `SVM`), fit preprocessing strictly inside training folds, run **3-fold stratified OOF CV** on the training data, apply MinMax + temperature-scaled softmax ($\tau = 0.25$) with a `0.01` low-spread uniform fallback, and soft-vote the refitted models—no clean validation split or meta-feature store needed!

**Q59. If an external examiner asks "Why didn't you include neural networks like TabNet or TabPFN?", how should you respond?**
**A:** Pre-registered scope rules (`PROJECT_BRIEF.md` Section 5) deliberately constrained the base portfolio to 6 classical, interpretable tabular families (`LR`, `KNN`, `DT`, `RF`, `SVM`, `XGBoost`) to isolate inductive-bias mechanics cleanly before adding deep/foundation models. Benchmarking `TabPFN` and `FT-Transformer` is explicitly charted in our Future Scope.

**Q60. What single takeaway should the audience remember after the presentation ends?**
**A:** **"Don't trust static single models or complex meta-feature heuristics on messy tabular data: simple temperature-scaled 3-fold OOF soft voting (`M3`, $\tau=0.25$) automatically drops broken learners, requires zero clean validation holdouts, and matches clean-validation Caruana selection (`0.8243` vs `0.8230` Macro-F1 across 20 datasets)."**

---

# Part 10: Master Technical Glossary (A–Z) & Quick-Check Cheat Sheet

## 10.1 Master Glossary (A–Z)
* **Adaptive Model Selection:** Dynamically computing classifier choices or ensemble probability weights per dataset/condition instead of locking in one fixed model.
* **AUC Degradation ($\text{AUC}_{\text{deg}}$):** Normalized trapezoidal area under the performance-drop curve across severities; summarizes cumulative vulnerability.
* **Benjamini-Hochberg (BH) FDR:** Multiple-testing correction controlling the False Discovery Rate ($q < 0.05$) across many correlation hypotheses (`204` tests in Phase 4; `216` across $N=20$).
* **Caruana Greedy Ensemble Selection:** Iterative forward selection with replacement ($B=20$ bags) greedily adding the model maximizing validation Macro-F1 (Caruana et al., ICML 2004).
* **Data-Centric AI:** Paradigm treating data quality, corruption profiling, and training hygiene as primary drivers of model reliability rather than architecture tweaks alone.
* **Data Leakage:** Contamination of training/selection routines with validation or test distribution information, inflating apparent scores.
* **Farthest-First (Max-Min) Sampling:** Greedy diversity algorithm sequentially choosing the candidate dataset maximally distant from all already-selected datasets in standardized meta-feature space.
* **Friedman Omnibus Test:** Non-parametric rank-based test checking whether $\ge 3$ methods differ significantly across $N$ datasets (Demšar, 2006).
* **Holm-Bonferroni Step-Down Correction:** Sequentially adjusted multiple-comparison $p$-value procedure controlling family-wise error rate without overly conservative Bonferroni penalties.
* **Inductive Bias:** Mathematical assumptions an algorithm uses to generalize (e.g., linear hyperplanes in LR, Euclidean neighborhoods in KNN, orthogonal rank splits in trees).
* **Kendall's Concordance ($W$):** Non-parametric agreement coefficient ($0 \le W \le 1$) measuring whether dataset rankings agree across perturbations.
* **Kerby Rank-Biserial Correlation ($r_{rb}$):** Effect size for paired Wilcoxon tests, $r_{rb} = (W^+ - W^-) / (W^+ + W^-)$ over non-zero pairs.
* **KNORA-E / KNORA-U:** Dynamic Ensemble Selection (DES) algorithms selecting or weighting classifiers per test query based on exact/union competence over $k=7$ nearest validation neighbors (Ko et al., 2008).
* **Leave-One-Dataset-Out (LODO):** Cross-dataset isolation protocol holding out target dataset $D_k$ completely from the KB, scaler, and nested hyperparameter tuning.
* **Macro-F1:** Unweighted arithmetic mean of per-class F1 scores; primary metric preventing majority classes from masking minority failures.
* **Mantel Test:** Matrix permutation correlation test (`10,000` permutations) comparing meta-feature distance matrices against degradation distance matrices.
* **MCAR / MNAR Missingness:** Missing Completely At Random (uniform cell masking) vs. Missing Not At Random (upper-quantile $3\times$ higher dropout).
* **OOF (Out-Of-Fold) Predictions:** Predictions obtained for every training sample strictly when that sample sits in the held-out fold of $k$-fold CV.
* **Platt Scaling:** Logistic sigmoid fitted via 3-fold CV on SVM decision margins (`CalibratedClassifierCV`) to produce calibrated probabilities for soft voting.
* **$P_{\text{global}} / P_{\text{sim}} / P_{\text{blend}}$:** Offline LODO historical robustness priors (dataset-agnostic global average, $k=3$ similarity-weighted, and nested $\lambda$ blend).
* **Soft Voting:** Averaging predicted class probability vectors $\sum_m w_m \mathbf{p}_m(\mathbf{x})$ before taking $\arg\max_c$.
* **TOST Equivalence Test:** Two One-Sided Tests establishing statistical parity within a pre-specified margin ($\Delta_{\text{eq}} = \pm 0.005$ Macro-F1).
* **Tukey Outliers:** Extreme feature replacements at $\mu_j \pm 5\sigma_j$ testing robustness to sensor spikes/typos.
* **Wilcoxon Signed-Rank Test:** Non-parametric paired difference test comparing two strategies across datasets without normality assumptions.
* **Zero-Numeric Guard:** Safety rule bypassing numeric noise and outlier injection on categorical-only datasets (`mushroom`, `car-evaluation`).

## 10.2 One-Page Last-Minute Revision Cheat Sheet

```text
================================================================================
                   ROBUSTSELECT — MASTER CHEAT SHEET (ALL FACTS)
================================================================================
1. CORE IDEA:
   In messy tabular data without clean validation holdouts, 3-fold OOF
   temperature-scaled soft voting (M3, tau=0.25) suppresses collapsed models and
   matches clean-validation Caruana selection — while offline historical priors
   (M5) and static meta-features add parity, not extra accuracy.

2. TWO MILESTONES (DO NOT MIX NUMBERS):
   * Capstone Web App / Phases 1-7 (N=8 KB + 2 Unseen = 10 sets):
     - Phase 2 Clean (240): XGB 0.8272 (rank 2.25), RF 0.8231 (2.31), Q=14.00
     - Phase 3 Corrupt (3,120): Outliers crush KNN (-0.1470), SVM (-0.1329),
       LR (-0.1122) vs XGB (-0.0195); Label flips crush DT (-0.0618)
     - Phase 4 Meta (8 KB): Kendall W=0.5206 (outliers p=0.008); Mantel r=-0.2117
       (p=0.4239); 204 BH-FDR tests -> 1 hit (RF label noise vs IR, rho=1.0)
     - Phase 7 Test (950 conds, 50 reads) + Ext Benchmark (520 conds, 40 reads):
       Oracle 0.8268 | M3 0.8100 | Caruana 0.8099 | M5 0.8098 | KNORA-E 0.8083
   * ICISET-2026 Camera-Ready Revision (Paper #314, N=8 KB + 12 Unseen = 20 sets):
     - Calibrated-SVM CV parity fix + matched CorruptVal & OOF external baselines
     - 1,240 primary conds + 380 stress tests + 280 k_CV runs + runtime/RAM
     - Combined N=20 (Macro-F1):
       Oracle 0.8353 | M3 0.8243 (0.8715 Acc) | Caruana-OOF 0.8238 |
       M5 0.8232 | Caruana-CleanVal 0.8230 | Top-2 0.8228 | Linear-CV 0.8220 |
       M1 0.8212 | Always-XGB 0.8185 | Always-RF 0.8135 | M2 0.8097 |
       KNORA-E-OOF 0.8039
     - Friedman N=20: Q=128.3523 (p < 1e-19); Unseen N=12: Q=60.7962 (p < 1e-8)
     - M3 beats M2 & KNORA-E-OOF/Corrupt (20/20, p_adj < 0.0001),
       KNORA-E-CleanVal (p_adj=0.0005), Always-RF (0.0006), Linear-CV (0.0029)
     - TOST Equivalence (+-0.005): M5 == M3 (p_W=5e-6); M3 == Caruana-CleanVal
       (p_W=0.0042)
     - Meta-Feature N=20 Audit: 215/216 null (p_adj >= 0.1980)
     - Stress Leads: M5 leads Compound 0.15 (0.7596); M3 leads 20% Asym Label
       (0.7865 vs 0.7586 XGB) and 20% MNAR (0.8123)
     - Complexity (Adult 48.8k): M3/M5 train 513.38s (2.07x Caruana), 116.23 MB

3. PREDICTION EQUATION TO REMEMBER:
   v_m = OOF Macro-F1 -> (if spread >= 0.01) v_tilde = MinMax(v)
   v_hat = softmax(v_tilde / 0.25)        [Method M3]
   w_M5  = alpha * P_global + (1-alpha) * v_hat   [Method M5, alpha*=0.25]
   y_hat = argmax_c sum_m w_m * p_{m,c}(x)
================================================================================
```

---

## 10.3 Ready-to-Use Prompts After Uploading This File to an AI Platform

Once you upload `RobustSelect_Master_AI_Knowledge_Base.md` (or `.docx`) to ChatGPT, Claude, Gemini, or NotebookLM, paste any of these prompts:

* **For Oral Viva / Exam Practice:**
  > *"Using only the uploaded RobustSelect Master Knowledge Base, act as a strict PhD/Capstone examiner. Ask me one technical or statistical question at a time (covering prediction math, leakage prevention, TOST equivalence, and our negative prior finding), wait for my answer, grade it out of 10, and tell me any exact numbers or details I missed."*
* **For Conference Presentation Prep (ICISET-2026):**
  > *"Using Section 8.2 and the Stage 3 N=20 results in the uploaded document, generate crisp 8-minute speaker scripts for Slides 1–11 of `RobustSelect_ICISET2026.pptx`, highlighting exact numbers (`0.8243`, TOST `p=0.0042`, `215/216` null meta-features) and transitions between slides."*
* **For Non-Technical Audience / Management / HR Interview:**
  > *"Explain our RobustSelect project to a non-technical recruiter or product manager in 2 minutes using the analogies from Part 1, explaining why Method M3 solves dirty-data prediction failures and what our honest negative finding saved."*
* **For Live Q&A Quick Lookup During Presentation:**
  > *"An audience member just asked: '[paste question]'. Give me a 3-sentence crisp spoken answer citing exact verified numbers from the uploaded document, plus one backup detail if they follow up."*
