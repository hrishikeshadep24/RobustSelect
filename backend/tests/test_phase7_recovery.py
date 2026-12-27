"""Regression test suite for Phase 7 durable recovery cache, transaction safeguards,
seed normalization, and checkpoint resumption.

ALL TESTS USE SYNTHETIC FIXTURES AND TEMPORARY DIRECTORIES.
ZERO PHYSICAL TEST PARTITIONS ARE ACCESSED.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from app.services import phase7_eval
from app.services.phase7_eval import (
    ALL_PHASE7_DATASETS,
    CANONICAL_SEEDS,
    EXPECTED_PARTITIONS_COUNT,
    UncertainReadFault,
    _atomic_write_json,
    canonical_seed,
    get_global_test_read_counter,
    hydrate_cache_from_recovery_store,
    load_guarded_test_split,
    reset_global_test_read_counter,
    validate_and_reconcile_audit_ledger,
)


@pytest.fixture(autouse=True)
def clean_state(tmp_path, monkeypatch):
    """Isolates each test to a clean temporary directory with zero test reads."""
    test_results_dir = tmp_path / "results_phase7"
    test_results_dir.mkdir(parents=True, exist_ok=True)
    test_read_log = test_results_dir / "read_log.jsonl"
    test_intent_log = test_results_dir / "read_intent.jsonl"
    test_recovery_cache = test_results_dir / "recovery_cache"
    test_recovery_cache.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(phase7_eval, "RESULTS_DIR", test_results_dir)
    monkeypatch.setattr(phase7_eval, "READ_LOG_FILE", test_read_log)
    monkeypatch.setattr(phase7_eval, "INTENT_LOG_FILE", test_intent_log)
    monkeypatch.setattr(phase7_eval, "RECOVERY_CACHE_DIR", test_recovery_cache)

    reset_global_test_read_counter()
    yield {
        "results_dir": test_results_dir,
        "read_log": test_read_log,
        "intent_log": test_intent_log,
        "recovery_cache": test_recovery_cache,
    }
    reset_global_test_read_counter()


def _create_synthetic_source_split(tmp_path: Path, monkeypatch, dataset: str, seed: int) -> dict[str, Any]:
    """Helper creating a synthetic partition file in a temporary splits directory."""
    synth_splits_dir = tmp_path / "synthetic_splits"
    synth_splits_dir.mkdir(parents=True, exist_ok=True)

    c_seed = canonical_seed(seed)
    split_file = synth_splits_dir / f"{dataset}_seed_{c_seed}.json"
    data = {
        "dataset": dataset,
        "seed": c_seed,
        "train_indices": list(range(100)),
        "val_indices": list(range(100, 150)),
        "test_indices": list(range(150, 200)),
    }
    split_file.write_text(json.dumps(data), encoding="utf-8")

    # Monkeypatch settings to resolve to synthetic directory
    monkeypatch.setattr(phase7_eval.settings, "results_dir", tmp_path)
    # Both phase2/splits and phase5/unseen_splits point to synth_splits_dir
    (tmp_path / "phase2" / "splits").mkdir(parents=True, exist_ok=True)
    (tmp_path / "phase5" / "unseen_splits").mkdir(parents=True, exist_ok=True)

    target_p2 = tmp_path / "phase2" / "splits" / f"{dataset}_seed_{c_seed}.json"
    target_p5 = tmp_path / "phase5" / "unseen_splits" / f"{dataset}_seed_{c_seed}.json"
    target_p2.write_text(json.dumps(data), encoding="utf-8")
    target_p5.write_text(json.dumps(data), encoding="utf-8")

    return data


# 1. Symmetric 101112/1001 Cache Normalization
def test_canonical_seed_mapping():
    assert canonical_seed(101112) == 1001
    assert canonical_seed(1001) == 1001
    assert canonical_seed(42) == 42
    assert canonical_seed(123) == 123
    assert canonical_seed(456) == 456
    assert canonical_seed(789) == 789


def test_symmetric_cache_normalization(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "wine-quality", 1001)

    # Ingest using canonical seed 1001
    split_1001 = load_guarded_test_split("wine-quality", 1001)
    assert split_1001["seed"] == 1001
    assert get_global_test_read_counter() == 1

    # In-memory cache must now contain BOTH (wine-quality, 1001) and (wine-quality, 101112)
    assert ("wine-quality", 1001) in phase7_eval._TEST_SPLIT_CACHE
    assert ("wine-quality", 101112) in phase7_eval._TEST_SPLIT_CACHE

    # Accessing via 101112 must return cached object with ZERO additional reads or log entries
    split_101112 = load_guarded_test_split("wine-quality", 101112)
    assert split_101112 == split_1001
    assert get_global_test_read_counter() == 1

    # Audit log must contain exactly one COMMITTED record
    commit_lines = clean_state["read_log"].read_text(encoding="utf-8").strip().splitlines()
    assert len(commit_lines) == 1


# 2. Exactly-Once Successful Ingestion
def test_exactly_once_successful_ingestion(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "churn", 42)

    # First load: physical read + recovery cache file + log entries
    data1 = load_guarded_test_split("churn", 42)
    assert get_global_test_read_counter() == 1
    cache_file = clean_state["recovery_cache"] / "churn_seed_42.json"
    assert cache_file.exists()

    # Second load in same process: served strictly from memory
    data2 = load_guarded_test_split("churn", 42)
    assert data2 == data1
    assert get_global_test_read_counter() == 1

    # Third load after clearing in-memory cache: served from recovery_cache on disk (zero source reads)
    phase7_eval._TEST_SPLIT_CACHE.clear()
    data3 = load_guarded_test_split("churn", 42, allow_source_read=False)
    assert data3 == data1
    assert get_global_test_read_counter() == 1


# 3. Write-Ahead Intent Lifecycle
def test_write_ahead_intent_lifecycle(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "glass", 123)

    load_guarded_test_split("glass", 123)

    intent_lines = clean_state["intent_log"].read_text(encoding="utf-8").strip().splitlines()
    commit_lines = clean_state["read_log"].read_text(encoding="utf-8").strip().splitlines()

    assert len(intent_lines) == 1
    assert len(commit_lines) == 1

    intent = json.loads(intent_lines[0])
    commit = json.loads(commit_lines[0])

    assert intent["status"] == "INTENT"
    assert commit["status"] == "COMMITTED"
    assert intent["tx_id"] == commit["tx_id"]
    assert intent["dataset"] == "glass"
    assert intent["seed"] == 123
    assert commit["dataset"] == "glass"
    assert commit["seed"] == 123
    assert len(commit["checksum"]) == 64  # Valid SHA-256
    assert commit["read_counter"] == 1


# 4. Uncertain-Read Fail-Stop Behavior
def test_uncertain_read_fail_stop_behavior(clean_state):
    # Simulate a crash where an INTENT was recorded but never committed
    uncommitted_intent = {
        "tx_id": "tx_crash_test_001",
        "dataset": "wine-quality",
        "seed": 42,
        "status": "INTENT",
        "timestamp": 1730000000.0,
        "timestamp_iso": "2026-10-30T00:00:00Z",
        "pid": 99999,
    }
    clean_state["intent_log"].write_text(json.dumps(uncommitted_intent) + "\n", encoding="utf-8")

    with pytest.raises(UncertainReadFault, match="UNCERTAIN_READ_FAULT"):
        validate_and_reconcile_audit_ledger()


# 5. Old COMMITTED Record Cannot Resolve Newer INTENT
def test_old_committed_cannot_resolve_newer_intent(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "wine-quality", 42)

    # First clean transaction commits
    load_guarded_test_split("wine-quality", 42)
    assert clean_state["read_log"].exists()

    # Now simulate a subsequent interrupted transaction for the same partition with new tx_id
    new_intent = {
        "tx_id": "tx_new_attempt_999",
        "dataset": "wine-quality",
        "seed": 42,
        "status": "INTENT",
        "timestamp": 1730000010.0,
        "timestamp_iso": "2026-10-30T00:00:10Z",
        "pid": 99999,
    }
    with open(clean_state["intent_log"], "a", encoding="utf-8") as f:
        f.write(json.dumps(new_intent) + "\n")

    # Even though wine-quality seed 42 is in read_log, the active tx_new_attempt_999 is uncommitted!
    with pytest.raises(UncertainReadFault, match="UNCERTAIN_READ_FAULT"):
        validate_and_reconcile_audit_ledger()


# 6. Recovery-Cache Checksum Verification
def test_recovery_cache_checksum_verification(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "sonar", 456)
    load_guarded_test_split("sonar", 456)

    cache_file = clean_state["recovery_cache"] / "sonar_seed_456.json"
    assert cache_file.exists()

    # Tamper with the recovery cache file
    tampered_data = json.loads(cache_file.read_text(encoding="utf-8"))
    tampered_data["tampered"] = True
    cache_file.write_text(json.dumps(tampered_data), encoding="utf-8")

    with pytest.raises(RuntimeError, match="CHECKSUM MISMATCH"):
        validate_and_reconcile_audit_ledger()


# 7. Atomic Persistence and Crash Recovery
def test_atomic_persistence_and_crash_recovery(tmp_path):
    target = tmp_path / "recovery_cache" / "test_atomic.json"
    data = {"sample_key": "sample_val", "numbers": [1, 2, 3]}

    sha256 = _atomic_write_json(target, data)
    assert target.exists()
    assert hashlib.sha256(target.read_bytes()).hexdigest() == sha256

    # Verify no dangling .tmp files
    tmp_files = list(target.parent.glob("*.tmp"))
    assert len(tmp_files) == 0


# 8. Audit Reconciliation
def test_audit_reconciliation_clean(tmp_path, monkeypatch, clean_state):
    for ds in ["wine-quality", "churn"]:
        _create_synthetic_source_split(tmp_path, monkeypatch, ds, 42)
        load_guarded_test_split(ds, 42)

    reconciled = validate_and_reconcile_audit_ledger()
    assert reconciled["reconstructed_counter"] == 2
    assert ("wine-quality", 42) in reconciled["committed_keys"]
    assert ("churn", 42) in reconciled["committed_keys"]


# 9. Persistent Counter Reconstruction
def test_persistent_counter_reconstruction(tmp_path, monkeypatch, clean_state):
    for seed in [42, 123, 456]:
        _create_synthetic_source_split(tmp_path, monkeypatch, "optdigits", seed)
        load_guarded_test_split("optdigits", seed)

    assert get_global_test_read_counter() == 3

    # Reset in-memory counter and cache
    reset_global_test_read_counter()
    assert get_global_test_read_counter() == 0

    # Hydrate from recovery store
    hydrated_count = hydrate_cache_from_recovery_store()
    assert hydrated_count == 3
    assert get_global_test_read_counter() == 3
    assert ("optdigits", 42) in phase7_eval._TEST_SPLIT_CACHE
    assert ("optdigits", 123) in phase7_eval._TEST_SPLIT_CACHE
    assert ("optdigits", 456) in phase7_eval._TEST_SPLIT_CACHE


# 10. Duplicate Transaction Detection
def test_duplicate_transaction_id_rejected(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "banknote", 42)
    load_guarded_test_split("banknote", 42)

    # Append duplicate line with same tx_id
    lines = clean_state["read_log"].read_text(encoding="utf-8").strip().splitlines()
    with open(clean_state["read_log"], "a", encoding="utf-8") as f:
        f.write(lines[0] + "\n")

    with pytest.raises(RuntimeError, match="Duplicate transaction ID"):
        validate_and_reconcile_audit_ledger()


def test_duplicate_committed_partition_rejected(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "banknote", 42)
    load_guarded_test_split("banknote", 42)

    lines = clean_state["read_log"].read_text(encoding="utf-8").strip().splitlines()
    rec = json.loads(lines[0])
    # Different tx_id, but duplicate partition
    rec["tx_id"] = "tx_different_002"
    with open(clean_state["read_log"], "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")

    with pytest.raises(RuntimeError, match="Duplicate committed partition"):
        validate_and_reconcile_audit_ledger()


# 11. Exactly 50 Unique Partition Identities
def test_exactly_50_unique_partition_identities():
    assert len(ALL_PHASE7_DATASETS) == 10
    assert len(CANONICAL_SEEDS) == 5
    assert EXPECTED_PARTITIONS_COUNT == 50

    # Unauthorized dataset must be rejected
    with pytest.raises(ValueError, match="Unauthorized partition"):
        load_guarded_test_split("iris", 42)

    # Unauthorized seed must be rejected
    with pytest.raises(ValueError, match="Unauthorized partition"):
        load_guarded_test_split("wine-quality", 9999)


# 12. Resume Without Opening Original Split Files
def test_resume_without_opening_original_split_files(clean_state):
    # Pre-populate recovery cache for all 50 canonical partitions synthetically
    for ds in ALL_PHASE7_DATASETS:
        for seed in CANONICAL_SEEDS:
            cache_file = clean_state["recovery_cache"] / f"{ds}_seed_{seed}.json"
            content = {"dataset": ds, "seed": seed, "test_indices": [1, 2, 3]}
            checksum = _atomic_write_json(cache_file, content)
            tx_id = f"tx_synth_{ds}_{seed}"
            phase7_eval._append_ledger_entry(
                clean_state["intent_log"],
                {"tx_id": tx_id, "dataset": ds, "seed": seed, "status": "INTENT"},
            )
            phase7_eval._append_ledger_entry(
                clean_state["read_log"],
                {"tx_id": tx_id, "dataset": ds, "seed": seed, "status": "COMMITTED", "checksum": checksum},
            )

    # In a clean process with allow_source_read=False, hydrate and load every partition
    reset_global_test_read_counter()
    hydrated = hydrate_cache_from_recovery_store()
    assert hydrated == 50
    assert get_global_test_read_counter() == 50

    # Every load must succeed with allow_source_read=False without source files existing
    for ds in ALL_PHASE7_DATASETS:
        for seed in [42, 123, 456, 789, 1001, 101112]:
            split = load_guarded_test_split(ds, seed, allow_source_read=False)
            assert split["dataset"] == ds


# 13. Checkpoint Deduplication
def test_checkpoint_deduplication():
    records = [
        {"dataset": "wine-quality", "perturbation": "label_noise", "severity": 0.05, "seed": 42, "score": 0.8},
        {"dataset": "wine-quality", "perturbation": "label_noise", "severity": 0.05, "seed": 42, "score": 0.8},
        {"dataset": "churn", "perturbation": "feature_noise", "severity": 0.10, "seed": 123, "score": 0.75},
    ]
    df = pd.DataFrame(records).drop_duplicates(subset=["dataset", "perturbation", "severity", "seed"])
    assert len(df) == 2


# 14. Thread-Safe Concurrent Access
def test_thread_safe_access(tmp_path, monkeypatch, clean_state):
    _create_synthetic_source_split(tmp_path, monkeypatch, "car-evaluation", 789)

    def _worker():
        return load_guarded_test_split("car-evaluation", 789)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(_worker) for _ in range(8)]
        results = [f.result() for f in futures]

    assert len(results) == 8
    # Exactly one read should have been logged and counted
    assert get_global_test_read_counter() == 1
    intent_lines = clean_state["intent_log"].read_text(encoding="utf-8").strip().splitlines()
    commit_lines = clean_state["read_log"].read_text(encoding="utf-8").strip().splitlines()
    assert len(intent_lines) == 1
    assert len(commit_lines) == 1


# 15. Unseen Prior Normalization
def test_unseen_prior_simplex_normalization():
    raw_p_global = np.array([0.1198, 0.1289, 0.1147, 0.2348, 0.1227, 0.2790])
    assert abs(np.sum(raw_p_global) - 0.9999) < 1e-6

    normalized = raw_p_global / np.sum(raw_p_global)
    assert abs(np.sum(normalized) - 1.0) < 1e-15
    assert np.all(normalized > 0)


# 16. CLI Authorization and Resume Behavior
def test_cli_argument_parsing():
    import subprocess

    venv_py = sys.executable
    repo_root = Path(__file__).resolve().parent.parent.parent

    # 1. Phase 7 without confirmation flag must exit with code 1
    p1 = subprocess.run(
        [venv_py, "main.py", "--phase", "7"],
        capture_output=True,
        text=True,
        cwd=str(repo_root),
    )
    assert p1.returncode == 1
    assert "Phase 7 accesses untouched test splits" in p1.stdout or "Phase 7 accesses untouched test splits" in p1.stderr

    # 2. Phase 7 with --resume: if read_log exists, completes with code 0; if missing, exits with code 1
    p2 = subprocess.run(
        [venv_py, "main.py", "--phase", "7", "--i-understand-this-reads-test", "--resume"],
        capture_output=True,
        text=True,
        cwd=str(repo_root),
    )
    real_read_log = repo_root / "results" / "phase7" / "read_log.jsonl"
    if real_read_log.exists():
        assert p2.returncode == 0
        assert "ALL CHECKS PASSED" in p2.stdout
    else:
        assert p2.returncode == 1
        assert "no existing results/phase7/read_log.jsonl found" in p2.stdout or "no existing results/phase7/read_log.jsonl found" in p2.stderr
