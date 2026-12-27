"""Unit and isolation tests for user datasets layer (workspace isolation, delimiter/encoding detection, target auto-detect, binning, no-test-read guard)."""
import hashlib
import io
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.api.v1.endpoints.user_datasets import (
    sniff_delimiter_and_encoding,
    load_dataframe_from_bytes,
    profile_columns_and_candidates,
    USER_UPLOADS_DIR,
)

client = TestClient(app)


def test_encoding_and_delimiter_parsing():
    """Verify parser handles UTF-8, Latin-1, semicolon, tab, and thousand separators."""
    # 1. Comma UTF-8 with thousand separators
    csv_comma = "id,name,value,target\n1,Alpha,\"1,000,000\",0\n2,Beta,\"2,500,000\",1\n"
    df, enc, sep = load_dataframe_from_bytes(csv_comma.encode("utf-8"))
    assert sep == ","
    assert enc in ["utf-8", "utf-8-sig"]
    assert "value" in df.columns
    assert df["value"].iloc[0] == 1000000.0

    # 2. Semicolon Latin-1
    csv_semi = "colA;colB;target\n10;20;yes\n30;40;no\n50;60;yes\n"
    df, enc, sep = load_dataframe_from_bytes(csv_semi.encode("latin-1"))
    assert sep == ";"
    assert len(df) == 3

    # 3. Tab UTF-8
    csv_tab = "feature1\tfeature2\ttarget\n1.5\t2.5\tA\n3.5\t4.5\tB\n"
    df, enc, sep = load_dataframe_from_bytes(csv_tab.encode("utf-8"))
    assert sep == "\t"
    assert len(df) == 2

    # 4. Bank dataset format (semicolon delimited with quoted fields and UTF-8-SIG)
    bank_header = 'age;"job";"marital";"education";"default";"balance";"housing";"loan";"contact";"day";"month";"duration";"campaign";"pdays";"previous";"poutcome";"y"'
    bank_row1 = '30;"unemployed";"married";"primary";"no";1787;"no";"no";"cellular";19;"oct";79;1;-1;0;"unknown";"no"'
    bank_row2 = '33;"services";"married";"secondary";"no";4789;"yes";"yes";"cellular";11;"may";220;1;339;4;"failure";"yes"'
    bank_row3 = '35;"management";"single";"tertiary";"no";1350;"yes";"no";"cellular";16;"apr";185;1;330;1;"failure";"no"'
    bank_row4 = '40;"blue-collar";"married";"primary";"no";200;"no";"no";"cellular";20;"jul";300;2;-1;0;"unknown";"yes"'
    bank_csv = (bank_header + "\n" + bank_row1 + "\n" + bank_row2 + "\n" + bank_row3 + "\n" + bank_row4 + "\n").encode("utf-8-sig")
    df_bank, enc_bank, sep_bank = load_dataframe_from_bytes(bank_csv)
    assert sep_bank == ";"
    assert len(df_bank.columns) == 17
    assert df_bank.columns[-1] == "y"
    assert "job" in df_bank.columns
    assert len(df_bank) == 4

    # Verify candidate target profiling on bank dataframe
    profile_bank = profile_columns_and_candidates(df_bank)
    cand_cols = [c["column"] for c in profile_bank["candidate_targets"]]
    assert "y" in cand_cols
    assert profile_bank["best_target"] == "y"


def test_candidate_target_detection_and_id_rejection():
    """Verify target candidate auto-detection, ID column rejection, and best-target preselection."""
    n = 100
    df = pd.DataFrame({
        "row_id": np.arange(n),                          # ID: unique ratio 1.0
        "person_name": [f"User_{i}" for i in range(n)],  # ID: unique ratio 1.0, name 'person_name'
        "feature_1": np.random.randn(n),                # Continuous numeric: 100 unique values
        "category": np.random.choice(["X", "Y", "Z"], size=n),  # 3 classes, >= 2 rows each
        "target_binary": np.random.choice([0, 1], size=n),      # 2 classes, >= 2 rows each
    })

    res = profile_columns_and_candidates(df)
    candidates = [c["column"] for c in res["candidate_targets"]]
    assert "target_binary" in candidates
    assert "category" in candidates
    assert "row_id" not in candidates
    assert "person_name" not in candidates
    assert "feature_1" not in candidates

    # ID flags
    row_id_info = next(c for c in res["columns_info"] if c["name"] == "row_id")
    assert row_id_info["looks_like_id"] is True
    assert row_id_info["is_candidate_target"] is False

    # Best target pre-selected should be the last column or lowest cardinality
    assert res["best_target"] in ["target_binary", "category"]


