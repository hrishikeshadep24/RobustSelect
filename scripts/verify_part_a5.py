import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict

def sh(cmd, cwd=None):
    print(f">>> {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    if r.stdout:
        print(r.stdout.strip())
    if r.stderr:
        print("STDERR:", r.stderr.strip())
    print()
    return r.returncode

# 1. Run pytest
xml_path = Path("docs/verification/pytest.xml")
ret_pytest = sh(f"python -m pytest backend/tests -v --junitxml={xml_path}")

# Parse XML for test counts
if xml_path.exists():
    tree = ET.parse(xml_path)
    root = tree.getroot()
    counts = defaultdict(int)
    total_from_xml = 0
    for tc in root.iter("testcase"):
        cn = tc.get("classname")
        # Format: tests.test_xyz -> test_xyz.py
        fn = cn.split(".")[-1] + ".py" if cn else (tc.get("file") or "unknown")
        counts[fn] += 1
        total_from_xml += 1

    suite = root.find("testsuite") or root
    suite_tests = int(suite.get("tests", -1))
    suite_errors = suite.get("errors")
    suite_failures = suite.get("failures")

    print("=== PYTEST TEST COUNTS PARSED FROM JUNIT XML ===")
    for fn in sorted(counts.keys()):
        print(f"  {fn:35s}: {counts[fn]} tests")
    print(f"Total parsed from XML: {total_from_xml}")
    print(f"XML root tests attribute: {suite_tests}")
    print(f"XML root errors/failures: {suite_errors}/{suite_failures}")
    print(f"Sum matches total: {total_from_xml == suite_tests}")
    print()

# 2. Run npm test
sh("npm test -- --run", cwd="frontend")

# 3. Run npm run build
sh("npm run build", cwd="frontend")
