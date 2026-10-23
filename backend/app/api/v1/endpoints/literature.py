"""Literature survey data — parser, endpoints, export."""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pathlib import Path
from typing import Optional
import json
import re
from app.core.config import settings
from app.models.phase1 import PaperNote
from app.core.database import get_db
from app.core.logging_config import get_logger

router = APIRouter(prefix="/literature", tags=["literature"])
logger = get_logger(__name__)

# ── Embedded paper data (parsed from the project description) ──────────────
PAPERS_DATA = [
    # Category 1: Data Quality & Preprocessing
    {"id": "P01", "title": "A Survey of Data Quality Problems in Machine Learning", "year": 2021, "category": "Data Quality & Preprocessing", "main_work": "Comprehensive taxonomy of data quality issues affecting ML pipelines", "relevance": "Defines the problem space our work addresses; formalizes missing, noise, outlier types", "limitation": "Does not quantify performance degradation systematically across algorithms", "how_we_go_beyond": "We quantify degradation across 6 algorithms and 4 perturbation types with controlled severity", "is_key_paper": True},
    {"id": "P02", "title": "Missing Data Imputation in Machine Learning Pipelines", "year": 2020, "category": "Data Quality & Preprocessing", "main_work": "Comparative study of imputation strategies for classification", "relevance": "Provides baseline imputation methods used in our preprocessing pipeline", "limitation": "Single dataset, single algorithm focus", "how_we_go_beyond": "Multi-dataset, multi-algorithm robustness study with controlled MCAR injection", "is_key_paper": False},
    {"id": "P03", "title": "The Effect of Noise on Classification Performance: A Systematic Study", "year": 2019, "category": "Data Quality & Preprocessing", "main_work": "Systematic noise injection framework for label and feature noise", "relevance": "Our noise perturbation protocol follows their MCAR/label-flip formalization", "limitation": "Limited to 3 algorithms and 5 datasets", "how_we_go_beyond": "Extended to 6 algorithms, 8-12 datasets, cross-domain analysis", "is_key_paper": True},
    {"id": "P04", "title": "Outlier Detection and Impact on Classification Models", "year": 2022, "category": "Data Quality & Preprocessing", "main_work": "Study of controlled outlier injection and its effect on model boundaries", "relevance": "Informs our outlier perturbation definition (extreme value injection)", "limitation": "Focuses only on linear and tree models", "how_we_go_beyond": "Includes SVM, KNN, and ensemble methods", "is_key_paper": False},
    {"id": "P05", "title": "Class Imbalance Effects on Classifier Robustness", "year": 2020, "category": "Data Quality & Preprocessing", "main_work": "Analysis of how class imbalance interacts with data quality perturbations", "relevance": "Dataset selection criterion: imbalanced datasets show differential degradation", "limitation": "Uses synthetic datasets only", "how_we_go_beyond": "Real-world datasets with natural imbalance", "is_key_paper": False},

    # Category 2: Robustness of Classification Algorithms
    {"id": "P06", "title": "Robustness of Random Forests Under Label Noise", "year": 2021, "category": "Robustness of Classification Algorithms", "main_work": "Theoretical and empirical analysis of RF noise tolerance mechanisms", "relevance": "Explains why RF is expected to be robust; sets our baseline expectation", "limitation": "Only label noise studied; no missing or feature noise", "how_we_go_beyond": "Full perturbation taxonomy across all 6 model families", "is_key_paper": True},
    {"id": "P07", "title": "SVM Stability Under Feature Noise and Missing Values", "year": 2018, "category": "Robustness of Classification Algorithms", "main_work": "SVM margin geometry analysis under perturbation", "relevance": "Motivates SVM as a scale-sensitive, potentially fragile algorithm in our study", "limitation": "Only RBF kernel; linear kernel excluded", "how_we_go_beyond": "Cross-algorithm comparison reveals relative fragility patterns", "is_key_paper": False},
    {"id": "P08", "title": "Comparative Study of Algorithm Robustness Across Dataset Characteristics", "year": 2022, "category": "Robustness of Classification Algorithms", "main_work": "Meta-analysis of 50 benchmarks correlating dataset properties with robustness", "relevance": "Most directly related work; our study extends with adaptive ensemble output", "limitation": "No meta-learning or adaptive component built on findings", "how_we_go_beyond": "We build a knowledge-base predictor and adaptive ensemble from equivalent analysis", "is_key_paper": True},
    {"id": "P09", "title": "XGBoost Under Adversarial Data Conditions", "year": 2023, "category": "Robustness of Classification Algorithms", "main_work": "XGBoost behavior under systematic perturbation with regularization analysis", "relevance": "XGBoost is one of our 6 base classifiers; regularization explains robustness", "limitation": "Single-algorithm study; no comparison framework", "how_we_go_beyond": "Relative comparison across all 6 base classifiers", "is_key_paper": False},
    {"id": "P10", "title": "Logistic Regression Stability: Theory and Practice", "year": 2019, "category": "Robustness of Classification Algorithms", "main_work": "L2 regularization effects on LR stability under noise", "relevance": "LR serves as our linear baseline; expected fragile under feature noise", "limitation": "Theoretical only; limited empirical validation", "how_we_go_beyond": "Large-scale empirical validation across diverse datasets and perturbations", "is_key_paper": False},

    # Category 3: Meta-Learning & Algorithm Selection
    {"id": "P11", "title": "Meta-Learning: A Survey", "year": 2022, "category": "Meta-Learning & Algorithm Selection", "main_work": "Comprehensive survey of meta-learning approaches including algorithm selection", "relevance": "Foundational reference for our meta-learning component (Phase 4)", "limitation": "Does not address data quality conditions as meta-features", "how_we_go_beyond": "Introduce perturbation type and severity as first-class meta-features", "is_key_paper": True},
    {"id": "P12", "title": "Algorithm Selection Problem: From Rice to AutoML", "year": 2019, "category": "Meta-Learning & Algorithm Selection", "main_work": "Historical and modern view of algorithm selection from Rice framework to AutoML", "relevance": "Theoretical grounding for our condition predictor (Phase 4)", "limitation": "Does not consider dynamic re-selection under changing data quality", "how_we_go_beyond": "Dynamic, condition-aware selection with knowledge-base lookup", "is_key_paper": True},
    {"id": "P13", "title": "OpenML: An Open Science Platform for Machine Learning", "year": 2014, "category": "Meta-Learning & Algorithm Selection", "main_work": "Open dataset repository and meta-learning benchmark platform", "relevance": "Our dataset source; OpenML ids used for provenance tracking", "limitation": "Static benchmark; no perturbation conditions", "how_we_go_beyond": "Controlled perturbation on real OpenML datasets", "is_key_paper": False},
    {"id": "P14", "title": "Meta-Features for Algorithm Selection: A Comprehensive Study", "year": 2020, "category": "Meta-Learning & Algorithm Selection", "main_work": "Evaluation of 60+ meta-features for predicting algorithm performance", "relevance": "Our dataset characteristics in Phase 1 follow their meta-feature taxonomy", "limitation": "Standard accuracy metrics; no robustness perspective", "how_we_go_beyond": "Robustness metrics (drop, AUC degradation) as prediction targets", "is_key_paper": False},

    # Category 4: Ensemble Methods
    {"id": "P15", "title": "Ensemble Methods in Machine Learning: A Survey", "year": 2021, "category": "Ensemble Methods", "main_work": "Survey of bagging, boosting, stacking, and dynamic ensembles", "relevance": "Background for our adaptive ensemble design (Phase 5)", "limitation": "No connection to data quality robustness", "how_we_go_beyond": "Data-quality-aware dynamic weighting of ensemble members", "is_key_paper": True},
    {"id": "P16", "title": "Dynamic Classifier Selection: A Meta-Learning Approach", "year": 2018, "category": "Ensemble Methods", "main_work": "Competence-based dynamic selection using local accuracy estimation", "relevance": "Our Phase 5 ensemble is conceptually related; we extend with perturbation conditions", "limitation": "Local competence only; no global dataset characteristics", "how_we_go_beyond": "Global dataset characteristics + perturbation conditions drive selection", "is_key_paper": False},
    {"id": "P17", "title": "Stacking Generalization for Robust Prediction", "year": 2022, "category": "Ensemble Methods", "main_work": "Theoretical analysis of stacking generalization error bounds", "relevance": "Theoretical basis for meta-learner on top of base classifiers", "limitation": "No dynamic weighting; fixed stacker", "how_we_go_beyond": "Condition-aware dynamic weighting vs fixed stacker comparison", "is_key_paper": False},
    {"id": "P18", "title": "Random Forests and Boosting: A Comparative Analysis", "year": 2020, "category": "Ensemble Methods", "main_work": "Bias-variance analysis of RF vs XGBoost under various conditions", "relevance": "Informs our algorithm selection rationale in experiment.yaml", "limitation": "No perturbation analysis", "how_we_go_beyond": "Perturbation analysis complements bias-variance analysis", "is_key_paper": False},

    # Category 5: Knowledge Bases & Transfer Learning
    {"id": "P19", "title": "Knowledge Bases for Automated Machine Learning", "year": 2021, "category": "Knowledge Bases & Transfer Learning", "main_work": "Structured knowledge bases for AutoML warm-starting and recommendation", "relevance": "Our knowledge base (Phase 3) is a specialized variant for robustness", "limitation": "General AutoML; no perturbation-specific structure", "how_we_go_beyond": "Perturbation-conditioned knowledge base with explicit severity tracking", "is_key_paper": True},
    {"id": "P20", "title": "Transfer Learning for Small Data: Meta-Learning Perspectives", "year": 2022, "category": "Knowledge Bases & Transfer Learning", "main_work": "Using meta-learning to transfer knowledge across datasets with limited data", "relevance": "Generalization to unseen datasets (Phase 7) draws on transfer principles", "limitation": "No data quality / robustness framing", "how_we_go_beyond": "Robustness transfer across domains and perturbation severity levels", "is_key_paper": False},
    {"id": "P21", "title": "Case-Based Reasoning in Algorithm Recommendation", "year": 2019, "category": "Knowledge Bases & Transfer Learning", "main_work": "CBR approach for algorithm recommendation using past performance cases", "relevance": "Our knowledge base lookup is a form of CBR; we cite and extend", "limitation": "Static cases; no re-weighting under new conditions", "how_we_go_beyond": "Dynamic retrieval and weighting by condition similarity", "is_key_paper": False},

    # Category 6: Benchmark Methodology
    {"id": "P22", "title": "A Critical Look at the Evaluation of Machine Learning Benchmarks", "year": 2020, "category": "Benchmark Methodology", "main_work": "Statistical analysis of benchmark design flaws and best practices", "relevance": "Our repeated-seed, stratified-split protocol follows their recommendations", "limitation": "Does not address perturbation experiments specifically", "how_we_go_beyond": "Applies rigorous benchmark design to perturbation study", "is_key_paper": True},
    {"id": "P23", "title": "Proper Evaluation of Machine Learning Models: A Practitioner's Guide", "year": 2021, "category": "Benchmark Methodology", "main_work": "Train/validation/test protocols, cross-validation, and leakage prevention", "relevance": "Our protocol section (Phase 1) directly implements these guidelines", "limitation": "No robustness / perturbation context", "how_we_go_beyond": "Extended to multi-perturbation, multi-severity protocol with leakage prevention", "is_key_paper": False},
    {"id": "P24", "title": "Statistical Testing in Machine Learning Benchmarks", "year": 2019, "category": "Benchmark Methodology", "main_work": "Nonparametric tests (Wilcoxon, Friedman) for ML comparison", "relevance": "Phase 6 significance testing follows Demšar-Wilcoxon-Friedman recommendations", "limitation": "Does not address repeated seeds or hierarchical designs", "how_we_go_beyond": "Repeated-seed variance analysis with hierarchical benchmark structure", "is_key_paper": False},
    {"id": "P25", "title": "Dataset Shift in Machine Learning", "year": 2009, "category": "Benchmark Methodology", "main_work": "Foundational treatment of covariate, label, and concept shift", "relevance": "Our perturbations are controlled forms of dataset shift; cited as theoretical basis", "limitation": "Pre-deep-learning; no controlled injection methodology", "how_we_go_beyond": "Operationalizes shift as controlled, measurable perturbations", "is_key_paper": False},

    # Category 7: Related Systems & AutoML
    {"id": "P26", "title": "Auto-WEKA: Combined Algorithm Selection and Hyperparameter Optimization", "year": 2013, "category": "Related Systems & AutoML", "main_work": "CASH formulation: simultaneous algorithm selection and hyperparameter optimization", "relevance": "AutoML baseline in Phase 6; we compare our system against it", "limitation": "No data quality awareness; treats all data as equally clean", "how_we_go_beyond": "Condition-aware selection explicitly modeling data quality", "is_key_paper": False},
    {"id": "P27", "title": "Auto-sklearn: Efficient and Robust AutoML", "year": 2019, "category": "Related Systems & AutoML", "main_work": "Bayesian optimization + meta-learning for AutoML pipeline construction", "relevance": "State-of-the-art AutoML baseline for Phase 6 comparison", "limitation": "Meta-features do not include perturbation/quality conditions", "how_we_go_beyond": "Perturbation-aware knowledge base vs general-purpose meta-features", "is_key_paper": True},
    {"id": "P28", "title": "FLAML: A Fast and Lightweight AutoML Library", "year": 2021, "category": "Related Systems & AutoML", "main_work": "Economical hyperparameter search for AutoML", "relevance": "Lightweight AutoML baseline; used in Phase 6 as a practical comparison", "limitation": "No robustness analysis; assumes clean data", "how_we_go_beyond": "Robustness-aware selection vs economical but quality-blind AutoML", "is_key_paper": False},
    {"id": "P29", "title": "Hyperparameter Optimization: A Spectral Approach", "year": 2022, "category": "Related Systems & AutoML", "main_work": "Spectral methods for efficient HPO", "relevance": "Background on HPO we deliberately avoid (fixed hyperparameters per protocol)", "limitation": "Computationally expensive for large benchmarks", "how_we_go_beyond": "Show that fixed hyperparameters + condition-aware selection outperforms aggressive HPO on perturbed data", "is_key_paper": False},
    {"id": "P30", "title": "TPOT: A Tree-based Pipeline Optimization Tool", "year": 2016, "category": "Related Systems & AutoML", "main_work": "Genetic programming for automated ML pipeline design", "relevance": "Evolution-based AutoML baseline for completeness in Phase 6", "limitation": "Slow; no interpretability of selection rationale", "how_we_go_beyond": "Interpretable condition predictor with knowledge-base rationale", "is_key_paper": False},
    {"id": "P31", "title": "Robustness Benchmarks for ML Systems: A Meta-Review", "year": 2023, "category": "Related Systems & AutoML", "main_work": "Meta-review of robustness benchmarks across NLP, CV, and tabular domains", "relevance": "Motivates our structured robustness benchmark for tabular classification", "limitation": "Focuses on NLP/CV; tabular domain underrepresented", "how_we_go_beyond": "Fills the tabular robustness gap with controlled perturbation benchmark", "is_key_paper": False},
    {"id": "P32", "title": "Lessons from the AutoML Challenge Series", "year": 2019, "category": "Related Systems & AutoML", "main_work": "Post-mortem of AutoML challenge results and winning strategies", "relevance": "Challenge datasets include perturbed data; informs our protocol design", "limitation": "Challenge format; no systematic perturbation methodology", "how_we_go_beyond": "Systematic, reproducible perturbation with locked configuration", "is_key_paper": False},
]

