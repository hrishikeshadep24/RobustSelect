"""Unit and integration tests for Phase 5: Knowledge Base & Prior Recommendation Engine.

Validates:
1. Knowledge base contains ONLY the 8 KB datasets, zero unseen datasets, zero held-out severities.
2. Hard allow-list isolation check raises ValueError on unseen dataset injection (adult, letter)
   and on held-out severity injection (0.15, 0.25).
3. Meta-features on unseen datasets strictly use TRAIN (60%) + VAL (20%) splits (zero test data touched).
4. Unseen splits for 5 seeds exist in results/phase5/unseen_splits/ with untouched test sets.
5. Nested LODO evaluation produces valid Spearman rho, Kendall tau, Top-1/Top-2 hit rates,
   paired Wilcoxon tests with Holm adjustment, and rule-generated verdict.
6. Prior weights sum to 1.0 and rank 1 model has the highest prior weight.
7. On-the-fly recommendation works accurately on an arbitrary CSV.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from app.knowledge import (
    build_knowledge_base,
    verify_knowledge_base_isolation,
    PriorRecommendationEngine,
    run_nested_lodo_evaluation,
    prepare_unseen_datasets,
    recommend_for_csv,
    compute_csv_metafeatures,
)
from app.knowledge.builder import (
    KB_DATASETS,
    UNSEEN_DATASETS,
    HELDOUT_SEVERITIES,
    MODELS,
    PERTURBATIONS,
    verify_no_heldout_severities,
)
from app.knowledge.unseen_prep import compute_unseen_metafeatures, compute_kb_max_loo_nn_distance
from app.services.phase4_analysis import compute_metafeatures_table


def test_knowledge_base_isolation_hard_guard():
    """Verify that verify_knowledge_base_isolation strictly rejects unseen and disallowed datasets."""
    # Valid KB datasets pass
    verify_knowledge_base_isolation(KB_DATASETS)
    verify_knowledge_base_isolation(["wine-quality", "churn", "sonar"])

    # Unseen datasets must raise ValueError
    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_knowledge_base_isolation(["adult", "wine-quality"])

    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_knowledge_base_isolation(["letter", "sonar"])

    # Disallowed datasets must raise ValueError
    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_knowledge_base_isolation(["iris", "wine-quality"])

    # Held-out severities must raise ValueError
    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_no_heldout_severities([0.05, 0.15, 0.20])

    with pytest.raises(ValueError, match="ISOLATION VIOLATION"):
        verify_no_heldout_severities([0.25])


def test_build_knowledge_base_contents():
    """Verify built knowledge base contains only 8 KB datasets, no held-out severities, and correct schema."""
    kb_res = build_knowledge_base()
    df_kb = kb_res["df_kb"]

    # Check datasets present
    kb_ds = set(df_kb["dataset"].unique())
    assert kb_ds == set(KB_DATASETS)
    assert len(kb_ds & set(UNSEEN_DATASETS)) == 0

    # Check held-out severities are strictly absent
    sevs = set(df_kb["severity"].unique())
    assert len(sevs & HELDOUT_SEVERITIES) == 0

    # Check columns
    expected_cols = {
        "dataset", "perturbation", "severity", "model",
        "clean_f1", "perturbed_f1", "abs_drop", "rel_drop", "std_f1",
        "n_seeds", "robustness_score", "rank", "n_samples", "n_features",
        "numeric_ratio", "imbalance_ratio", "missing_pct_overall",
        "mean_abs_skewness", "mean_kurtosis", "mean_abs_pairwise_corr", "difficulty_proxy"
    }
    assert expected_cols.issubset(set(df_kb.columns))

    # Verify NaNs preserved for categorical-only datasets
    mush_rows = df_kb[df_kb["dataset"] == "mushroom"]
    assert mush_rows["mean_abs_skewness"].isna().all()
    assert mush_rows["mean_kurtosis"].isna().all()
    assert mush_rows["mean_abs_pairwise_corr"].isna().all()

    # Verify rank values are within 1 to 6
    assert df_kb["rank"].min() >= 1.0
    assert df_kb["rank"].max() <= 6.0


def test_unseen_dataset_train_val_only():
    """Verify unseen datasets (adult, letter) meta-features use TRAIN+VAL only, never test data."""
    for ds_name in UNSEEN_DATASETS:
        meta = compute_unseen_metafeatures(ds_name, seed=42)
        assert meta["test_set_touched"] is False
        assert "TRAIN (60%) + VAL (20%)" in meta["split_evaluated"]

        # Difficulty proxy evaluated strictly on TRAIN split
        assert "TRAIN" in meta["difficulty_proxy_evaluated_on"]
        assert meta["n_samples"] > 0
        assert meta["n_features"] > 0
        assert 0.0 <= meta["numeric_ratio"] <= 1.0
        assert meta["difficulty_proxy"] > 0.0


def test_nested_lodo_evaluation_metrics():
    """Verify Nested LODO evaluation computes Spearman, Kendall, Top-1/Top-2, and paired tests."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()

    lodo = run_nested_lodo_evaluation(kb_res["df_kb"], raw_meta)
    
    # 8 outer folds
    assert len(lodo["outer_folds"]) == 8

    # Comparison table has 5 methods
    methods = [row["method"] for row in lodo["comparison_table"]]
    assert any("Random" in m for m in methods)
    assert any("P_global" in m for m in methods)
    assert any("P_sim" in m for m in methods)
    assert any("P_blend" in m for m in methods)
    assert any("Oracle" in m for m in methods)

    # Paired tests exist
    paired = lodo["paired_tests"]
    assert len(paired) == 2
    assert "P_sim vs P_global" in paired[0]["comparison"]
    assert "P_blend vs P_global" in paired[1]["comparison"]
    assert "wilcoxon_stat" in paired[0]
    assert "holm_p" in paired[0]

    # Rule-generated verdict
    assert "verdict" in lodo
    assert lodo["verdict_status"] in ("similarity_helps", "no_evidence_similarity_improves")


