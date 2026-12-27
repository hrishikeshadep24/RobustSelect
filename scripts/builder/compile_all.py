# scripts/builder/compile_all.py
"""Compiles all chapters into Markdown, styled HTML, and final PDF."""
import os
import sys
import subprocess
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from chapter1_2 import CHAPTER_1_AND_2
from chapter3_4 import CHAPTER_3_AND_4
from chapter5_6 import CHAPTER_5_AND_6
from chapter7_8 import CHAPTER_7_AND_8
from chapter9_10 import CHAPTER_9_AND_10
from chapter11_12 import CHAPTER_11_AND_12
from chapter13_14_15 import CHAPTER_13_14_15

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
GUIDES_DIR = ROOT_DIR / "reports" / "guides"
GUIDES_DIR.mkdir(parents=True, exist_ok=True)

MD_PATH = GUIDES_DIR / "Adaptive_Model_Selection_Complete_Project_Guide.md"
HTML_PATH = GUIDES_DIR / "Adaptive_Model_Selection_Complete_Project_Guide.html"
PDF_PATH = GUIDES_DIR / "Adaptive_Model_Selection_Complete_Project_Guide.pdf"

def main():
    print("1. Assembling Master Markdown...")
    full_markdown = "\n".join([
        CHAPTER_1_AND_2,
        CHAPTER_3_AND_4,
        CHAPTER_5_AND_6,
        CHAPTER_7_AND_8,
        CHAPTER_9_AND_10,
        CHAPTER_11_AND_12,
        CHAPTER_13_14_15
    ])

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(full_markdown)
    print(f"   -> Markdown written to: {MD_PATH} ({len(full_markdown)} bytes)")

    print("2. Converting Markdown to Styled HTML via Pandoc...")
    # CSS for professional PDF rendering
    custom_css = """
    @page {
        size: A4;
        margin: 20mm 15mm 20mm 15mm;
        @bottom-right {
            content: counter(page);
        }
    }
    body {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: #1e293b;
        line-height: 1.6;
        font-size: 10.5pt;
        background-color: #ffffff;
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
    }
    h1 {
        color: #0f172a;
        font-size: 20pt;
        border-bottom: 2px solid #3b82f6;
        padding-bottom: 6px;
        margin-top: 28pt;
        margin-bottom: 14pt;
        page-break-after: avoid;
    }
    h1:first-of-type {
        margin-top: 0;
        border-bottom: 3px solid #1d4ed8;
        font-size: 24pt;
        text-align: center;
        padding-bottom: 12px;
    }
    h2 {
        color: #1e40af;
        font-size: 15pt;
        margin-top: 20pt;
        margin-bottom: 10pt;
        page-break-after: avoid;
    }
    h3 {
        color: #334155;
        font-size: 12.5pt;
        margin-top: 16pt;
        margin-bottom: 8pt;
        page-break-after: avoid;
    }
    h4 {
        color: #475569;
        font-size: 11pt;
        margin-top: 12pt;
        margin-bottom: 6pt;
        page-break-after: avoid;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 14pt 0;
        font-size: 9pt;
        page-break-inside: avoid;
    }
    th, td {
        border: 1px solid #cbd5e1;
        padding: 6px 10px;
        text-align: left;
    }
    th {
        background-color: #f1f5f9;
        color: #0f172a;
        font-weight: 600;
    }
    tr:nth-child(even) {
        background-color: #f8fafc;
    }
    code {
        font-family: "JetBrains Mono", Consolas, "Courier New", monospace;
        font-size: 9pt;
        background-color: #f1f5f9;
        padding: 2px 4px;
        border-radius: 4px;
        color: #0f172a;
    }
    pre {
        background-color: #0f172a;
        color: #f8fafc;
        padding: 12px;
        border-radius: 6px;
        font-size: 8.5pt;
        overflow-x: auto;
        page-break-inside: avoid;
        margin: 12pt 0;
    }
    pre code {
        background-color: transparent;
        color: inherit;
        padding: 0;
    }
    blockquote {
        border-left: 4px solid #3b82f6;
        margin: 12pt 0;
        padding: 8pt 14pt;
        background-color: #eff6ff;
        color: #1e3a8a;
        font-style: italic;
    }
    ul, ol {
        margin: 6pt 0 12pt 20pt;
        padding: 0;
    }
    li {
        margin-bottom: 4pt;
    }
    hr {
        border: none;
        border-top: 1px solid #e2e8f0;
        margin: 20pt 0;
    }
    """

    css_temp_path = ROOT_DIR / "scripts" / "builder" / "style.css"
    with open(css_temp_path, "w", encoding="utf-8") as f:
        f.write(custom_css)

    # Call pandoc
    pandoc_cmd = [
        "pandoc",
        str(MD_PATH),
        "-o", str(HTML_PATH),
        "--standalone",
        "--css", str(css_temp_path),
        "--metadata", "title=Adaptive Model Selection Under Data Quality Variations - Complete Project Guide"
    ]
    res = subprocess.run(pandoc_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("Pandoc Error:", res.stderr)
        return
    print(f"   -> HTML generated at: {HTML_PATH}")

    print("3. Compiling HTML to PDF via Google Chrome Headless...")
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    pdf_cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        str(HTML_PATH)
    ]
    res_pdf = subprocess.run(pdf_cmd, capture_output=True, text=True)
    if res_pdf.returncode != 0:
        print("PDF compilation error:", res_pdf.stderr)
    else:
        if PDF_PATH.exists():
            size_kb = PDF_PATH.stat().st_size / 1024
            print(f"   -> SUCCESS! PDF compiled at: {PDF_PATH} ({size_kb:.1f} KB)")
        else:
            print("   -> PDF file not found after command execution.")

if __name__ == "__main__":
    main()
