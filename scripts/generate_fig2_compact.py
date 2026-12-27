"""Generate sleek compact Figure 2 heatmap preserving exact KB degradation values."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"


def main() -> None:
    models = ["Logistic Reg.", "KNN", "Decision Tree", "Random Forest", "SVM (RBF)", "XGBoost"]
    perts = ["Feature Noise", "Label Noise", "MCAR Missing", "Tukey Outliers"]
    # Exact KB Macro-F1 drops (clean - corrupt), rows=models, cols=perts -> transpose to 4x6 for sleek layout
    vals_6x4 = np.array([
        [0.0161, 0.0272, 0.0119, 0.1122],
        [0.0183, 0.0272, 0.0180, 0.1470],
        [0.0181, 0.0619, 0.0267, 0.0262],
        [0.0096, 0.0241, 0.0200, 0.0309],
        [0.0190, 0.0239, 0.0233, 0.1329],
        [0.0065, 0.0311, 0.0197, 0.0195],
    ])
    mat = vals_6x4.T  # shape (4, 6)

    fig, ax = plt.subplots(figsize=(8.2, 2.25), dpi=300)
    im = ax.imshow(mat, cmap="YlOrRd", aspect="auto", vmin=0.0, vmax=0.16)

    ax.set_xticks(np.arange(len(models)))
    ax.set_xticklabels(models, fontsize=8.3, weight="bold")
    ax.set_yticks(np.arange(len(perts)))
    ax.set_yticklabels(perts, fontsize=8.3, weight="bold")

    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            color = "white" if v >= 0.095 else "#111827"
            ax.text(j, i, f"{v:.4f}", ha="center", va="center", fontsize=8.2, weight="bold", color=color)

    ax.set_xticks(np.arange(-0.5, len(models), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(perts), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.026, pad=0.02)
    cbar.ax.tick_params(labelsize=7.5)
    cbar.set_label(r"Macro-F1 Drop ($\Delta$)", fontsize=8.0, weight="bold")
    ax.set_title("Algorithmic Vulnerability Profiles Across Corruption Modalities ($N=8$ KB)", fontsize=9.2, weight="bold", pad=6)

    plt.tight_layout(pad=0.25)
    fig_dir = Path(__file__).resolve().parents[1] / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    for out in [fig_dir / "fig2_vulnerability_heatmap.pdf", fig_dir / "fig2_vulnerability_heatmap.png"]:
        plt.savefig(out, bbox_inches="tight", dpi=300)
    plt.close()
    print("Generated compact Fig 2 cleanly.")


if __name__ == "__main__":
    main()
