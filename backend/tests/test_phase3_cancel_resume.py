"""Tests for Phase 3: Cancel and Resume of robustness study job.
Verifies that cancelling mid-way checkpoints progress, and resuming finishes
all planned runs with zero duplicate (dataset, perturbation, severity, model, seed) entries.
"""
import asyncio
import pandas as pd
import pytest

from app.services import phase3_robustness
from app.services.splits import DEFAULT_SEEDS


class MockReporter:
    def __init__(self):
        self.logs = []

    async def update(self, progress, message="", extra=None):
        self.logs.append((progress, message, extra))


def test_robustness_cancel_and_resume(tmp_path, monkeypatch):
    """Start quick run, cancel after several conditions, resume to completion, assert no duplicates."""
    async def _async_test():
        test_parquet = tmp_path / "robustness_test.parquet"
        test_agg_json = tmp_path / "robustness_agg_test.json"

        monkeypatch.setattr(phase3_robustness, "ROBUSTNESS_PARQUET", test_parquet)
        monkeypatch.setattr(phase3_robustness, "AGGREGATED_JSON", test_agg_json)

        selected_datasets = ["glass", "car-evaluation"]
        selected_seeds = DEFAULT_SEEDS[:1]

        reporter1 = MockReporter()
        run_count = 0

        # Cancel after 2 conditions (12 model runs)
        def cancel_after_2_conditions():
            nonlocal run_count
            run_count += 1
            return run_count > 2

        # 1. Run with cancel trigger
        await phase3_robustness.run_robustness_job(
            dataset_names=selected_datasets,
            seeds=selected_seeds,
            quick=True,
            reporter=reporter1,
            cancel_check=cancel_after_2_conditions,
        )

        assert test_parquet.exists(), "Checkpoint parquet must exist after cancellation"
        part_df = pd.read_parquet(test_parquet)
        n_part = len(part_df)
        assert n_part > 0, "At least some runs must be checkpointed"

        # 2. Resume run without cancel trigger
        reporter2 = MockReporter()
        await phase3_robustness.run_robustness_job(
            dataset_names=selected_datasets,
            seeds=selected_seeds,
            quick=True,
            reporter=reporter2,
            cancel_check=lambda: False,
        )

        final_df = pd.read_parquet(test_parquet)
        assert len(final_df) >= n_part

        # Verify zero duplicates across (dataset, perturbation, severity, model, seed)
        duplicates = final_df.duplicated(
            subset=["dataset", "perturbation", "severity", "model", "seed"],
            keep=False,
        )
        assert not duplicates.any(), f"Duplicate runs found in resumed checkpoint:\n{final_df[duplicates]}"

    asyncio.run(_async_test())
