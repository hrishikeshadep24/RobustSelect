1. Project

Title: Adaptive Model Selection Under Data Quality Variations App name: RobustSelect

Central research question: Can knowledge of how machine-learning algorithms behave under controlled data-quality variations be used to improve model selection and adaptive ensemble prediction on previously unseen datasets?

Research questions

RQ1: Do different algorithms show significantly different degradation under the same perturbation type and intensity?
RQ2: Does a perturbation's impact vary with dataset structural/statistical characteristics?
RQ3: Can dataset + perturbation characteristics predict which algorithms stay relatively robust?
RQ4: Can historical robustness observations give useful model-selection information for an unseen dataset?
RQ5: Does combining historical robustness with limited validation results beat individual models and static ensembles?
RQ6: How well does the adaptive strategy generalize to an unseen dataset or an unseen degradation condition?

Core idea (shown in the UI as a pipeline diagram): DATA CONDITION -> MODEL BEHAVIOUR -> ROBUSTNESS PATTERN -> HISTORICAL KNOWLEDGE -> NEW DATASET -> MODEL SELECTION/WEIGHTING -> ADAPTIVE ENSEMBLE

This is NOT "build the most accurate hybrid model". It is a research project. Order of work is strict: understand behaviour -> measure robustness -> find cross-dataset patterns -> store knowledge -> test on unseen dataset -> build the adaptive ensemble LAST.

2. The 7 phases
Research foundation and experiment design (research question, literature, datasets, models, perturbations, metrics, protocol)
Baseline model benchmark (clean data)
Controlled perturbation and robustness study
Cross-dataset robustness analysis
Robustness knowledge base and unseen dataset
Adaptive model selection and hybrid ensemble
Final evaluation, generalization and research findings
3. Tech stack (fixed)
Backend: Python 3.11, FastAPI, Pydantic v2, scikit-learn, XGBoost, pandas, numpy, scipy, statsmodels, openml, joblib, SQLModel + SQLite, Parquet for big result tables, pytest, ruff.
Frontend: React 18 + Vite + TypeScript (strict), Tailwind CSS, shadcn/ui, Recharts (plus Plotly.js only for heatmaps/radar if needed), TanStack Query, TanStack Table, TanStack Virtual, Zustand, React Router, Framer Motion, lucide-react, cmdk (command palette).
Jobs: background job runner with live progress via Server-Sent Events. Jobs are resumable and survive page refresh.
Repo layout:
  /backend/app/{api,core,data,models,perturb,analysis,knowledge,ensemble,eval,jobs}
  /backend/tests
  /frontend/src/{app,components,features,hooks,lib,pages,styles}
  /config/experiment.yaml        <- single source of truth, locked at end of Phase 1
  /data/{raw,processed,cache}
  /results/{phase1..phase7}
  /docs
  Makefile  README.md  PROJECT_BRIEF.md
make dev starts both servers. make test runs backend tests + frontend typecheck/lint.
4. Design system (applies to every page, every phase)

Feel: modern research-lab studio. Calm, precise, information-dense but never cluttered. Think Linear + Vercel + Weights & Biases.

Tokens (CSS variables, light + dark, default = system):

Neutral slate base. One accent: indigo-500 (hover indigo-600). Semantic: success emerald, warning amber, danger rose, info sky.
Surfaces: --bg, --surface, --surface-2, --border, --text, --text-muted.
Radius: cards 12px, inputs/buttons 8px. Borders 1px subtle instead of heavy shadows. 8px spacing grid.
Type: Inter (UI), JetBrains Mono (numbers, code, IDs). Tabular numerals for all numeric tables.
Motion: 150-250ms ease-out, Framer Motion for page/section transitions, honor prefers-reduced-motion.

Fixed model colors (colorblind-safe, identical in every chart in the app): LR = blue, KNN = amber, DT = purple, RF = green, SVM = orange, XGB = pink/magenta. Also map perturbation types to icons: Missing = EyeOff, Noise = Waves, Outliers = Zap, Label noise = Tag.

Shell:

Left sidebar: logo, 7-phase stepper (status: locked / not started / running / done, with a small progress ring), then Experiments Log, Settings. Collapsible, keyboard accessible.
Top bar: breadcrumbs, command palette (Ctrl/Cmd+K), global job indicator (click to open jobs drawer), theme toggle.
Phases whose prerequisite is not done show a lock state with a clear "Complete Phase N first" call to action, not a broken page.
Responsive: desktop-first, fully usable at tablet width.

UX rules (non-negotiable):

Every page has: a one-line purpose statement at the top, a loading skeleton, a helpful empty state with a primary action, and a friendly error state with Retry.
Every metric/term has an (i) tooltip with a plain-language definition (relative drop, stability, kurtosis, class-imbalance ratio, etc.).
Every chart: title, axis labels, legend, tooltip, "View as table" toggle (accessibility), and Export PNG/CSV.
Every table: sort, filter, column visibility, CSV export, sticky header, virtualization above 200 rows.
Long actions show progress, ETA, a cancel button; completion fires a toast with a "View results" action.
Destructive or irreversible actions (locking config, deleting runs) use a confirmation dialog that states consequences.
Number format: scores 3 decimals; drops as percentages with sign; mono font.
Accessibility: WCAG AA contrast, visible focus rings, full keyboard nav, ARIA labels, no information conveyed by color alone.
A "Methodology notes" collapsible on each phase page documenting what was done, assumptions and limitations.
Provide a Demo Mode toggle that loads small pre-computed sample results so the UI is explorable even before heavy experiments finish.
5. Global research rules (enforce in code AND tests)
The test set is NEVER used for training, model selection, weight selection, alpha selection, or any tuning.
Protocol: Train -> Validation -> Final untouched Test. Stratified, fixed seeds.
Unseen datasets (defined in Phase 1) NEVER enter the knowledge base, similarity index, or any fitted statistic. Add an automated test that fails if they do.
Every random operation is seeded; the seed, parameters and a description of exactly what changed are logged for every perturbation.
All models in one experimental condition receive identical data and identical preprocessing.
Do not choose a model because it did well on one dataset. Do not report only the best result. Do not hide failures.
Correlation is never presented as causation (UI labels it "correlational").
No deep learning, RL, neural meta-models, real-time deployment, extra perturbations or extra models until the core pipeline is proven.
Equal weights must never be labelled "adaptive".
Keep everything simple and interpretable first.
6. Working style
TypeScript strict; Python type hints and docstrings; ruff + prettier clean.
Typed API client generated from FastAPI OpenAPI schema.
Small, meaningful commits per feature.
After each phase: run all tests, run the app, list what works / what doesn't, then STOP and wait for my go-ahead.
If something is ambiguous: choose the simplest reasonable option, state the assumption, continue.