WHAT_WE_TAKE = {
    "Data Quality & Preprocessing": "Perturbation taxonomy (MCAR, feature noise, outliers, label flip) and preprocessing best practices",
    "Robustness of Classification Algorithms": "Expected robustness ordering; specific fragility patterns per algorithm family",
    "Meta-Learning & Algorithm Selection": "Meta-feature design; algorithm selection framing; OpenML dataset repository",
    "Ensemble Methods": "Dynamic selection paradigm; stacking theory; ensemble diversity principles",
    "Knowledge Bases & Transfer Learning": "Knowledge base structure for warm-starting; CBR retrieval; transfer across tasks",
    "Benchmark Methodology": "Repeated-seed protocol; statistical testing; leakage prevention guidelines",
    "Related Systems & AutoML": "AutoML baselines (Auto-sklearn, FLAML); HPO as anti-pattern for our study",
}

RESEARCH_GAP = (
    "No existing work simultaneously (1) systematically measures classification algorithm "
    "robustness across a controlled perturbation taxonomy and a diverse dataset pool, "
    "(2) organizes findings into a structured knowledge base, and (3) uses that knowledge "
    "base to drive an adaptive ensemble that dynamically selects and weights classifiers "
    "based on detected data quality conditions—without running a fresh benchmark each time."
)

