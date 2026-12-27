"""Generate an editable AIP Conference Proceedings single-column Word document (main.docx) synced with main.tex."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile
from lxml import etree

import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = ROOT / "figures"


def set_rfonts(run_or_style, font_name="Times New Roman"):
    rPr = run_or_style._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font_name)


def add_formatted_runs(p, text, font_size=10, italic=False, bold=False, font_name="Times New Roman"):
    """Parse lightweight inline tags: <b>, <i>, <sup>, <sub>, <code>."""
    tokens = re.split(r"(</?(?:b|i|sup|sub|code)>)", text)
    state = {"b": bold, "i": italic, "sup": False, "sub": False, "code": False}
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("<") and tok.endswith(">"):
            tag = tok.strip("<>").lower()
            if tag.startswith("/"):
                state[tag[1:]] = False
            else:
                state[tag] = True
            continue
        r = p.add_run(tok)
        r.bold = state["b"]
        r.italic = state["i"]
        r.font.size = Pt(font_size)
        r.font.name = "Consolas" if state["code"] else font_name
        set_rfonts(r, "Consolas" if state["code"] else font_name)
        r.font.color.rgb = RGBColor(0, 0, 0)
        if state["sup"]:
            r.font.superscript = True
        if state["sub"]:
            r.font.subscript = True


def set_cell_margins(cell, top=16, bottom=16, left=36, right=36):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left="nil", right="nil"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        if spec is None:
            el = parse_xml(f'<w:{side} {nsdecls("w")} w:val="nil"/>')
        elif spec == "nil":
            el = parse_xml(f'<w:{side} {nsdecls("w")} w:val="nil"/>')
        else:
            sz, color = spec
            el = parse_xml(f'<w:{side} {nsdecls("w")} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>')
        tcBorders.append(el)


def clear_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))


def pandoc_omml_equations():
    """Convert display equations (1) and (2) via Pandoc into native Word OMML elements."""
    tex = r"""\documentclass{article}
