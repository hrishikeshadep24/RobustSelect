"""Test for Item 6: Cancel and Resume of Phase 2 benchmark job.
Verifies that cancelling mid-way checkpoints progress, and resuming finishes
all planned runs with zero duplicate (dataset, model, seed) entries.
"""
import pytest
import pandas as pd
from pathlib import Path
from app.services import phase2_benchmark
from app.services.experiment_config import ALGORITHMS
from app.services.splits import DEFAULT_SEEDS

class MockReporter:
    def __init__(self):
        self.logs = []
    async def update(self, progress, message="", extra=None):
        self.logs.append((progress, message, extra))


def test_benchmark_cancel_and_resume(tmp_path, monkeypatch):
    """Start quick-mode (24 runs), cancel after ~10 runs, resume to completion, assert no duplicates."""
    import asyncio

    async def _async_test():
        test_parquet = tmp_path / "baseline_test.parquet"
        test_agg_json = tmp_path / "baseline_agg_test.json"
        
        # Monkeypatch storage paths to isolated temporary test paths
        monkeypatch.setattr(phase2_benchmark, "BASELINE_PARQUET", test_parquet)
        monkeypatch.setattr(phase2_benchmark, "AGGREGATED_JSON", test_agg_json)
        
        selected_datasets = ["wine-quality", "mushroom"]
        selected_models = [a.name for a in ALGORITHMS]
        selected_seeds = DEFAULT_SEEDS[:2]
        planned_runs = len(selected_datasets) * len(selected_models) * len(selected_seeds)  # 2 x 6 x 2 = 24
        
        reporter1 = MockReporter()
        run_count = 0
        def cancel_after_10():
            nonlocal run_count
            run_count += 1
            return run_count > 10

        # 1. Run with cancel trigger
        await phase2_benchmark.run_benchmark_job(
            dataset_names=selected_datasets,
            model_names=selected_models,
            seeds=selected_seeds,
            reporter=reporter1,
            cancel_check=cancel_after_10,
        )
        
        # Verify partial checkpoint
        assert test_parquet.exists(), "Parquet checkpoint must be saved on cancel"
        part1_df = pd.read_parquet(test_parquet)
        n_part1 = len(part1_df)
        assert 10 <= n_part1 < planned_runs, f"Expected 10 to {planned_runs-1} checkpointed runs, got {n_part1}"
        
        # 2. Resume run without cancel trigger
        reporter2 = MockReporter()
        await phase2_benchmark.run_benchmark_job(
            dataset_names=selected_datasets,
            model_names=selected_models,
            seeds=selected_seeds,
            reporter=reporter2,
            cancel_check=lambda: False,
        )
        
        # Verify full completion and zero duplicates
        final_df = pd.read_parquet(test_parquet)
        assert len(final_df) == planned_runs, f"Expected {planned_runs} completed runs, got {len(final_df)}"
        
        # Assert no duplicate (dataset, model, seed) rows
        duplicates = final_df.duplicated(subset=["dataset", "model", "seed"], keep=False)
        assert not duplicates.any(), f"Found duplicate runs in checkpoint:\n{final_df[duplicates]}"

    asyncio.run(_async_test())
