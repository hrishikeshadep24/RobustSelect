import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BANNED_PATTERNS = [
    ("Brier", r"\bBrier\b"),
    ("T = 0.5", r"T\s*=\s*0\.5"),
    ("scaling corruption", r"scaling\s+corruption"),
    ("class imbalance as perturbation", r"class\s+imbalance\s+(?:corruption|perturbation)"),
    ("0 / 120", r"0\s*/\s*120"),
    ("5280", r"\b5280\b"),
    ("5-fold", r"\b5-fold\b"),
    ("18.4%", r"18\.4%"),
    ("2.5%", r"2\.5%"),
    ("research@robustselect.org", r"research@robustselect\.org"),
    ("github.com/robustselect", r"github\.com/robustselect"),
    ("Computational Data Intelligence", r"Computational\s+Data\s+Intelligence"),
    ("OSF", r"\bOSF\b"),
    ("n=16", r"\bn\s*=\s*16\b"),
    ("sqrt(24/k)", r"sqrt\(24/k\)"),
    ("gradient_boosting", r"\bgradient_boosting\b"),
    ("Zero Leakage", r"Zero\s+Leakage"),
    ("never accessed", r"never\s+accessed"),
    ("untouched", r"\buntouched\b"),
    ("old plan hash 785d1e2e", r"785d1e2e"),
    ("old config hash 75ec55e2", r"75ec55e2"),
    ("due to small sample size", r"\bdue\s+to\s+small\s+sample\s+size\b"),
]

# Paths to scan: frontend/src, README.md, docs/ (excluding verification logs and facts.json)
SCAN_TARGETS = [
    ROOT / "README.md",
    ROOT / "docs" / "methodology.md",
    ROOT / "docs" / "DEPLOY.md",
    ROOT / "docs" / "results_summary.md",
    ROOT / "docs" / "phase7_deviations.md",
]

for p in (ROOT / "frontend" / "src").rglob("*"):
    if p.is_file() and p.suffix in [".ts", ".tsx", ".js", ".jsx", ".html", ".css"]:
        SCAN_TARGETS.append(p)

def run_lint():
    violations = []
    print(f"Scanning {len(SCAN_TARGETS)} files for banned claim patterns...")

    for target in SCAN_TARGETS:
        if not target.exists():
            continue
        try:
            content = target.read_text(encoding="utf-8")
        except Exception:
            continue

        # Standard banned patterns
        for label, pat in BANNED_PATTERNS:
            matches = list(re.finditer(pat, content, re.IGNORECASE if label != "OSF" else 0))
            for m in matches:
                line_no = content[:m.start()].count("\n") + 1
                snippet = content[max(0, m.start()-30):min(len(content), m.end()+30)].replace("\n", " ")
                violations.append((target.relative_to(ROOT), line_no, label, snippet))

        # Check for 'statistically indistinguishable' without a cited statistical test
        for m in re.finditer(r"statistically\s+indistinguishable", content, re.IGNORECASE):
            window = content[max(0, m.start()-120):min(len(content), m.end()+120)]
            test_cited = bool(re.search(r"(Wilcoxon|Mantel|test|p\s*=|p\s*<|p-value)", window, re.IGNORECASE))
            if not test_cited:
                line_no = content[:m.start()].count("\n") + 1
                snippet = content[max(0, m.start()-30):min(len(content), m.end()+30)].replace("\n", " ")
                violations.append((target.relative_to(ROOT), line_no, "statistically indistinguishable (no test cited)", snippet))

        # Check for 'W = 5.0' inside Phase 5 tab / RecommenderPage
        if target.name in ["RecommenderPage.tsx", "phase5.py", "unseen_prep.py", "knowledge_base.py"]:
            for m in re.finditer(r"W\s*=\s*5\.0", content):
                line_no = content[:m.start()].count("\n") + 1
                snippet = content[max(0, m.start()-30):min(len(content), m.end()+30)].replace("\n", " ")
                violations.append((target.relative_to(ROOT), line_no, "W = 5.0 inside Phase 5 tab", snippet))

    if violations:
        print(f"\n[FAIL] Found {len(violations)} banned claim violations:")
        for rel, line, label, snippet in violations:
            print(f"  {rel}:{line} [{label}] -> ...{snippet}...")
        return 1
    else:
        print("\n[PASS] Zero banned claim violations found across all target files!")
        return 0

if __name__ == "__main__":
    sys.exit(run_lint())
