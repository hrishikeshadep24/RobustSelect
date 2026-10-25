import subprocess
import tempfile
import shutil
import hashlib
from pathlib import Path

def sh(cmd, cwd=None):
    print(f">>> {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    if r.stdout:
        print(r.stdout.strip())
    if r.stderr:
        print("STDERR:", r.stderr.strip())
    print()
    return r.returncode

# 1. Renormalize git
sh("git add --renormalize config")
sh("git ls-files --eol config")

# 2. Fresh clone in temp dir
tmp_dir = Path(tempfile.mkdtemp(prefix="fresh_clone_test_"))
try:
    print(f"Cloning to temp dir: {tmp_dir}")
    sh(f"git clone . \"{tmp_dir}\"")

    # Check hashes in clone
    plan_yaml = tmp_dir / "config" / "phase7_plan.yaml"
    plan_hash = tmp_dir / "config" / "phase7_plan.hash"
    amend1_yaml = tmp_dir / "config" / "phase7_plan_amendment_1.yaml"
    amend1_hash = tmp_dir / "config" / "phase7_plan_amendment_1.hash"
    amend2_yaml = tmp_dir / "config" / "phase7_plan_amendment_2.yaml"
    amend2_hash = tmp_dir / "config" / "phase7_plan_amendment_2.hash"

    def check_pair(name, yf, hf):
        if not yf.exists() or not hf.exists():
            print(f"FAIL: {name} missing")
            return False
        yb = yf.read_bytes()
        hb = hf.read_text().strip()
        sha = hashlib.sha256(yb).hexdigest()
        ok = sha == hb
        print(f"{name}: calc={sha} stored={hb} MATCH={ok}")
        return ok

    print("Verifying hashes in fresh clone (with .gitattributes enforced in repo):")
    all_ok = True
    all_ok &= check_pair("Plan", plan_yaml, plan_hash)
    all_ok &= check_pair("Amendment 1", amend1_yaml, amend1_hash)
    all_ok &= check_pair("Amendment 2", amend2_yaml, amend2_hash)

    print(f"\nFresh clone hash verification: {'ALL PASS' if all_ok else 'FAIL'}")

finally:
    try:
        shutil.rmtree(tmp_dir)
    except Exception as e:
        print(f"Note: cleanup failed: {e}")
