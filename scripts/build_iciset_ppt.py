"""Build the ICISET-2026 conference presentation directly from the official template.

Strict adherence to ICISET-2026_Presentation_Template_23-24_December.pptx:
- Preserves all slide masters, logos (CESS, Poornima University, COPAL), color theme,
  header/footer banners, and slide numbering across Slides 1-11.
- Populates verified experimental results, formal statistical tests, literature summary,
  architecture flowchart, and plots cleanly without AI boilerplate or text collisions.
"""

import os
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = Path(
    os.environ.get(
        "ICISET_TEMPLATE_PATH",
        str(ROOT / "reports" / "presentation" / "ICISET2026_CameraReady_Slides.pptx"),
    )
)
OUT_PPTX = ROOT / "reports" / "presentation" / "RobustSelect_ICISET2026.pptx"
FIG2_PATH = ROOT / "figures" / "fig2_vulnerability_heatmap.png"
FIG3_PATH = ROOT / "figures" / "fig3_revision_panels.png"

# Official ICISET-2026 Theme Palette
NAVY = RGBColor(0x1B, 0x2A, 0x6B)
CRIMSON = RGBColor(0xB8, 0x32, 0x1F)
FOREST = RGBColor(0x2E, 0x7D, 0x5B)
AMBER = RGBColor(0xB4, 0x76, 0x0A)
INK = RGBColor(0x1A, 0x1A, 0x1A)
SUB_INK = RGBColor(0x33, 0x33, 0x33)
MUTED = RGBColor(0x55, 0x5E, 0x70)
ICE_BLUE = RGBColor(0xEE, 0xF2, 0xFA)
SOFT_GREEN = RGBColor(0xEE, 0xF7, 0xF2)
SOFT_RED = RGBColor(0xFC, 0xF1, 0xEF)
SOFT_GRAY = RGBColor(0xF6, 0xF8, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRID_BORDER = RGBColor(0x9A, 0xA5, 0xC8)
FONT_NAME = "Calibri"


def clear_text_frame(tf):
    """Remove all paragraphs except an empty first paragraph."""
    txBody = tf._txBody
    for p in list(txBody.findall(qn("a:p"))):
        txBody.remove(p)
    txBody.append(parse_xml(f'<a:p xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def set_no_bullet(p):
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buBlip"):
        el = pPr.find(qn(tag))
        if el is not None:
            pPr.remove(el)
    if pPr.find(qn("a:buNone")) is None:
        pPr.append(parse_xml('<a:buNone xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def set_bullet(p, char="•", marL_emu=250000, indent_emu=-250000):
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buNone", "a:buAutoNum", "a:buBlip"):
        el = pPr.find(qn(tag))
        if el is not None:
            pPr.remove(el)
    pPr.set("marL", str(marL_emu))
    pPr.set("indent", str(indent_emu))
    for el in list(pPr.findall(qn("a:buChar"))):
        pPr.remove(el)
    pPr.append(parse_xml(f'<a:buChar xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" char="{char}"/>'))


def add_run(p, text, size=11, bold=False, italic=False, color=INK, sub=False, sup=False):
    r = p.add_run()
    r.text = text
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    if sub:
        r.font._element.set("baseline", "-25000")
    elif sup:
        r.font._element.set("baseline", "30000")
    return r


def add_mixed_runs(p, segments, size=11, default_color=INK):
    """Add rich inline spans: list of dicts or (text, bold, color, sub/sup)."""
    for seg in segments:
        if isinstance(seg, str):
            add_run(p, seg, size=size, color=default_color)
        elif isinstance(seg, tuple):
            text = seg[0]
            bold = seg[1] if len(seg) > 1 else False
            color = seg[2] if len(seg) > 2 and seg[2] is not None else default_color
            script = seg[3] if len(seg) > 3 else None
            add_run(
                p,
                text,
                size=size,
                bold=bold,
                color=color,
                sub=(script == "sub"),
                sup=(script == "sup"),
            )
        elif isinstance(seg, dict):
            add_run(
                p,
                seg["t"],
                size=seg.get("sz", size),
                bold=seg.get("b", False),
                italic=seg.get("i", False),
                color=seg.get("c", default_color),
                sub=seg.get("sub", False),
                sup=seg.get("sup", False),
            )


def set_cell_style(cell, fill_rgb=WHITE, border_rgb=GRID_BORDER, border_pt=0.75, pad=(0.06, 0.04, 0.06, 0.04)):
    """Set uniform cell fill, crisp thin borders, and compact internal margins."""
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(pad[0])
    cell.margin_top = Inches(pad[1])
    cell.margin_right = Inches(pad[2])
    cell.margin_bottom = Inches(pad[3])

    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:solidFill", "a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcPr.findall(qn(tag)):
            tcPr.remove(el)

    w = int(border_pt * 12700)
    hex_b = f"{border_rgb[0]:02X}{border_rgb[1]:02X}{border_rgb[2]:02X}"
    hex_f = f"{fill_rgb[0]:02X}{fill_rgb[1]:02X}{fill_rgb[2]:02X}"
    for side in ("lnL", "lnR", "lnT", "lnB"):
        tcPr.append(
            parse_xml(
                f'<a:{side} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{w}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{hex_b}"/></a:solidFill>'
                f'<a:prstDash val="solid"/></a:{side}>'
            )
        )
    tcPr.append(
        parse_xml(
            f'<a:solidFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:srgbClr val="{hex_f}"/></a:solidFill>'
        )
    )


def add_card(slide, left, top, width, height, fill=WHITE, border=GRID_BORDER, border_w=1.0, accent_color=None):
    """Draw a clean crisp card container (subtle border + optional thin top/left rule)."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(border_w)
    clear_text_frame(box.text_frame)
    if accent_color is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.06), Inches(height))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_color
        bar.line.fill.background()
        clear_text_frame(bar.text_frame)
    return box


def add_textbox(slide, left, top, width, height, anchor=MSO_ANCHOR.TOP, margins=(0.08, 0.06, 0.08, 0.05)):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_top = Inches(margins[1])
    tf.margin_right = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    clear_text_frame(tf)
    return tf


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_slide1(slide):
    """Populate Slide 1 preserving exact template logos, title frame, and all 6 authors."""
    # Find template shapes on Slide 1
    title_shape = None
    author_left = None
    author_right = None
    for sh in slide.shapes:
        if sh.name == "Paper title":
            title_shape = sh
        elif sh.name == "Author block":
            if sh.left.inches < 2.0:
                author_left = sh
            else:
                author_right = sh

    # Paper title & ID
    tf_title = title_shape.text_frame
    tf_title.word_wrap = True
    clear_text_frame(tf_title)
    p0 = tf_title.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.space_after = Pt(6)
    set_no_bullet(p0)
    add_run(p0, "RobustSelect: Adaptive Model Selection Under Data Quality Variations", size=21, bold=True, color=NAVY)

    p1 = tf_title.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    set_no_bullet(p1)
    add_run(p1, "(Paper ID: 314)", size=14, bold=True, color=CRIMSON)

    # Left block: Presenter details & Date of presentation
    author_left.left = Inches(0.40)
    author_left.top = Inches(3.84)
    author_left.width = Inches(4.40)
    author_left.height = Inches(1.28)
    tf_l = author_left.text_frame
    tf_l.word_wrap = True
    tf_l.vertical_anchor = MSO_ANCHOR.MIDDLE
    clear_text_frame(tf_l)

    pl0 = tf_l.paragraphs[0]
    pl0.space_after = Pt(2)
    set_no_bullet(pl0)
    add_run(pl0, "Presenter: Hrishikesh Sanjay Adep", size=16.5, bold=True, color=CRIMSON)

    pl1 = tf_l.add_paragraph()
    pl1.space_after = Pt(2)
    set_no_bullet(pl1)
    add_run(pl1, "Dept. of Computer Engineering, Vishwakarma Institute of Technology, Pune", size=11, bold=True, color=NAVY)

    pl2 = tf_l.add_paragraph()
    pl2.space_after = Pt(4)
    set_no_bullet(pl2)
    add_run(pl2, "Corresponding Author  •  hrishikesh.adep241@vit.edu", size=10.5, bold=False, color=SUB_INK)

    pl3 = tf_l.add_paragraph()
    set_no_bullet(pl3)
    add_run(pl3, "Date of Presentation: 23–24 December 2026", size=11, bold=True, color=FOREST)

    # Right block: Complete 6-author list (including [Third Author Name] placeholder)
    author_right.left = Inches(4.88)
    author_right.top = Inches(3.74)
    author_right.width = Inches(4.74)
    author_right.height = Inches(1.46)
    tf_r = author_right.text_frame
    tf_r.word_wrap = True
    tf_r.vertical_anchor = MSO_ANCHOR.MIDDLE
    clear_text_frame(tf_r)

    pr_hdr = tf_r.paragraphs[0]
    pr_hdr.alignment = PP_ALIGN.RIGHT
    pr_hdr.space_after = Pt(2)
    set_no_bullet(pr_hdr)
    add_run(pr_hdr, "Authors", size=10.5, bold=True, color=NAVY)

    authors = [
        ("1. Nilam Sahebrao Honmane", " (VIT Pune)", True),
        ("2. Hrishikesh Sanjay Adep*", " (VIT Pune)", True),
        ("3. [Third Author Name]", " ([Affiliation])", False),
        ("4. Manjushri Vilas Raut", " (PICT Pune)", True),
        ("5. Ashwini Prakash Kotkar", " ([Affiliation])", True),
        ("6. Rahul Sadashiv Kumbhar", " (TKIET, Warana Univ.)", True),
    ]
    for name, aff, is_real in authors:
        pr = tf_r.add_paragraph()
        pr.alignment = PP_ALIGN.RIGHT
        pr.space_after = Pt(1)
        set_no_bullet(pr)
        add_run(pr, name, size=9.8, bold=True, color=CRIMSON if "*" in name else (NAVY if is_real else MUTED))
        add_run(pr, aff, size=9.3, bold=False, color=SUB_INK if is_real else MUTED)

    set_notes(
        slide,
        "Slide 1: Welcome to Paper 314 — RobustSelect: Adaptive Model Selection Under Data Quality Variations, "
        "presented on behalf of all six co-authors from VIT Pune, PICT Pune, and TKIET Warananagar."
    )


def build_slide2(slide):
    """Slide 2: Introduction — clean scannable left points + empirical callout cards."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.92)
    body_ph.width = Inches(5.35)
    body_ph.height = Inches(4.15)
    tf = body_ph.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    clear_text_frame(tf)

    bullets = [
        (
            [("Tabular Data Rarely Arrives Clean: ", True, NAVY),
             ("Real pipelines face missing entries (MCAR/MNAR), Gaussian sensor noise, Tukey outliers, and mislabeled targets [1–3].", False, INK)],
            [[("Degradation differs sharply across classifier inductive biases [12, 13].", False, SUB_INK)]],
        ),
        (
            [("Why Static Single Models Fail: ", True, NAVY),
             ("Distance and margin models (", False, INK), ("KNN, RBF-SVM, LR", True, CRIMSON),
             (") break under extreme feature outliers, while Decision Trees lose accuracy under label noise.", False, INK)],
            [],
        ),
        (
            [("Validation Bottleneck in Existing Selectors: ", True, NAVY),
             ("Caruana ensemble selection [4] and Dynamic Ensemble Selection (KNORA [17]) routinely assume an uncorrupted holdout set.", False, INK)],
            [],
        ),
        (
            [("Our Focus (RobustSelect): ", True, FOREST),
             ("Adapt soft-voting ensemble weights purely inside corrupted training folds—without any clean validation labels—and audit whether historical priors help.", False, INK)],
            [],
        ),
    ]

    first = True
    for main_segs, subs in bullets:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(6)
        set_bullet(p, "•", 240000, -240000)
        add_mixed_runs(p, main_segs, size=13.5, default_color=INK)
        for sub_segs in subs:
            sp = tf.add_paragraph()
            sp.level = 1
            sp.space_after = Pt(6)
            set_bullet(sp, "◦", 480000, -220000)
            add_mixed_runs(sp, sub_segs, size=12, default_color=SUB_INK)

    # Right Callout 1: Family Vulnerability Snapshot (from Fig 2 KB means)
    add_card(slide, 5.98, 0.96, 3.60, 2.02, fill=ICE_BLUE, border=GRID_BORDER, accent_color=NAVY)
    tf1 = add_textbox(slide, 6.12, 1.02, 3.40, 1.90, margins=(0.06, 0.04, 0.06, 0.04))
    h1 = tf1.paragraphs[0]
    h1.space_after = Pt(5)
    set_no_bullet(h1)
    add_run(h1, "Complementary Failure Modes (N = 8 KB)", size=12.5, bold=True, color=NAVY)

    rows = [
        ("Tukey Outliers (5σ):", " KNN −0.147 | SVM −0.133 | LR −0.112", "  vs XGBoost −0.020"),
        ("Label Noise (Flips):", " DT −0.062 | XGBoost −0.031", "  vs RF −0.024 | SVM −0.024"),
        ("MCAR Missing:", " LR −0.012 | KNN −0.018", "  vs DT −0.027 | SVM −0.023"),
    ]
    for lbl, bad, good in rows:
        pr = tf1.add_paragraph()
        pr.space_after = Pt(4)
        set_bullet(pr, "•", 180000, -180000)
        add_run(pr, lbl, size=10.5, bold=True, color=NAVY)
        add_run(pr, bad, size=10.5, bold=False, color=CRIMSON if "0.147" in bad or "0.062" in bad else INK)
        add_run(pr, good, size=10.5, bold=True, color=FOREST)

    # Right Callout 2: Headline Result Without Clean Holdouts
    add_card(slide, 5.98, 3.16, 3.60, 1.88, fill=SOFT_GREEN, border=RGBColor(0x98, 0xC9, 0xB2), accent_color=FOREST)
    tf2 = add_textbox(slide, 6.12, 3.22, 3.40, 1.76, margins=(0.06, 0.04, 0.06, 0.04))
    h2 = tf2.paragraphs[0]
    h2.space_after = Pt(5)
    set_no_bullet(h2)
    add_run(h2, "Core Empirical Takeaway (20 OpenML Sets)", size=12.5, bold=True, color=FOREST)

    kpoints = [
        [("In-situ CV softmax (", False, INK), ("M3", True, NAVY), (") reaches ", False, INK),
         ("0.8243 Macro-F1", True, FOREST), (" across 1,240 conditions.", False, INK)],
        [("Matches ", False, INK), ("Caruana-CleanVal (0.8230)", True, NAVY),
         (" via TOST equivalence (p = 0.0042) with ", False, INK), ("no clean holdout data", True, CRIMSON), (".", False, INK)],
        [("Adding offline priors (", False, INK), ("M5, 0.8232", True, NAVY), (") adds parity, not gain.", False, INK)],
    ]
    for kp in kpoints:
        pk = tf2.add_paragraph()
        pk.space_after = Pt(4)
        set_bullet(pk, "•", 180000, -180000)
        add_mixed_runs(pk, kp, size=10.8, default_color=INK)

    set_notes(
        slide,
        "Slide 2: Real-world tabular data corrupts classifier families unevenly—KNN and RBF-SVM lose 0.13 to 0.15 Macro-F1 "
        "under Tukey outliers where XGBoost drops only 0.020, whereas Decision Trees degrade worst under label noise. "
        "Most selection methods assume clean validation data; our study asks how well in-situ CV weighting performs without it."
    )


def build_slide3(slide):
    """Slide 3: Problem Description — 2x2 structured problem cards + formulation bar."""
    # Remove default body placeholder text cleanly and hide/reuse it invisibly so layout stays clean
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    cards = [
        (0.45, 0.92, 4.42, 1.56, CRIMSON, "1. Absence of Clean Validation Holdouts",
         [
             [("Standard ensemble selectors fit weights on ", False, INK), ("D", False, INK), ("val", False, INK, "sub"),
              (" ~ P", False, INK), ("clean", False, INK, "sub"), (" [4, 5].", False, INK)],
             [("Under production corruption, internal validation splits share the same artifacts as training data.", False, SUB_INK)],
         ]),
        (5.13, 0.92, 4.42, 1.56, NAVY, "2. Failure of Local Neighborhood DES",
         [
             [("Dynamic selectors (", False, INK), ("KNORA-E / KNORA-U [17]", True, NAVY),
              (") rely on local ", False, INK), ("k\u2011NN", False, INK), (" competence regions.", False, INK)],
             [("Feature noise and outliers distort distances, cutting ", False, INK),
              ("KNORA-E", True, CRIMSON), (" from 0.8143 (clean) to ", False, INK), ("0.8039 (OOF)", True, CRIMSON), (".", False, INK)],
         ]),
        (0.45, 2.62, 4.42, 1.56, AMBER, "3. Discrete Argmax vs. Equal-Voting Tradeoff",
         [
             [("Best Single CV (", False, INK), ("M1: 0.8212", True, NAVY),
              ("): discrete argmax suffers fold-level rank variance under noise [8].", False, INK)],
             [("Equal Weighting (", False, INK), ("M2: 0.8097", True, CRIMSON),
              ("): broken distance learners pollute strong tree models.", False, INK)],
         ]),
        (5.13, 2.62, 4.42, 1.56, FOREST, "4. Unverified Utility of Offline Priors & Meta-Features",
         [
             [("Do dataset-level robustness priors (", False, INK), ("P", False, INK), ("global", False, INK, "sub"),
              (") or static meta-features improve over active fold CV?", False, INK)],
             [("Requires leak-free LODO evaluation, formal equivalence testing, and FDR auditing.", False, SUB_INK)],
         ]),
    ]

    for x, y, w, h, col, title, pts in cards:
        add_card(slide, x, y, w, h, fill=WHITE, border=GRID_BORDER, accent_color=col)
        tf = add_textbox(slide, x + 0.14, y + 0.06, w - 0.22, h - 0.12)
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(5)
        set_no_bullet(p0)
        add_run(p0, title, size=13, bold=True, color=col)
        for segs in pts:
            p = tf.add_paragraph()
            p.space_after = Pt(4)
            set_bullet(p, "•", 190000, -190000)
            add_mixed_runs(p, segs, size=11.5)

    # Bottom Problem Objective Strip
    add_card(slide, 0.45, 4.34, 9.10, 0.74, fill=ICE_BLUE, border=NAVY, border_w=1.0)
    tf_bot = add_textbox(slide, 0.56, 4.38, 8.88, 0.66, anchor=MSO_ANCHOR.MIDDLE)
    pb = tf_bot.paragraphs[0]
    set_no_bullet(pb)
    add_mixed_runs(
        pb,
        [
            ("Formal Goal: ", True, CRIMSON),
            ("Given corrupted ", False, INK),
            ("D", False, INK), ("train", False, INK, "sub"),
            (" ~ P", False, INK), ("corrupt", False, INK, "sub"),
            (" and a 6-model portfolio ", False, INK),
            ("M = {m", False, NAVY), ("1", False, NAVY, "sub"), (",...,m", False, NAVY), ("6", False, NAVY, "sub"), ("}", False, NAVY),
            (", compute weights ", False, INK),
            ("w", True, NAVY),
            (" in-fold (no clean val labels) to maximize test Macro-F1:\n", False, INK),
            ("ŷ = argmax", True, NAVY), ("c", True, NAVY, "sub"),
            (" Σ", True, NAVY), ("m", True, NAVY, "sub"),
            (" w", True, NAVY), ("m", True, NAVY, "sub"),
            (" p", True, NAVY), ("m,c", True, NAVY, "sub"), ("(x).", True, NAVY),
        ],
        size=11.3,
    )

    set_notes(
        slide,
        "Slide 3: Here are the four concrete gaps motivating our study. Standard selectors expect clean validation sets; "
        "KNORA degrades when neighbor coordinates are corrupted; single CV winners have high variance while uniform "
        "ensembles include broken models; and the real value of offline priors vs live CV error remained untested."
    )


def build_slide4(slide):
    """Slide 4: Summary of Reviewed Literature — populate exact 6-col template table cleanly."""
    tbl_shape = [sh for sh in slide.shapes if sh.has_table][0]
    tbl_shape.left = Inches(0.42)
    tbl_shape.top = Inches(0.92)
    tbl_shape.width = Inches(9.16)
    tbl_shape.height = Inches(4.18)
    tbl = tbl_shape.table

    col_widths = [0.52, 1.48, 1.88, 1.48, 1.92, 1.88]
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Inches(w)

    row_heights = [0.46, 0.93, 0.93, 0.93, 0.93]
    for r, h in enumerate(row_heights):
        tbl.rows[r].height = Inches(h)

    rows_data = [
        ["1", "Caruana et al.\n(2004) [4]",
         "Forward greedy ensemble selection with replacement",
         "UCI & KDD benchmarks (e.g., Adult, Covertype)",
         "Optimizes arbitrary metrics from model libraries; curbs overfitting via bagging",
         "Requires clean validation holdouts; untested under corrupted validation splits"],
        ["2", "Ko et al.\n(2008) [17]",
         "Dynamic Ensemble Selection (KNORA-E / KNORA-U)",
         "UCI classification benchmarks & NIST SD19 numerals",
         "Selects locally competent subsets using Oracle k-NN validation competence",
         "Distance-based validation neighborhoods degrade sharply under feature/outlier noise"],
        ["3", "Feurer et al.\n(2022) [5]",
         "Auto-Sklearn 2.0 (Meta-feature-free portfolio + bandit)",
         "208 OpenML meta-sets + 39 AutoML benchmarks",
         "Replaces manual meta-features via portfolios; cuts error up to 4.5× in 10 min",
         "Assumes reliable CV/holdout quality; lacks multi-corruption stress audits"],
        ["4", "Walmsley et al.\n(2022) [14]",
         "Empirical label-noise robustness analysis of DES",
         "UCI classification benchmarks (injected label noise)",
         "Shows mislabeled neighbors corrupt dynamic competence estimation in DES",
         "Evaluates label flips alone; omits MCAR, Tukey outliers, and matched OOF"],
    ]

    for c_idx in range(6):
        set_cell_style(tbl.cell(0, c_idx), fill_rgb=NAVY, border_rgb=GRID_BORDER)
        for p in tbl.cell(0, c_idx).text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for run in p.runs:
                run.font.name = FONT_NAME
                run.font.size = Pt(10.5)
                run.font.bold = True
                run.font.color.rgb = WHITE

    for r_idx, row_vals in enumerate(rows_data, start=1):
        fill = WHITE if r_idx % 2 == 1 else ICE_BLUE
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            set_cell_style(cell, fill_rgb=fill, border_rgb=GRID_BORDER)
            clear_text_frame(cell.text_frame)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT
            set_no_bullet(p)
            add_run(
                p,
                val,
                size=10.0,
                bold=(c_idx in (0, 1)),
                color=NAVY if c_idx == 1 else (CRIMSON if c_idx == 5 else INK),
            )

    set_notes(
        slide,
        "Slide 4: Summary of key foundational studies in ensemble selection, dynamic selection, AutoML meta-learning, "
        "and label-noise robustness—highlighting why clean-validation-free, multi-corruption evaluation under matched OOF is needed."
    )


def build_slide5(slide):
    """Slide 5: Research Objectives — preserve 3 core objectives with structured pillars."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    objectives = [
        ("Objective 1", NAVY, "Develop Leak-Free In-Situ Selection Without Clean Validation Data",
         [
             [("Construct a calibrated 6-family tabular portfolio (", False, INK),
              ("LR, KNN, DT, RF, RBF-SVM, XGBoost", True, NAVY), (") with strictly in-fold imputation, encoding, and scaling.", False, INK)],
             [("Compare pure 3-fold OOF temperature-scaled softmax (", False, INK),
              ("M3, τ = 0.25", True, NAVY), (") against LODO historical-prior blending (", False, INK),
              ("M5, α*", True, FOREST), (").", False, INK)],
         ]),
        ("Objective 2", FOREST, "Benchmark Matched-Information Baselines & Extreme Stress Shifts",
         [
             [("Evaluate ", False, INK), ("20 OpenML tabular benchmarks", True, FOREST),
              (" (8 Knowledge-Base LODO + 12 unseen out-of-domain transfer) across 1,240 primary conditions.", False, INK)],
             [("Place ", False, INK), ("Caruana [4]", True, NAVY), (" and ", False, INK), ("KNORA-E/U [17]", True, NAVY),
              (" on equal footing (", False, INK), ("CorruptVal & 3-fold OOF", True, CRIMSON),
              ("), plus 380 stress runs (40% extrapolation, 4-way compound, asymmetric labels, MNAR).", False, INK)],
         ]),
        ("Objective 3", CRIMSON, "Establish Statistical Equivalence, Meta-Feature Utility, & Runtime Cost",
         [
             [("Test significance via Friedman + Holm-Wilcoxon [9, 10] and formal ", False, INK),
              ("TOST equivalence (Δ", True, CRIMSON), ("eq", True, CRIMSON, "sub"), (" = ±0.005)", True, CRIMSON), (".", False, INK)],
             [("Audit 216 BH-FDR static meta-feature tests across N = 20, sweep hyperparameters (", False, INK),
              ("τ, α, δ", False, INK), ("min", False, INK, "sub"), (", k", False, INK), ("CV", False, INK, "sub"),
              ("), and profile train time, query latency, and RAM.", False, INK)],
         ]),
    ]

    y = 0.94
    for badge_txt, col, title, bullets in objectives:
        add_card(slide, 0.45, y, 9.10, 1.30, fill=WHITE, border=GRID_BORDER)
        # Left numbered pillar badge
        badge = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(y), Inches(1.42), Inches(1.30))
        badge.fill.solid()
        badge.fill.fore_color.rgb = col
        badge.line.fill.background()
        tf_b = badge.text_frame
        tf_b.word_wrap = True
        tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
        clear_text_frame(tf_b)
        pb = tf_b.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        set_no_bullet(pb)
        add_run(pb, badge_txt, size=14.5, bold=True, color=WHITE)

        # Objective content
        tf_c = add_textbox(slide, 1.98, y + 0.06, 7.46, 1.18, anchor=MSO_ANCHOR.MIDDLE)
        p_t = tf_c.paragraphs[0]
        p_t.space_after = Pt(4)
        set_no_bullet(p_t)
        add_run(p_t, title, size=13, bold=True, color=col)
        for segs in bullets:
            p = tf_c.add_paragraph()
            p.space_after = Pt(3)
            set_bullet(p, "•", 190000, -190000)
            add_mixed_runs(p, segs, size=11.3, default_color=INK)

        y += 1.44

    set_notes(
        slide,
        "Slide 5: Three core objectives guide this work: designing leak-free M3 and M5 without clean holdouts, "
        "testing them fairly under matched information plus compound and asymmetric stress shifts across 20 datasets, "
        "and formally checking statistical equivalence, meta-feature value, and single-threaded runtime cost."
    )


def build_slide6(slide):
    """Slide 6: Methodology / Proposed System / Model — preserve template Phase 1-4 flowchart."""
    step_labels = {
        "Step 1 text": ("Phase 1", "Offline LODO Profiling", True),
        "Step 2 text": ("Phase 2", "In-Fold Preprocessing", False),
        "Step 3 text": ("Phase 3", "In-Situ CV Weighting (M3)", True),
        "Step 4 text": ("Phase 4", "Prior Blend & Soft Vote (M5)", False),
    }

    # Adjust top flow box vertical position slightly upward for crisp room below
    for sh in slide.shapes:
        if sh.name.startswith("Step ") and "text" not in sh.name:
            sh.top = Inches(0.88)
            sh.height = Inches(0.86)
        elif sh.name.startswith("Arrow "):
            sh.top = Inches(1.17)
        elif sh.name in step_labels:
            sh.top = Inches(0.88)
            sh.height = Inches(0.86)
            ph_name, sub_name, is_dark = step_labels[sh.name]
            tf = sh.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            clear_text_frame(tf)
            p0 = tf.paragraphs[0]
            p0.alignment = PP_ALIGN.CENTER
            p0.space_after = Pt(2)
            set_no_bullet(p0)
            add_run(p0, ph_name, size=13, bold=True, color=WHITE if is_dark else NAVY)
            p1 = tf.add_paragraph()
            p1.alignment = PP_ALIGN.CENTER
            set_no_bullet(p1)
            add_run(p1, sub_name, size=11.5, bold=True, color=WHITE if is_dark else NAVY)

    # Clear template's Method description placeholder cleanly and replace with 2x2 step cards + formula strip
    for sh in list(slide.shapes):
        if sh.name == "Method description":
            clear_text_frame(sh.text_frame)
            sh.top = Inches(1.80)
            sh.height = Inches(0.1)
            sh.width = Inches(0.1)

    phase_cards = [
        (0.45, 1.86, 4.42, 1.24, NAVY, "Phase 1: Offline LODO Prior Profiling (8 KB Sets)",
         [
             [("Relative Macro-F1 decay: ", False, INK),
              ("δ(m,p,s) = (F", True, NAVY), ("1,clean", True, NAVY, "sub"),
              (" − F", True, NAVY), ("1,corrupt", True, NAVY, "sub"), (") / F", True, NAVY), ("1,clean", True, NAVY, "sub")],
             [("Leave-One-Dataset-Out normalized robustness ", False, INK), ("R(m,d,p)", True, NAVY),
              (" averaged over 7 remaining KB sets → ", False, INK), ("P", True, NAVY), ("global", True, NAVY, "sub"),
              ("(m) at τ = 0.25.", False, INK)],
         ]),
        (5.13, 1.86, 4.42, 1.24, FOREST, "Phase 2: Leak-Free In-Fold Portfolio Pipeline",
         [
             [("Portfolio M (K = 6): ", True, FOREST), ("LR, KNN (k=5), DT (d=10), RF (100), RBF\u2011SVM (3\u2011fold Platt), XGB (100).", False, INK)],
             [("Numeric median/categorical mode imputation, one-hot encoding, and scaling fit ", False, INK),
              ("strictly inside CV folds", True, CRIMSON), (".", False, INK)],
         ]),
        (0.45, 3.22, 4.42, 1.24, NAVY, "Phase 3: In-Situ 3-Fold OOF Weighting (M3)",
         [
             [("Execute 3-fold stratified CV on corrupted D", False, INK), ("train", False, INK, "sub"),
              (" → pooled OOF scores ", False, INK), ("v = [v", True, NAVY), ("1", True, NAVY, "sub"), (",...,v", True, NAVY), ("6", True, NAVY, "sub"), ("]", True, NAVY), (".", False, INK)],
             [("If max(v) − min(v) < 0.01, default ", False, INK), ("1/K", True, CRIMSON),
              ("; else MinMax normalize ṽ", False, INK), ("m", False, INK, "sub"),
              (" and apply softmax ", False, INK), ("v̂", True, NAVY), ("m", True, NAVY, "sub"),
              (" ∝ exp(ṽ", True, NAVY), ("m", True, NAVY, "sub"), ("/τ).", True, NAVY)],
         ]),
        (5.13, 3.22, 4.42, 1.24, CRIMSON, "Phase 4: Prior Blending (M5) & Soft Vote",
         [
             [("Convex combination: ", False, INK),
              ("w", True, CRIMSON), ("M5", True, CRIMSON, "sup"), (" = α* w", True, CRIMSON), ("prior", True, CRIMSON, "sup"),
              (" + (1 − α*) w", True, CRIMSON), ("CV", True, CRIMSON, "sup"),
              (" (nested LODO α* = 0.25; 0.0 on Sonar).", False, INK)],
             [("Soft-vote inference on refit calibrated base models:\n", False, INK),
              ("ŷ = argmax", True, NAVY), ("c", True, NAVY, "sub"), (" Σ", True, NAVY), ("m", True, NAVY, "sub"),
              (" w", True, NAVY), ("m", True, NAVY, "sub"), (" p", True, NAVY), ("m,c", True, NAVY, "sub"), ("(x)", True, NAVY), (".", False, INK)],
         ]),
    ]

    for x, y, w, h, col, title, pts in phase_cards:
        add_card(slide, x, y, w, h, fill=WHITE if col != NAVY else SOFT_GRAY, border=GRID_BORDER, accent_color=col)
        tf = add_textbox(slide, x + 0.12, y + 0.04, w - 0.18, h - 0.08, anchor=MSO_ANCHOR.MIDDLE)
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(4)
        set_no_bullet(p0)
        add_run(p0, title, size=12, bold=True, color=col)
        for segs in pts:
            p = tf.add_paragraph()
            p.space_after = Pt(3)
            set_bullet(p, "•", 170000, -170000)
            add_mixed_runs(p, segs, size=10.5, default_color=INK)

    # Bottom Baseline Comparison Key Strip
    add_card(slide, 0.45, 4.58, 9.10, 0.54, fill=ICE_BLUE, border=GRID_BORDER)
    tf_k = add_textbox(slide, 0.56, 4.61, 8.90, 0.48, anchor=MSO_ANCHOR.MIDDLE)
    pk = tf_k.paragraphs[0]
    set_no_bullet(pk)
    add_mixed_runs(
        pk,
        [
            ("Matched-Info Design: ", True, NAVY),
            ("Caruana (B=20) [4] and KNORA-E/U (k=7) [16, 17] evaluated under ", False, INK),
            ("CleanVal", True, FOREST), (" (20% clean), ", False, INK),
            ("CorruptVal", True, CRIMSON), (" (20% corrupt), and ", False, INK),
            ("OOF", True, NAVY), (" (60% train 3-fold).", False, INK),
        ],
        size=10.8,
    )

    set_notes(
        slide,
        "Slide 6: RobustSelect operates in four structured phases. Stage 1 derives a leak-free LODO prior P_global across "
        "8 KB sets. At inference, Stage 2 fits 3-fold stratified CV inside corrupted D_train with identical Platt-calibrated "
        "SVM pipelines, converts MinMax scores via softmax (tau=0.25) for M3, optionally blends P_global for M5, and outputs a weighted soft vote."
    )


def build_slide7(slide):
    """Slide 7: Experiments Conducted — setup, datasets, scope cards + Fig 2 vulnerability heatmap."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    cols = [
        (0.42, 2.95, NAVY, "Experimental Setup & Tools",
         [
             [("Software: ", True, NAVY), ("Python 3.13.2, scikit-learn 1.9.1, XGBoost 3.4.1, SciPy 1.18.1.", False, INK)],
             [("Runtime Audit: ", True, NAVY), ("Single-threaded (", False, INK), ("n_jobs=1", True, INK), ("), tracemalloc peak RAM on Intel x86-64.", False, INK)],
             [("Portfolio (6): ", True, NAVY), ("LR, KNN, DT, RF, Calibrated RBF-SVM, XGBoost.", False, INK)],
         ]),
        (3.52, 2.98, FOREST, "Datasets & Parameters",
         [
             [("20 OpenML Sets: ", True, FOREST), ("8 KB (diversity-sampled) + 12 Unseen (208–48,842 rows, 2–26 cls).", False, INK)],
             [("Splits: ", True, FOREST), ("60% / 20% / 20% stratified, 5 seeds (seed 42 on Adult, Letter, Bank Mktg).", False, INK)],
             [("Params: ", True, FOREST), ("k", False, INK), ("CV", False, INK, "sub"), (" = 3, τ = 0.25, δ", False, INK), ("min", False, INK, "sub"), (" = 0.01, α* = 0.25.", False, INK)],
         ]),
        (6.65, 2.93, CRIMSON, "Experimental Scope",
         [
             [("Primary: ", True, CRIMSON), ("1,240 conditions across 4 shifts, s ∈ [0.05, 0.30] (520 KB + 720 Unseen).", False, INK)],
             [("Offline + Sweeps: ", True, CRIMSON), ("3,120 KB runs, 280 held-out s (0.15/0.25), 280 k", False, INK), ("CV", False, INK, "sub"), (" sweeps.", False, INK)],
             [("Stress Tests: ", True, CRIMSON), ("380 runs (s = 0.40, 4-way compound, asym. label, 3× MNAR).", False, INK)],
         ]),
    ]

    for x, w, col, heading, pts in cols:
        add_card(slide, x, 0.88, w, 1.92, fill=WHITE, border=GRID_BORDER, accent_color=col)
        tf = add_textbox(slide, x + 0.10, 0.92, w - 0.14, 1.84, anchor=MSO_ANCHOR.TOP)
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(4)
        set_no_bullet(p0)
        add_run(p0, heading, size=11.8, bold=True, color=col)
        for segs in pts:
            p = tf.add_paragraph()
            p.space_after = Pt(3)
            set_bullet(p, "•", 150000, -150000)
            add_mixed_runs(p, segs, size=9.8, default_color=INK)

    # Bottom Figure 2 Vulnerability Heatmap
    add_card(slide, 0.42, 2.88, 9.16, 2.30, fill=WHITE, border=GRID_BORDER)
    # Image aspect = 2497 / 714 = 3.497 -> width = 7.75 in -> height = 2.216 in (leaves clean margin)
    fig_w = 7.80
    fig_h = fig_w / 3.497
    fig_x = 0.42 + (9.16 - fig_w) / 2.0
    slide.shapes.add_picture(str(FIG2_PATH), Inches(fig_x), Inches(2.92), width=Inches(fig_w), height=Inches(fig_h))

    set_notes(
        slide,
        "Slide 7: Experiments span 20 OpenML datasets across 1,240 primary corruption conditions plus 380 stress tests. "
        "The vulnerability heatmap at the bottom confirms orthogonal failure modes: KNN, RBF-SVM, and Logistic Regression "
        "lose 0.11 to 0.15 Macro-F1 on Tukey outliers where tree ensembles remain stable, motivating adaptive weighting."
    )


def build_slide8(slide):
    """Slide 8: Results — compact N=20 Scorecard table + Statistical Validity card + Fig 3 panels."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    # Top Left: Master N=20 Benchmark Scorecard Table (L=0.40, T=0.86, W=5.32, H=2.42)
    rows_n, cols_n = 10, 6
    tbl_shape = slide.shapes.add_table(rows_n, cols_n, Inches(0.40), Inches(0.86), Inches(5.32), Inches(2.42))
    tbl = tbl_shape.table
    t_widths = [1.56, 0.74, 0.74, 0.76, 0.76, 0.76]
    for i, w in enumerate(t_widths):
        tbl.columns[i].width = Inches(w)

    headers = ["Strategy (N=20)", "F1", "Acc.", "Noise", "Outlier", "Label"]
    score_rows = [
        ("Oracle (Ceiling)", "0.8353", "0.8783", "0.8250", "0.8098", "0.8368"),
        ("M3 (In-Situ CV)", "0.8243", "0.8715", "0.8101", "0.7992", "0.8288"),
        ("M5 (Hybrid α*)", "0.8232", "0.8716", "0.8091", "0.7980", "0.8269"),
        ("Caruana-OOF", "0.8238", "0.8715", "0.8077", "0.7966", "0.8266"),
        ("Caruana-CleanVal", "0.8230", "0.8704", "0.8084", "0.7928", "0.8246"),
        ("KNORA-E-CleanVal", "0.8143", "0.8651", "0.8020", "0.7812", "0.8185"),
        ("KNORA-E-OOF", "0.8039", "0.8567", "0.7936", "0.7678", "0.8036"),
        ("Always-XGBoost", "0.8185", "0.8645", "0.8068", "0.7989", "0.8069"),
        ("M2 (Equal Weight)", "0.8097", "0.8650", "0.8000", "0.7751", "0.8129"),
    ]

    tbl.rows[0].height = Inches(0.27)
    for c_i, hdr in enumerate(headers):
        cell = tbl.cell(0, c_i)
        set_cell_style(cell, fill_rgb=NAVY, border_rgb=GRID_BORDER, pad=(0.04, 0.02, 0.04, 0.02))
        clear_text_frame(cell.text_frame)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
        set_no_bullet(p)
        add_run(p, hdr, size=9.2, bold=True, color=WHITE)

    for r_i, row_vals in enumerate(score_rows, start=1):
        tbl.rows[r_i].height = Inches(0.238)
        is_m3 = row_vals[0].startswith("M3")
        is_m5 = row_vals[0].startswith("M5")
        fill = SOFT_GREEN if is_m3 else (ICE_BLUE if is_m5 or r_i % 2 == 0 else WHITE)
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            set_cell_style(cell, fill_rgb=fill, border_rgb=GRID_BORDER, pad=(0.04, 0.01, 0.04, 0.01))
            clear_text_frame(cell.text_frame)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
            set_no_bullet(p)
            col = FOREST if is_m3 else (CRIMSON if "OOF" in row_vals[0] and "KNORA" in row_vals[0] and c_i == 1 else INK)
            add_run(p, val, size=8.9, bold=(is_m3 or c_i == 0 and is_m5), color=col)

    # Top Right: Statistical Validity, Negative Result & Stress Highlights
    add_card(slide, 5.84, 0.86, 3.74, 2.42, fill=WHITE, border=GRID_BORDER, accent_color=NAVY)
    tf_r = add_textbox(slide, 5.96, 0.89, 3.56, 2.36, anchor=MSO_ANCHOR.TOP)
    pr0 = tf_r.paragraphs[0]
    pr0.space_after = Pt(4)
    set_no_bullet(pr0)
    add_run(pr0, "Statistical Validity & Novelty (1,240 + 380 Runs)", size=11.0, bold=True, color=NAVY)

    highlights = [
        [("Friedman (N=20): ", True, NAVY), ("Q = 128.35 (df = 14, p < 10", False, INK), ("−19", False, INK, "sup"), (")", False, INK)],
        [("Holm vs M3: ", True, NAVY), ("Beats M2 & KNORA-E-OOF/Corrupt (", False, INK), ("20/0, p < 10", True, FOREST), ("−4", True, FOREST, "sup"),
         ("), Always-RF (p = 0.0006), Linear-CV (p = 0.0029)", False, INK)],
        [("TOST (±0.005): ", True, FOREST), ("M3 ≈ Caruana-CleanVal (p = 0.0042); M5 ≈ M3 (p < 10", False, INK), ("−5", False, INK, "sup"), (")", False, INK)],
        [("Stress & Audit: ", True, CRIMSON), ("M5 tops 0.15 compound (0.7596); M3 leads 20% asym. label (", False, INK), ("0.7865 vs 0.7586 XGB", True, CRIMSON),
         (") & MNAR (0.8123); ", False, INK), ("215/216", True, NAVY), (" meta-features null", False, INK)],
        [("Cost (Adult): ", True, NAVY), ("513.4s train (2.07× Caruana), 116.2 MB RAM, zero query neighbor lookup", False, INK)],
    ]
    for segs in highlights:
        p = tf_r.add_paragraph()
        p.space_after = Pt(3)
        set_bullet(p, "•", 145000, -145000)
        add_mixed_runs(p, segs, size=9.2, default_color=INK)

    # Bottom Figure 3 Panels: (a) Extrapolation, (b) Tau sweep, (c) Alpha sweep
    add_card(slide, 0.40, 3.35, 9.18, 1.84, fill=WHITE, border=GRID_BORDER)
    # Image aspect = 3710 / 705 = 5.262 -> width = 9.08 in -> height = 1.725 in
    fig3_w = 9.06
    fig3_h = fig3_w / 5.262
    slide.shapes.add_picture(str(FIG3_PATH), Inches(0.46), Inches(3.40), width=Inches(fig3_w), height=Inches(fig3_h))

    set_notes(
        slide,
        "Slide 8: Across all 1,240 conditions on 20 datasets, M3 leads overall at 0.8243 Macro-F1 and establishes "
        "TOST equivalence with clean-validation Caruana without touching clean holdouts. Matched KNORA-E collapses under "
        "OOF noise (20/0 wins for M3), and M3 beats XGBoost by +0.0279 F1 under 20% asymmetric label noise. The bottom panels "
        "show stable tau in [0.10, 0.25] and monotonic degradation as offline prior weight alpha increases."
    )


def build_slide9(slide):
    """Slide 9: Conclusions and Future Scope — two structured balanced academic columns."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    # Left Card: Conclusions
    add_card(slide, 0.45, 0.94, 4.44, 4.14, fill=WHITE, border=GRID_BORDER, accent_color=NAVY)
    tf_c = add_textbox(slide, 0.60, 1.00, 4.18, 4.02, anchor=MSO_ANCHOR.TOP)
    pc0 = tf_c.paragraphs[0]
    pc0.space_after = Pt(8)
    set_no_bullet(pc0)
    add_run(pc0, "Conclusions — Research Summary", size=14.5, bold=True, color=NAVY)

    conclusions = [
        [("Clean-Validation-Free Parity: ", True, NAVY),
         ("In-situ 3-fold OOF softmax weighting (", False, INK), ("M3", True, FOREST),
         (") reaches ", False, INK), ("0.8243 Macro-F1", True, FOREST),
         (" across 20 benchmarks, achieving formal TOST equivalence with privileged ", False, INK),
         ("Caruana-CleanVal", True, NAVY), (" (0.8230, p = 0.0042).", False, INK)],
        [("Robust Against Diverse Shifts: ", True, NAVY),
         ("Temperature scaling (τ = 0.25) suppresses damaged models significantly better than uniform voting (+0.0146), Linear-CV (+0.0023), Always-RF (+0.0108), and matched KNORA-E-OOF (+0.0204).", False, INK)],
        [("Resilience Under Compound & Label Noise: ", True, NAVY),
         ("M5 leads 4-way compound 0.15 (0.7596 vs 0.7550 XGBoost); M3 leads 20% asymmetric label flips (+0.0279 over XGBoost) and 20% MNAR missingness (0.8123).", False, INK)],
        [("Unambiguous Negative Finding: ", True, CRIMSON),
         ("Adding LODO historical priors (", False, INK), ("M5, 0.8232", True, NAVY),
         (") yields statistical equivalence rather than gain (p < 10", False, INK), ("−5", False, INK, "sup"),
         ("), and ", False, INK), ("215/216", True, CRIMSON), (" static meta-feature tests are null.", False, INK)],
    ]
    for segs in conclusions:
        p = tf_c.add_paragraph()
        p.space_after = Pt(7)
        set_bullet(p, "•", 200000, -200000)
        add_mixed_runs(p, segs, size=11.0, default_color=INK)

    # Right Card: Future Scope
    add_card(slide, 5.11, 0.94, 4.44, 4.14, fill=SOFT_GRAY, border=GRID_BORDER, accent_color=FOREST)
    tf_f = add_textbox(slide, 5.26, 1.00, 4.18, 4.02, anchor=MSO_ANCHOR.TOP)
    pf0 = tf_f.paragraphs[0]
    pf0.space_after = Pt(8)
    set_no_bullet(pf0)
    add_run(pf0, "Future Scope", size=14.5, bold=True, color=FOREST)

    future_items = [
        [("Large-N Kernel Substitutes: ", True, FOREST),
         ("Replace O(n", False, INK), ("2", False, INK, "sup"),
         (") Platt-calibrated RBF-SVM inside CV with linear or Nyström approximations to reduce training cost on tables with N > 50,000 rows.", False, INK)],
        [("Noise-Aware Sample Filtering: ", True, FOREST),
         ("Combine clean-sample identification or sample confidence weighting inside CV folds to harden against >30% asymmetric label corruption.", False, INK)],
        [("Distribution & Temporal Drift: ", True, FOREST),
         ("Extend evaluation beyond stochastic table corruptions to covariate shift and non-stationary concept drift across time.", False, INK)],
        [("Adaptive Online Weighting: ", True, FOREST),
         ("Investigate warm-started or incremental OOF scoring to lower the (k", False, INK), ("CV", False, INK, "sub"),
         (" + 1) training pass overhead in streaming AutoML.", False, INK)],
    ]
    for segs in future_items:
        p = tf_f.add_paragraph()
        p.space_after = Pt(7)
        set_bullet(p, "•", 200000, -200000)
        add_mixed_runs(p, segs, size=11.0, default_color=INK)

    set_notes(
        slide,
        "Slide 9: In conclusion, simple 3-fold OOF temperature-scaled weighting achieves clean-validation-grade ensemble "
        "performance directly from corrupted data, rendering global priors and static meta-features redundant. "
        "Future directions focus on fast Nystrom SVM scaling, noise-aware CV pruning, and temporal covariate shifts."
    )


def build_slide10(slide):
    """Slide 10: References — crisp two-column sequential IEEE reference list [1]-[20]."""
    body_ph = [sh for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 107][0]
    clear_text_frame(body_ph.text_frame)
    body_ph.left = Inches(0.45)
    body_ph.top = Inches(0.88)
    body_ph.width = Inches(0.1)
    body_ph.height = Inches(0.1)

    refs_left = [
        "[1] S. E. Whang et al., \"Data collection and quality challenges in deep learning: A data-centric AI perspective,\" VLDB J., 32(4), 791–813, 2023.",
        "[2] Y. Fu et al., \"Tabular data-centric AI: Challenges, techniques and future perspectives,\" Proc. ACM CIKM, 5275–5278, 2024.",
        "[3] D. Zha et al., \"Data-centric artificial intelligence: A survey,\" ACM Comput. Surv., 57(5), 1–39, 2025.",
        "[4] R. Caruana et al., \"Ensemble selection from libraries of models,\" Proc. ICML, 18–25, 2004.",
        "[5] M. Feurer et al., \"Auto-Sklearn 2.0: Hands-free AutoML via meta-learning,\" JMLR, 23(261), 1–61, 2022.",
        "[6] J. R. Rice, \"The algorithm selection problem,\" Adv. Comput., 15, 65–118, 1976.",
        "[7] A. Tornede et al., \"Algorithm selection on a meta level,\" Machine Learning, 112(4), 1297–1341, 2023.",
        "[8] T. G. Dietterich, \"Ensemble methods in machine learning,\" MCS (LNCS 1857), 1–15, 2000.",
        "[9] J. Demšar, \"Statistical comparisons of classifiers over multiple data sets,\" JMLR, 7, 1–30, 2006.",
        "[10] S. García & F. Herrera, \"An extension on 'Statistical comparisons of classifiers...' for pairwise comparisons,\" JMLR, 9, 2677–2694, 2008.",
    ]

    refs_right = [
        "[11] M. H. Jarrahi et al., \"The principles of data-centric AI,\" Commun. ACM, 66(8), 84–92, 2023.",
        "[12] D. Hendrycks & T. Dietterich, \"Benchmarking neural network robustness to common corruptions,\" ICLR, 2019.",
        "[13] B. Erichson et al., \"NoisyMix: Boosting model robustness to common corruptions,\" AISTATS (PMLR 238), 4582–4590, 2024.",
        "[14] F. N. Walmsley et al., \"Effects of label noise on dynamic selection algorithms,\" Inf. Fusion, 80, 104–120, 2022.",
        "[15] C. Xu et al., \"Meta-learning sample discrimination for dynamic selection under label noise,\" Knowl.-Based Syst., 295, 111811, 2024.",
        "[16] R. M. O. Cruz et al., \"DES-lib: A dynamic ensemble selection library in Python,\" JMLR, 19(8), 1–5, 2018.",
        "[17] A. H. R. Ko et al., \"From dynamic classifier selection to dynamic ensemble selection,\" Pattern Recognit., 41(5), 1718–1731, 2008.",
        "[18] A. R. S. Parmezan et al., \"Recommendation of feature selection algorithms via dataset characteristics,\" Expert Syst. Appl., 185, 2021.",
        "[19] S. Uddin & H. Lu, \"Dataset meta-level and statistical features affect ML performance,\" Sci. Rep., 14(1), 21473, 2024.",
        "[20] L. Li et al., \"Meta-learning feature nearest algorithm selection framework,\" J. Manuf. Syst., 62(4), 767–776, 2022.",
    ]

    for x, refs in ((0.42, refs_left), (5.08, refs_right)):
        add_card(slide, x, 0.88, 4.50, 4.26, fill=WHITE, border=GRID_BORDER)
        tf = add_textbox(slide, x + 0.08, 0.92, 4.34, 4.18, anchor=MSO_ANCHOR.TOP, margins=(0.06, 0.04, 0.06, 0.04))
        for i, ref in enumerate(refs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(4.2)
            set_no_bullet(p)
            num_end = ref.index("]") + 1
            add_run(p, ref[:num_end] + " ", size=8.9, bold=True, color=NAVY)
            add_run(p, ref[num_end + 1:], size=8.8, bold=False, color=INK)

    set_notes(
        slide,
        "Slide 10: Complete IEEE numbered references [1]-[20] matching the camera-ready manuscript."
    )


def build_slide11(slide):
    """Slide 11: Thank You — dignified academic closing with Paper ID and contact info."""
    closing = [sh for sh in slide.shapes if sh.name == "Closing"][0]
    closing.left = Inches(0.85)
    closing.top = Inches(1.22)
    closing.width = Inches(8.30)
    closing.height = Inches(3.25)

    # Subtle centered frame matching Slide 1 style
    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.22), Inches(8.30), Inches(3.25))
    frame.fill.solid()
    frame.fill.fore_color.rgb = ICE_BLUE
    frame.line.color.rgb = NAVY
    frame.line.width = Pt(1.25)
    clear_text_frame(frame.text_frame)

    # Move frame behind text box cleanly by populating frame text directly and hiding old Closing box
    closing.left = Inches(0.1)
    closing.top = Inches(0.1)
    closing.width = Inches(0.1)
    closing.height = Inches(0.1)
    clear_text_frame(closing.text_frame)

    tf = frame.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.35)
    tf.margin_right = Inches(0.35)
    clear_text_frame(tf)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.space_after = Pt(10)
    set_no_bullet(p0)
    add_run(p0, "Questions & Discussion", size=28, bold=True, color=CRIMSON)

    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(6)
    set_no_bullet(p1)
    add_run(p1, "Hrishikesh Sanjay Adep  •  hrishikesh.adep241@vit.edu", size=15.5, bold=True, color=NAVY)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(12)
    set_no_bullet(p2)
    add_run(p2, "Department of Computer Engineering, Vishwakarma Institute of Technology, Pune, India", size=12, bold=False, color=SUB_INK)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_after = Pt(6)
    set_no_bullet(p3)
    add_run(p3, "Paper ID: 314  •  ICISET-2026  •  M3 In-Situ CV Weighting (0.8243 Macro-F1 across 20 OpenML Sets)", size=11, bold=True, color=FOREST)

    p4 = tf.add_paragraph()
    p4.alignment = PP_ALIGN.CENTER
    set_no_bullet(p4)
    add_run(p4, "Co-authors: N. S. Honmane, [Third Author Name], M. V. Raut, A. P. Kotkar, R. S. Kumbhar", size=10.2, bold=False, color=MUTED)

    set_notes(
        slide,
        "Slide 11: Thank you for your attention. I would be glad to answer any questions regarding our experimental setup, "
        "equivalence tests, negative findings on offline priors, or runtime profiling."
    )


def main():
    assert TEMPLATE_PATH.exists(), f"Missing template: {TEMPLATE_PATH}"
    assert FIG2_PATH.exists(), f"Missing {FIG2_PATH}"
    assert FIG3_PATH.exists(), f"Missing {FIG3_PATH}"

    prs = Presentation(str(TEMPLATE_PATH))
    assert len(prs.slides) == 11, f"Expected 11 slides in template, found {len(prs.slides)}"

    builders = [
        build_slide1,
        build_slide2,
        build_slide3,
        build_slide4,
        build_slide5,
        build_slide6,
        build_slide7,
        build_slide8,
        build_slide9,
        build_slide10,
        build_slide11,
    ]
    for slide, builder in zip(prs.slides, builders):
        builder(slide)

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
