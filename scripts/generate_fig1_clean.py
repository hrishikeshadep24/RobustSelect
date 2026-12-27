"""Generate crisp, non-overlapping publication vector Figure 1 (RobustSelect Architecture)."""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"


def build_fig1(out_paths: list[Path]) -> None:
    fig, ax = plt.subplots(figsize=(11.4, 3.25), dpi=300)
    ax.set_xlim(0, 114)
    ax.set_ylim(0, 34)
    ax.axis("off")

    navy = "#1E3A8A"
    teal = "#0F766E"
    amber = "#B45309"
    slate = "#334155"

    # Outer Stage 1 banner
    s1_bg = patches.FancyBboxPatch((1.0, 19.2), 112.0, 13.8, boxstyle="round,pad=0.45",
                                   ec=navy, fc="#F8FAFC", lw=1.3, linestyle="--")
    ax.add_patch(s1_bg)
    ax.text(2.5, 31.6, "Stage 1: Offline Robustness Profiling (Leave-One-Dataset-Out Isolation)",
            fontsize=9.0, weight="bold", color=navy, va="center")

    def draw_box(x, y, w, h, title, body, ec, fc, title_color, ls=1.22):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4",
                                     ec=ec, fc=fc, lw=1.35)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.85, title, ha="center", va="top",
                fontsize=8.4, weight="bold", color=title_color)
        ax.text(x + w / 2, y + (h - 2.3) / 2, body, ha="center", va="center",
                fontsize=7.6, color="#1E293B", linespacing=ls)

    draw_box(2.5, 20.2, 31.5, 9.6,
             "Knowledge-Base Profiling",
             "8 Tabular Benchmarks | 4 Corruptions\n(MCAR, Noise, Outliers, Label) x 5 Seeds",
             navy, "#EFF6FF", navy)

    draw_box(38.5, 20.2, 34.5, 9.6,
             "Normalized Degradation",
             "Relative drop $\\delta(m,p,s)$\nMinMax $R(m,d,p)\\in[0,1]$; LODO exclusion",
             navy, "#EFF6FF", navy)

    draw_box(77.5, 20.2, 34.0, 9.6,
             "Global Robustness Prior",
             "$P(m\\mid p)=\\mathrm{softmax}(\\bar{R}(m,p)/\\tau)$\n$P_{\\mathrm{global}}(m)=\\frac{1}{|\\mathcal{P}|}\\Sigma_p P(m\\mid p)$ ($\\tau=0.25$)",
             navy, "#DBEAFE", navy)

    arr = dict(arrowstyle="-|>", lw=1.5, color=navy, mutation_scale=11)
    ax.annotate("", xy=(38.1, 25.0), xytext=(34.4, 25.0), arrowprops=arr)
    ax.annotate("", xy=(77.1, 25.0), xytext=(73.4, 25.0), arrowprops=arr)

    # Outer Stage 2 banner
    s2_bg = patches.FancyBboxPatch((1.0, 1.0), 112.0, 14.8, boxstyle="round,pad=0.45",
                                   ec=teal, fc="#F8FAFC", lw=1.3)
    ax.add_patch(s2_bg)
    ax.text(2.5, 14.5, "Stage 2: Online In-Situ Adaptation (No Clean Validation Labels)",
            fontsize=9.0, weight="bold", color=teal, va="center")

    draw_box(2.5, 2.0, 26.5, 10.6,
             "Target Corrupted Split",
             "$D_{\\mathrm{train}} \\sim P_{\\mathrm{corrupt}}$ (60% split)\nFit 6 models $m_1\\dots m_6$ in-fold",
             slate, "#F1F5F9", slate)

    draw_box(33.0, 2.0, 32.0, 10.6,
             "In-Situ 3-Fold CV (M3)",
             "3-fold CV OOF Macro-F1 $\\mathbf{v}$\n$\\Delta < 0.01 \\Rightarrow 1/K$; else $\\mathrm{softmax}(\\tilde{v}_m/\\tau)$",
             teal, "#CCFBF1", teal)

    draw_box(69.0, 2.0, 26.0, 10.6,
             "Adaptive Blending (M5)",
             "$\\mathbf{w}=\\alpha^* P_{\\mathrm{global}} + (1-\\alpha^*)\\hat{\\mathbf{v}}$\nM3: $\\alpha^*=0$ | M5: $\\alpha^* \\in [0,1]$",
             amber, "#FEF3C7", amber)

    draw_box(98.5, 2.0, 13.0, 10.6,
             "Soft Vote",
             "$\\hat{y}=\\arg\\max_c$\n$\\Sigma_m\\,w_m\\,p_{m,c}(x)$",
             "#0F172A", "#E2E8F0", "#0F172A")

    arr_t = dict(arrowstyle="-|>", lw=1.5, color=teal, mutation_scale=11)
    arr_a = dict(arrowstyle="-|>", lw=1.5, color=amber, mutation_scale=11)
    arr_s = dict(arrowstyle="-|>", lw=1.5, color=slate, mutation_scale=11)

    ax.annotate("", xy=(32.6, 7.3), xytext=(29.4, 7.3), arrowprops=arr_s)
    ax.annotate("", xy=(68.6, 7.3), xytext=(65.4, 7.3), arrowprops=arr_t)
    ax.annotate("", xy=(98.1, 7.3), xytext=(95.4, 7.3), arrowprops=arr_a)

    # Prior feed arrow from Stage 1 down to Stage 2 Adaptive Blending
    ax.annotate(
        "",
        xy=(82.0, 13.0),
        xytext=(94.5, 19.8),
        arrowprops=dict(arrowstyle="-|>", lw=1.6, color=navy,
                        connectionstyle="arc3,rad=-0.12", mutation_scale=12),
    )
    ax.text(89.5, 17.3, "Prior $P_{\\mathrm{global}}$", fontsize=7.6, color=navy, weight="bold",
            va="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))

    plt.tight_layout(pad=0.15)
    for p in out_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(p, bbox_inches="tight", dpi=300)
    plt.close()


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    build_fig1([
        root / "figures" / "fig1_robustselect_architecture.png",
        root / "figures" / "fig1_robustselect_architecture.pdf",
        root / "figures" / "fig1_architecture.pdf",
    ])
    print("Generated crisp Fig 1.")
