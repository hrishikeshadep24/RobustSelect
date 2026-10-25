import sys
import os
import subprocess
import datetime
from pathlib import Path

def get_tool_versions():
    def run_cmd(cmd):
        try:
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=3)
            out = (r.stdout + r.stderr).strip()
            return out.splitlines()[0] if out else "not found"
        except Exception:
            return "not found"

    # Fast node package version check
    def get_node_pkg_ver(pkg):
        p = Path("frontend/node_modules") / pkg / "package.json"
        if p.exists():
            try:
                import json
                return json.loads(p.read_text(encoding="utf-8")).get("version", "unknown")
            except Exception:
                pass
        return "not installed"

    versions = {
        "PYTHON": sys.version.replace("\n", " "),
        "PYTEST": run_cmd("python -m pytest --version"),
        "NODE": run_cmd("node -v"),
        "VITE": get_node_pkg_ver("vite"),
        "VITEST": get_node_pkg_ver("vitest"),
        "PLAYWRIGHT": get_node_pkg_ver("@playwright/test"),
    }
    return versions

def run_logged(log_name: str, command: str, cwd: str = None) -> int:
    log_dir = Path("docs/verification")
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{log_name}.log"

    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    versions = get_tool_versions()

    header = [
        f"COMMAND: {command}",
        f"UTC TIME: {now_utc}",
        f"PYTHON: {versions['PYTHON']}",
        f"PYTEST: {versions['PYTEST']}",
        f"NODE: {versions['NODE']}",
        f"VITE: {versions['VITE']}",
        f"VITEST: {versions['VITEST']}",
        f"PLAYWRIGHT: {versions['PLAYWRIGHT']}",
        "=" * 80,
        ""
    ]

    header_text = "\n".join(header)

    proc = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
    output = proc.stdout + proc.stderr

    with open(log_path, "w", encoding="utf-8") as f:
        f.write(header_text + output)

    print(f"Log written to {log_path} (exit code: {proc.returncode})")
    return proc.returncode

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/log_runner.py <log_name> <command> [cwd]")
        sys.exit(1)
    name = sys.argv[1]
    cmd = sys.argv[2]
    c = sys.argv[3] if len(sys.argv) > 3 else None
    sys.exit(run_logged(name, cmd, c))