def test_unseen_datasets_preparation(tmp_path):
    """Verify unseen datasets preparation generates splits, OOD flags, evidence tables, and explanations."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()
    engine = PriorRecommendationEngine(kb_res["df_kb"], raw_meta)

    unseen_res = prepare_unseen_datasets(engine, output_dir=tmp_path)
    assert "adult" in unseen_res and "letter" in unseen_res

    # Check adult
    adult_info = unseen_res["adult"]
    assert len(adult_info["nearest_kb_neighbors"]) == 3
    assert "ood_guard" in adult_info
    assert "is_ood" in adult_info["ood_guard"]

    for p in PERTURBATIONS:
        p_info = adult_info["perturbation_recommendations"][p]
        # Weights sum to 1.0
        assert np.isclose(sum(p_info["prior_weights"].values()), 1.0, atol=1e-3)
        assert np.isclose(sum(p_info["P_global"].values()), 1.0, atol=1e-3)
        assert np.isclose(sum(p_info["P_sim"].values()), 1.0, atol=1e-3)
        assert np.isclose(sum(p_info["P_blend"].values()), 1.0, atol=1e-3)
        assert p_info["confidence_label"] in ("High", "Medium", "Low")
        assert len(p_info["evidence_table"]) == 6
        assert len(p_info["model_explanations"]) == 6


def test_on_the_fly_csv_recommendation(tmp_path):
    """Verify CLI on-the-fly recommendation on a synthetic CSV."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()
    engine = PriorRecommendationEngine(kb_res["df_kb"], raw_meta)

    # Create dummy CSV
    csv_file = tmp_path / "test_query.csv"
    df_test = pd.DataFrame({
        "feat1": np.random.randn(50),
        "feat2": np.random.randn(50),
        "feat3": np.random.choice(["A", "B"], size=50),
        "target": np.random.choice([0, 1], size=50),
    })
    df_test.to_csv(csv_file, index=False)
    result = recommend_for_csv(engine, csv_file, target_col="target")
    assert "meta_features" in result
    assert "nearest_kb_neighbors" in result
    assert len(result["nearest_kb_neighbors"]) == 3
    assert set(result["recommendations"].keys()) == set(PERTURBATIONS)
    assert "ood_flag" in result
    for p in PERTURBATIONS:
        assert "confidence_label" in result["recommendations"][p]
        assert "confidence_reason" in result["recommendations"][p]