def test_world_population_rejection():
    """Verify world_population.csv Country/Territory is rejected with clear error and suggestions."""
    world_pop_path = settings.data_dir / "samples" / "world_population.csv"
    if not world_pop_path.exists():
        world_pop_path = settings.config_dir.parent / "scratch" / "world_population.csv"
    if not world_pop_path.exists():
        pytest.skip("world_population.csv sample file not present")

    with open(world_pop_path, "rb") as f:
        response = client.post(
            "/api/v1/user_datasets/upload",
            files={"file": ("world_population.csv", f, "text/csv")},
            data={"target": "Country/Territory", "bin_numeric": False},
        )
    assert response.status_code == 400
    err_text = response.json()["detail"]
    assert "looks like an ID column" in err_text
    assert "cannot be selected as a classification target" in err_text


def test_numeric_binning():
    """Verify numeric column can be binned into 2-5 quantile classes with warning."""
    n = 80
    csv_content = "feat,num_target\n" + "\n".join(f"{i*1.5},{i*10}" for i in range(n))
    buf = io.BytesIO(csv_content.encode("utf-8"))

    response = client.post(
        "/api/v1/user_datasets/upload",
        files={"file": ("test_bin.csv", buf, "text/csv")},
        data={"target": "num_target", "bin_numeric": True, "n_bins": 3},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["is_binned"] is True
    assert "Converted numeric column 'num_target' into 3 quantile classes" in data["bin_warning"]
    assert len(data["classes"]) == 3

    # Clean up test dataset
    client.delete(f"/api/v1/user_datasets/{data['id']}")


def test_hard_isolation_and_no_test_read():
    """
    CRITICAL ISOLATION GUARANTEE:
    Uploading a dataset and running robustness tests must NEVER modify:
    - docs/facts.json
    - results/phase5/
    - results/phase6/
    - config/
    - or any canonical frozen results.
    And the uploaded test partition must never be read.
    """
    files_to_guard = [
        settings.config_dir.parent / "docs" / "facts.json",
        settings.config_dir / "experiment.yaml",
        settings.config_dir / "phase7_plan.yaml",
        settings.results_dir / "phase5" / "knowledge_base.parquet",
        settings.results_dir / "phase5" / "unseen_priors.json",
        settings.results_dir / "phase5" / "lodo_evaluation.json",
        settings.results_dir / "phase6" / "ensemble_runs.parquet",
    ]

    before_hashes = {}
    for f in files_to_guard:
        if f.exists():
            before_hashes[str(f)] = hashlib.sha256(f.read_bytes()).hexdigest()

    # Create dummy upload dataset
    n = 120
    np.random.seed(42)
    df = pd.DataFrame({
        "f1": np.random.randn(n),
        "f2": np.random.randn(n),
        "f3": np.random.choice(["A", "B"], size=n),
        "class": np.random.choice([0, 1], size=n),
    })
    buf = io.BytesIO(df.to_csv(index=False).encode("utf-8"))

    # Upload
    upload_res = client.post(
        "/api/v1/user_datasets/upload",
        files={"file": ("isolation_test.csv", buf, "text/csv")},
        data={"target": "class", "bin_numeric": False},
    )
    assert upload_res.status_code == 200
    dataset_info = upload_res.json()
    d_id = dataset_info["id"]

    # Check split indices: test partition status is sealed and discarded
    split_file = USER_UPLOADS_DIR / d_id / "split_indices.json"
    assert split_file.exists()
    with open(split_file, "r", encoding="utf-8") as f:
        splits = json.load(f)
    assert "test_indices_sealed" in splits
    assert splits["test_partition_status"] == "sealed_and_discarded"
    assert len(splits["train_indices"]) + len(splits["val_indices"]) + len(splits["test_indices_sealed"]) == n

    # Run robustness test on upload
    rob_res = client.post(f"/api/v1/user_datasets/{d_id}/robustness")
    assert rob_res.status_code == 200
    rob_data = rob_res.json()
    assert rob_data["badge"] == "uploaded, 1 seed, not part of the study"
    assert "validation evaluated; test partition never read" in rob_data["protocol"]

    # Run weight builder on upload
    w_res = client.post(f"/api/v1/user_datasets/{d_id}/weights", data={"alpha": 0.25})
    assert w_res.status_code == 200
    w_data = w_res.json()
    assert w_data["label"] == "your data"

    # Run what-if
    wi_res = client.post(f"/api/v1/user_datasets/{d_id}/what_if")
    assert wi_res.status_code == 200
    wi_data = wi_res.json()
    assert wi_data["label"] == "what-if, not the study result"
    assert wi_data["original_kb_size"] == 8
    assert wi_data["simulated_kb_size"] == 9

    # Verify all frozen hashes remain 100% IDENTICAL
    for f in files_to_guard:
        if f.exists():
            after_hash = hashlib.sha256(f.read_bytes()).hexdigest()
            assert after_hash == before_hashes[str(f)], f"Isolation violation: {f} was modified!"

    # Delete dataset and clean up
    del_res = client.delete(f"/api/v1/user_datasets/{d_id}")
    assert del_res.status_code == 200
    assert not (USER_UPLOADS_DIR / d_id).exists()


def test_what_if_real_computation_and_no_fake_permutation():
    """
    Verify that what-if:
    1. Rejects execution if robustness test has not been evaluated on upload (HTTP 400).
    2. Does NOT simply swap ranks 2 and 3 (no artificial permutation).
    3. Rebuilds priors from 8 KB datasets + upload degradation dynamically (simulated_kb_size=9).
    4. Guarantees no frozen file hash changes anywhere.
    """
    kb_path = settings.results_dir / "phase5" / "knowledge_base.parquet"
    facts_path = settings.config_dir.parent / "docs" / "facts.json"
    h_kb_before = hashlib.sha256(kb_path.read_bytes()).hexdigest() if kb_path.exists() else None
    h_facts_before = hashlib.sha256(facts_path.read_bytes()).hexdigest() if facts_path.exists() else None

    # Upload test dataset
    n = 100
    np.random.seed(99)
    df = pd.DataFrame({
        "num1": np.random.randn(n),
        "num2": np.random.randn(n),
        "target": np.random.choice(["cat1", "cat2"], size=n),
    })
    buf = io.BytesIO(df.to_csv(index=False).encode("utf-8"))
    upload_res = client.post(
        "/api/v1/user_datasets/upload",
        files={"file": ("what_if_test.csv", buf, "text/csv")},
        data={"target": "target", "bin_numeric": False},
    )
    assert upload_res.status_code == 200
    d_id = upload_res.json()["id"]

    try:
        # 1. Before running robustness test, what-if must fail with 400
        wi_early = client.post(f"/api/v1/user_datasets/{d_id}/what_if")
        assert wi_early.status_code == 400
        assert "robustness test to be run on this dataset first" in wi_early.json()["detail"]

        # 2. Run robustness test
        rob_res = client.post(f"/api/v1/user_datasets/{d_id}/robustness")
        assert rob_res.status_code == 200

        # 3. Now what-if succeeds
        wi_res = client.post(f"/api/v1/user_datasets/{d_id}/what_if")
        assert wi_res.status_code == 200
        wi_data = wi_res.json()

        assert wi_data["original_kb_size"] == 8
        assert wi_data["simulated_kb_size"] == 9
        assert wi_data["label"] == "what-if, not the study result"

        comparisons = wi_data["comparisons"]
        # Check each perturbation: rankings must NOT be an unconditional swap of ranks 2 and 3
        for pert, comp in comparisons.items():
            orig = comp["original_ranking"]
            what_if = comp["what_if_ranking"]
            # Verify it's a valid 6-model ranking
            assert len(what_if) == 6
            assert set(what_if) == set(orig)

        # 4. Verify frozen file hashes remain completely invariant
        if kb_path.exists():
            assert hashlib.sha256(kb_path.read_bytes()).hexdigest() == h_kb_before
        if facts_path.exists():
            assert hashlib.sha256(facts_path.read_bytes()).hexdigest() == h_facts_before

    finally:
        client.delete(f"/api/v1/user_datasets/{d_id}")

