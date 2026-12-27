# ROBUSTSELECT FINAL PRESENTATION: SHARED VISUAL DESIGN SPECIFICATION
**Project:** RobustSelect – Adaptive Model Selection Under Data Quality Variations  
**Institution:** Vishwakarma Institute of Technology (VIT), Pune  
**Department:** Department of Computer Engineering (Academic Year 2026–27)  
**Target Platform:** Gamma AI (16:9 Widescreen Academic Presentation)  

---

## 1. Design Philosophy & Academic Identity

The presentation must project a **rigorous, modern, and mathematically grounded university engineering defense**. It must completely avoid cartoonish illustrations, neon gradients, playful floating bubbles, or generic AI decoration. Every visual element must serve a pedagogical or evidential purpose (data tables, structured workflow boxes, metric scorecards, comparative bar charts, and formal hypothesis test boxes).

---

## 2. Color Palette & Hex Codes

| Role | Color Name | HEX Code | Usage & Application |
| :--- | :--- | :--- | :--- |
| **Primary (Brand)** | VIT Deep Navy | `#002147` | Slide titles, key emphasis headers, primary card headers, major diagram nodes. |
| **Secondary (Accent)** | Academic Gold | `#C5A059` | Subtitles, key metrics, callout borders, focal highlights, badge backgrounds. |
| **Supporting Accent** | Academic Crimson | `#800000` | Critical warnings, limitations, outlier failure badges, degradation alerts. |
| **Background (Canvas)** | Pure Minimal Canvas | `#F8FAFC` | Clean, crisp, distraction-free slide canvas for maximum projector readability. |
| **Card / Surface** | Clean White Card | `#FFFFFF` | Content card containers, table cells, metric containers with subtle 1px border. |
| **Card Border** | Subtle Slate Border | `#E2E8F0` | Structural dividing lines and container outlines. |
| **Text (Primary)** | Deep Slate Charcoal | `#0F172A` | Body text, table data, lead paragraphs (high contrast for classroom projectors). |
| **Text (Secondary)** | Muted Slate | `#475569` | Captions, footnotes, table headers, methodology descriptions, metadata. |
| **Metric / Code** | Monospace Indigo | `#1E1B4B` | Macro-F1 scores, statistical $p$-values, equations, mathematical notation. |

---

## 3. Typography & Hierarchy

- **Title / Heading Font:** `Inter`, `Plus Jakarta Sans`, or `Arial` (Bold, clean sans-serif for high projection clarity).
- **Body / Content Font:** `Inter`, `Roboto`, or `Calibri` (Regular / Medium, 1.4 line height).
- **Type Sizes (Scaled for 16:9 Projection):**
  - Slide Main Titles: **26–30 pt** (Bold, Navy `#002147`)
  - Section Headers / Subtitles: **18–20 pt** (Semi-bold, Slate `#334155`)
  - Card Titles / Table Headers: **14–16 pt** (Bold, Navy or Gold `#C5A059`)
  - Body Text / Bullet Points: **12–14 pt** (Regular, Slate Charcoal `#0F172A`)
  - Captions, Footers & Disclaimers: **10–11 pt** (Muted Slate `#475569`)

---

## 4. Header, Footer & Framing Conventions

Every slide in both decks must follow an identical structural frame:

1. **Top Institutional Breadcrumb (Top Left):**
   `Vishwakarma Institute of Technology (VIT), Pune | Department of Computer Engineering`
2. **Top Institutional Logo Placement (Top Right):**
   Official VIT Logo (Square or horizontal lockup, un-distorted, authentic maroon/navy seal).
3. **Bottom Footer Banner (Spanning Full Width):**
   - **Left:** `B.Tech Final Year Project — Group 2 (2026–27) | Guide: Prof. Nilam Honmane`
   - **Center:** `RobustSelect: Adaptive Model Selection Under Data Quality Variations`
   - **Right:** Slide Counter: `Slide X of 15` (Deck 1 uses `Slide 1 of 15` to `Slide 10 of 15`; Deck 2 uses `Slide 11 of 15` to `Slide 15 of 15`).

---

## 5. UI Elements, Cards & Tables Style

- **Cards & Containers:** White background (`#FFFFFF`), 8px border radius, 1px border (`#E2E8F0`), subtle drop shadow (`0 2px 4px rgba(0, 0, 0, 0.04)`).
- **Tables:**
  - Header row: Navy fill (`#002147`) with crisp white bold text (`#FFFFFF`).
  - Row striping: Alternating `#FFFFFF` and `#F8FAFC`.
  - Cell padding: 10px vertical, 14px horizontal.
  - Numbers: Right-aligned, formatted to 4 decimal places where applicable.
- **Metric Scorecards:** Large bold numbers (28–32 pt) with a gold or navy pill tag and a concise caption below.
- **Workflow & Architecture Diagrams:** Connected horizontal sequence boxes with subtle directional arrows (`→`), clearly separating In-Situ Training, Validation Layer, Knowledge Base Prior, and Test Evaluation.

---

## 6. Two-Part Generation Contract for Gamma AI

Because Gamma AI's free tier allows a maximum of 10 slides per deck:
1. **Part 1 (Prompt 1):** Generates **Slides 1 to 10**. Ends naturally on *Slide 10: Proposed Methodology and Architecture*.
2. **Part 2 (Prompt 2):** Generates **Slides 11 to 15**. It must:
   - Inherit this exact visual specification in full.
   - Begin directly on *Slide 11: Experimental Setup*.
   - Never create a second title slide, agenda, or duplicate abstract.
   - Use slide numbering `Slide 11 of 15` through `Slide 15 of 15`.
   - Maintain identical colors, card borders, table styles, and font sizes so the exported PDF/PPTX can be merged seamlessly into one 15-slide deck.