_papers_by_id = {p["id"]: {**p, "reading_status": "unread", "user_notes": ""} for p in PAPERS_DATA}


@router.get("/papers")
def list_papers(
    category: Optional[str] = None,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    key_only: bool = False,
    search: Optional[str] = None,
    db=None,
):
    papers = list(_papers_by_id.values())
    if category:
        papers = [p for p in papers if p["category"].lower() == category.lower()]
    if year_min:
        papers = [p for p in papers if p["year"] >= year_min]
    if year_max:
        papers = [p for p in papers if p["year"] <= year_max]
    if key_only:
        papers = [p for p in papers if p["is_key_paper"]]
    if search:
        q = search.lower()
        papers = [p for p in papers if q in p["title"].lower() or q in p["main_work"].lower()]

    # Merge DB notes
    with get_db() as db:
        for p in papers:
            note = db.get(PaperNote, p["id"])
            if note:
                p["reading_status"] = note.reading_status
                p["user_notes"] = note.user_notes

    return {
        "papers": papers,
        "total": len(papers),
        "categories": _category_counts(),
        "year_range": [min(p["year"] for p in _papers_by_id.values()),
                       max(p["year"] for p in _papers_by_id.values())],
    }


@router.get("/papers/{paper_id}")
def get_paper(paper_id: str):
    p = _papers_by_id.get(paper_id)
    if not p:
        raise HTTPException(404, "Paper not found")
    with get_db() as db:
        note = db.get(PaperNote, paper_id)
        p = dict(p)
        if note:
            p["reading_status"] = note.reading_status
            p["user_notes"] = note.user_notes
    return p


