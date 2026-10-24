"""Phase 5: Robustness Knowledge Base & Prior Recommendation Engine."""
from .builder import build_knowledge_base, verify_knowledge_base_isolation
from .recommender import (
    PriorRecommendationEngine,
    run_nested_lodo_evaluation,
    run_nested_lodo_evaluation as run_lodo_evaluation,
)
from .unseen_prep import prepare_unseen_datasets
from .on_the_fly import recommend_for_csv, compute_csv_metafeatures

__all__ = [
    "build_knowledge_base",
    "verify_knowledge_base_isolation",
    "PriorRecommendationEngine",
    "run_nested_lodo_evaluation",
    "run_lodo_evaluation",
    "prepare_unseen_datasets",
    "recommend_for_csv",
    "compute_csv_metafeatures",
]

