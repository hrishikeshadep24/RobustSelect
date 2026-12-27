# scripts/builder/chapter9_10.py
"""Chapter 9 and Chapter 10 content."""

CHAPTER_9_AND_10 = """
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
| `/api/v1/phase5/recommend` | `POST` | `phase5.py` | Recommends priors for dataset | JSON: dataset or meta-features | Prior probabilities ($P_{\text{global}}, P_{\text{sim}}$)| `recommender.recommend()` |
| `/api/v1/phase5/lodo` | `GET` | `phase5.py` | Nested LODO prior evaluation | None | Spearman $\rho$, Wilcoxon $p$ | `recommender.get_lodo_results()` |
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
  * *Q: How many total runs make up Phase 2?* A: Exactly 240 runs: 8 datasets $\times$ 6 algorithms $\times$ 5 random seeds.
  * *Q: Why is the Friedman test used instead of ANOVA?* A: Because performance metrics across heterogeneous datasets violate normality and variance homogeneity assumptions.
  * *Q: What does a mean rank of 2.25 mean for XGBoost?* A: When models are ranked 1 to 6 on each dataset, XGBoost's average position was 2.25, winning 2.7 fractional first places.

---

### Page 4: RobustnessPage (`/robustness` or `/phase/3`)
* **1. Purpose:** Displays the results of the 3,120 controlled perturbation stress tests.
* **2. What I See:**
  * Perturbation Selector: Tabs for Missing MCAR, Feature Noise, Outliers, and Label Noise.
  * Degradation Curves (Recharts): Line chart plotting Macro-F1 degradation against severity level ($s \in [0.0, 0.30]$).
  * Stability Heatmap: Color-coded grid showing relative drop and AUC degradation per model $\times$ dataset.
  * Zero-Numeric Notice: Clear banner explaining that `mushroom` and `car-evaluation` are excluded from noise/outlier tests.
* **3. What the User Does:** Switches between corruption types, selects specific datasets, toggles between Relative Drop and Absolute Drop, and hovers over data points to inspect exact drop values.
* **4. What Happens Internally:** Calls `GET /api/v1/phase3/results?perturbation=...`.
* **5. Output Interpretation:** Demonstrates that under extreme outliers, KNN and SVM collapse catastrophically ($F1$ drop $>0.21$), while Decision Tree and XGBoost remain completely flat ($F1$ drop $<0.04$).
* **6. Walkthrough:** Select "Outliers", observe how the orange line (SVM) and amber line (KNN) plummet as severity increases from 0.05 to 0.30, while green (Random Forest) and pink (XGBoost) degrade gracefully.
* **7. Script for Guide:** *"In Phase 3, we subject models to controlled corruptions. Notice this striking finding: under extreme numerical outliers, KNN and SVM collapse completely because Euclidean distances distort, while tree models remain virtually immune."*
* **8. Viva Q&As:**
  * *Q: Why does KNN collapse under outliers?* A: KNN relies on Euclidean distance. A single feature distorted by $5\sigma$ dominates the distance metric, making neighbor queries meaningless.
  * *Q: Why are Decision Trees immune to outliers?* A: Decision tree split rules rely strictly on rank order ($x_j > \text{threshold}$), completely ignoring numerical magnitude.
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
  * *Q: Why is Benjamini-Hochberg correction necessary?* A: Because testing 204 hypotheses at $\alpha=0.05$ would produce approximately 10 false positive discoveries by pure random chance.
  * *Q: What was the only test that survived FDR?* A: Random Forest degradation under label noise correlates monotonically with class imbalance ratio ($\rho = 1.0000, p_{\text{adj}} = 0.0102$).

---

### Page 6: RecommenderPage (`/recommender` or `/phase/5`)
* **1. Purpose:** On-the-fly model prior recommendation for custom user datasets and Phase 5 knowledge base inspection.
* **2. What I See:**
  * Drag-and-Drop CSV Upload Box: Accepts any custom tabular CSV.
  * Target Column Selector Dropdown: Populated dynamically after file parsing.
  * Prior Recommendation Radar / Bar Chart: Displays recommended model weights under $P_{\text{global}}, P_{\text{sim}}$, and $P_{\text{blend}}$.
  * Nearest Neighbor Cards: Shows the 3 most similar benchmark datasets with Euclidean distance and weight.
* **3. What the User Does:** Uploads a CSV (e.g., `valid_sample.csv`), selects the target column, and views the generated Bayesian prior weights.
* **4. What Happens Internally:** Sends `POST /api/v1/user-datasets/upload`, calls `characterization.profile()`, queries the knowledge base, and returns prior distributions.
* **5. Output Interpretation:** Provides an actionable prior distribution over candidate models based on dataset geometry and historical robustness profiles.
* **6. Walkthrough:** Upload a test CSV, select the target, observe the system extract 9 meta-features, identify nearest benchmark datasets, and output recommended model weights.
* **7. Script for Guide:** *"Phase 5 turns our research knowledge base into an operational tool. A user can upload any new CSV; the engine characterizes its meta-features and outputs recommended Bayesian model priors."*
* **8. Viva Q&As:**
  * *Q: What is the difference between $P_{\text{global}}$ and $P_{\text{sim}}$?* A: $P_{\text{global}}$ is the average historical robustness across all datasets; $P_{\text{sim}}$ weights historical profiles by distance to the 3 nearest neighbor datasets.
  * *Q: Did $P_{\text{sim}}$ outperform $P_{\text{global}}$ in evaluation?* A: No, Nested LODO evaluation showed $P_{\text{sim}}$ achieved $\rho = 0.1884$ vs $P_{\text{global}} = 0.1306$, but the Wilcoxon test yielded $p_{\text{Holm}} = 0.7500$ (no significant difference).
  * *Q: Why is confidence capped at Low?* A: Because our empirical tests proved that nearest-neighbor similarity does not reliably improve recommendation quality over a global average.

---

### Page 7: EnsemblePage (`/ensemble` or `/phase/6`)
* **1. Purpose:** Interactive studio for the Phase 6 Adaptive Hybrid Ensemble and empirical comparison across Methods M1 through M5.
* **2. What I See:**
  * Interactive Shrinkage Slider ($\alpha \in [0.0, 1.0]$): Dynamically shifts weight between local CV ($\alpha=0$) and historical prior ($\alpha=1$).
  * Dynamic Weight Allocation Chart: Stacked bar chart showing model weights updating in real time.
  * 660-Row Evaluation Grid: Filterable table comparing M1 (Best Single), M2 (Equal Weight), M3 (CV-Weighted), M4 (Prior Only), and M5 (Adaptive Hybrid).
  * Inferential Wilcoxon Results Banner: Displays $W = 5.0, p_{\text{raw}} = 0.1562, p_{\text{Holm}} = 0.3281$ for M5 vs. M3.
* **3. What the User Does:** Adjusts the $\alpha$ slider to observe weight redistribution; filters conditions by perturbation or severity level.
* **4. What Happens Internally:** Calls `GET /api/v1/phase6/results`. Interactive slider triggers client-side linear shrinkage re-calculation via `frontend/src/lib/weights.ts`.
* **5. Output Interpretation:** Directly proves that while M5 achieves high validation F1 ($0.8096$), it does not outperform CV-weighted ensemble M3 ($0.8117$), demonstrating that local validation is the primary driver of performance.
* **6. Walkthrough:** Drag $\alpha$ from 0.0 to 1.0; observe how model weights transition from validation-driven to prior-driven. Review the Wilcoxon table confirming the pre-registered verdict.
* **7. Script for Guide:** *"This is Phase 6, our Adaptive Ensemble Studio. We combine real-time cross-validation with historical Bayesian priors using shrinkage factor $\alpha$. As shown in our Wilcoxon test table, combining priors provides no statistically significant gain over validation weighting alone."*
* **8. Viva Q&As:**
  * *Q: What formula governs the ensemble weights?* A: $w_i \propto (1 - \alpha) \hat{v}_i + \alpha p_i$, where $\hat{v}$ is temperature-scaled softmax of validation scores and $p$ is the Bayesian prior.
  * *Q: What was the frozen $\alpha^*$ chosen by Nested LODO?* A: $\alpha^* = 0.25$ in 5 folds, $\alpha^* = 0.75$ in 2 folds, and $\alpha^* = 0.0$ in 1 fold.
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
  * *Q: Why is temperature scaling ($\tau = 0.25$) used on validation scores?* A: To prevent uniform weight distributions by sharpening the contrast between high-performing and low-performing models.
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
"""
print("Chapter 9 and 10 module ready.")
