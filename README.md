# RobustSelect: Adaptive Model Selection Under Data Quality Variations

> **Which machine learning model should you trust when your tabular data quality varies—and can in-situ adaptive weighting match clean-validation ensembling without clean holdout labels?**

[![Phases 1-7](https://img.shields.io/badge/Experiments-Phases%201--7%20Complete-emerald)](#11-model-evaluation--verified-results)
[![20 OpenML Suite](https://img.shields.io/badge/Benchmarks-20%20Real%20OpenML%20Datasets-blue)](#5-dataset-description--source)
[![Verification Checklist](https://img.shields.io/badge/25--Point%20Audit-Passed%20(Exit%200)-success)](#16-execution-instructions)
[![Backend Stack](https://img.shields.io/badge/Backend-FastAPI%20%7C%20scikit--learn%20%7C%20XGBoost-informational)](#13-technology-stack)
[![Frontend Stack](https://img.shields.io/badge/Frontend-React%2018%20%7C%20TypeScript%20%7C%20Vite-blueviolet)](#13-technology-stack)

---

## 1. Project Overview

**RobustSelect** is an end-to-end Data Science research platform and full-stack analytical web application (`FastAPI` + `React/TypeScript` + CLI) developed to systematically measure how tabular classifiers degrade under controlled data quality variations and evaluate whether adaptive hybrid ensembling outperforms fixed models and established ensemble-selection baselines.

Instead of assuming clean training and validation partitions, RobustSelect evaluates **in-situ competence estimation** strictly from corrupted training folds (`3-fold` stratified cross-validation) alongside **Leave-One-Dataset-Out (LODO)** historical robustness priors extracted across benchmark datasets. All empirical findings, negative/parity verdicts, protocol hashes, and audit logs are preserved transparently across code, results tables, and publication artifacts.

---

## 2. Problem Statement

In academic benchmarks, tabular classifiers are typically tuned and compared on clean, well-curated datasets. In operational pipelines (clinical sensors, financial logs, IoT telemetry, manual surveys), data quality degrades through missing entries, Gaussian measurement noise, extreme feature outliers, and mislabeled targets. Under such shifts:

1. **Clean-data winners degrade unevenly:** Models that excel on clean data (e.g., `KNN`, `RBF-SVM`) can collapse under extreme feature outliers while tree ensembles (`XGBoost`, `Random Forest`) remain structurally resilient.
2. **Discrete CV winners fluctuate:** Picking a single top-ranked model (`argmax`) across noisy cross-validation folds shows substantial ranking variance.
3. **Uniform voting is polluted:** Equal-weight ensembles retain severely degraded classifiers.
4. **Clean validation holdouts may be unavailable:** Post-hoc selectors (`Caruana`, `KNORA`) conventionally rely on uncorrupted validation splits that rarely exist when live training batches are corrupted.

---

## 3. Objectives & Research Questions

The experimental framework addresses six pre-registered research questions (`PROJECT_BRIEF.md` & `config/experiment.yaml`):

- **RQ1:** Do different ML algorithms exhibit significantly different degradation under the same perturbation type and intensity?
- **RQ2:** Does a perturbation's impact vary with dataset structural and statistical characteristics?
- **RQ3:** Can dataset meta-features and perturbation descriptors predict which algorithms remain relatively robust?
- **RQ4:** Can historical robustness observations provide useful prior model-selection signals for an unseen dataset?
- **RQ5:** Does combining historical robustness priors with in-situ cross-validation (`M5`) beat individual models (`M1`), uniform voting (`M2`), CV-only weighting (`M3`), and historical selection (`M4`)?
- **RQ6:** How well does the adaptive strategy generalize to held-out severities, completely unseen datasets, and external baselines?

---

## 4. Architecture & Experimental Pipeline

<p align="center">
  <img src="figures/fig1_robustselect_architecture.png" alt="RobustSelect Two-Stage Architecture" width="95%" />
</p>

1. **Stage 1 (Offline Robustness Profiling & Knowledge Base):** Profiles 6 candidate classifiers across 8 Knowledge-Base (KB) datasets, 4 perturbation types, multiple severities, and 5 stratified seeds (`3,120` runs) to compute normalized robustness ranks and global LODO priors ($P_{\text{global}}$).
2. **Stage 2 (Online In-Situ Adaptation):** Given a corrupted training split ($60\%$), computes 3-fold stratified out-of-fold Macro-F1 scores ($v_m$), converts them via Min-Max scaling and temperature-scaled softmax ($\tau = 0.25$) into $\hat{\mathbf{v}}$ (`M3`), and blends with $P_{\text{global}}$ via convex shrinkage $\alpha$ (`M5`) for soft-voting inference.

---

## 5. Dataset Description & Source

All experiments use **20 real OpenML tabular classification datasets** (`0` synthetic datasets; provenance verified in `data/processed/dataset_provenance.json`, stored in compressed Parquet under `data/raw/`, `2.53 MB` total). No private, confidential, or restricted data is included.

### Primary Knowledge-Base Datasets ($N = 8$, Phases 1–7)

| Dataset | OpenML ID | Samples ($N$) | Features ($D$) | Num / Cat | Classes ($C$) | Imbalance Ratio | Baseline Missing |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `wine-quality` | 40691 | 1,599 | 11 | 11 / 0 | 6 | 68.10 | 0.0% |
| `mushroom` | 24 | 8,124 | 22 | 0 / 22 | 2 | 1.07 | 1.4% |
| `churn` | 40701 | 5,000 | 20 | 16 / 4 | 2 | 6.07 | 0.0% |
| `glass` | 41 | 214 | 9 | 9 / 0 | 6 | 8.44 | 0.0% |
| `sonar` | 40 | 208 | 60 | 60 / 0 | 2 | 1.14 | 0.0% |
| `optdigits` | 28 | 5,620 | 64 | 64 / 0 | 10 | 1.03 | 0.0% |
| `banknote` | 1462 | 1,372 | 4 | 4 / 0 | 2 | 1.25 | 0.0% |
| `car-evaluation` | 991 | 1,728 | 6 | 0 / 6 | 2 | 2.34 | 0.0% |

### Primary Unseen Holdout Datasets ($N = 2$, Phases 5 & 7)

| Dataset | OpenML ID | Samples ($N$) | Features ($D$) | Num / Cat | Classes ($C$) | Imbalance Ratio |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `adult` | 179 | 48,842 | 14 | 2 / 12 | 2 | 3.18 |
| `letter` | 6 | 20,000 | 16 | 16 / 0 | 26 | 1.11 |

### Extended Revision Unseen Benchmarks ($N = 10$ additional, 20 Total OpenML Benchmarks)

To increase statistical power in `results/revision_experiments/`, 10 additional OpenML datasets were evaluated alongside `adult` and `letter` (forming a 12-dataset unseen suite and 20-dataset combined suite): `bank-marketing`, `breast-w`, `credit-g`, `diabetes`, `heart-disease`, `ionosphere`, `phoneme`, `satimage`, `spambase`, and `vehicle`.

Lightweight sample CSV fixtures (`data/samples/valid_sample.csv` and `data/samples/world_population.csv`) are also included for CLI/UI upload tests.

---

## 6. Data Preprocessing & Controlled Perturbations

Implemented in [`backend/app/models/preprocessing.py`](backend/app/models/preprocessing.py) and [`backend/app/perturb/engine.py`](backend/app/perturb/engine.py) under frozen config `v1.2.0` (`acddc2117502`):

1. **Stratified Splitting:** Fixed `60%` Train / `20%` Validation / `20%` Test split repeated over 5 seeds (`[42, 123, 456, 789, 1001]`).
2. **Leakage Prevention:** Imputers (`SimpleImputer`: median for numeric, most-frequent for categorical), `OneHotEncoder(handle_unknown="ignore")`, and `StandardScaler` (applied to `Logistic Regression`, `KNN`, and `SVM (RBF)`) are fitted strictly on the perturbed training fold.
3. **Train-Only Controlled Perturbations:**
   - **Missing Values (`missing_mcar`):** Masks fraction $s \in \{0.05, 0.10, 0.20, 0.30\}$ of feature cells as `NaN`.
   - **Feature Noise (`feature_noise`):** Adds Gaussian noise $\mathcal{N}(0, (\sigma_{\text{noise}} \cdot \text{std}_j)^2)$ with $\sigma_{\text{noise}} = 1.0$ to fraction $s \in \{0.05, 0.10, 0.20, 0.30\}$ of numeric cells.
   - **Extreme Outliers (`outlier`):** Replaces fraction $s \in \{0.05, 0.10, 0.20, 0.30\}$ of numeric cells with $\mu_j \pm 5.0\,\sigma_j$.
   - **Label Noise (`label_noise`):** Randomly flips fraction $s \in \{0.05, 0.10, 0.20\}$ of training labels to other classes.
   - **Zero-Numeric Guard:** Purely categorical datasets (`mushroom`, `car-evaluation`) skip numeric perturbations (`feature_noise`, `outlier`), yielding `3,120` active Phase 3 runs (`6 numeric * 15 conditions * 30 + 2 categorical * 7 conditions * 30`).
   - **Extended Stress Grid (Revision Suite):** Adds held-out severities ($s \in \{0.15, 0.25\}$ in Phase 7; $s = 0.40$ extrapolation, compound corruptions, asymmetric label noise, and MNAR missingness in `results/revision_experiments/`).
4. **Custom CSV Ingestion Engine ([`user_datasets.py`](backend/app/api/v1/endpoints/user_datasets.py)):** Auto-detects encodings (`utf-8-sig`, `utf-8`, `latin-1`, `cp1252`), delimiters (`,`, `;`, `\t`, `|`), quoted fields, ID-like columns (rejected with guidance), and supports optional 2–5 quantile binning for continuous targets.

---

## 7. Exploratory Data Analysis (EDA)

Implemented in [`backend/app/services/characterization.py`](backend/app/services/characterization.py) and [`backend/app/services/phase4_analysis.py`](backend/app/services/phase4_analysis.py):

- **9 Dataset Meta-Features:** `n_samples`, `n_features`, `numeric_ratio`, `imbalance_ratio`, `missing_pct_overall`, `mean_abs_skewness`, `mean_kurtosis`, `mean_abs_pairwise_corr`, and `difficulty_proxy` (cross-validated shallow decision tree baseline error proxy).
- **Undefined Moment Handling:** For categorical-only datasets (`mushroom`, `car-evaluation`), skewness, kurtosis, and pairwise correlation are stored as `NaN` (`n/a`), never `0.0`.
- **PCA Feature Space:** 2D PCA on the 6 common meta-features across the 8 KB datasets captures `68.1%` total variance (`PC1 = 46.4%`, `PC2 = 21.7%`).

---

## 8. Statistical Analysis

Implemented in `backend/app/services/phase4_analysis.py`, `phase6_ensemble.py`, `phase7_eval.py`, and `scripts/analyze_revision_results.py`:

- **Omnibus & Post-Hoc Ranking Tests:** Friedman $\chi^2$ (`Q`) omnibus tests across classifiers/methods with Holm-Bonferroni step-down correction.
- **Bootstrap Confidence Intervals:** `2,000`-resample dataset-level bootstrap 95% CIs across all 24 `(model, perturbation)` profiles and paired method differences.
- **Cross-Dataset Concordance:** Kendall's $W$ and Leave-One-Dataset-Out Spearman $\rho$ stability.
- **Meta-Feature Association Audit:** `204` valid univariate Spearman permutation tests (`10,000` permutations, Benjamini-Hochberg FDR adjusted; `12` zero-variance `missing_pct_overall` combinations excluded from `216`), paired with a two-tailed Mantel matrix permutation test (`r = -0.2117, p = 0.4239`, `10,000` permutations).
- **Pairwise Hypothesis & Equivalence Testing:** Paired Wilcoxon signed-rank tests (`zero_method='wilcox'`), Kerby rank-biserial correlation ($r_{rb}$), and Two One-Sided Tests (TOST) equivalence testing ($\Delta_{\text{eq}} = \pm 0.005$ and $\pm 0.010$).

---

## 9. Data Visualization

- **Publication Figures ([`figures/`](figures/)):**
  - `fig1_robustselect_architecture.png` / `.pdf` — Two-stage offline prior & online in-situ adaptation pipeline.
  - `fig2_vulnerability_heatmap.png` / `.pdf` — Macro-F1 degradation heatmap across 6 classifiers and 4 corruption modalities.
  - `fig3_revision_panels.png` / `.pdf` — Severity/extrapolation trajectories ($s = 0.05\dots 0.40$), softmax temperature $\tau$ sweep, and blending $\alpha$ sensitivity.
  - `fig3_severity_trajectories.pdf` — Held-out and main severity degradation curves.
- **Interactive Web Dashboard (`frontend/` & `docs/screenshots/`):**
  - 10 full-page React routes (`/`, `/datasets`, `/benchmark`, `/robustness`, `/insights`, `/recommender`, `/ensemble`, `/evidence`, `/method`, `/about`) with Recharts visualizations, light/dark themes, tabular accessibility toggles, and PNG/CSV exports.

---

## 10. Machine Learning & Analytical Techniques Implemented

### Candidate Classifiers ($K = 6$)
1. **Logistic Regression (`LR`)** — L2 regularized (`C=1.0`, `max_iter=500`, `lbfgs`) with standard scaling.
2. **K-Nearest Neighbors (`KNN`)** — Euclidean instance-based (`n_neighbors=5`, `uniform`) with standard scaling.
3. **Decision Tree (`DT`)** — Axis-aligned CART (`max_depth=10`, `min_samples_split=5`).
4. **Random Forest (`RF`)** — Bagged ensemble (`n_estimators=100`).
5. **Support Vector Machine (`SVM RBF`)** — RBF kernel (`C=1.0`, `gamma='scale'`) with standard scaling and 3-fold Platt sigmoid probability calibration (`CalibratedClassifierCV`).
6. **XGBoost (`XGBoost`)** — Gradient boosted trees (`n_estimators=100`, `max_depth=6`, `learning_rate=0.1`, `subsample=0.8`, `colsample_bytree=0.8`).

### Model Selection & Ensembling Strategies
- **M1 (Best Single CV):** Discrete `argmax` model selected via 3-fold CV on corrupted training data.
- **M2 (Equal-Weight):** Uniform soft-voting average ($w_m = 1/6$).
- **M3 (CV-Weighted, $\alpha = 0.0$):** 3-fold OOF Macro-F1 $\mathbf{v}$ converted via Min-Max scaling and temperature-scaled softmax ($\tau = 0.25$); falls back to uniform weights if $\max(\mathbf{v}) - \min(\mathbf{v}) < 0.01$.
- **M4 (Historical Selection):** Discrete top-1 model chosen from offline KB priors.
- **M5 (Adaptive Hybrid):** Convex blend $\mathbf{w} = \alpha^* P_{\text{global}} + (1 - \alpha^*) \hat{\mathbf{v}}$ using Nested LODO $\alpha^*$.
- **External Literature Baselines:** `Caruana Greedy Selection` ($B=20$), `KNORA-E`, and `KNORA-U` evaluated under clean validation (`20%`), corrupted validation, and out-of-fold (`OOF`) protocols, plus `Top-2/3 CV`, `Linear CV`, `Raw CV`, and single-model static baselines.

---

## 11. Model Evaluation & Verified Results

> [!NOTE]
> **Evaluation Provenance:** Phase 7 completed all **950 pre-registered conditions** (`50/50` test split reads logged in `results/phase7/read_log.jsonl`) under Amendment 3 (`config/phase7_plan_amendment_3.yaml`). Earlier interrupted partial runs (`820` conditions) remain sealed in `results/phase7/quarantine*` for audit provenance.

### Phase 2 Clean Baseline (240 Runs, 8 KB Datasets, Validation Macro-F1)
- `XGBoost`: Mean Rank `2.25` (Mean F1 `0.8272`, Wins `2.7`) | `Random Forest`: `2.31` (`0.8231`, `2.2`) | `SVM (RBF)`: `3.12` (`0.7927`, `1.7`) | `Decision Tree`: `4.19` (`0.7873`, `0.2`) | `KNN`: `4.19` (`0.7567`, `1.2`) | `Logistic Regression`: `4.94` (`0.7569`, `0.2`).
- Friedman Omnibus: $Q = 14.00, p = 0.0156$.

### Phase 3 & 4 Robustness Drop Summary (3,120 Active Runs, Mean Absolute Drop)

| Classifier | Feature Noise ($n=6$) | Label Noise ($n=8$) | Missing MCAR ($n=8$) | Extreme Outliers ($n=6$) |
| :--- | :---: | :---: | :---: | :---: |
| **XGBoost** | `0.0065` | `0.0311` | `0.0197` | **`0.0195`** |
| **Random Forest** | `0.0096` | `0.0241` | `0.0200` | `0.0309` |
| **Decision Tree** | `0.0181` | `0.0618` | `0.0267` | `0.0262` |
| **Logistic Regression** | `0.0161` | `0.0272` | **`0.0119`** | `0.1122` |
| **SVM (RBF)** | `0.0190` | **`0.0239`** | `0.0233` | `0.1329` |
| **KNN** | `0.0183` | `0.0272` | `0.0180` | `0.1470` |

### Phase 7 & External Literature Scorecard (520 Matched KB Test Conditions)

| Method | Paradigm / Validation Data | KB Test Mean F1 (520) | Held-Out Sev. F1 (280) | Wins vs M2 (KB) |
| :--- | :--- | :---: | :---: | :---: |
| *Ref: Oracle Upper Bound* | *Single Test Ceiling* | *0.8268* | *0.8156* | *8 / 8* |
| **M3 (CV-Weighted, $\alpha=0$)** | **In-Situ 3-Fold CV (Corrupted Train)** | **0.8100** | **0.8003** | **8 / 8** |
| Caruana Greedy (2004) | Clean Val (20%) | 0.8099 | — | 8 / 8 |
| **M5 (Adaptive Hybrid)** | **Corrupted Train + LODO Prior** | **0.8098** | **0.8002** | **8 / 8** |
| KNORA-E (Ko et al., 2008) | Clean Val (20%) | 0.8083 | — | 6 / 8 |
| KNORA-U (Ko et al., 2008) | Clean Val (20%) | 0.8051 | — | 6 / 8 |
| *Ref: Prior-Only* | *Historical KB* | *0.8037* | *0.7923* | *6 / 8* |
| M2 (Equal Weight) | Uniform Voting | 0.7966 | 0.7861 | — |
| M4 (Historical Selection) | Discrete KB Prior | 0.7919 | 0.7736 | 4 / 8 |
| M1 (Best Single CV) | Discrete In-Situ CV | 0.7887 | 0.7705 | 2 / 8 |

- **Unseen Transfer (`adult` & `letter`, descriptive $n=2$):** `M3` (`0.8617` mean) and `M5` (`0.8616`) outperform `M2` (`0.8532`) and `M1` (`0.8578`).

### Extended 20-Dataset Revision Suite (`results/revision_experiments/`, 1,240 Main Conditions)

Across **20 OpenML datasets** (`8` KB + `12` Unseen, `1,240` main conditions + `380` stress conditions):
- **M3 (In-Situ CV Weighting):** `0.8243` Macro-F1 (`0.8715` Accuracy)
- **M5 (Adaptive Hybrid):** `0.8232` Macro-F1 (`0.8716` Accuracy)
- **Caruana (Clean Val):** `0.8230` Macro-F1 (`0.8704` Accuracy) — **TOST Equivalent to M3** ($\Delta_{\text{eq}}=\pm 0.005$, Wilcoxon $p_{\text{TOST}} = 0.0042$)
- **Linear CV:** `0.8220` Macro-F1 | **Always-XGB:** `0.8185` | **Always-RF:** `0.8135` | **M2 Equal Weight:** `0.8097` | **KNORA-E (OOF):** `0.8039`

---

## 12. Key Findings & Observations

1. **Vulnerability Depends on Inductive Bias & Corruption Modality (`F1`, Mixed):** Distance- and margin-based models (`KNN`: `0.1470` drop, `SVM`: `0.1329`, `LR`: `0.1122`) degrade drastically under extreme feature outliers, whereas tree ensembles (`XGBoost`: `0.0195`, `RF`: `0.0309`) remain stable (dataset-level outlier Friedman $Q = 15.62, p_{\text{raw}} = 0.0080, p_{\text{Holm}} = 0.0320$). Under label noise, Decision Trees degrade steepest (`0.0618` drop).
2. **Cross-Dataset Rankings Are Corruption-Specific (`F2`, Mixed):** Transfer concordance holds weakly only for outliers (Kendall's $W = 0.5206$) and is inconclusive under `missing_mcar` ($W = 0.0701, p = 0.7302$), `feature_noise` ($W = 0.1905, p = 0.3350$), and `label_noise` ($W = 0.2714, p = 0.0543$).
3. **Summary Meta-Features Do Not Predict Vulnerability (`F3` & `F4`):** Only `1` of `204` BH-FDR univariate Spearman tests met $p_{\text{adj}} < 0.05$ (`Random Forest` label noise vs `imbalance_ratio`, correlational exploratory hit), and the Mantel test between meta-feature distance and behaviour degradation distance showed no correlation ($r = -0.2117, p = 0.4239$).
4. **Honest Finding on Historical Priors (`F5`–`F7` & TOST):** Blending historical priors (`M5`) does **not** outperform pure in-situ CV weighting (`M3`) on either Phase 7 test splits (`0.8098` vs `0.8100`, Holm $p = 1.0000$) or the 20-dataset revision suite (`0.8232` vs `0.8243`, TOST equivalence $p_{\text{TOST}} < 10^{-5}$). In-situ 3-fold softmax CV weighting (`M3`) already captures active corruption geometry directly and matches clean-validation Caruana selection (`0.8243` vs `0.8230`) without needing uncorrupted validation holdouts.

---

## 13. Technology Stack

- **Backend & ML:** Python 3.10–3.13, FastAPI, Pydantic v2, SQLModel / SQLite, scikit-learn, XGBoost, pandas, NumPy, SciPy, statsmodels, PyArrow, OpenML, PyYAML
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Recharts, TanStack Query/Table, Zustand, Framer Motion, Lucide Icons, KaTeX
- **Testing & Verification:** `pytest`, `httpx`, `TestClient`, Playwright + `axe-core` (WCAG 2.1 AA), `ruff`, ESLint

---

## 14. Repository Structure

```text
RobustSelect/
├── main.py                         # Master CLI, reporting, 25-point audit (--check), and server (--serve)
├── Makefile                        # Developer tasks (dev, test, build, check, lint)
├── requirements.txt                # Python dependencies
├── package.json                    # Monorepo npm convenience scripts
├── PROJECT_BRIEF.md                # Pre-registered research brief & governance rules
├── README.md                       # Project documentation
├── config/                         # Frozen experiment.yaml, phase7_plan.yaml, hashes, and amendments
├── data/
│   ├── raw/                        # 20 real OpenML datasets in compressed Parquet (2.53 MB total)
│   ├── processed/                  # Provenance, selection, and meta-feature summaries (JSON)
│   ├── samples/                    # Sample CSVs for CLI/UI upload tests
│   └── datasense.db                # SQLite job/metadata store
├── backend/
│   ├── app/                        # FastAPI endpoints, perturbation engine, ML services, LODO recommender
│   └── tests/                      # Automated unit, isolation, and guard test suites
├── frontend/
│   ├── src/                        # React 18 + TypeScript SPA (10 interactive routes)
│   └── e2e/                        # Playwright browser & WCAG accessibility test suites
├── figures/                        # Publication-ready PNG/PDF figures
├── reports/
│   ├── manuscript/                 # Final LaTeX/DOCX/PDF manuscript, BibTeX, drafts, and method audits
│   ├── guides/                     # Comprehensive and simplified viva/project guides (MD/HTML/PDF)
│   └── presentation/               # ICISET-2026 camera-ready paper, slides (PPTX), and SDG/CO-PO mapping
├── results/
│   ├── phase2/ .. phase7/          # Verified empirical outputs, read ledgers, and validation probability caches
│   ├── external_benchmark/         # Caruana, KNORA-E, KNORA-U benchmark comparison (520 KB conditions)
│   ├── revision_experiments/       # Extended 20-dataset & stress corruption experiments + TOST analysis
│   ├── finalization/               # 12-part repository, code, leakage, and statistical audit reports
│   └── report_all.md               # Consolidated empirical report (Phases 1-7)
├── docs/                           # Technical methodology, results summary, deviations log, and UI screenshots
└── scripts/                        # Reproducibility, figure generation, verification, and build utilities
```

---

## 15. Installation Instructions

### Prerequisites
- **Python:** 3.10 to 3.13 (verified on Python 3.13.2)
- **Node.js:** v18+ (required only if rebuilding frontend assets)

### Setup (Windows PowerShell)

```powershell
# 1. Clone the repository
git clone https://github.com/hrishikeshadep24/RobustSelect.git
cd RobustSelect

# 2. Create and activate Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install and build frontend assets (optional unless running --serve or E2E)
npm --prefix frontend install
npm --prefix frontend run build
```

*(On Linux/macOS, activate with `source .venv/bin/activate` and use the same `pip` and `npm` commands.)*

---

## 16. Execution Instructions

| Task | Command | Notes |
| :--- | :--- | :--- |
| **Run 25-Point Verification Checklist** | `python main.py --check` | Verifies config locks, leakage isolation, exact run counts, and statistical invariants (`exit 0`). |
| **Launch Unified Web App (API + UI)** | `python main.py --serve` | Serves FastAPI backend + built React SPA at `http://127.0.0.1:8000` (API docs at `/docs`). |
| **CLI Prior Recommendation on CSV** | `python main.py --recommend data/samples/valid_sample.csv --target target` | Computes meta-features, nearest KB neighbors, and perturbation-wise model priors. |
| **Run Backend Unit & Guard Tests** | `python -m pytest backend/tests` | Runs unit, isolation, leakage guard, and API endpoint tests. |
| **Run Claims Lint Audit** | `python scripts/claims_lint.py` | Verifies documentation and UI text against pre-registered claim rules. |
| **Regenerate Publication Figures** | `python scripts/generate_fig1_clean.py` (and `fig2`, `fig3`) | Rebuilds figures into `figures/`. |

> [!TIP]
> Running `python main.py` without `--check` regenerates `results/report_all.md` for Phases 1–6 only (`--phase safe`), whereas `results/report_all.md` currently preserves the full Phases 1–7 report. Use `python main.py --check` to audit without overwriting `results/report_all.md`.

---

## 17. Results and Visualizations

### Algorithmic Vulnerability & Sensitivity Analyses

<p align="center">
  <img src="figures/fig2_vulnerability_heatmap.png" alt="Algorithmic Vulnerability Heatmap" width="90%" />
</p>

<p align="center">
  <img src="figures/fig3_revision_panels.png" alt="Severity Extrapolation, Temperature, and Alpha Sensitivity" width="95%" />
</p>

### Interactive Platform Screenshots

| Home Overview | Perturbation Robustness Lab |
| :---: | :---: |
| ![Home Overview](docs/screenshots/home_1440_light.png) | ![Robustness Lab](docs/screenshots/robustness_1440_light.png) |

| Adaptive Ensemble Studio | CSV Prior Recommender |
| :---: | :---: |
| ![Ensemble Studio](docs/screenshots/ensemble_1440_light.png) | ![Recommender](docs/screenshots/recommender_1440_light.png) |

---

## 18. Limitations and Future Scope

### Current Limitations
- **KB Statistical Power ($N = 8$):** With 8 KB datasets, the minimum achievable two-sided Wilcoxon $p$-value is $1/2^7 = 0.0078$, limiting power to detect sub-$0.005$ Macro-F1 differences without the extended 20-dataset revision suite.
- **Platt Calibration Variance on Small Folds:** On `sonar` ($N=208$), 3-fold Platt sigmoid calibration degraded probability estimates in `21` of `75` conditions compared to hard-label SVM F1.
- **Static Synthetic Corruptions & Global Priors:** Primary Phases 1–7 apply stationary single-corruption schedules per run and dataset-level global priors rather than instance-level dynamic competence models.
- **Non-Predictive Summary Meta-Features:** Classic distributional summary statistics did not predict algorithm vulnerability shifts (`Mantel p = 0.4239`).

### Future Scope
1. Expand the offline Knowledge Base from 8 to 20+ diverse OpenML/real-world domains to learn conditional priors directly from meta-learned corruption embeddings.
2. Investigate calibration-aware or temperature-regularized SVM wrappers (`Isotonic` / regularized Platt) for small-sample ($N < 300$) regimes.
3. Extend the live Ensemble Studio to handle real-time streaming covariate shift and multi-modal tabular-text feature corruptions.
