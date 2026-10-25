import subprocess
import hashlib
from pathlib import Path

def sh(cmd):
    print(f">>> {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout.strip())
    if r.stderr:
        print("STDERR:", r.stderr.strip())
    print()
    return r.stdout

print("=== CHECK TRACKED FILES FOR QUARANTINE / TEST RUNS / PARQUET ===")
out = sh("git ls-files")
tracked = out.splitlines()

forbidden_patterns = ["quarantine", "test_runs", "read_log"]
violations = []
for f in tracked:
    for p in forbidden_patterns:
        if p in f.lower():
            violations.append(f)

print(f"Tracked Phase 7 test violations in git: {len(violations)}")
for v in violations:
    print(f"  VIOLATION: {v}")

parquet_files = [f for f in tracked if f.endswith(".parquet")]
print(f"Tracked .parquet files in git: {len(parquet_files)}")
for p in parquet_files:
    print(f"  Tracked parquet: {p}")

print("\n=== QUARANTINED FILES INTEGRITY (ON DISK ONLY, NOT IN GIT) ===")
quarantine_dirs = list(Path(".").glob("quarantine*"))
for qd in quarantine_dirs:
    print(f"Directory: {qd}")
    for item in qd.rglob("*"):
        if item.is_file():
            sha = hashlib.sha256(item.read_bytes()).hexdigest()
            print(f"  {item.name}: size={item.stat().st_size:,} bytes, sha256={sha}")
