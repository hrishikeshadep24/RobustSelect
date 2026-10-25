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

sh("git log --oneline --all --decorate -n 30")
sh("git show --stat 2491ce2")
sh("git show --stat 374eef5")
sh("git diff --name-status 391e01e HEAD -- config backend/app/services backend/app/knowledge backend/app/perturb")

plan_path = Path("config/phase7_plan.yaml")
hash_path = Path("config/phase7_plan.hash")
plan_bytes = plan_path.read_bytes()
calc_sha = hashlib.sha256(plan_bytes).hexdigest()
stored_hash = hash_path.read_text().strip()
expected_sha = "2fa074f41d84c5d76455183163a3341e5cad79e8bfbc47de1666255f63554700"

print(">>> HASH VERIFICATION")
print(f"calc sha256:      {calc_sha}")
print(f"stored in .hash:  {stored_hash}")
print(f"expected sha256:  {expected_sha}")
print(f"plan == .hash:    {calc_sha == stored_hash}")
print(f"calc == expected: {calc_sha == expected_sha}")
