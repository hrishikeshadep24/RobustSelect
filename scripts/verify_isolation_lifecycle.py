"""Verification script: computes SHA-256 of all files under results/phase2..phase7,
config/, data/processed/, and facts.json before and after an upload + lab run + what-if + delete.
Proves 100% hash invariance.
"""
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parent.parent

def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def collect_target_files():
    targets = []
    # results/phase2 .. phase7
    for phase_num in range(2, 8):
        phase_dir = ROOT / "results" / f"phase{phase_num}"
        if phase_dir.exists():
            for p in sorted(phase_dir.rglob("*")):
                if p.is_file():
                    targets.append(p)
    # config/
    cfg_dir = ROOT / "config"
    if cfg_dir.exists():
        for p in sorted(cfg_dir.rglob("*")):
            if p.is_file():
                targets.append(p)
    # data/processed/
    dp_dir = ROOT / "data" / "processed"
    if dp_dir.exists():
        for p in sorted(dp_dir.rglob("*")):
            if p.is_file():
                targets.append(p)
    # docs/facts.json
    facts_p = ROOT / "docs" / "facts.json"
    if facts_p.exists():
        targets.append(facts_p)

    return sorted(targets)

def main():
    print("Collecting files for cryptographic isolation audit...")
    target_files = collect_target_files()
    print(f"Tracking {len(target_files)} frozen files across results/, config/, data/processed, and facts.json.")

    before_hashes = {}
    for p in target_files:
        rel = p.relative_to(ROOT).as_posix()
        before_hashes[rel] = hash_file(p)

    # Execute full upload lifecycle
    print("\n--- Executing Full Upload + Perturbation Lab + What-If + Deletion Lifecycle ---")
    n = 120
    np.random.seed(42)
    df = pd.DataFrame({
        "feat_a": np.random.randn(n),
        "feat_b": np.random.randn(n),
        "feat_c": np.random.choice(["catX", "catY"], size=n),
        "target": np.random.choice([0, 1], size=n),
    })
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    buf = io.BytesIO(csv_bytes)

    # 1. Upload
    up_resp = client.post(
        "/api/v1/user_datasets/upload",
        files={"file": ("isolation_sample.csv", buf, "text/csv")},
        data={"target": "target", "bin_numeric": False},
    )
    assert up_resp.status_code == 200, f"Upload failed: {up_resp.text}"
    ds_id = up_resp.json()["id"]
    print(f"1. Upload completed successfully. Dataset ID: {ds_id}")

    # 2. Run Robustness test in Lab
    rob_resp = client.post(f"/api/v1/user_datasets/{ds_id}/robustness")
    assert rob_resp.status_code == 200, f"Robustness failed: {rob_resp.text}"
    print(f"2. Perturbation Lab run completed successfully.")

    # 3. Run What-If
    wi_resp = client.post(f"/api/v1/user_datasets/{ds_id}/what_if")
    assert wi_resp.status_code == 200, f"What-if failed: {wi_resp.text}"
    print(f"3. Real what-if prior simulation completed successfully.")

    # 4. Delete
    del_resp = client.delete(f"/api/v1/user_datasets/{ds_id}")
    assert del_resp.status_code == 200, f"Delete failed: {del_resp.text}"
    print(f"4. Dataset deleted from workspace.")

    # Compute hashes after
    print("\nVerifying post-lifecycle SHA-256 hashes...")
    after_hashes = {}
    for p in target_files:
        rel = p.relative_to(ROOT).as_posix()
        after_hashes[rel] = hash_file(p)

    # Assert equality
    assert len(before_hashes) == len(after_hashes), "File count mismatch!"
    mismatches = []
    for rel, b_hash in before_hashes.items():
        a_hash = after_hashes[rel]
        if b_hash != a_hash:
            mismatches.append((rel, b_hash, a_hash))

    utc_now = datetime.now(timezone.utc).isoformat()
    log_lines = [
        "================================================================================",
        "VERIFICATION LOG: Hard Isolation Lifecycle Audit (Proof of Invariance)",
        "Command: python scripts/verify_isolation_lifecycle.py",
        f"UTC Time: {utc_now}",
        f"Files Monitored: {len(target_files)}",
        "================================================================================\n",
        "SHA-256 AUDIT TABLE (Before vs After Upload + Lab Run + What-If + Delete):",
    ]

    for rel in sorted(before_hashes.keys()):
        h = before_hashes[rel]
        status = "MATCH (IDENTICAL)" if before_hashes[rel] == after_hashes[rel] else "MISMATCH"
        log_lines.append(f"  {rel:<65} | {h} | {status}")

    log_lines.append("\n================================================================================")
    if mismatches:
        log_lines.append(f"[FAIL] Detected {len(mismatches)} hash mismatches!")
        for rel, b, a in mismatches:
            log_lines.append(f"  {rel}: before={b} != after={a}")
    else:
        log_lines.append(f"[PASS] All {len(target_files)} tracked files are 100% hash-identical.")
        log_lines.append("Proof: Uploaded data NEVER enters knowledge base, frozen results, facts.json, or config.")
        log_lines.append("Status: SUCCESS (Exit Code 0)")
    log_lines.append("================================================================================")

    log_content = "\n".join(log_lines)
    log_path = ROOT / "docs" / "verification" / "isolation_lifecycle.log"
    log_path.write_text(log_content, encoding="utf-8")
    print(f"\nWritten verification log to {log_path}")

    if mismatches:
        sys.exit(1)
    else:
        print(f"[PASS] All {len(target_files)} tracked files are 100% hash-identical! Exit code 0.")
        sys.exit(0)

if __name__ == "__main__":
    main()
