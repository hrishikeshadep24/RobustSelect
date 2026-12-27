# scripts/builder/chapter3_4.py
"""Chapter 3 and Chapter 4 content."""

CHAPTER_3_AND_4 = """
<div style="page-break-after: always;"></div>

# Chapter 3 — Complete Project Architecture

This chapter provides a verified, structural breakdown of the repository. Every directory, entry point, and source file described below was inspected directly on the local disk.

---

### 3.1 Repository Directory Tree

```
RobustSelect/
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
| `backend/app/perturb/engine.py` | Synthetic corruption generator (MCAR, Noise, Outliers, Labels) | Feature matrix $X$, labels $y$, severity $s$, seed | Corrupted $X_{\text{pert}}, y_{\text{pert}}$, audit log | Phase 3 runner, Unit tests | **Crucial** |
| `backend/app/services/dataset_loader.py` | OpenML dataset ingestion & raw Parquet caching | Dataset name, cache directory | Clean pandas DataFrame, metadata | Phase 1, Phase 2, Phase 3 | **Crucial** |
| `backend/app/services/splits.py` | Stratified 60/20/20 train/val/test splitting | Clean DataFrame, seed, split ratios | Dict of train/val/test row indices | All experimental phases | **Crucial** |
| `backend/app/services/characterization.py`| Computes 9 meta-features & difficulty proxy | Feature matrix $X$, labels $y$ | Meta-feature dictionary | Phase 4 analysis, Prior engine | **Crucial** |
| `backend/app/services/phase2_benchmark.py`| Executes clean baseline benchmarks across 6 models | Raw datasets, split indices, seeds | `baseline.parquet`, Friedman $Q$ | Phase 2 API, `main.py` | **Crucial** |
| `backend/app/services/phase3_robustness.py`| Runs 3,120 controlled perturbation experiments | Perturb engine, candidate models | `robustness_runs.parquet` | Phase 3 API, `main.py` | **Crucial** |
| `backend/app/services/phase4_analysis.py`| Statistical tests (Mantel, Friedman, BH-FDR) | Robustness Parquet, meta-features | Degradation curves, FDR table | Phase 4 API, `main.py` | **Crucial** |
| `backend/app/knowledge/recommender.py`| Bayesian prior recommendation engine | Knowledge base Parquet, target dataset | Model prior probabilities ($P_{\text{global}}, P_{\text{sim}}$) | Phase 5 API, Phase 6 ensemble | **Crucial** |
| `backend/app/services/phase6_ensemble.py`| Adaptive hybrid ensemble & Wilcoxon significance | Validation predictions, priors, $\alpha$ | 660-row evaluation grid, $p$-values | Phase 6 API, `main.py` | **Crucial** |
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
In `app.services.phase2_benchmark.run_benchmark_job()`, all 6 candidate algorithms are fitted on the clean 60% training partition and evaluated on the clean 20% validation split. This generates 240 benchmark records (8 datasets $\times$ 6 algorithms $\times$ 5 seeds), recorded in `results/phase2/baseline.parquet`. Macro-F1 scores, accuracy, macro-precision, and macro-recall are computed. Friedman omnibus tests determine whether baseline algorithm differences are statistically significant ($Q = 14.00, p = 0.0156$).

#### Stage 6: Phase 3 Controlled Perturbation Grid
`app.services.phase3_robustness.run_robustness_job()` executes the large-scale stress test:
* For each dataset, seed, perturbation type, and active severity level, `app.perturb.engine` injects synthetic corruption into the training partition only (`pollution_mode=train`).
* The **Zero-Numeric Guard** automatically detects that `mushroom` and `car-evaluation` contain zero numerical features, safely skipping feature noise and outlier injections.
* The 6 models are trained on the corrupted training data and evaluated on the **clean** validation partition.
* Performance drop metrics ($\Delta_{\text{abs}}, \Delta_{\text{rel}}$, AUC of degradation, seed stability) are calculated against the Phase 2 clean baseline.
* Exactly 3,120 active perturbation runs are completed and appended to `results/phase3/robustness_runs.parquet`.

#### Stage 7: Phase 4 Cross-Dataset Analysis & Meta-Feature Extraction
`app.services.phase4_analysis.run_phase4_analysis()` computes 9 statistical meta-features for each dataset (imbalance ratio, skewness, kurtosis, correlation, etc.). It performs:
1. **The Mantel Test:** Measures whether pairwise meta-feature Euclidean distance correlates with algorithm degradation distance ($r = -0.2117, p = 0.4239$).
2. **204 Univariate Correlation Tests:** Evaluates Spearman correlations between meta-features and model degradation curves, adjusted via Benjamini-Hochberg FDR. Exactly 1 test achieves significance (Random Forest under label noise vs. imbalance ratio, $\rho = 1.0000, p_{\text{adj}} = 0.0102$).

#### Stage 8: Phase 5 Knowledge Base Assembly & Bayesian Prior Recommendation
`app.knowledge.builder.build_knowledge_base()` aggregates Phase 3 results into 624 structured condition rows across 104 unique experimental conditions, saved in `results/phase5/knowledge_base.parquet`. `app.knowledge.recommender.py` evaluates three prior formulation mechanisms under an 8-fold Nested Leave-One-Dataset-Out (LODO) scheme:
* $P_{\text{global}}$: Dataset-agnostic historical average robustness.
* $P_{\text{sim}}$: Similarity-weighted prior using $k=3$ nearest neighbor datasets.
* $P_{\text{blend}}$: Dynamically blended prior combining $P_{\text{global}}$ and $P_{\text{sim}}$ via parameter $\lambda$.

#### Stage 9: Phase 6 Adaptive Hybrid Ensemble Studio
`app.services.phase6_ensemble.run_phase6_ensemble()` executes the ensemble evaluation:
* SVM posterior probabilities are calibrated using 3-fold Platt scaling on the training split.
* Cross-validation validation scores $v_i$ are extracted from 3-fold Stratified CV on the training split.
* Scores are normalized via temperature-scaled softmax ($\tau = 0.25$) to obtain validation weights $\hat{v}_i$.
* Linear shrinkage combines validation weights with historical Bayesian priors:
  $$w_{\text{hybrid}, i} = (1 - \alpha) \hat{v}_i + \alpha p_i$$
* Evaluates five strategies (M1 through M5) across a 660-condition grid under an outer LODO protocol where $\alpha^*$ is chosen strictly on the remaining 7 datasets.

#### Stage 10: Inferential Statistical Significance Testing
The backend executes paired non-parametric Wilcoxon signed-rank tests with Holm-Bonferroni step-down correction comparing Method 5 against M1, M2, M3, and M4 across the 8 datasets. The test confirms that Method 5 ($F1 = 0.8096$) does not statistically outperform Method 3 ($F1 = 0.8117$, Wilcoxon $W = 5.0, p_{\text{Holm}} = 0.3281$).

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
"""
print("Chapter 3 and 4 module ready.")
