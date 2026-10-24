"""Tests for Phase 1 Lock Validator Provenance Enforcement:
1. Synthetic dataset in selection is rejected.
2. Failed dataset in selection is rejected.
3. Real dataset selection is accepted and locks successfully.
"""
import pytest
from fastapi import HTTPException
from app.api.v1.endpoints import phase1

def test_lock_validator_rejects_synthetic(monkeypatch):
    """Test that lock_phase1 / validate_config rejects when any dataset has synthetic=True."""
    fake_selection = {
        "knowledge_base": ["wine-quality", "synthetic_ds", "churn", "glass", "sonar", "optdigits", "banknote", "car-evaluation"],
        "unseen": ["adult", "letter"],
        "coverage_report": {"warnings": []},
    }
    fake_provenance = {
        "wine-quality": {"synthetic": False, "status": "LOADED"},
        "synthetic_ds": {"synthetic": True, "simulated": True, "source": "synthetic_demo", "status": "LOADED"},
        "churn": {"synthetic": False, "status": "LOADED"},
        "glass": {"synthetic": False, "status": "LOADED"},
        "sonar": {"synthetic": False, "status": "LOADED"},
        "optdigits": {"synthetic": False, "status": "LOADED"},
        "banknote": {"synthetic": False, "status": "LOADED"},
        "car-evaluation": {"synthetic": False, "status": "LOADED"},
        "adult": {"synthetic": False, "status": "LOADED"},
        "letter": {"synthetic": False, "status": "LOADED"},
    }
    monkeypatch.setattr(phase1, "_get_selection", lambda: fake_selection)
    monkeypatch.setattr("app.services.dataset_loader.get_provenance", lambda: fake_provenance)

    val = phase1.validate_config()
    assert val["valid"] is False
    assert any("synthetic or simulated" in err for err in val["errors"])


def test_lock_validator_rejects_failed_dataset(monkeypatch):
    """Test that lock_phase1 / validate_config rejects when any dataset has status='FAILED'."""
    fake_selection = {
        "knowledge_base": ["wine-quality", "broken_ds", "churn", "glass", "sonar", "optdigits", "banknote", "car-evaluation"],
        "unseen": ["adult", "letter"],
        "coverage_report": {"warnings": []},
    }
    fake_provenance = {
        "wine-quality": {"synthetic": False, "status": "LOADED"},
        "broken_ds": {"synthetic": False, "status": "FAILED", "source": "failed"},
        "churn": {"synthetic": False, "status": "LOADED"},
        "glass": {"synthetic": False, "status": "LOADED"},
        "sonar": {"synthetic": False, "status": "LOADED"},
        "optdigits": {"synthetic": False, "status": "LOADED"},
        "banknote": {"synthetic": False, "status": "LOADED"},
        "car-evaluation": {"synthetic": False, "status": "LOADED"},
        "adult": {"synthetic": False, "status": "LOADED"},
        "letter": {"synthetic": False, "status": "LOADED"},
    }
    monkeypatch.setattr(phase1, "_get_selection", lambda: fake_selection)
    monkeypatch.setattr("app.services.dataset_loader.get_provenance", lambda: fake_provenance)

    val = phase1.validate_config()
    assert val["valid"] is False
    assert any("has status 'FAILED'" in err for err in val["errors"])


def test_lock_validator_accepts_real_datasets():
    """Test that the true real datasets in the knowledge base and unseen pool pass validation."""
    val = phase1.validate_config()
    assert val["valid"] is True, f"Expected validation to succeed for real datasets, got errors: {val['errors']}"
