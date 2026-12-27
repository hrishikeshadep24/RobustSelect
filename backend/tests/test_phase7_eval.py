import os
import json
from pathlib import Path
import pytest
import numpy as np

from app.services.phase7_eval import (
    verify_phase7_plan_hash,
    verify_held_out_severities_isolated,
    load_guarded_test_split,
    get_global_test_read_counter,
    reset_global_test_read_counter,
    run_phase7_pilot,
    friedman_test,
    bootstrap_ci_over_datasets,
)


@pytest.fixture(autouse=True)
def isolate_test_read_log(tmp_path, monkeypatch):
    """Enforces that all test split reads in test suite write strictly to a temporary read_log.jsonl path."""
    from app.services import phase7_eval
    temp_log = tmp_path / "temp_read_log.jsonl"
    monkeypatch.setattr(phase7_eval, "READ_LOG_FILE", temp_log)
    phase7_eval.reset_global_test_read_counter()


def test_no_test_touches_results_phase7_read_log():
    """Fails if any test touches, pollutes or corrupts results/phase7/read_log.jsonl."""
    from app.services import phase7_eval
    # The fixture isolate_test_read_log must ensure READ_LOG_FILE points to a temporary directory
    assert phase7_eval.READ_LOG_FILE != Path("results/phase7/read_log.jsonl")

    real_log = Path("results/phase7/read_log.jsonl")
    if real_log.exists():
        # Assert the real frozen log contains exactly 50 validated entries and is never appended to by tests
        lines = [l for l in real_log.read_text(encoding="utf-8").strip().splitlines() if l]
        assert len(lines) == 50, f"HYGIENE VIOLATION: Real log has {len(lines)} lines, expected exactly 50."



def test_phase7_plan_hash_verification():
    """Verifies that the frozen evaluation plan hash matches config/phase7_plan.hash."""
    h = verify_phase7_plan_hash()
    assert len(h) == 64
    assert isinstance(h, str)


def test_phase7_plan_hash_mismatch_raises(monkeypatch):
    """Verifies that simulated plan hash mismatch raises RuntimeError and halts."""
    monkeypatch.setenv("TEST_INJECT_PLAN_HASH_MISMATCH", "1")
    with pytest.raises(RuntimeError, match="PHASE 7 PLAN INTEGRITY VIOLATION"):
        verify_phase7_plan_hash()


def test_held_out_severities_isolated():
    """Verifies that severities 0.15 and 0.25 are absent from the Phase 5 Knowledge Base."""
    verify_held_out_severities_isolated()


def test_held_out_severity_leakage_raises(monkeypatch):
    """Verifies that detected held-out severity in Knowledge Base raises RuntimeError."""
    monkeypatch.setenv("TEST_INJECT_HELD_OUT_SEVERITY_IN_KB", "1")
    with pytest.raises(RuntimeError, match="HELD-OUT SEVERITY LEAKAGE"):
        verify_held_out_severities_isolated()


def test_test_read_guard_counter_tracks_and_caches():
    """Verifies that load_guarded_test_split caches partitions and increments counter only once per (dataset, seed)."""
    reset_global_test_read_counter()
    assert get_global_test_read_counter() == 0

    # First read: increments counter to 1
    s1 = load_guarded_test_split("wine-quality", 42)
    assert get_global_test_read_counter() == 1
    assert "test_indices" in s1

    # Second read of same partition: returns from cache, counter remains 1
    s2 = load_guarded_test_split("wine-quality", 42)
    assert get_global_test_read_counter() == 1
    assert s1 == s2

    # Different seed: increments counter to 2
    _ = load_guarded_test_split("wine-quality", 123)
    assert get_global_test_read_counter() == 2


def test_unauthorized_second_test_read_raises(monkeypatch):
    """Verifies that duplicate un-cached test read injection raises RuntimeError."""
    reset_global_test_read_counter()
    monkeypatch.setenv("TEST_INJECT_SECOND_TEST_READ", "1")
    with pytest.raises(RuntimeError, match="UNAUTHORIZED TEST SPLIT ACCESS"):
        load_guarded_test_split("wine-quality", 42)


def test_phase7_pilot_runs_on_validation_only():
    """Verifies that pilot executes using validation data only, leaving test read counter at 0."""
    reset_global_test_read_counter()
    res = run_phase7_pilot()
    assert res["status"] == "passed"
    assert res["test_reads_during_pilot"] == 0
    assert get_global_test_read_counter() == 0


