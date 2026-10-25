import os
import sys
import shutil
import tempfile
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

def run_cmd(cmd, cwd=None, env=None):
    print("=" * 80)
    print(f"COMMAND: {cmd}")
    print(f"CWD:     {cwd or ROOT_DIR}")
    print("-" * 80)
    
    proc = subprocess.run(cmd, shell=True, cwd=cwd or ROOT_DIR, env=env or os.environ, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print("STDERR:")
        print(proc.stderr.strip())
    print(f"EXIT CODE: {proc.returncode}")
    print("=" * 80)
    print()
    return proc.returncode

def main():
    tmp_base = Path(tempfile.mkdtemp(prefix="robustselect_fresh_clone_"))
    tmp_repo = tmp_base / "clone"
    print(f"Creating fresh clone in: {tmp_repo}")
    
    try:
        # 1. Clone repository from current dir
        ret_clone = run_cmd(f"git clone \"{ROOT_DIR}\" \"{tmp_repo}\"")
        if ret_clone != 0:
            print("[FAIL] Git clone failed.")
            sys.exit(1)

        # 2. Link node_modules for frontend build
        orig_node_modules = ROOT_DIR / "frontend" / "node_modules"
        target_node_modules = tmp_repo / "frontend" / "node_modules"
        if orig_node_modules.exists():
            print(f"Linking frontend node_modules into fresh clone...")
            subprocess.run(f"cmd.exe /c mklink /J \"{target_node_modules}\" \"{orig_node_modules}\"", shell=True, capture_output=True)

        results = []

        # 3. make check (python main.py --check)
        print("\n>>> [1/3] EXECUTING: make check (python main.py --check)")
        ret_check = run_cmd(f"\"{sys.executable}\" main.py --check", cwd=str(tmp_repo))
        results.append(("make check", ret_check, ret_check == 0))

        # 4. make test (python -m pytest backend/tests/ -v)
        print("\n>>> [2/3] EXECUTING: make test (python -m pytest backend/tests/ -v)")
        ret_test = run_cmd(f"\"{sys.executable}\" -m pytest backend/tests/ -v", cwd=str(tmp_repo))
        results.append(("make test", ret_test, ret_test == 0))

        # 5. make build (npm run build inside frontend)
        print("\n>>> [3/3] EXECUTING: make build (npm run build)")
        ret_build = run_cmd("npm run build", cwd=str(tmp_repo / "frontend"))
        results.append(("make build", ret_build, ret_build == 0))

        # Summary
        print("\n" + "=" * 80)
        print("FRESH CLONE VERIFICATION SUMMARY:")
        print("=" * 80)
        all_passed = True
        for name, code, passed in results:
            mark = "[PASS]" if passed else "[FAIL]"
            if not passed:
                all_passed = False
            print(f"{mark} {name} (exit code: {code})")
        print("=" * 80)

        if not all_passed:
            print("\n[ERROR] One or more commands failed in fresh clone.")
            sys.exit(1)
        else:
            print("\n[CONFIRMED] All 3 verification commands (make check, make test, make build) passed in fresh clone.")
            sys.exit(0)

    finally:
        # Clean up directory junction before deleting temp folder
        junction = tmp_repo / "frontend" / "node_modules"
        if junction.exists():
            try:
                subprocess.run(f"cmd.exe /c rmdir \"{junction}\"", shell=True, capture_output=True)
            except Exception:
                pass
        try:
            shutil.rmtree(tmp_base, ignore_errors=True)
        except Exception:
            pass

if __name__ == "__main__":
    main()
