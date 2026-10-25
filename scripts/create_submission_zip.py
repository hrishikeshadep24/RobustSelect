#!/usr/bin/env python3
"""Produces submission.zip excluding venvs, node_modules, __pycache__, scratch/, and quarantined files."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_ZIP = ROOT_DIR / "submission.zip"

EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    "scratch",
    "user_uploads",
    ".pytest_cache",
    "test-results",
    ".playwright",
    ".idea",
    ".vscode",
}

def is_excluded(rel_path: Path) -> bool:
    parts = rel_path.parts
    for p in parts:
        if p in EXCLUDE_DIRS:
            return True
        if p.startswith("quarantine") or p.startswith("test_runs") or "read_log" in p:
            return True
    if rel_path.name.endswith(".pyc"):
        return True
    if rel_path.name.startswith("test_runs") or "read_log" in rel_path.name:
        return True
    if rel_path.name == "submission.zip":
        return True
    return False

def main():
    if OUTPUT_ZIP.exists():
        OUTPUT_ZIP.unlink()
        
    print(f"Building {OUTPUT_ZIP} from {ROOT_DIR}...")
    included_files = []
    excluded_files = []
    
    with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith("quarantine")]
            for f in files:
                abs_f = Path(root) / f
                rel_f = abs_f.relative_to(ROOT_DIR)
                if is_excluded(rel_f):
                    excluded_files.append(str(rel_f))
                    continue
                zf.write(abs_f, arcname=str(rel_f))
                included_files.append(str(rel_f))
                
    zip_size = OUTPUT_ZIP.stat().st_size
    print("\n" + "=" * 78)
    print(f"SUBMISSION ARCHIVE CREATED: {OUTPUT_ZIP.name}")
    print(f"File Size: {zip_size:,} bytes ({zip_size / (1024*1024):.2f} MB)")
    print(f"Total Files Included: {len(included_files)}")
    print(f"Total Files Excluded: {len(excluded_files)}")
    print("=" * 78)
    print("Excluded Directories / Patterns:")
    print("  - .git/ (version control metadata)")
    print("  - .venv/, venv/, env/ (Python virtual environments)")
    print("  - node_modules/ (NPM dependencies)")
    print("  - __pycache__/, *.pyc (compiled bytecode)")
    print("  - scratch/ (temporary scratch scripts)")
    print("  - results/phase7/quarantine*/ (quarantined Phase 7 runs)")
    print("=" * 78)

if __name__ == "__main__":
    main()
