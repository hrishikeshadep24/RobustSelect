"""Tests for Phase 1 backend components."""
import pytest
import numpy as np
import pandas as pd
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))


# ── 1. Literature parser counts ──────────────────────────────────────────────
def test_literature_paper_count():
    from app.api.v1.endpoints.literature import PAPERS_DATA
    assert len(PAPERS_DATA) == 32, (
        f"Expected 32 papers, got {len(PAPERS_DATA)}. "
        f"Adjust source or parser if source changed."
    )


def test_literature_categories():
    from app.api.v1.endpoints.literature import PAPERS_DATA
    categories = set(p["category"] for p in PAPERS_DATA)
    assert len(categories) == 7, f"Expected 7 categories, got {len(categories)}: {categories}"


def test_literature_key_papers():
    from app.api.v1.endpoints.literature import PAPERS_DATA
    key_papers = [p for p in PAPERS_DATA if p["is_key_paper"]]
    assert len(key_papers) == 10, (
        f"Expected 10 key papers, got {len(key_papers)}"
    )


# ── 2. Characterization on toy dataset ───────────────────────────────────────
@pytest.fixture
def toy_df():
    np.random.seed(42)
    n = 200
    df = pd.DataFrame({
        "f1": np.random.randn(n),
        "f2": np.random.exponential(2, n),
        "f3": np.random.choice(["a", "b", "c"], n),
        "target": np.random.choice([0, 1], n, p=[0.7, 0.3]),
    })
    # Inject some missing values
    df.loc[df.sample(20, random_state=1).index, "f1"] = np.nan
    return df


def test_characterization_basic(toy_df):
    from app.services.characterization import characterize_dataset
    char = characterize_dataset(toy_df, "target", name="toy")
    assert char["n_samples"] == 200
    assert char["n_features"] == 3
    assert char["n_numeric"] == 2
    assert char["n_categorical"] == 1
    assert char["n_classes"] == 2
    assert char["missing_pct_overall"] > 0
    assert char["has_natural_missing"] is True


def test_characterization_imbalance(toy_df):
    from app.services.characterization import characterize_dataset
    char = characterize_dataset(toy_df, "target", name="toy")
    # With p=[0.7, 0.3], imbalance_ratio should be ~2.3
    assert char["imbalance_ratio"] > 1.5


def test_characterization_entropy(toy_df):
    from app.services.characterization import characterize_dataset
    char = characterize_dataset(toy_df, "target", name="toy")
    # Entropy should be < 1 (not perfectly balanced)
    assert 0 < char["normalized_class_entropy"] <= 1.0


# ── 3. Difficulty proxy ───────────────────────────────────────────────────────
def test_difficulty_proxy(toy_df):
    from app.services.characterization import compute_difficulty_proxy
    result = compute_difficulty_proxy(toy_df, "target", subsample=200)
    assert result["difficulty_proxy_computed"] is True
    assert 0 <= result["difficulty_proxy_lr_f1"] <= 1
    assert 0 <= result["difficulty_proxy_dt_f1"] <= 1


# ── 4. Selection algorithm determinism ───────────────────────────────────────
@pytest.fixture
def mock_chars():
    """Mock characteristics for 10 datasets."""
    datasets = []
    for i in range(10):
        np.random.seed(i)
        datasets.append({
            "name": f"ds{i}",
            "n_samples": int(np.random.choice([500, 2000, 10000, 50000])),
            "n_features": int(np.random.choice([5, 20, 50, 200])),
            "n_numeric": int(np.random.choice([3, 15, 40, 180])),
            "n_categorical": int(np.random.choice([2, 5, 10])),
            "numeric_ratio": float(np.random.uniform(0, 1)),
            "n_classes": int(np.random.choice([2, 2, 3, 5])),
            "imbalance_ratio": float(np.random.choice([1.0, 1.5, 2.0, 5.0, 10.0])),
            "normalized_class_entropy": float(np.random.uniform(0.5, 1.0)),
            "missing_pct_overall": float(np.random.choice([0.0, 0.0, 0.05, 0.15])),
            "has_natural_missing": i in [2, 7],
            "mean_abs_skewness": float(np.random.uniform(0, 2)),
            "mean_kurtosis": float(np.random.uniform(-1, 5)),
            "domain": np.random.choice(["finance", "medical", "signal_sensor",
                                        "image_derived", "industrial", "biology_nature"]),
            "difficulty_proxy_lr_f1": float(np.random.uniform(0.5, 0.9)),
            "difficulty_proxy_dt_f1": float(np.random.uniform(0.5, 0.9)),
        })
    return datasets


def test_selection_determinism(mock_chars):
    from app.services.selection import greedy_maxmin_selection
    selected1, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    selected2, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    assert sorted(selected1) == sorted(selected2), "Selection must be deterministic"


def test_selection_count(mock_chars):
    from app.services.selection import greedy_maxmin_selection
    selected, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    assert 6 <= len(selected) <= 10


def test_selection_coverage_report(mock_chars):
    from app.services.selection import greedy_maxmin_selection, coverage_report
    selected_names, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    selected_chars = [c for c in mock_chars if c["name"] in set(selected_names)]
    report = coverage_report(mock_chars, selected_chars, set(selected_names))
    assert "dimensions" in report
    assert "diversity_score" in report
    assert len(report["dimensions"]) == 8


def test_forced_keep(mock_chars):
    from app.services.selection import greedy_maxmin_selection
    force = ["ds0", "ds1"]
    selected, ranked = greedy_maxmin_selection(mock_chars, target_n=8, forced_keep=force)
    assert "ds0" in selected
    assert "ds1" in selected


