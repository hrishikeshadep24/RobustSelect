"""
Script: clean_latex_manuscript.py
Refines LaTeX sources for flawless two-column compilation, character encodings, and table alignments.
"""

import os
import glob
import re

LATEX_DIR = os.path.join("results", "manuscript", "latex")

def clean_file(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    orig = content
    # Replace unicode em-dashes
    content = content.replace("—", "---")
    # Replace accented characters with LaTeX escapes
    content = content.replace("Demšar", r"Dem\v{s}ar")
    content = content.replace("Dem\v{s}ar", r"Dem\v{s}ar")

    if content != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Cleaned encodings in {path}")

# Iterate all .tex files
for tex_file in glob.glob(os.path.join(LATEX_DIR, "**", "*.tex"), recursive=True):
    clean_file(tex_file)

# Specific refinement in sections/07_discussion.tex for equation line breaks
disc_path = os.path.join(LATEX_DIR, "sections", "07_discussion.tex")
with open(disc_path, "r", encoding="utf-8") as f:
    disc_text = f.read()

# Break equation 28 into multiline
old_eq1 = r"""\begin{equation}
    \text{M5} = 0.8098 \quad \text{vs.} \quad \text{M3} = 0.8100, \quad W = 14.0, \quad p = 1.0000, \quad r_{rb} = 0.0000.
\end{equation}"""
new_eq1 = r"""\begin{align}
    \text{M5} &= 0.8098 \quad \text{vs.} \quad \text{M3} = 0.8100, \nonumber \\
    W &= 14.0, \quad p = 1.0000, \quad r_{rb} = 0.0000.
\end{align}"""
disc_text = disc_text.replace(old_eq1, new_eq1)

old_eq2 = r"""\begin{equation}
    \alpha \in \{0.0, 0.25, 0.50, 0.75, 1.0\} \implies \{0.8088, 0.8086, 0.8082, 0.8062, 0.8033\}.
\end{equation}"""
new_eq2 = r"""\begin{align}
    \alpha &\in \{0.0, 0.25, 0.50, 0.75, 1.0\} \nonumber \\
    &\implies \{0.8088, 0.8086, 0.8082, 0.8062, 0.8033\}.
\end{align}"""
disc_text = disc_text.replace(old_eq2, new_eq2)

with open(disc_path, "w", encoding="utf-8") as f:
    f.write(disc_text)
print("Refined equations in 07_discussion.tex")

# Refine tab8 to table*
tab8_path = os.path.join(LATEX_DIR, "tables", "tab8_heldout_severity.tex")
with open(tab8_path, "r", encoding="utf-8") as f:
    t8 = f.read()
t8 = t8.replace(r"\begin{table}[t]", r"\begin{table*}[t]").replace(r"\end{table}", r"\end{table*}")
with open(tab8_path, "w", encoding="utf-8") as f:
    f.write(t8)
print("Updated tab8_heldout_severity.tex to table*")

# Refine tab7 column spacing
tab7_path = os.path.join(LATEX_DIR, "tables", "tab7_demsar_battery.tex")
with open(tab7_path, "r", encoding="utf-8") as f:
    t7 = f.read()
if r"\setlength{\tabcolsep}" not in t7:
    t7 = t7.replace(r"\small", r"\small" + "\n" + r"\setlength{\tabcolsep}{4.5pt}")
with open(tab7_path, "w", encoding="utf-8") as f:
    f.write(t7)
print("Refined column padding in tab7_demsar_battery.tex")

# Refine tab6 column spacing
tab6_path = os.path.join(LATEX_DIR, "tables", "tab6_perturbation_breakdown.tex")
with open(tab6_path, "r", encoding="utf-8") as f:
    t6 = f.read()
if r"\setlength{\tabcolsep}" not in t6:
    t6 = t6.replace(r"\small", r"\small" + "\n" + r"\setlength{\tabcolsep}{4pt}")
with open(tab6_path, "w", encoding="utf-8") as f:
    f.write(t6)
print("Refined column padding in tab6_perturbation_breakdown.tex")

print("All LaTeX cleanup complete.")
