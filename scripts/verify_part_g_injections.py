import os
import sys
import subprocess
from pathlib import Path

def run_check(env_overrides, label):
    print("=" * 80)
    print(f"RUNNING INJECTION TEST: {label}")
    print(f"ENV OVERRIDES: {env_overrides}")
    print("-" * 80)
    
    env = os.environ.copy()
    # Clean any existing injection vars
    for k in list(env.keys()):
        if k.startswith("TEST_INJECT_"):
            del env[k]
    for k, v in env_overrides.items():
        env[k] = v

    proc = subprocess.run([sys.executable, "main.py", "--check"], env=env, capture_output=True, text=True)
    
    print(f"EXIT CODE: {proc.returncode}")
    # Print lines that indicate pass/fail or errors
    for line in proc.stdout.splitlines():
        if "[FAIL]" in line or "FAILED:" in line or "OVERALL STATUS:" in line or "Validation checks" in line:
            print(f"  STDOUT: {line}")
    for line in proc.stderr.splitlines():
        if line.strip():
            print(f"  STDERR: {line}")
    print("=" * 80)
    print()
    return proc.returncode

def main():
    results = []

    # 1. Unseen dataset injection
    ret1 = run_check({"TEST_INJECT_UNSEEN_DATASET": "adult"}, "TEST_INJECT_UNSEEN_DATASET=adult (Must exit 1)")
    results.append(("TEST_INJECT_UNSEEN_DATASET=adult", ret1, 1, ret1 == 1))

    # 2. Outer dataset leakage injection
    ret2 = run_check({"TEST_INJECT_OUTER_DATASET_LEAKAGE": "1"}, "TEST_INJECT_OUTER_DATASET_LEAKAGE=1 (Must exit 1)")
    results.append(("TEST_INJECT_OUTER_DATASET_LEAKAGE=1", ret2, 1, ret2 == 1))

    # 3. Test read injection
    ret3 = run_check({"TEST_INJECT_TEST_READ": "1"}, "TEST_INJECT_TEST_READ=1 (Must exit 1)")
    results.append(("TEST_INJECT_TEST_READ=1", ret3, 1, ret3 == 1))

    # 4. Clean run
    ret4 = run_check({}, "Clean run with no injections (Must exit 0)")
    results.append(("Clean run", ret4, 0, ret4 == 0))

    print("\nINJECTION AUDIT SUMMARY:")
    all_ok = True
    for name, actual, expected, passed in results:
        status = "PASSED" if passed else "FAILED"
        if not passed:
            all_ok = False
        print(f"[{status}] {name}: exit code = {actual} (expected {expected})")

    if not all_ok:
        print("\n[ERROR] Some injection checks did not produce expected exit codes.")
        sys.exit(1)
    else:
        print("\n[CONFIRMED] All 3 injection checks exited with 1, and clean run exited with 0.")
        sys.exit(0)

if __name__ == "__main__":
    main()
