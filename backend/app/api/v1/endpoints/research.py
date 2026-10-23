"""Research definition: RQs, objectives, do-not rules — served from structured YAML."""
from fastapi import APIRouter
import yaml
from pathlib import Path
from app.core.config import settings

router = APIRouter(prefix="/research", tags=["research"])

_RESEARCH_DEF = {
    "central_question": (
        "Under what data quality conditions does an adaptive ensemble meta-learner "
        "that dynamically selects and weights base classifiers outperform any "
        "single algorithm, and can we build a knowledge-base-driven system that "
        "predicts those conditions without running the full benchmark?"
    ),
    "core_principle": "Do not build the hybrid model first.",
    "research_questions": [
        {
            "id": "RQ1",
            "question": "How do different data quality perturbations (missing values, noise, outliers, label noise) affect classification performance across diverse datasets and algorithms?",
            "phases": ["Phase 2", "Phase 3"],
        },
        {
            "id": "RQ2",
            "question": "Which classification algorithms exhibit the greatest robustness to specific types of data quality issues, and are these patterns consistent across domains?",
            "phases": ["Phase 3", "Phase 4"],
        },
        {
            "id": "RQ3",
            "question": "Can dataset characteristics (size, imbalance, dimensionality, missingness) reliably predict which algorithms will degrade most/least under perturbation?",
            "phases": ["Phase 4"],
        },
        {
            "id": "RQ4",
            "question": "How does a meta-learning approach (knowledge base + condition predictor) compare to selecting a fixed 'best' algorithm or a fixed ensemble?",
            "phases": ["Phase 5", "Phase 6"],
        },
        {
            "id": "RQ5",
            "question": "Does the adaptive ensemble generalize to unseen datasets and unseen severity levels not in the knowledge base?",
            "phases": ["Phase 7"],
        },
        {
            "id": "RQ6",
            "question": "What is the minimum size and diversity of the benchmark knowledge base needed for reliable meta-learning predictions?",
            "phases": ["Phase 4", "Phase 7"],
        },
    ],
    "objectives": [
        {"id": "O01", "text": "Define and formalize the data quality perturbation taxonomy.", "phase": "Phase 1"},
        {"id": "O02", "text": "Select 8-12 diverse benchmark datasets covering multiple domains, sizes, and class structures.", "phase": "Phase 1"},
        {"id": "O03", "text": "Lock the experiment configuration (algorithms, severities, metrics, protocol) before any benchmarking.", "phase": "Phase 1"},
        {"id": "O04", "text": "Conduct a systematic literature review covering robustness, meta-learning, and ensemble methods.", "phase": "Phase 1"},
        {"id": "O05", "text": "Run the full benchmark: 6 algorithms × 4 perturbations × 5 severity levels × N datasets × 5 seeds.", "phase": "Phase 2"},
        {"id": "O06", "text": "Produce per-dataset, per-algorithm robustness profiles (absolute drop, relative drop, AUC degradation).", "phase": "Phase 3"},
        {"id": "O07", "text": "Build the structured knowledge base mapping (dataset characteristics, perturbation, severity) → performance.", "phase": "Phase 3"},
        {"id": "O08", "text": "Train and evaluate a meta-learning condition predictor on the knowledge base.", "phase": "Phase 4"},
        {"id": "O09", "text": "Implement the adaptive ensemble that queries the knowledge base to select and weight base classifiers.", "phase": "Phase 5"},
        {"id": "O10", "text": "Benchmark the adaptive ensemble against baselines (best single model, voting ensemble, AutoML).", "phase": "Phase 6"},
        {"id": "O11", "text": "Test generalization on held-out datasets and held-out severity levels.", "phase": "Phase 7"},
        {"id": "O12", "text": "Publish findings, release code and data under an open license.", "phase": "Phase 7"},
    ],
    "do_not_rules": [
        "Do NOT build or train the adaptive ensemble in Phase 1.",
        "Do NOT run the full benchmark in Phase 1; only compute the small difficulty proxy for dataset selection.",
        "Do NOT tune hyperparameters beyond the fixed defaults defined in experiment.yaml.",
        "Do NOT use the test set for any selection, tuning, or inspection before Phase 6.",
        "Do NOT reveal or use the UNSEEN datasets in any knowledge-base construction step.",
        "Do NOT add new perturbation types or severity levels after Phase 1 is locked (they invalidate the benchmark).",
        "Do NOT hard-code dataset IDs; always resolve by name and record provenance.",
        "Do NOT skip the coverage report; the diversity of the dataset pool is a core scientific contribution.",
    ],
    "pipeline_stages": [
        {"stage": 1, "name": "Data Condition Assessment", "phase": "Phase 2", "tooltip": "Characterize perturbation severity applied to each dataset"},
        {"stage": 2, "name": "Benchmark Execution", "phase": "Phase 2", "tooltip": "Run all algorithm×perturbation×severity combinations"},
        {"stage": 3, "name": "Robustness Profiling", "phase": "Phase 3", "tooltip": "Compute drop metrics and build performance profiles"},
        {"stage": 4, "name": "Knowledge Base Construction", "phase": "Phase 3", "tooltip": "Store (condition → performance) mappings"},
        {"stage": 5, "name": "Condition Predictor", "phase": "Phase 4", "tooltip": "Meta-learner predicting best algorithm for conditions"},
        {"stage": 6, "name": "Adaptive Ensemble", "phase": "Phase 5-6", "tooltip": "Dynamically selects and weights classifiers via knowledge base"},
    ],
}


@router.get("/definition")
def get_research_definition():
    return _RESEARCH_DEF


@router.get("/questions")
def get_research_questions():
    return _RESEARCH_DEF["research_questions"]


@router.get("/objectives")
def get_objectives():
    return _RESEARCH_DEF["objectives"]


@router.get("/do-not-rules")
def get_do_not_rules():
    return _RESEARCH_DEF["do_not_rules"]


@router.get("/pipeline")
def get_pipeline():
    return _RESEARCH_DEF["pipeline_stages"]