def test_friedman_test_calculation():
    """Verifies omnibus Friedman test calculation."""
    # Matrix of 8 datasets x 5 methods
    mat = np.array([
        [0.80, 0.81, 0.82, 0.79, 0.83],
        [0.70, 0.72, 0.73, 0.69, 0.74],
        [0.85, 0.84, 0.86, 0.83, 0.87],
        [0.60, 0.62, 0.63, 0.59, 0.64],
        [0.90, 0.91, 0.92, 0.89, 0.93],
        [0.75, 0.76, 0.77, 0.74, 0.78],
        [0.65, 0.67, 0.68, 0.64, 0.69],
        [0.95, 0.96, 0.97, 0.94, 0.98],
    ])
    fr = friedman_test(mat)
    assert "statistic" in fr
    assert "p_value" in fr
    assert fr["statistic"] > 0
    assert 0.0 <= fr["p_value"] <= 1.0


def test_bootstrap_ci_over_datasets():
    """Verifies 95% bootstrap CI calculation over datasets."""
    diffs = [0.01, 0.02, 0.015, -0.005, 0.03, 0.025, 0.01, 0.02]
    ci_low, ci_high = bootstrap_ci_over_datasets(diffs, n_boot=1000)
    assert ci_low <= np.mean(diffs) <= ci_high


def test_persistent_read_log(tmp_path, monkeypatch):
    """Verifies that load_guarded_test_split appends to persistent read_log.jsonl."""
    import json
    from app.services import phase7_eval
    test_log = tmp_path / "read_log.jsonl"
    monkeypatch.setattr(phase7_eval, "READ_LOG_FILE", test_log)
    phase7_eval.reset_global_test_read_counter()

    phase7_eval.load_guarded_test_split("wine-quality", 42)
    assert test_log.exists()
    lines = [json.loads(l) for l in test_log.read_text(encoding="utf-8").strip().splitlines()]
    assert len(lines) == 1
    assert lines[0]["dataset"] == "wine-quality"
    assert lines[0]["seed"] == 42
    assert lines[0]["read_counter"] == 1
    assert "pid" in lines[0]


def test_evaluate_condition_validation_only_zero_test_reads():
    """Verifies that evaluate_condition_on_test with use_val_only=True never touches test splits."""
    reset_global_test_read_counter()
    from app.services.dataset_loader import load_dataset, DATASET_REGISTRY
    from app.services.phase7_eval import evaluate_condition_on_test

    ds = next(r for r in DATASET_REGISTRY if r["name"] == "wine-quality")
    raw = load_dataset(ds)
    res = evaluate_condition_on_test(
        dataset_name="wine-quality",
        perturbation_type="label_noise",
        severity=0.05,
        seed=42,
        df_raw=raw["df"],
        target_col=raw["target_col"],
        use_val_only=True,
    )
    assert "eval_probs" in res
    assert get_global_test_read_counter() == 0, "Validation-only mode must not increment test read counter!"


def test_checkpoint_hash_tampering_raises(tmp_path, monkeypatch):
    """Verifies that an unauthorized/tampered 820-row checkpoint raises RuntimeError."""
    import pandas as pd
    from app.services import phase7_eval
    fake_chk = tmp_path / "test_runs.parquet"
    df_fake = pd.DataFrame([{"dataset": f"d_{i}", "perturbation": "p", "severity": 0.05, "seed": 42} for i in range(820)])
    df_fake.to_parquet(fake_chk)
    monkeypatch.setattr(phase7_eval, "TEST_RUNS_PARQUET", fake_chk)

    with pytest.raises(RuntimeError, match="CHECKPOINT INTEGRITY VIOLATION"):
        phase7_eval.run_phase7_evaluation(quick=True)


def test_read_log_records_every_physical_disk_read(tmp_path, monkeypatch):
    """Verifies that read_log.jsonl authenticates every physical disk read without suppression."""
    from app.services import phase7_eval
    test_log = tmp_path / "read_log.jsonl"
    monkeypatch.setattr(phase7_eval, "READ_LOG_FILE", test_log)
    phase7_eval.reset_global_test_read_counter()

    # First load: reads from disk, caches in memory, logs entry
    phase7_eval.load_guarded_test_split("wine-quality", 42)
    lines_1 = test_log.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines_1) == 1
    entry1 = json.loads(lines_1[0])
    assert entry1["dataset"] == "wine-quality"
    assert entry1["seed"] == 42
    assert entry1["read_counter"] == 1

    # Second load in same process: served from in-memory cache, ZERO disk reads, ZERO log additions
    phase7_eval.load_guarded_test_split("wine-quality", 42)
    lines_2 = test_log.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines_2) == 1, "In-memory cache must prevent duplicate disk reads and log writes"
    assert phase7_eval.get_global_test_read_counter() == 1