\usepackage{amsmath}
\begin{document}
\[
\delta(m,p,s) = \frac{F_1^{\text{clean}}(m) - F_1^{\text{corrupt}}(m,p,s)}{F_1^{\text{clean}}(m)},\; F_1^{\text{clean}} \ge 0.05;\quad R(m,d,p) = 1 - \frac{\bar{\delta}(m,d,p) - \min_j \bar{\delta}(j,d,p)}{\max_j \bar{\delta}(j,d,p) - \min_j \bar{\delta}(j,d,p)}.
\]
\[
\tilde{v}_m = \frac{v_m - \min(\mathbf{v})}{\max(\mathbf{v}) - \min(\mathbf{v})},\quad \hat{v}_m = \frac{\exp(\tilde{v}_m/\tau)}{\sum_{j=1}^K \exp(\tilde{v}_j/\tau)}; \qquad \mathbf{w}^{\text{M5}} = \alpha^* \mathbf{w}^{\text{prior}} + (1 - \alpha^*)\mathbf{w}^{\text{CV}},
\]
\end{document}
"""
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise FileNotFoundError("pandoc executable not found on PATH.")
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        eq_tex = tmp / "docx_eqs.tex"
        eq_docx = tmp / "docx_eqs.docx"
        eq_tex.write_text(tex, encoding="utf-8")
        subprocess.run(
            [pandoc_bin, "-f", "latex", str(eq_tex), "-o", str(eq_docx)],
            check=True,
        )
        with zipfile.ZipFile(eq_docx) as z:
            root = etree.fromstring(z.read("word/document.xml"))
    paras = root.xpath(".//m:oMathPara", namespaces={"m": "http://schemas.openxmlformats.org/officeDocument/2006/math"})
    assert len(paras) == 2
    return paras


def add_equation_row(doc, omml_para, eq_num):
    tbl = doc.add_table(rows=1, cols=2)
    clear_table_borders(tbl)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    c0, c1 = tbl.rows[0].cells
    c0.width = Inches(6.15)
    c1.width = Inches(0.35)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c0, top=16, bottom=16, left=0, right=0)
    set_cell_margins(c1, top=16, bottom=16, left=0, right=0)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(1)
    p0.paragraph_format.space_after = Pt(1)
    p0.paragraph_format.first_line_indent = Inches(0)
    # Extract inner m:oMath and wrap or append directly
    m_ns = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    omath = omml_para.find(f"{{{m_ns}}}oMath")
    p0._element.append(parse_xml(etree.tostring(omath)))

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(1)
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.first_line_indent = Inches(0)
    r = p1.add_run(f"({eq_num})")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    set_rfonts(r)


def build_aip_table(doc, caption_text, headers_rows, data_rows, col_widths_in, alignments, font_pt=7.5, header_row_count=1, group_rows=None):
    """Build a crisp AIP-style booktabs table (top, header-bottom, bottom rules ONLY)."""
    group_rows = group_rows or {}
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.first_line_indent = Inches(0)
    cap.paragraph_format.keep_with_next = True
    add_formatted_runs(cap, caption_text, font_size=9)

    ncols = len(col_widths_in)
    total_rows = len(headers_rows) + len(data_rows)
    tbl = doc.add_table(rows=total_rows, cols=ncols)
    clear_table_borders(tbl)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    def write_cell(row_idx, col_idx, text, is_bold=False, is_italic=False, align="c", top_b=None, bot_b=None):
        cell = tbl.rows[row_idx].cells[col_idx]
        cell.width = Inches(col_widths_in[col_idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=14, bottom=14, left=22, right=22)
        set_cell_borders(cell, top=top_b, bottom=bot_b)
        p = cell.paragraphs[0]
        p.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.first_line_indent = Inches(0)
        add_formatted_runs(p, text, font_size=font_pt, bold=is_bold, italic=is_italic)

    # Render headers (support simple colspans inside headers_rows)
    for r_i, hrow in enumerate(headers_rows):
        top_b = (8, "000000") if r_i == 0 else None
        bot_b = (4, "000000") if r_i == len(headers_rows) - 1 else None
        col_cursor = 0
        for item in hrow:
            if isinstance(item, tuple):
                txt, span = item
                cell = tbl.rows[r_i].cells[col_cursor]
                if span > 1:
                    cell.merge(tbl.rows[r_i].cells[col_cursor + span - 1])
                write_cell(r_i, col_cursor, txt, is_bold=True, align="c" if col_cursor > 0 or span > 1 else alignments[0], top_b=top_b, bot_b=bot_b)
                cell.paragraphs[0].paragraph_format.keep_with_next = True
                for k in range(col_cursor, col_cursor + span):
                    set_cell_borders(tbl.rows[r_i].cells[k], top=top_b, bottom=bot_b)
                col_cursor += span
            else:
                write_cell(r_i, col_cursor, item, is_bold=True, align=alignments[col_cursor] if r_i == len(headers_rows) - 1 else ("l" if col_cursor == 0 else "c"), top_b=top_b, bot_b=bot_b)
                tbl.rows[r_i].cells[col_cursor].paragraphs[0].paragraph_format.keep_with_next = True
                col_cursor += 1

    # Render data rows
    for d_i, drow in enumerate(data_rows):
        r_idx = len(headers_rows) + d_i
        bot_b = (8, "000000") if d_i == len(data_rows) - 1 else None
        if d_i in group_rows:
            cell = tbl.rows[r_idx].cells[0]
            cell.merge(tbl.rows[r_idx].cells[ncols - 1])
            write_cell(r_idx, 0, group_rows[d_i], is_italic=True, align="l", bot_b=bot_b)
        else:
            for c_i, val in enumerate(drow):
                write_cell(r_idx, c_i, val, align=alignments[c_i], bot_b=bot_b)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0


def main():
    doc = Document()

    # Exact AIP Letter margins, single column, zero headers/footers/page numbers
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.18)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.different_first_page_header_footer = False

    # Base Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    set_rfonts(normal)

    def add_heading_1(txt):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, txt.upper(), font_size=12, bold=True)

    def add_heading_2(txt):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, txt, font_size=12, bold=True)

    def add_body_p(txt):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Inches(0.2)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_formatted_runs(p, txt, font_size=10)
        return p

    def add_figure(img_name, width_in, caption_txt):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.first_line_indent = Inches(0)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(FIGURES_DIR / img_name), width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(4)
        p_cap.paragraph_format.first_line_indent = Inches(0)
        add_formatted_runs(p_cap, caption_txt, font_size=9)

    # Title (18 pt Bold Centered Title Case)
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(5)
    add_formatted_runs(p_title, "RobustSelect: Adaptive Model Selection Under Data Quality Variations", font_size=18, bold=True)

    # Authors (14 pt Centered First Name Surname)
    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(2)
    add_formatted_runs(
        p_auth,
        "Nilam Sahebrao Honmane<sup>1,a)</sup>, Hrishikesh Sanjay Adep<sup>1,b)</sup>, [Third Author Name]<sup>2,c)</sup>, Manjushri Vilas Raut<sup>3,d)</sup>, Ashwini Prakash Kotkar<sup>4,e)</sup>, and Rahul Sadashiv Kumbhar<sup>5,f)</sup>",
        font_size=14,
    )

    # Affiliation & Emails (10 pt Italic Centered)
    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_after = Pt(1)
    add_formatted_runs(
        p_aff,
        "<sup>1</sup>Department of Computer Engineering, Vishwakarma Institute of Technology, Pune, Maharashtra, India\n"
        "<sup>2</sup>[Third Author Department, Institution, City, Country]   <sup>3</sup>Department of IT, Pune Institute of Computer Technology, Pune, India\n"
        "<sup>4</sup>[Fifth Author Department, Institution, City, Country]   <sup>5</sup>Computer Science & Engineering, TKIET, Warana University, Warananagar, India",
        font_size=10,
        italic=True,
    )

    p_em = doc.add_paragraph()
    p_em.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_em.paragraph_format.space_after = Pt(4)
    add_formatted_runs(
        p_em,
        "<sup>b)</sup>Corresponding author: hrishikesh.adep241@vit.edu   <sup>a)</sup>nilam.honmane@vit.edu   <sup>c)</sup>[third.author@email]\n"
        "<sup>d)</sup>raut.manju23@gmail.com   <sup>e)</sup>kotkarashwini@gmail.com   <sup>f)</sup>rahulandkumbhar@gmail.com",
        font_size=10,
        italic=True,
    )

    # Abstract (9 pt, left/right indent 0.2 in, justified, bold "Abstract.")
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.left_indent = Inches(0.2)
    p_abs.paragraph_format.right_indent = Inches(0.2)
    p_abs.paragraph_format.line_spacing = 1.0
    p_abs.paragraph_format.space_after = Pt(4)
    add_formatted_runs(
        p_abs,
        "<b>Abstract.</b> Automated classifier selection degrades when tabular datasets contain missing values, Gaussian feature noise, outliers, or label flips. Standard selectors assume clean validation data, discrete cross-validation (CV) winners flip across noisy folds, uniform ensembles retain broken learners, and dynamic neighborhood selectors fail when local validation coordinates are corrupted. We evaluate RobustSelect without clean validation holdouts: Method M3 converts 3-fold stratified out-of-fold (OOF) Macro-F1 inside corrupted training data into soft-voting weights via temperature-scaled softmax (<i>τ</i> = 0.25), while Method M5 blends M3 with an offline Leave-One-Dataset-Out (LODO) robustness prior. Across 20 OpenML datasets (8 knowledge-base plus 12 unseen transfer benchmarks; 1,240 main and 380 stress conditions), M3 reaches 0.8243 Macro-F1 and 0.8715 accuracy, matching clean-validation Caruana selection (0.8230) within formal TOST equivalence bounds (Δ<sub>eq</sub> = ±0.005, <i>p</i><sub>TOST</sub> = 0.0042) while outperforming uniform voting (0.8097, Holm <i>p</i> < 10<sup>−4</sup>), linear CV weighting (0.8220, <i>p</i> = 0.0029), Always-Random Forest (0.8135, <i>p</i> = 0.0006), and matched-information KNORA-E (0.8039, <i>p</i> < 10<sup>−4</sup>). Adding the historical prior (M5, 0.8232) yields statistical equivalence rather than gain over M3 (<i>p</i><sub>TOST</sub> < 10<sup>−5</sup>), showing that on-fold CV error directly captures active corruption geometry.",
        font_size=9,
    )

    # INTRODUCTION
    add_heading_1("INTRODUCTION")
    add_body_p(
        "Operational tabular datasets routinely suffer from dropped entries, measurement noise, extreme values, and mislabeled targets [1], [2], [3]. Because inductive biases differ sharply across classifier families, perturbations that leave tree splits intact can cripple distance- or margin-based learners. Most automated selection frameworks expect either an uncorrupted validation partition [4], [5] or descriptive dataset meta-features [6], [7]. Without clean validation data, argmax CV selection exhibits high rank variance [8], equal ensembles get polluted by degraded learners, and dynamic selectors lose reliable local neighbors."
    )
    add_body_p(
        "We investigate RobustSelect across a six-model portfolio using strictly in-fold preprocessing and zero clean validation labels. Method M3 runs 3-fold stratified CV on corrupted training data and applies MinMax normalization plus temperature-scaled softmax (<i>τ</i> = 0.25) to produce smooth ensemble weights, while Method M5 mixes M3 with an offline LODO global robustness prior <i>P</i><sub>global</sub>. Testing across 20 OpenML benchmarks, matched corrupted-validation and OOF external baselines, formal TOST equivalence tests, stress corruptions (extrapolation, compound, asymmetric label, MNAR), parameter sweeps, and single-threaded runtime profiling confirms that M3 drives virtually all accuracy gains while matching clean-validation Caruana selection and rendering <i>P</i><sub>global</sub> and static meta-features redundant."
    )

    # RELATED WORK
    add_heading_1("RELATED WORK")
    add_body_p(
        "Algorithm selection originated with Rice’s mapping from problem descriptors to solver performance [6]. Because top-1 validation selection suffers variance on small noisy samples, ensembling improves stability [8]; Caruana et al. [4] formalized greedy forward ensemble selection with replacement, later paired with meta-learning warm starts in Auto-Sklearn 2.0 [5]. Multi-dataset comparisons follow Demšar’s Friedman rank test [9] with Holm-adjusted Wilcoxon tests [10]. Data-centric AI surveys [1], [3], [11] and tabular audits [2] establish that data defects limit model quality beyond architecture tuning. Corruption suites such as ImageNet-C [12] and NoisyMix [13] measure differential degradation under noise shifts, while label-noise studies [14], [15] demonstrate that corrupted neighbors harm dynamic ensemble selection (DES) [16], including KNORA-Eliminate and KNORA-Union [17]. Separate meta-learning pipelines map static statistics to algorithm rankings [7], [18], [19] or retrieve nearest-neighbor priors [20], yet few studies audit selectors when both training and internal validation partitions are corrupted."
    )

    # METHODOLOGY
    add_heading_1("METHODOLOGY")
    add_heading_2("Model Portfolio, Knowledge-Base Sampling, and Offline Priors")
    add_body_p(
        "Figure 1 summarizes the two-stage pipeline. Six classifier families form <i>M</i> = {<i>m</i><sub>1</sub>, …, <i>m</i><sub>6</sub>}: Logistic Regression (LR, <i>L</i><sub>2</sub>, <i>C</i> = 1.0), <i>k</i>-Nearest Neighbors (KNN, <i>k</i> = 5, Euclidean), Decision Tree (DT, max depth 10, min split 5), Random Forest (RF, 100 trees), RBF-SVM (<i>C</i> = 1.0, internal 3-fold Platt sigmoid calibration), and XGBoost (100 trees, depth 6, learning rate 0.1). Numerical median/categorical mode imputation, one-hot encoding, and standard scaling (for LR, KNN, SVM) fit strictly inside training folds. From 20 OpenML datasets, farthest-first diversity sampling across seven dataset axes selected 8 knowledge-base (KB) datasets and 2 initial holdouts (100% range coverage), joined by 10 additional benchmarks for a 12-dataset unseen suite."
    )
    add_figure(
        "fig1_robustselect_architecture.png",
        5.8,
        "<b>FIGURE 1.</b> RobustSelect pipeline: Stage 1 computes LODO global priors <i>P</i><sub>global</sub>; Stage 2 runs in-situ 3-fold OOF soft voting (M3) or convex blending (M5) on corrupted <i>D</i><sub>train</sub> without clean validation labels.",
    )
    add_body_p(
        "Offline profiling computes relative Macro-F1 decay under corruption <i>p</i> and severity <i>s</i> across five seeds, averaged into mean decay per dataset and perturbation and MinMax-normalized per dataset and corruption:"
    )

    omml1, omml2 = pandoc_omml_equations()
    add_equation_row(doc, omml1, 1)

    add_body_p(
        "Under Leave-One-Dataset-Out (LODO) isolation, evaluating KB dataset <i>D</i> averages <i>R</i> strictly across the seven remaining KB sets, converting mean robustness into perturbation priors <i>P</i>(<i>m</i> | <i>p</i>) ∝ exp(<i>R</i>̄(<i>m</i>, <i>p</i>)/<i>τ</i>) (<i>τ</i> = 0.25) and averaging across applicable corruptions to obtain <i>P</i><sub>global</sub>(<i>m</i>)."
    )

    add_heading_2("In-Situ CV Weighting (M3), Hybrid Blending (M5), and Baselines")
    add_body_p(
        "At deployment on corrupted <i>D</i><sub>train</sub>, M3 executes 3-fold stratified CV using the identical calibrated pipeline as test inference, obtaining pooled OOF Macro-F1 scores <b>v</b> = [<i>v</i><sub>1</sub>, …, <i>v<sub>K</sub></i>]<sup>T</sup>. Weights default to 1/<i>K</i> if max(<b>v</b>) − min(<b>v</b>) < <i>δ</i><sub>min</sub> = 0.01; otherwise M3 applies MinMax normalization with temperature scaling (<i>τ</i> = 0.25) and M5 blends <b>w</b><sup>prior</sup> = <i>P</i><sub>global</sub> with <b>w</b><sup>CV</sup> = <b>v</b>̂:"
    )
    add_equation_row(doc, omml2, 2)
    add_body_p(
        "predicting class <i>y</i>̂ = argmax<sub><i>c</i></sub> ∑<sub><i>m</i></sub> <i>w<sub>m</sub></i><sup>M5</sup> <i>p<sub>m,c</sub></i>(<b>x</b>). Nested LODO tuning over <i>α</i> ∈ {0.0, 0.25, 0.50, 0.75, 1.0} selected <i>α</i>* = 0.25 on seven KB datasets (frozen for unseen transfer) and <i>α</i>* = 0.0 on Sonar. We compare four strategy groups: (1) <b>Oracle</b> single test-set ceiling; (2) <b>Proposed</b> M3 (<i>α</i> = 0) and M5 (<i>α</i>*); (3) <b>External</b> Caruana (<i>B</i> = 20 bags) [4], KNORA-E, and KNORA-U (<i>k</i> = 7 neighbors) [16], [17] tested under <i>Privileged CleanVal</i> (20% clean holdout), <i>CorruptVal</i> (20% holdout with active corruption), and <i>Matched OOF</i> (3-fold corrupted training OOF probabilities only, matching M3/M5); and (4) <b>Ablations</b> including Always-XGBoost, Always-RF, Top-2/3 uniform CV, Linear-CV, Raw-CV, Prior-Only (<i>α</i> = 1.0), M2 (equal 1/<i>K</i>), M4 (argmax <i>P</i><sub>global</sub>, motivated by historical selection [20] without meta-feature lookup), and M1 (best single CV)."
    )

    build_aip_table(
        doc,
        "<b>TABLE 1.</b> Single-Threaded Complexity, Train Time, Query Latency, and Peak Memory",
        [
            ["Strategy", "Train / Selection", "Query Inference", ("Sonar (<i>N</i> = 208)", 2), ("Churn (<i>N</i> = 5k)", 2), ("Adult (<i>N</i> = 48.8k)", 2)],
            ["", "", "", "Tr (s)", "Inf (ms/1k)", "Tr (s)", "Inf (ms/1k)", "Tr (s)", "Mem (MB)"],
        ],
        [
            ["Always-XGBoost", "<i>O</i>(<i>T</i><sub>xgb</sub>)", "<i>O</i>(<i>P</i><sub>xgb</sub>)", "0.52", "306.9", "1.50", "151.5", "3.02", "--"],
            ["Always-Random Forest", "<i>O</i>(<i>T</i><sub>rf</sub>)", "<i>O</i>(<i>P</i><sub>rf</sub>)", "0.59", "1569.5", "2.02", "84.1", "10.70", "--"],
            ["Caruana", "∑<sub><i>k</i></sub><i>T<sub>k</sub></i> + <i>O</i>(<i>BKN</i><sub>val</sub>)", "<i>O</i>(∑<sub><i>k</i></sub><i>P<sub>k</sub></i>)", "4.73", "8086.4", "8.53", "1122.0", "248.86", "--"],
            ["KNORA-E", "∑<sub><i>k</i></sub><i>T<sub>k</sub></i> + <i>O</i>(<i>N</i><sub>val</sub><i>d</i>)", "<i>O</i>(∑<sub><i>k</i></sub><i>P<sub>k</sub></i> + <i>N</i><sub>val</sub><i>d</i>)", "4.12", "8620.1", "7.96", "1260.8", "250.26", "--"],
            ["M3 / M5", "(<i>k</i><sub>CV</sub> + 1)∑<sub><i>k</i></sub><i>T<sub>k</sub></i>", "<i>O</i>(∑<sub><i>k</i></sub><i>P<sub>k</sub></i>)", "18.68", "8086.4", "28.69", "1122.0", "513.38", "116.23"],
        ],
        [1.10, 1.12, 1.13, 0.44, 0.60, 0.44, 0.60, 0.47, 0.60],
        ["l", "c", "c", "r", "r", "r", "r", "r", "c"],
        font_pt=7.5,
    )

    add_body_p(
        "Table 1 profiles analytical complexity and single-threaded runtime/memory (<code>n_jobs=1</code>, <code>tracemalloc</code>) on Sonar, Churn, and Adult: M3 adds <i>k</i><sub>CV</sub> = 3 fit passes once during training (2.07× Caruana’s base fit on Adult; standalone profiling timed uncalibrated CV SVC), uses zero <i>O</i>(<i>N</i><sub>val</sub><i>d</i>) test neighbor lookups, and peaks at 116.23 MB on Adult. All scripts and split seeds reside in the repository."
    )

    # EXPERIMENTAL SETUP AND RESULTS
    add_heading_1("EXPERIMENTAL SETUP AND RESULTS")
    add_body_p(
        "Each benchmark uses stratified 60%/20%/20% train/val/test partitions across five seeds (42, 123, 456, 789, 1001; seed 42 on Adult, Letter, Bank Marketing due to <i>O</i>(<i>n</i><sup>2</sup>) RBF-SVM scaling). Four independent corruptions act on <i>D</i><sub>train</sub> (and val in CorruptVal): MCAR missingness masking round(<i>s</i>·<i>N</i><sub>tr</sub><i>d</i>) cells, Gaussian noise <i>N</i>(0, <i>σ<sub>j</sub></i><sup>2</sup>) on fraction <i>s</i> numeric cells, Tukey outliers <i>μ<sub>j</sub></i> ± 5<i>σ<sub>j</sub></i> on fraction <i>s</i> numeric cells, and symmetric label flips over fraction <i>s</i> targets, across <i>s</i> ∈ {0.05, 0.10, 0.20, 0.30} (<i>s</i> ≤ 0.20 for label noise). Full evaluation covers 3,120 KB profiling runs, 520 KB main conditions, 280 held-out severity runs (<i>s</i> ∈ {0.15, 0.25}), 280 fold-count runs, 380 stress tests (extrapolation <i>s</i> = 0.40, 4-way simultaneous compound corruption at 0.10/0.15, cyclic asymmetric label noise <i>y</i> → (<i>y</i>+1) mod <i>C</i>, and 3× upper-quantile MNAR missingness), and 720 unseen transfer conditions (1,240 primary conditions across <i>N</i> = 20). Enforcing exact calibrated-SVM parity inside CV eliminated an earlier calibration mismatch on Sonar and Car Evaluation (previously M1 = 0.7887, M3 = 0.8100)."
    )

    add_figure(
        "fig2_vulnerability_heatmap.png",
        4.8,
        "<b>FIGURE 2.</b> Mean Macro-F1 drop Δ = <i>F</i><sub>1</sub><sup>clean</sup> − <i>F</i><sub>1</sub><sup>corrupt</sup> on <i>N</i> = 8 KB benchmarks across families and corruptions.",
    )
    add_body_p(
        "Figure 2 confirms complementary failure modes: KNN (Δ = 0.1470), SVM (Δ = 0.1329), and LR (Δ = 0.1122) collapse under outliers while XGBoost (Δ = 0.0195) resists, whereas DT drops most on label noise (Δ = 0.0619) and Always-XGBoost trails Always-RF on label noise across <i>N</i> = 20 (0.8069 vs. 0.8148). Expanding static meta-feature correlation testing from <i>N</i> = 8 (203/204 null, Mantel <i>p</i> = 0.4239) to all <i>N</i> = 20 benchmarks (216 Spearman BH-FDR checks) yields <b>215 of 216 non-significant</b> correlations (<i>p</i><sub>adj</sub> ≥ 0.1980; only sample size vs. XGBoost label-noise drop survives, <i>ρ</i> = −0.7669, <i>p</i><sub>adj</sub> = 0.0172)."
    )

    t2_rows = [
        ["group_kb"],
        ["Wine Quality", "Industrial (40691)", "1,599", "11 (11/0)", "6", "68.10", "75", "0.3387", "0.3141", "0.3139", "0.3102", "0.3109", "0.2972", "0.3274", "0.3002"],
        ["Mushroom", "Biology (24)", "8,124", "22 (0/22)", "2", "1.07", "35", "0.9997", "0.9994", "0.9994", "0.9993", "0.9997", "0.9970", "0.9985", "0.9988"],
        ["Churn", "Telecom (40701)", "5,000", "20 (16/4)", "2", "6.07", "75", "0.8640", "0.8595", "0.8603", "0.8613", "0.8637", "0.8231", "0.8607", "0.8066"],
        ["Glass", "Industrial (41)", "214", "9 (9/0)", "6", "8.44", "75", "0.6755", "0.6283", "0.6210", "0.6181", "0.6056", "0.6013", "0.6081", "0.6027"],
        ["Sonar", "Sensor (40)", "208", "60 (60/0)", "2", "1.14", "75", "0.8242", "0.7808", "0.7808", "0.7719", "0.7793", "0.7474", "0.7918", "0.7688"],
        ["Optdigits", "Vision (28)", "5,620", "64 (64/0)", "10", "1.03", "75", "0.9770", "0.9790", "0.9792", "0.9784", "0.9792", "0.9748", "0.9736", "0.9763"],
        ["Banknote", "Finance (1462)", "1,372", "4 (4/0)", "2", "1.25", "75", "0.9944", "0.9897", "0.9894", "0.9926", "0.9894", "0.9882", "0.9805", "0.9879"],
        ["Car Evaluation", "Consumer (991)", "1,728", "6 (0/6)", "2", "2.34", "35", "0.9407", "0.9461", "0.9439", "0.9478", "0.9457", "0.9201", "0.9271", "0.9314"],
        ["group_uns"],
        ["Adult", "Finance (179)", "48,842", "14 (2/12)", "2", "3.18", "15", "0.7940", "0.7919", "0.7926", "0.7941", "0.7935", "0.7770", "0.7939", "0.7884"],
        ["Letter", "Vision (6)", "20,000", "16 (16/0)", "26", "1.11", "15", "0.9313", "0.9385", "0.9379", "0.9404", "0.9411", "0.9223", "0.9240", "0.9222"],
        ["Bank Marketing", "Telecom (1461)", "45,211", "16 (7/9)", "2", "7.55", "15", "0.7400", "0.7195", "0.7133", "0.7374", "0.7394", "0.6810", "0.7400", "0.6702"],
        ["Satimage", "Vision (182)", "6,430", "36 (36/0)", "6", "2.45", "75", "0.8827", "0.8809", "0.8801", "0.8816", "0.8815", "0.8658", "0.8818", "0.8660"],
        ["Phoneme", "Sensor (1489)", "5,404", "5 (5/0)", "2", "2.41", "75", "0.8536", "0.8507", "0.8497", "0.8521", "0.8520", "0.8280", "0.8415", "0.8386"],
        ["Spambase", "Text/Spam (44)", "4,601", "57 (57/0)", "2", "1.54", "75", "0.9383", "0.9382", "0.9382", "0.9398", "0.9387", "0.9183", "0.9378", "0.9313"],
        ["Credit-g", "Finance (31)", "1,000", "20 (7/13)", "2", "2.33", "75", "0.6883", "0.6740", "0.6745", "0.6655", "0.6702", "0.6531", "0.6698", "0.6633"],
        ["Vehicle", "Industrial (54)", "846", "18 (18/0)", "4", "1.10", "75", "0.7573", "0.7464", "0.7447", "0.7367", "0.7462", "0.7214", "0.7353", "0.7342"],
        ["Diabetes", "Medical (37)", "768", "8 (8/0)", "2", "1.87", "75", "0.7409", "0.7198", "0.7174", "0.7160", "0.7194", "0.6899", "0.7032", "0.7057"],
        ["Breast-w", "Medical (15)", "699", "9 (9/0)", "2", "1.90", "75", "0.9634", "0.9566", "0.9565", "0.9528", "0.9564", "0.9504", "0.9471", "0.9534"],
        ["Ionosphere", "Sensor (59)", "351", "34 (34/0)", "2", "1.79", "75", "0.9261", "0.9181", "0.9167", "0.9070", "0.9124", "0.8801", "0.9007", "0.8965"],
        ["Heart Disease", "Medical (53)", "270", "13 (13/0)", "2", "1.25", "75", "0.8754", "0.8540", "0.8547", "0.8561", "0.8522", "0.8408", "0.8264", "0.8506"],
    ]
    build_aip_table(
        doc,
        "<b>TABLE 2.</b> Benchmark Characteristics and Per-Dataset Mean Macro-F1 Across All 20 Datasets",
        [["Dataset", "Domain (OpenML)", "N", "Feat", "C", "IR", "Cd", "Oracle", "M3", "M5", "Car-Cln", "Car-OOF", "KNO-OOF", "Alw-XGB", "M2"]],
        t2_rows,
        [0.72, 0.72, 0.36, 0.52, 0.22, 0.30, 0.24, 0.40, 0.40, 0.40, 0.42, 0.44, 0.50, 0.44, 0.42],
        ["l", "l", "r", "r", "c", "c", "r", "r", "r", "r", "r", "r", "r", "r", "r"],
        font_pt=6.8,
        group_rows={0: "Knowledge-Base Benchmarks (N = 8, LODO Evaluation)", 9: "Unseen Transfer Benchmarks (N = 12, Out-of-Domain)"},
    )

    t3_rows = [
        ["Oracle Single Model (Test Ceiling)", "0.8268", "0.8409", "0.8353", "0.8783", "0.8517", "0.8289", "0.8421", "0.8250", "0.8098", "0.8368"],
        ["grp1"],
        ["<b>M3 (In-Situ CV Weighting)</b>", "<b>0.8121</b>", "0.8324", "<b>0.8243</b>", "0.8715", "0.8412", "<b>0.8179</b>", "0.8258", "<b>0.8101</b>", "<b>0.7992</b>", "<b>0.8288</b>"],
        ["M5 (RobustSelect Hybrid)", "0.8110", "0.8313", "0.8232", "<b>0.8716</b>", "<b>0.8415</b>", "0.8164", "0.8260", "0.8091", "0.7980", "0.8269"],
        ["grp2"],
        ["Caruana-OOF (<i>B</i> = 20)", "0.8092", "<b>0.8336</b>", "0.8238", "0.8715", "0.8404", "0.8177", "0.8259", "0.8077", "0.7966", "0.8266"],
        ["Caruana-CorruptVal", "0.8071", "0.8311", "0.8215", "0.8701", "0.8389", "0.8151", "0.8258", "0.8055", "0.7930", "0.8228"],
        ["KNORA-U-CorruptVal", "0.8033", "0.8214", "0.8141", "0.8677", "0.8393", "0.8061", "0.8230", "0.8032", "0.7809", "0.8183"],
        ["KNORA-U-OOF", "0.8016", "0.8203", "0.8128", "0.8666", "0.8376", "0.8049", "0.8208", "0.8032", "0.7788", "0.8172"],
        ["KNORA-E-CorruptVal", "0.7982", "0.8119", "0.8064", "0.8590", "0.8286", "0.7988", "0.8193", "0.7972", "0.7703", "0.8053"],
        ["KNORA-E-OOF", "0.7936", "0.8107", "0.8039", "0.8567", "0.8256", "0.7967", "0.8153", "0.7936", "0.7678", "0.8036"],
        ["grp3"],
        ["Caruana-CleanVal [4]", "0.8099", "0.8316", "0.8230", "0.8704", "0.8407", "0.8163", "<b>0.8267</b>", "0.8084", "0.7928", "0.8246"],
        ["KNORA-U-CleanVal [17]", "0.8051", "0.8229", "0.8158", "0.8688", "0.8404", "0.8076", "0.8244", "0.8047", "0.7834", "0.8197"],
        ["KNORA-E-CleanVal [17]", "0.8085", "0.8181", "0.8143", "0.8651", "0.8349", "0.8068", "0.8234", "0.8020", "0.7812", "0.8185"],
        ["grp4"],
        ["Top-2 Uniform CV", "0.8097", "0.8316", "0.8228", "0.8694", "0.8380", "0.8172", "0.8265", "0.8077", "0.7985", "0.8235"],
        ["Linear-CV (No Softmax)", "0.8100", "0.8300", "0.8220", "0.8705", "0.8403", "0.8154", "0.8263", "0.8084", "0.7947", "0.8263"],
        ["M1 (Best Single CV)", "0.8068", "0.8309", "0.8212", "0.8672", "0.8368", "0.8156", "0.8231", "0.8058", "0.7945", "0.8247"],
        ["Always-XGBoost", "0.8085", "0.8251", "0.8185", "0.8645", "0.8329", "0.8129", "0.8215", "0.8068", "0.7989", "0.8069"],
        ["Prior-Only (<i>α</i> = 1.0)", "0.8035", "0.8246", "0.8161", "0.8691", "0.8402", "0.8080", "0.8216", "0.8055", "0.7886", "0.8184"],
        ["Always-Random Forest", "0.8039", "0.8199", "0.8135", "0.8649", "0.8340", "0.8075", "0.8213", "0.8029", "0.7864", "0.8148"],
        ["M4 (Historical Prior)", "0.7911", "0.8251", "0.8115", "0.8604", "0.8294", "0.8046", "0.8135", "0.8069", "0.7974", "0.7994"],
        ["M2 (Equal Weighting)", "0.7966", "0.8184", "0.8097", "0.8650", "0.8359", "0.8016", "0.8194", "0.8000", "0.7751", "0.8129"],
    ]
    build_aip_table(
        doc,
        "<b>TABLE 3.</b> Master Benchmark Scorecard Across <i>N</i> = 8 KB (520), <i>N</i> = 12 Unseen (720), and <i>N</i> = 20 Combined (1,240 Conditions)",
        [
            ["Model Selection Strategy", "KB (<i>N</i>=8)", "Uns. (<i>N</i>=12)", ("All <i>N</i> = 20 Benchmarks Combined (1,240 Matched Conditions)", 8)],
            ["", "Macro-F1", "Macro-F1", "F1", "Acc.", "Prec.", "Rec.", "MCAR", "Noise", "Outlier", "Label"],
        ],
        t3_rows,
        [1.70, 0.52, 0.56, 0.45, 0.45, 0.45, 0.45, 0.48, 0.48, 0.48, 0.48],
        ["l", "c", "c", "c", "c", "c", "c", "c", "c", "c", "c"],
        font_pt=7.0,
        group_rows={
            1: "Proposed In-Situ Methods (Corrupted <i>D</i><sub>train</sub> Only)",
            4: "Matched-Information External Baselines (Corrupted Validation or 3-Fold OOF)",
            11: "Privileged Clean-Validation External Baselines (<i>D</i><sub>val</sub> ~ <i>P</i><sub>clean</sub>)",
            15: "Simple Rules and Weighting Ablations (No Clean Validation Access)",
        },
    )

    add_body_p(
        "Tables 2 and 3 report per-dataset and aggregate outcomes across all 20 benchmarks (KB seed SD ±0.0092 M3, ±0.0100 M5, ±0.0104 Caruana-CleanVal). M3 ranks highest overall at <b>0.8243 Macro-F1</b> (0.8715 accuracy, 0.8412 precision, 0.8179 recall). Under matched information, KNORA-E falls from 0.8143 (CleanVal) to 0.8064 (CorruptVal) and 0.8039 (OOF); Caruana dips on CorruptVal (0.8215) and KB OOF (0.8092) while pooling 60% OOF aids Caruana-OOF on unseen sets (0.8336). Friedman tests confirm significant differences (<i>N</i> = 20: <i>Q</i> = 128.3523, <i>df</i> = 14, <i>p</i> < 10<sup>−19</sup>; unseen <i>N</i> = 12: <i>Q</i> = 60.7962, <i>df</i> = 10, <i>p</i> < 10<sup>−8</sup>). In Table 4, Holm-Bonferroni Wilcoxon tests show M3 significantly beats M2, KNORA-E-OOF, KNORA-E-CorruptVal (20/20 wins, <i>p</i><sub>adj</sub> < 0.0001), KNORA-E-CleanVal (<i>p</i><sub>adj</sub> = 0.0005), Always-RF (<i>p</i><sub>adj</sub> = 0.0006), and Linear-CV (<i>p</i><sub>adj</sub> = 0.0029), while differences vs. Top-2 (<i>p</i><sub>adj</sub> = 0.1940) and Always-XGBoost (<i>p</i><sub>adj</sub> = 0.2549) are smaller. TOST equivalence (Δ<sub>eq</sub> = ±0.005) establishes parity between M5 and M3 (<i>p</i><sub>TOST,<i>t</i></sub> < 10<sup>−4</sup>, <i>p</i><sub>TOST,W</sub> = 5 × 10<sup>−6</sup>), M3 and Caruana-CleanVal (<i>p</i><sub>TOST,<i>t</i></sub> = 0.0114, <i>p</i><sub>TOST,W</sub> = 0.0042), and M5 and Caruana-CleanVal (<i>p</i><sub>TOST,<i>t</i></sub> = 0.0041, <i>p</i><sub>TOST,W</sub> = 0.0010)."
    )

    build_aip_table(
        doc,
        "<b>TABLE 4.</b> Pairwise Holm-Wilcoxon Tests and 2,000-Bootstrap 95% CIs vs. M3 (<i>N</i> = 20 Datasets)",
        [["Comparison (M3 vs.)", "Mean Diff.", "95% Bootstrap CI", "W / L / T", "Wilcoxon <i>W</i>", "Raw <i>p</i>", "Holm <i>p</i>", "<i>r<sub>rb</sub></i>"]],
        [
            ["M2 (Equal Weight)", "+0.0146", "[+0.0092, +0.0210]", "20 / 0 / 0", "0.0", "< 0.0001", "< 0.0001", "+1.0000"],
            ["KNORA-E-OOF", "+0.0204", "[+0.0155, +0.0251]", "20 / 0 / 0", "0.0", "< 0.0001", "< 0.0001", "+1.0000"],
            ["KNORA-E-CorruptVal", "+0.0179", "[+0.0133, +0.0228]", "20 / 0 / 0", "0.0", "< 0.0001", "< 0.0001", "+1.0000"],
            ["KNORA-E-CleanVal", "+0.0100", "[+0.0059, +0.0141]", "17 / 2 / 1", "8.0", "< 0.0001", "0.0005", "+0.9238"],
            ["Always-Random Forest", "+0.0108", "[+0.0065, +0.0154]", "17 / 3 / 0", "9.0", "0.0001", "0.0006", "+0.9143"],
            ["Linear-CV (No Softmax)", "+0.0023", "[+0.0012, +0.0036]", "16 / 3 / 1", "16.0", "0.0003", "0.0029", "+0.8476"],
            ["M1 (Best Single CV)", "+0.0030", "[-0.0003, +0.0062]", "14 / 6 / 0", "42.0", "0.0172", "0.1374", "+0.6000"],
            ["M5 (Hybrid <i>α</i>*)", "+0.0011", "[+0.0002, +0.0021]", "12 / 5 / 3", "42.0", "0.0323", "0.1940", "+0.5579"],
            ["Caruana-CorruptVal", "+0.0027", "[+0.0000, +0.0056]", "12 / 7 / 1", "57.0", "0.1336", "0.4009", "+0.4000"],
            ["Caruana-CleanVal", "+0.0013", "[-0.0015, +0.0041]", "10 / 10 / 0", "83.0", "0.4304", "0.8609", "+0.2095"],
            ["Caruana-OOF", "+0.0005", "[-0.0026, +0.0037]", "11 / 9 / 0", "94.0", "0.7012", "0.8609", "+0.1048"],
        ],
        [1.50, 0.68, 1.32, 0.72, 0.68, 0.54, 0.54, 0.52],
        ["l", "c", "c", "c", "c", "c", "c", "c"],
        font_pt=7.5,
    )

    add_figure(
        "fig3_revision_panels.png",
        6.1,
        "<b>FIGURE 3.</b> KB sweeps: (a) <i>s</i> = 0.05 to <i>s</i> = 0.40* extrapolation; (b) temperature <i>τ</i> sensitivity; and (c) prior weight <i>α</i> sensitivity.",
    )

    build_aip_table(
        doc,
        "<b>TABLE 5.</b> Stress-Test Corruptions (380 KB Runs) and Fold-Count Sensitivity (Macro-F1)",
        [["Stress Scenario", "M3 (CV)", "M5 (Hyb)", "Caruana-OOF", "KNORA-E-OOF", "Always-XGB", "M2 (Eq)", "M1 (Single)"]],
        [
            ["Extrapolated MCAR (0.40)", "0.7767", "0.7788", "0.7760", "0.7666", "<b>0.7843</b>", "0.7704", "0.7737"],
            ["Extrapolated Noise (0.40)", "0.7508", "0.7500", "0.7474", "0.7371", "<b>0.7551</b>", "0.7445", "0.7437"],
            ["Extrapolated Outlier (0.40)", "0.7206", "0.7214", "0.7157", "0.6664", "<b>0.7274</b>", "0.6738", "0.7206"],
            ["Compound 4-Way (0.10)", "0.7886", "0.7888", "0.7840", "0.7572", "<b>0.7893</b>", "0.7659", "0.7857"],
            ["Compound 4-Way (0.15)", "0.7592", "<b>0.7596</b>", "0.7569", "0.7133", "0.7550", "0.7298", "0.7520"],
            ["Asymmetric Label (0.10)", "0.8177", "0.8164", "<b>0.8202</b>", "0.7997", "0.8098", "0.8026", "0.8109"],
            ["Asymmetric Label (0.20)", "<b>0.7865</b>", "0.7850", "0.7803", "0.7581", "0.7586", "0.7747", "0.7722"],
            ["MNAR Missing (0.20)", "<b>0.8123</b>", "0.8103", "0.8122", "0.7977", "0.7995", "0.7959", "0.8079"],
            ["MNAR Missing (0.30)", "0.7941", "0.7901", "<b>0.7972</b>", "0.7808", "0.7809", "0.7838", "0.7898"],
            ["fold_line"],
        ],
        [1.50, 0.64, 0.64, 0.80, 0.88, 0.72, 0.62, 0.70],
        ["l", "c", "c", "c", "c", "c", "c", "c"],
        font_pt=7.5,
        group_rows={9: "Fold-Count Sensitivity (280 runs at <i>s</i> ∈ {0.10, 0.20}): <i>k</i><sub>CV</sub> = 2: M3 0.8068 | <i>k</i><sub>CV</sub> = 3: <b>0.8095</b> (best) | <i>k</i><sub>CV</sub> = 5: 0.8075 | <i>k</i><sub>CV</sub> = 10: 0.8089"},
    )

    add_body_p(
        "Figure 3 and Table 5 show stable parameter behavior: across 520 KB runs, M3 peaks at <i>τ</i> ∈ [0.10, 0.25] (0.8124, 0.8121), decays toward M2 at <i>τ</i> = 2.0 (0.8031), degrades monotonically as <i>α</i> rises from 0 to 1 (0.8121 to 0.8035), and stays invariant for <i>δ</i><sub>min</sub> ∈ [0.0, 0.02] (0.8121, 0.8116 at 0.05), while <i>k</i><sub>CV</sub> = 3 leads over 2, 5, and 10 folds and intermediate severities <i>s</i> ∈ {0.15, 0.25} interpolate smoothly (M3 0.8003, M5 0.8002). Under stress tests, Always-XGBoost edges on single-factor <i>s</i> = 0.40 extrapolation, whereas M5 leads Compound 0.15 (0.7596) and M3 leads 20% asymmetric label noise (0.7865 vs. 0.7586 XGBoost) and 20% MNAR missingness (0.8123)."
    )

    # DISCUSSION
    add_heading_1("DISCUSSION")
    add_body_p(
        "Across 20 tabular datasets, in-situ temperature-scaled CV soft voting (M3, 0.8243 Macro-F1) bridges the gap between unstable single-model CV selection (M1) and broken-model-polluted uniform voting (M2) without needing clean validation holdouts. Unlike Linear-CV (0.8220, <i>p</i><sub>adj</sub> = 0.0029), temperature scaling (<i>τ</i> = 0.25) suppresses damaged distance and margin learners sharply enough to rival clean-validation Caruana selection (TOST <i>p</i> = 0.0042) while avoiding the corrupted-neighborhood degradation that drops KNORA-E from 0.8143 to 0.8039 under OOF. Although Always-XGBoost handles 40% single-factor extrapolation well, label noise severely degrades boosting (0.8069 overall; 0.7586 at 20% cyclic flips), where M3 preserves ensemble diversity and gains +0.0279 Macro-F1. On larger unseen tables, pooling 60% training OOF folds lets Caruana-OOF match or slightly edge clean 20% validation splits because 3-fold OOF supplies three times as many target examples for greedy weight fitting."
    )
    add_body_p(
        "Conversely, our negative result on offline priors is unambiguous: because 3-fold OOF error directly registers active target corruptions, blending dataset-agnostic priors (M5, 0.8232) adds no statistical gain (<i>p</i><sub>TOST</sub> < 10<sup>−5</sup>), and static meta-features fail 215 of 216 FDR checks across <i>N</i> = 20. Replacing <i>O</i>(<i>n</i><sup>2</sup>) Platt-calibrated RBF-SVM inside CV with linear or Nyström approximations for <i>N</i> > 50,000 tables is a direct practical optimization."
    )

    # CONCLUSION
    add_heading_1("CONCLUSION")
    add_body_p(
        "This work audited RobustSelect across 20 OpenML tabular benchmarks spanning 1,240 main conditions and 380 stress tests. Temperature-scaled in-situ CV weighting (M3: 0.8243 Macro-F1, 0.8715 accuracy) delivers reliable adaptation without clean validation labels, achieves TOST equivalence with clean-validation Caruana selection (Δ<sub>eq</sub> = ±0.005, <i>p</i><sub>TOST</sub> = 0.0042), significantly outperforms uniform voting, linear CV weighting, Always-RF, and matched-information KNORA-E, and remains competitive under compound, asymmetric label, and MNAR corruptions, while offline historical priors (M5: 0.8232) yield statistical equivalence rather than added improvement."
    )

    # ACKNOWLEDGMENTS
    add_heading_1("ACKNOWLEDGMENTS")
    add_body_p(
        "The authors thank the reviewers for suggestions that shaped the 20-dataset, matched-baseline, equivalence, stress, and runtime extensions. An earlier version of Figure 1 was laid out using OpenAI ChatGPT and redesigned by the authors."
    )

    # REFERENCES
    add_heading_1("REFERENCES")
    refs = [
        '1. S. E. Whang, Y. Roh, H. Song, and J.-G. Lee, “Data collection and quality challenges in deep learning: A data-centric AI perspective,” <i>The VLDB Journal</i>, vol. 32, no. 4, pp. 791–813, 2023, initial overview in IEEE Data Engineering Bulletin, 44(1):11–23, 2021.',
        '2. Y. Fu, D. Wang, H. Xiong, and K. Liu, “Tabular data-centric AI: Challenges, techniques and future perspectives,” in <i>Proceedings of the 33rd ACM International Conference on Information and Knowledge Management (CIKM 2024)</i>. ACM, 2024, pp. 5275–5278.',
        '3. D. Zha, Z. P. Bhat, K.-H. Lai, F. Yang, Z. Jiang, S. Zhong, and X. Hu, “Data-centric artificial intelligence: A survey,” <i>ACM Computing Surveys</i>, vol. 57, no. 5, pp. 1–39, 2025.',
        '4. R. Caruana, A. Niculescu-Mizil, G. Crew, and A. Ksikes, “Ensemble selection from libraries of models,” in <i>Proceedings of the Twenty-First International Conference on Machine Learning (ICML 2004)</i>. ACM, 2004, pp. 18–25.',
        '5. M. Feurer, K. Eggensperger, S. Falkner, M. Lindauer, and F. Hutter, “Auto-sklearn 2.0: Hands-free AutoML via meta-learning,” <i>Journal of Machine Learning Research</i>, vol. 23, no. 261, pp. 1–61, 2022. [Online]. Available: https://jmlr.org/papers/v23/20-1311.html',
        '6. J. R. Rice, “The algorithm selection problem,” <i>Advances in Computers</i>, vol. 15, pp. 65–118, 1976.',
        '7. A. Tornede, L. Gehring, T. Tornede, M. Wever, and E. Hüllermeier, “Algorithm selection on a meta level,” <i>Machine Learning</i>, vol. 112, no. 4, pp. 1297–1341, 2023.',
        '8. T. G. Dietterich, “Ensemble methods in machine learning,” in <i>Proceedings of the First International Workshop on Multiple Classifier Systems (MCS 2000)</i>, ser. Lecture Notes in Computer Science, vol. 1857. Springer, 2000, pp. 1–15.',
        '9. J. Demšar, “Statistical comparisons of classifiers over multiple data sets,” <i>Journal of Machine Learning Research</i>, vol. 7, pp. 1–30, 2006. [Online]. Available: https://www.jmlr.org/papers/v7/demsar06a.html',
        '10. S. García and F. Herrera, “An extension on ‘statistical comparisons of classifiers over multiple data sets’ for all pairwise comparisons,” <i>Journal of Machine Learning Research</i>, vol. 9, pp. 2677–2694, 2008. [Online]. Available: https://www.jmlr.org/papers/v9/garcia08a.html',
        '11. M. H. Jarrahi, A. Memariani, and S. Guha, “The principles of data-centric AI,” <i>Communications of the ACM</i>, vol. 66, no. 8, pp. 84–92, 2023.',
        '12. D. Hendrycks and T. Dietterich, “Benchmarking neural network robustness to common corruptions and perturbations,” in <i>Proceedings of the 7th International Conference on Learning Representations (ICLR 2019)</i>, 2019, pp. 1–16. [Online]. Available: https://openreview.net/forum?id=HJz6tiCqYm',
        '13. B. Erichson, S. H. Lim, W. Xu, F. Utrera, Z. Cao, and M. W. Mahoney, “NoisyMix: Boosting model robustness to common corruptions,” in <i>Proceedings of the 27th International Conference on Artificial Intelligence and Statistics (AISTATS 2024)</i>, ser. Proceedings of Machine Learning Research, vol. 238. PMLR, 2024, pp. 4582–4590. [Online]. Available: https://proceedings.mlr.press/v238/erichson24a.html',
        '14. F. N. Walmsley, G. D. C. Cavalcanti, R. Sabourin, and R. M. O. Cruz, “An investigation into the effects of label noise on dynamic selection algorithms,” <i>Information Fusion</i>, vol. 80, pp. 104–120, 2022.',
        '15. C. Xu, Y. Zhu, P. Zhu, and L. Cui, “Meta-learning-based sample discrimination framework for improving dynamic selection of classifiers under label noise,” <i>Knowledge-Based Systems</i>, vol. 295, p. 111811, 2024.',
        '16. R. M. O. Cruz, L. G. Hafemann, R. Sabourin, and G. D. C. Cavalcanti, “DES-lib: A dynamic ensemble selection library in Python,” <i>Journal of Machine Learning Research</i>, vol. 19, no. 8, pp. 1–5, 2018. [Online]. Available: https://jmlr.org/papers/v19/18-144.html',
        '17. A. H. R. Ko, R. Sabourin, and A. S. Britto Jr., “From dynamic classifier selection to dynamic ensemble selection,” <i>Pattern Recognition</i>, vol. 41, no. 5, pp. 1718–1731, 2008.',
        '18. A. R. S. Parmezan, H. D. Lee, N. Spolaôr, and F. C. Wu, “Automatic recommendation of feature selection algorithms based on dataset characteristics,” <i>Expert Systems with Applications</i>, vol. 185, p. 115589, 2021.',
        '19. S. Uddin and H. Lu, “Dataset meta-level and statistical features affect machine learning performance,” <i>Scientific Reports</i>, vol. 14, no. 1, p. 21473, 2024.',
        '20. L. Li, Y. Wang, Y. Xu, and K.-Y. Lin, “Meta-learning based industrial intelligence of feature nearest algorithm selection framework for classification problems,” <i>Journal of Manufacturing Systems</i>, vol. 62, no. 4, pp. 767–776, 2022.',
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.22)
        p.paragraph_format.first_line_indent = Inches(-0.22)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        add_formatted_runs(p, ref, font_size=8.5)

    out_path = ROOT / "reports" / "manuscript" / "main.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    print(f"Saved editable Word document: {out_path}")


if __name__ == "__main__":
    main()