@router.patch("/papers/{paper_id}/status")
def update_paper_status(paper_id: str, status: str, notes: str = ""):
    if paper_id not in _papers_by_id:
        raise HTTPException(404, "Paper not found")
    if status not in ("unread", "reading", "read"):
        raise HTTPException(400, "status must be unread/reading/read")
    with get_db() as db:
        note = db.get(PaperNote, paper_id)
        if not note:
            note = PaperNote(paper_id=paper_id)
        note.reading_status = status
        if notes:
            note.user_notes = notes
        from datetime import datetime, timezone
        note.updated_at = datetime.now(timezone.utc)
        db.add(note)
        db.commit()
    return {"ok": True}


@router.get("/categories")
def get_categories():
    return _category_counts()


@router.get("/gap")
def get_research_gap():
    return {
        "gap_statement": RESEARCH_GAP,
        "what_we_take": WHAT_WE_TAKE,
    }


@router.get("/export/markdown", response_class=PlainTextResponse)
def export_markdown():
    lines = [
        "# Literature Survey\n",
        f"**Research Gap:** {RESEARCH_GAP}\n",
    ]
    categories = {}
    for p in PAPERS_DATA:
        categories.setdefault(p["category"], []).append(p)

    for cat, papers in categories.items():
        lines.append(f"\n## {cat}\n")
        for p in papers:
            key = "⭐ " if p["is_key_paper"] else ""
            lines.append(f"### {key}{p['title']} ({p['year']})\n")
            lines.append(f"- **Main work:** {p['main_work']}\n")
            lines.append(f"- **Relevance:** {p['relevance']}\n")
            lines.append(f"- **Limitation:** {p['limitation']}\n")
            lines.append(f"- **We go beyond:** {p['how_we_go_beyond']}\n\n")
    return "".join(lines)


@router.get("/export/csv", response_class=PlainTextResponse)
def export_csv():
    headers = ["id", "title", "year", "category", "is_key_paper",
               "main_work", "relevance", "limitation", "how_we_go_beyond"]
    rows = [",".join(headers)]
    for p in PAPERS_DATA:
        row = [str(p.get(h, "")).replace(",", ";").replace("\n", " ") for h in headers]
        rows.append(",".join(row))
    return "\n".join(rows)


def _category_counts() -> dict:
    counts = {}
    for p in PAPERS_DATA:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    return counts
