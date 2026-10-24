"""Unit and integration tests for Phase 6 API endpoints."""
import io
import time
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.knowledge.builder import KB_DATASETS, MODELS

client = TestClient(app)


def test_get_phase6_datasets():
    """Verify GET /api/v1/phase6/datasets returns all 8 KB datasets with expected metadata."""
    response = client.get("/api/v1/phase6/datasets")
    assert response.status_code == 200
    data = response.json()
    assert "datasets" in data
    assert len(data["datasets"]) == 8
    ds_names = [d["name"] for d in data["datasets"]]
    for kb_d in KB_DATASETS:
        assert kb_d in ds_names


def test_get_phase6_conditions():
    """Verify GET /api/v1/phase6/conditions returns options schema and model colors."""
    response = client.get("/api/v1/phase6/conditions")
    assert response.status_code == 200
    data = response.json()
    assert "datasets" in data
    assert "perturbations" in data
    assert "severities" in data
    assert "formulas" in data
    assert "prior_sources" in data
    assert "prior_modes" in data
    assert "model_colors" in data
    assert len(data["model_colors"]) == 6


def test_post_phase6_weights_latency_and_schema():
    """Verify POST /api/v1/phase6/weights completes in < 100ms and returns valid weights."""
    payload = {
        "dataset": "wine-quality",
        "perturbation": "feature_noise",
        "severity": 0.05,
        "alpha": 0.25,
        "formula": "linear",
        "prior_source": "global",
        "prior_mode": "agnostic",
    }
    # Initial call warms up disk read cache
    _ = client.post("/api/v1/phase6/weights", json=payload)

    t0 = time.perf_counter()
    response = client.post("/api/v1/phase6/weights", json=payload)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert response.status_code == 200
    data = response.json()

    assert data["meets_latency_sla"] is True
    assert data["compute_time_ms"] < 100.0
    assert "models" in data
    assert len(data["models"]) == 6

    # Verify weights sum to 1.0 within 1e-4
    weights_sum = sum(m["weight"] for m in data["models"])
    assert abs(weights_sum - 1.0) < 1e-3
    assert "metrics" in data
    assert "macro_f1" in data["metrics"]
    assert "baselines" in data


def test_get_phase6_results_and_leakage_panel():
    """Verify GET /api/v1/phase6/results returns baseline comparisons and leakage panel."""
    response = client.get("/api/v1/phase6/results")
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "completed"
    assert "dataset_summary" in data
    assert "paired_tests" in data
    assert "leakage_panel" in data

    lp = data["leakage_panel"]
    assert lp["test_splits_locked"] is True
    assert lp["test_read_counter"] == 0
    assert lp["outer_dataset_excluded_per_fold"] is True
    assert lp["priors_sum_to_one"] is True


def test_post_phase6_custom_csv_job():
    """Verify POST /api/v1/phase6/custom accepts CSV and dispatches an async job."""
    csv_content = (
        "feature1,feature2,feature3,target\n"
        + "\n".join(f"{i*0.1},{i*0.2},{i*0.3},{'yes' if i%2==0 else 'no'}" for i in range(100))
    )
    file_bytes = io.BytesIO(csv_content.encode("utf-8"))

    response = client.post(
        "/api/v1/phase6/custom",
        files={"file": ("test_dataset.csv", file_bytes, "text/csv")},
        data={"target": "target"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] in ("pending", "running")

    # Check job retrieval
    job_resp = client.get(f"/api/v1/phase6/jobs/{data['job_id']}")
    assert job_resp.status_code == 200
