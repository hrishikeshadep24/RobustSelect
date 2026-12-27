import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
tex_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT_DIR / "reports" / "manuscript" / "main.tex"
with open(tex_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Stack-based environment matching
tokens = re.findall(r"\\(begin|end)\{([^}]+)\}", text)
stack = []
for action, env in tokens:
    if action == "begin":
        stack.append(env)
    else:
        if not stack:
            raise ValueError(f"Extra \\end{{{env}}} with empty stack")
        top = stack.pop()
        if top != env:
            raise ValueError(f"Mismatched environment: \\begin{{{top}}} closed by \\end{{{env}}}")

if stack:
    raise ValueError(f"Unclosed environments: {stack}")
print("All environments properly nested and closed:", [e for a, e in tokens if a == "begin"])

# 2. Check tabular columns
tabulars = re.findall(r"\\begin\{tabular\}\{([^}]+)\}(.*?)\\end\{tabular\}", text, flags=re.DOTALL)
for idx, (col_spec, body) in enumerate(tabulars):
    expected_cols = len(re.findall(r"[lrcp]", col_spec))
    print(f"Table {idx+1}: col_spec = '{col_spec}', expected_cols = {expected_cols}")
    rows = [r.strip() for r in body.split("\\\\") if r.strip()]
    for r_idx, row in enumerate(rows):
        clean_row = re.sub(r"\\hline|\\toprule|\\midrule|\\bottomrule|\\addlinespace(?:\[[^\]]*\])?", "", row).strip()
        if not clean_row or "\\multicolumn" in clean_row:
            continue
        amp_count = clean_row.count("&")
        actual_cols = amp_count + 1
        if actual_cols != expected_cols:
            print(f"  ROW MISMATCH in Table {idx+1}, row {r_idx+1}: expected {expected_cols}, got {actual_cols}: {clean_row}")

# 3. Check for markdown asterisks in textbf
bad_bold = re.findall(r"\\textbf\{[^\}]*\*+[^\}]*\}", text)
print("Bad bold tags with asterisks:", bad_bold)

# 4. Check unescaped % outside comments
for line_no, line in enumerate(text.splitlines(), 1):
    stripped = line.strip()
    if stripped.startswith("%"):
        continue
    # find unescaped % (not preceded by \)
    unescaped = re.findall(r"(?<!\\)%", line)
    if unescaped:
        print(f"Warning: unescaped % on line {line_no}: {line}")

# 5. Check for internal project-log jargon
jargon = re.findall(r"\b(?:phase\s*\d|amendment\s*\d?|smoke_test|pilot_only)\b", text, flags=re.IGNORECASE)
if jargon:
    raise ValueError(f"Internal project-log jargon found: {jargon}")
print("LaTeX validation passed cleanly.")
