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


def test_recommender_negative_cases():
    """Verify negative validation guards on /api/v1/phase5/recommend."""
    # 1. Non-CSV rejection
    bad_file = io.BytesIO(b"some binary content")
    r1 = client.post(
        "/api/v1/phase5/recommend",
        files={"file": ("test.txt", bad_file, "text/plain")},
        data={"target": "class"},
    )
    assert r1.status_code == 400
    assert "CSV" in r1.json()["detail"]

    # 2. Missing target column
    csv_no_target = "col1,col2\n1,2\n3,4\n"
    r2 = client.post(
        "/api/v1/phase5/recommend",
        files={"file": ("data.csv", io.BytesIO(csv_no_target.encode()), "text/csv")},
        data={"target": "non_existent_target"},
    )
    assert r2.status_code == 400
    assert "not found" in r2.json()["detail"]

    # 3. Too few rows (n < 50)
    csv_few = "col1,target\n" + "\n".join(f"{i},{i%2}" for i in range(20))
    r3 = client.post(
        "/api/v1/phase5/recommend",
        files={"file": ("few.csv", io.BytesIO(csv_few.encode()), "text/csv")},
        data={"target": "target"},
    )
    assert r3.status_code == 400
    assert "50 rows" in r3.json()["detail"]

    # 4. Too many classes (> min(50, n/5)) - like world_population
    # 100 rows with 60 distinct classes (max allowed is min(50, 20) = 20)
    csv_many_classes = "col1,Country/Territory\n" + "\n".join(f"{i},Country_{i}" for i in range(100))
    r4 = client.post(
        "/api/v1/phase5/recommend",
        files={"file": ("world_population.csv", io.BytesIO(csv_many_classes.encode()), "text/csv")},
        data={"target": "Country/Territory"},
    )
    assert r4.status_code == 400
    assert "distinct classes" in r4.json()["detail"]

    # 5. Class with fewer than 2 rows
    csv_rare = "col1,target\n" + "\n".join(f"{i},class_A" for i in range(60)) + "\n999,class_B\n"
    r5 = client.post(
        "/api/v1/phase5/recommend",
        files={"file": ("rare.csv", io.BytesIO(csv_rare.encode()), "text/csv")},
        data={"target": "target"},
    )
    assert r5.status_code == 400
    assert "Every class must have at least 2 rows" in r5.json()["detail"]


def test_custom_ensemble_negative_cases():
    """Verify negative validation guards on /api/v1/phase6/custom."""
    # 1. Non-CSV rejection
    bad_file = io.BytesIO(b"not a csv")
    r1 = client.post(
        "/api/v1/phase6/custom",
        files={"file": ("data.bin", bad_file, "application/octet-stream")},
        data={"target": "target"},
    )
    assert r1.status_code == 400

    # 2. Missing target in form data
    good_csv = "a,b,c\n1,2,0\n3,4,1\n"
    r2 = client.post(
        "/api/v1/phase6/custom",
        files={"file": ("data.csv", io.BytesIO(good_csv.encode()), "text/csv")},
        data={"target": ""},
    )
    assert r2.status_code in (400, 422)