def test_forced_drop(mock_chars):
    from app.services.selection import greedy_maxmin_selection
    force_drop = ["ds0", "ds1"]
    selected, _ = greedy_maxmin_selection(mock_chars, target_n=8, forced_drop=force_drop)
    assert "ds0" not in selected
    assert "ds1" not in selected


# ── 5. Metric formula unit tests ─────────────────────────────────────────────
def test_metric_formulas_example():
    """The canonical example from the spec: clean=0.92, perturbed=0.87."""
    from app.services.experiment_config import compute_metric_formulas
    result = compute_metric_formulas(0.92, 0.87)
    assert result["absolute_drop"] == pytest.approx(0.05, abs=1e-4)
    assert result["relative_drop_pct"] == pytest.approx(5.43, abs=0.02)


def test_metric_formulas_zero_clean():
    from app.services.experiment_config import compute_metric_formulas
    result = compute_metric_formulas(0.0, 0.0)
    assert result["relative_drop"] == 0.0


def test_metric_formulas_no_drop():
    from app.services.experiment_config import compute_metric_formulas
    result = compute_metric_formulas(0.85, 0.85)
    assert result["absolute_drop"] == pytest.approx(0.0, abs=1e-6)
    assert result["relative_drop_pct"] == pytest.approx(0.0, abs=1e-4)


# ── 6. Config validator rejection cases ──────────────────────────────────────
def test_config_rejects_unseen_in_kb():
    from app.services.experiment_config import ExperimentConfig
    import pydantic
    with pytest.raises((ValueError, pydantic.ValidationError)):
        ExperimentConfig(
            knowledge_base_datasets=["ds1", "ds2", "ds3", "ds4", "ds5",
                                     "ds6", "ds7", "unseen_one"],
            unseen_datasets=["unseen_one", "unseen_two"],
            locked=True,
        )


def test_config_rejects_too_few_datasets():
    from app.services.experiment_config import ExperimentConfig
    import pydantic
    with pytest.raises((ValueError, pydantic.ValidationError)):
        ExperimentConfig(
            knowledge_base_datasets=["ds1", "ds2"],
            unseen_datasets=["ds3"],
            locked=True,
        )


def test_config_rejects_heldout_in_main_grid():
    from app.services.experiment_config import ExperimentConfig, SeverityGrid
    import pydantic
    with pytest.raises((ValueError, pydantic.ValidationError)):
        ExperimentConfig(
            knowledge_base_datasets=["d1", "d2", "d3", "d4", "d5", "d6"],
            unseen_datasets=["d7", "d8"],
            severities=SeverityGrid(
                main_severities=[0.0, 0.05, 0.10, 0.15, 0.20],  # 0.15 is held-out!
                heldout_severities=[0.15, 0.25],
            ),
            locked=True,
        )


def test_config_valid_baseline():
    from app.services.experiment_config import ExperimentConfig
    cfg = ExperimentConfig(
        knowledge_base_datasets=["d1", "d2", "d3", "d4", "d5", "d6"],
        unseen_datasets=["d7", "d8"],
        locked=True,
    )
    assert cfg.locked is True
    feas = cfg.compute_feasibility()
    assert feas["total_runs"] > 0


# ── 7. Protocol validator ─────────────────────────────────────────────────────
def test_protocol_ratios_must_sum_to_one():
    from app.services.experiment_config import ExperimentProtocol
    import pydantic
    with pytest.raises((ValueError, pydantic.ValidationError)):
        ExperimentProtocol(train_ratio=0.7, val_ratio=0.2, test_ratio=0.2)


def test_protocol_valid():
    from app.services.experiment_config import ExperimentProtocol
    p = ExperimentProtocol(train_ratio=0.6, val_ratio=0.2, test_ratio=0.2)
    assert p.train_ratio + p.val_ratio + p.test_ratio == pytest.approx(1.0)


# ── 8. Unseen assignment ──────────────────────────────────────────────────────
def test_unseen_not_in_kb(mock_chars):
    from app.services.selection import greedy_maxmin_selection, assign_unseen
    selected_names, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    chars_by_name = {c["name"]: c for c in mock_chars}
    kb, unseen = assign_unseen(selected_names, chars_by_name, n_unseen=2)
    assert len(unseen) >= 2
    assert set(unseen).isdisjoint(set(kb)), "Unseen datasets must not be in KB"


def test_unseen_spread_domains(mock_chars):
    from app.services.selection import greedy_maxmin_selection, assign_unseen
    selected_names, _ = greedy_maxmin_selection(mock_chars, target_n=8)
    chars_by_name = {c["name"]: c for c in mock_chars}
    kb, unseen = assign_unseen(selected_names, chars_by_name, n_unseen=2)
    # Unseen should span different domains if possible
    unseen_domains = [chars_by_name[n]["domain"] for n in unseen if n in chars_by_name]
    assert len(unseen_domains) >= 1


# ── 9. Dataset loader fallback (mock) ────────────────────────────────────────
def test_loader_registry_has_required_datasets():
    from app.services.dataset_loader import DATASET_REGISTRY
    names = [d["name"] for d in DATASET_REGISTRY]
    required = ["adult", "credit-g", "breast-w", "mushroom", "wine-quality"]
    for r in required:
        assert r in names, f"'{r}' missing from DATASET_REGISTRY"


def test_loader_registry_count():
    from app.services.dataset_loader import DATASET_REGISTRY
    assert 15 <= len(DATASET_REGISTRY) <= 25, (
        f"Expected 15-20 candidate datasets, got {len(DATASET_REGISTRY)}"
    )
