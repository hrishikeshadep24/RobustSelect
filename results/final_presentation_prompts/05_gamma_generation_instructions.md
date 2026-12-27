# ROBUSTSELECT PRESENTATION: GAMMA AI STEP-BY-STEP GENERATION & MERGING GUIDE
**Project:** RobustSelect – Adaptive Model Selection Under Data Quality Variations  
**Institution:** Vishwakarma Institute of Technology (VIT), Pune  
**Department:** Department of Computer Engineering (Academic Year 2026–27)  

---

## 1. Overview of the Two-Part Strategy

Gamma AI’s free tier limits each generation to **10 cards/slides**. To generate our complete **15-slide capstone project presentation**, we split the generation into two logically complete parts:
- **Part 1:** Generates **Slides 1–10** using `01_gamma_prompt_slides_1_to_10.md`.
- **Part 2:** Generates **Slides 11–15** using `02_gamma_prompt_slides_11_to_15.md`.

Because both prompts enforce the exact same design system (VIT Deep Navy `#002147`, Academic Gold `#C5A059`, minimal white canvas `#F8FAFC`, identical typography, card borders, and institutional header/footer), the two parts look like a single, seamless 15-slide engineering defense deck.

---

## 2. Step-by-Step Generation Instructions

### Step 1: Generate Part 1 (Slides 1 to 10)
1. Log into your account at [gamma.app](https://gamma.app).
2. Click **"Create new"** $\to$ Select **"Paste in text"** (or **"Generate"** $\to$ **"Presentation"**).
3. Set the generation format:
   - **Type:** Presentation
   - **Aspect Ratio:** **16:9 Widescreen**
   - **Number of Cards:** **10 cards**
4. Open [`01_gamma_prompt_slides_1_to_10.md`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/final_presentation_prompts/01_gamma_prompt_slides_1_to_10.md) and copy the entire text inside the code block.
5. Paste it directly into Gamma's text box.
6. When Gamma asks you to pick a theme:
   - Select a clean, modern, academic theme (e.g., **"Navy"**, **"Corporate Clean"**, or **"Modern Minimal"** with dark navy accents and an off-white background).
   - If customizing theme colors, set the Primary color to `#002147` (VIT Navy) and Accent to `#C5A059` (Academic Gold).
7. Click **"Generate"**.
8. Verify that Gamma produces exactly 10 slides matching the slide titles from Title Slide to Methodology.

---

### Step 2: Generate Part 2 (Slides 11 to 15)
1. In your Gamma workspace, click **"Create new"** $\to$ Select **"Paste in text"**.
2. Set the generation format:
   - **Type:** Presentation
   - **Aspect Ratio:** **16:9 Widescreen**
   - **Number of Cards:** **5 cards**
3. Open [`02_gamma_prompt_slides_11_to_15.md`](file:///c:/Users/hrish/Desktop/3rd%20year/1st%20sem/DS/cp/DS_CP/DS_CP/results/final_presentation_prompts/02_gamma_prompt_slides_11_to_15.md) and copy the entire text inside the code block.
4. Paste it directly into Gamma's text box.
5. **Theme Selection:**
   - Choose the **exact same theme** you used for Part 1 (or select **"Use existing deck as theme reference"** if available in your Gamma account).
   - Ensure the background remains `#F8FAFC` and the primary color is `#002147`.
6. Click **"Generate"**.
7. Verify that Gamma begins directly with **Slide 11: Experimental Setup** and finishes with **Slide 15: Conclusion and References** without inserting any extra title or agenda cards.

---

## 3. How to Merge the Two Decks into a Single Presentation

### Option A: Merge in Microsoft PowerPoint (Recommended)
1. In Gamma, open the Part 1 deck $\to$ Click the **Share** menu (top right) $\to$ Select **"Export"** $\to$ **"Export to PowerPoint (.pptx)"**.
2. Open the Part 2 deck $\to$ Click **"Export to PowerPoint (.pptx)"**.
3. Open `Part1.pptx` in Microsoft PowerPoint.
4. Scroll to the bottom of the slide thumbnail list on the left pane (after Slide 10).
5. Click **"New Slide"** dropdown $\to$ Select **"Reuse Slides..."**.
6. Browse and select `Part2.pptx`.
7. Check the box **"Keep source formatting"** $\to$ Click **"Insert All Slides"**.
8. Save the combined file as `RobustSelect_Final_Presentation_Group2.pptx`.

### Option B: Merge as PDF
1. In Gamma, export both decks as **PDF** (`Part1.pdf` and `Part2.pdf`).
2. Use any PDF merger (e.g. Adobe Acrobat, PDFsam, or Python `pypdf`) to combine them into one 15-page document.
3. Because the aspect ratios, fonts, margins, and footers (`Slide 1 of 15` ... `Slide 15 of 15`) are identical, the PDF transitions seamlessly between Slide 10 and Slide 11.

---

## 4. Final Review & Presentation Defense Tips

Before presenting to the examination committee:
1. **Ensure Logo Integrity:** In Slide 1, replace any generic placeholder with the official VIT Pune heraldic logo. Do not recolor or distort it.
2. **Double Check Slide Numbers:** Ensure slide footers read cleanly from `Slide 1 of 15` through `Slide 15 of 15`.
3. **Master the Non-Inferiority Finding:** Expect questions on why M5 (0.8098) does not beat M3 (0.8100). Highlight that this is an honest scientific finding: in-situ cross-validation on corrupted training data is surprisingly robust, and historical meta-learning priors achieve parity without requiring a pristine validation set.
4. **Highlight the Outlier Advantage:** Point the examiners to Slide 12 and Slide 13 showing where RobustSelect excels: under extreme outliers, continuous ensembling achieves 0.7510 vs. KNORA-U's collapse to 0.7295.