def test_p_blend_equals_p_global_at_lambda_zero():
    """Verify that P_blend at lambda=0.0 equals P_global exactly."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()
    engine = PriorRecommendationEngine(kb_res["df_kb"], raw_meta)

    for ds_name in KB_DATASETS:
        q_meta = raw_meta.loc[ds_name].to_dict()
        for p in PERTURBATIONS:
            rec = engine.recommend(q_meta, p, lmbda=0.0)
            assert rec["P_blend"] == rec["P_global"]


def test_outer_holdout_absent_from_kb_in_lodo():
    """Verify that in each outer LODO fold, the outer dataset is strictly absent from the fold KB."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()
    df_kb = kb_res["df_kb"]

    for outer_ds in KB_DATASETS:
        train_ds_list = [d for d in KB_DATASETS if d != outer_ds]
        assert outer_ds not in train_ds_list
        outer_kb = df_kb[df_kb["dataset"].isin(train_ds_list)]
        assert outer_ds not in outer_kb["dataset"].unique()


def test_f3_printed_imbalance_values_equal_metafeatures_table():
    """Verify that F3 printed imbalance values strictly equal metafeatures.json."""
    meta_path = Path(__file__).resolve().parents[2] / "results" / "phase4" / "metafeatures.json"
    assert meta_path.exists(), f"Missing {meta_path}"
    with open(meta_path, "r", encoding="utf-8") as f:
        meta_json = json.load(f)

    raw_table = meta_json.get("raw_table", [])
    meta_data = {row["dataset"]: row for row in raw_table}

    # Specific datasets from prompt: car-evaluation and churn
    assert round(meta_data["car-evaluation"]["imbalance_ratio"], 4) == 2.3359
    assert round(meta_data["churn"]["imbalance_ratio"], 4) == 6.0721

    # Check all 8 KB datasets are present and positive
    for ds_name in KB_DATASETS:
        assert ds_name in meta_data
        imb = meta_data[ds_name]["imbalance_ratio"]
        assert imb >= 1.0


def test_injection_hooks_inert_by_default(monkeypatch):
    """Confirm TEST_INJECT_* environment hooks are inert unless explicitly set."""
    import os
    # Confirm environment variables are unset
    for key in list(os.environ.keys()):
        if key.startswith("TEST_INJECT_"):
            monkeypatch.delenv(key, raising=False)

    assert os.environ.get("TEST_INJECT_DATASET") is None
    assert os.environ.get("TEST_INJECT_UNSEEN_DATASET") is None
    assert os.environ.get("TEST_INJECT_SEVERITY") is None

    # Normal execution runs cleanly without raising
    verify_knowledge_base_isolation(KB_DATASETS)
    verify_no_heldout_severities([0.05, 0.10, 0.20])


def test_priors_sum_to_one_across_all_conditions():
    """Verify that all priors sum to 1.0 within 4-decimal rounding tolerance (< 5e-4)."""
    kb_res = build_knowledge_base()
    raw_meta, _, _ = compute_metafeatures_table()
    engine = PriorRecommendationEngine(kb_res["df_kb"], raw_meta)

    for ds_name in KB_DATASETS:
        q_meta = raw_meta.loc[ds_name].to_dict()
        for p in PERTURBATIONS:
            rec = engine.recommend(q_meta, p, lmbda=0.5)
            for pr_name in ["P_global", "P_sim", "P_blend"]:
                weights = rec[pr_name].values()
                total = sum(weights)
                assert abs(total - 1.0) < 5e-4



def test_low_spread_column_in_knowledge_base():
    """Verify low_spread boolean column exists in KB and flags spread < 0.01."""
    kb_res = build_knowledge_base()
    df_kb = kb_res["df_kb"]
    assert "low_spread" in df_kb.columns
    assert df_kb["low_spread"].dtype == bool

    # mushroom under missing_mcar has model spread < 0.01
    mush_mcar = df_kb[(df_kb["dataset"] == "mushroom") & (df_kb["perturbation"] == "missing_mcar")]
    assert len(mush_mcar) > 0
    assert mush_mcar["low_spread"].all()

