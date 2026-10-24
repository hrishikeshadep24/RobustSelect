"""Audit guards and verification tests for RobustSelect API, governance, and frontend integrity."""
import hashlib
import io
import os
import zipfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def client():
    return TestClient(app)


def test_no_hardcoded_numbers_in_frontend():
    """Verifies that no experimental result numbers (e.g. 0.8121, 0.8116, 0.0320) are hardcoded in frontend source."""
    frontend_src = ROOT_DIR / "frontend" / "src"
    assert frontend_src.exists(), f"Frontend source directory missing: {frontend_src}"

    forbidden_patterns = ["0.8121", "0.8116", "0.0320"]
    violations = []

    for file_path in frontend_src.rglob("*.tsx"):
        content = file_path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            if pat in content:
                violations.append(f"{file_path.relative_to(ROOT_DIR)} contains forbidden literal '{pat}'")

    for file_path in frontend_src.rglob("*.ts"):
        if file_path.name.endswith(".test.ts"):
            continue
        content = file_path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            if pat in content:
                violations.append(f"{file_path.relative_to(ROOT_DIR)} contains forbidden literal '{pat}'")

    assert not violations, "Found hardcoded result numbers in frontend source:\n" + "\n".join(violations)


def test_frozen_plan_hash_integrity():
    """Verifies that the frozen plan hash matches the recorded hash exactly."""
    plan_file = ROOT_DIR / "config" / "phase7_plan.yaml"
    hash_file = ROOT_DIR / "config" / "phase7_plan.hash"

    assert plan_file.exists(), "config/phase7_plan.yaml missing"
    assert hash_file.exists(), "config/phase7_plan.hash missing"

    computed = hashlib.sha256(plan_file.read_bytes()).hexdigest()
    recorded = hash_file.read_text(encoding="utf-8").strip()

    expected_hash = "2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700"
    assert computed == expected_hash, f"Plan hash {computed} does not match locked freeze hash {expected_hash}"
    assert recorded == expected_hash, f"Recorded hash {recorded} does not match locked freeze hash {expected_hash}"
    assert computed == recorded, "Computed plan hash does not match config/phase7_plan.hash"


def test_methodology_endpoint(client):
    """Verifies that /api/v1/methodology returns documentation content."""
    res = client.get("/api/v1/methodology")
    assert res.status_code == 200
    data = res.json()
    assert "content" in data
    assert "RobustSelect" in data["content"]
    assert "660-Row Table" in data["content"]
    assert "520-Row Table" in data["content"]


def test_evidence_bundle_endpoint(client):
    """Verifies that /api/v1/evidence/bundle returns a valid zip bundle with required governance files."""
    res = client.get("/api/v1/evidence/bundle")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/zip"

    # Inspect zip contents in memory
    zf = zipfile.ZipFile(io.BytesIO(res.content))
    names = zf.namelist()

    assert "phase7_plan.yaml" in names
    assert "phase7_plan.hash" in names
    assert "phase7_deviations.md" in names

    # Strictly ensure NO test data or parquets leaked into evidence bundle
    for name in names:
        assert not name.endswith(".parquet"), f"Leaked parquet file in evidence bundle: {name}"
        assert "test_runs" not in name, f"Leaked test runs in evidence bundle: {name}"


def test_phase5_recommend_endpoint_validation(client):
    """Verifies /api/v1/phase5/recommend input validation."""
    # 1. Non-CSV file rejection
    res = client.post(
        "/api/v1/phase5/recommend",
        data={"target": "target"},
        files={"file": ("test.txt", b"not a csv", "text/plain")},
    )
    assert res.status_code == 400
    assert "Only CSV" in res.json()["detail"]

    # 2. Missing target column rejection
    csv_bytes = b"feature1,feature2\n1.0,2.0\n3.0,4.0\n5.0,6.0\n"
    res = client.post(
        "/api/v1/phase5/recommend",
        data={"target": "nonexistent_col"},
        files={"file": ("test.csv", csv_bytes, "text/csv")},
    )
    assert res.status_code == 400
    assert "Target column 'nonexistent_col' not found" in res.json()["detail"]


def test_phase6_custom_endpoint_validation(client):
    """Verifies /api/v1/phase6/custom input validation."""
    res = client.post(
        "/api/v1/phase6/custom",
        data={"target": "target"},
        files={"file": ("test.txt", b"not a csv", "text/plain")},
    )
    assert res.status_code == 400
    assert "Only CSV" in res.json()["detail"]
