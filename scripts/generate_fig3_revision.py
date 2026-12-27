"""Generate crisp 3-panel Figure 3: Severity/Extrapolation, Temperature (tau), and Blending (alpha) Sensitivity."""
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"

ROOT = Path(__file__).resolve().parents[1]
REV_DIR = ROOT / "results" / "revision_experiments"


def main() -> None:
    df_m = pd.read_parquet(REV_DIR / "kb_main_revision.parquet")
    df_s = pd.read_parquet(REV_DIR / "kb_stress_revision.parquet")
    df_ext = df_s[df_s["perturbation"].str.startswith("extrap_")].copy()
    cols = [
        "dataset", "severity", "ref_oracle_f1", "m3_cv_weighted_f1",
        "m5_adaptive_f1", "caruana_oof_f1", "knora_e_oof_f1", "m2_equal_weight_f1"
    ]
    df_traj = pd.concat([df_m[cols], df_ext[cols]], ignore_index=True)
    traj = df_traj.groupby(["severity", "dataset"]).mean().groupby("severity").mean()

    summary = json.loads((REV_DIR / "analysis" / "revision_summary.json").read_text(encoding="utf-8"))
    sens_tau = summary["sensitivities"]["tau"]
    sens_alpha = summary["sensitivities"]["alpha"]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 2.25), dpi=300)

    # Panel (a): Severity & Extrapolation
    sevs = traj.index.tolist()
    ax1.axvspan(0.35, 0.43, color="#FEF3C7", alpha=0.55, label="Extrap. ($s=0.40$)")
    ax1.plot(sevs, traj["ref_oracle_f1"], "k--o", lw=1.5, ms=4, label="Oracle (Upper)")
    ax1.plot(sevs, traj["m3_cv_weighted_f1"], color="#0F766E", marker="s", lw=2.0, ms=4.5, label="M3 (In-Situ CV)")
    ax1.plot(sevs, traj["m5_adaptive_f1"], color="#1E3A8A", marker="^", lw=1.7, ms=4.5, ls="-.", label="M5 (Hybrid)")
    ax1.plot(sevs, traj["caruana_oof_f1"], color="#7C3AED", marker="d", lw=1.4, ms=4, ls=":", label="Caruana-OOF")
    ax1.plot(sevs, traj["knora_e_oof_f1"], color="#DC2626", marker="v", lw=1.4, ms=4, label="KNORA-E-OOF")
    ax1.plot(sevs, traj["m2_equal_weight_f1"], color="#D97706", marker="x", lw=1.4, ms=4.5, label="M2 (Equal)")
    ax1.set_title("(a) Severity & Extrapolation ($N=8$ KB)", fontsize=9.5, weight="bold")
    ax1.set_xlabel("Corruption Severity $s$", fontsize=8.5, weight="bold")
    ax1.set_ylabel("Dataset-Weighted Macro-F1", fontsize=8.5, weight="bold")
    ax1.set_xticks(sevs)
    ax1.set_xticklabels(["0.05", "0.10", "0.20", "0.30", "0.40*"], fontsize=8)
    ax1.set_ylim(0.732, 0.852)
    ax1.grid(True, ls="--", alpha=0.45)
    ax1.legend(fontsize=6.5, loc="lower left", ncol=2, framealpha=0.92)

    # Panel (b): Softmax Temperature tau sensitivity
    taus = [r["tau"] for r in sens_tau]
    x_idx = list(range(len(taus)))
    m3_t = [r["m3_f1"] for r in sens_tau]
    m5_t = [r["m5_f1"] for r in sens_tau]
    ax2.plot(x_idx, m3_t, color="#0F766E", marker="s", lw=2.0, ms=5, label="M3 ($\\alpha=0$)")
    ax2.plot(x_idx, m5_t, color="#1E3A8A", marker="^", lw=1.7, ms=5, ls="--", label="M5 ($\\alpha^*$)")
    ax2.axvline(2, color="#D97706", ls=":", lw=1.5, label="Default $\\tau=0.25$")
    ax2.set_title("(b) Temperature $\\tau$ Sensitivity", fontsize=9.5, weight="bold")
    ax2.set_xlabel("Softmax Temperature $\\tau$", fontsize=8.5, weight="bold")
    ax2.set_ylabel("Macro-F1 (520 Conds)", fontsize=8.5, weight="bold")
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels([str(t) for t in taus], fontsize=8)
    ax2.set_ylim(0.800, 0.816)
    ax2.grid(True, ls="--", alpha=0.45)
    ax2.legend(fontsize=7.2, loc="lower left", framealpha=0.92)
    for xi, yv in zip(x_idx, m3_t):
        ax2.text(xi, yv + 0.0005, f"{yv:.4f}", ha="center", va="bottom", fontsize=6.6, color="#0F766E")

    # Panel (c): Blending alpha sensitivity
    alphas = [r["alpha"] for r in sens_alpha]
    f1_a = [r["f1"] for r in sens_alpha]
    ax3.plot(alphas, f1_a, color="#1E3A8A", marker="o", lw=2.0, ms=5, label="Hybrid Blend")
    ax3.axvline(0.25, color="#D97706", ls=":", lw=1.5, label="LODO $\\alpha^*=0.25$")
    ax3.axhline(0.8121, color="#0F766E", ls="--", lw=1.1, alpha=0.7, label="M3 ($\\alpha=0$)")
    ax3.set_title("(c) Prior Blending $\\alpha$ Sensitivity", fontsize=9.5, weight="bold")
    ax3.set_xlabel("Prior Weight $\\alpha$ (0=CV, 1=Prior)", fontsize=8.5, weight="bold")
    ax3.set_ylabel("Macro-F1 (520 Conds)", fontsize=8.5, weight="bold")
    ax3.set_xticks(alphas)
    ax3.set_xticklabels([f"{a:.2f}" if a in (0.1, 0.25, 0.75) else f"{a:.1f}" for a in alphas], fontsize=7.8)
    ax3.set_ylim(0.800, 0.816)
    ax3.grid(True, ls="--", alpha=0.45)
    ax3.legend(fontsize=7.2, loc="lower left", framealpha=0.92)
    for xv, yv in zip(alphas, f1_a):
        ax3.text(xv, yv + 0.0005, f"{yv:.4f}", ha="center", va="bottom", fontsize=6.6, color="#1E3A8A")

    plt.tight_layout(pad=0.35)
    for out in [
        ROOT / "figures" / "fig3_revision_panels.pdf",
        ROOT / "figures" / "fig3_revision_panels.png",
    ]:
        out.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(out, bbox_inches="tight", dpi=300)
    plt.close()
    print("Generated fig3_revision_panels cleanly.")


if __name__ == "__main__":
    main()
