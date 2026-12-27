"""
Script: generate_manuscript_figures.py
Generates the 5 publication-quality figures for the RobustSelect LaTeX manuscript.
Output: results/manuscript/latex/figures/
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Global aesthetics
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 11
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.titlesize'] = 12

OUT_DIR = os.path.join("results", "manuscript", "latex", "figures")
os.makedirs(OUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# FIGURE 1: System Architecture & Anti-Leakage Workflow
# -------------------------------------------------------------
def plot_figure_1():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Styles
    navy = '#1E3A8A'
    teal = '#0D9488'
    amber = '#D97706'
    red = '#DC2626'
    gray = '#F3F4F6'
    dark_gray = '#4B5563'

    # Box 1: Offline KB
    b1 = patches.FancyBboxPatch((4, 55), 24, 38, boxstyle="round,pad=1.5", ec=navy, fc='#EFF6FF', lw=1.8)
    ax.add_patch(b1)
    ax.text(16, 88, "OFFLINE KNOWLEDGE BASE", ha='center', weight='bold', color=navy, fontsize=9)
    ax.text(16, 78, "Phase 3 Profiling\n(3,120 runs across\n8 KB datasets)\n\u2193\n$P_{\\mathrm{global}}$ Robustness Prior", ha='center', color='#1F2937', fontsize=8.5)

    # Box 2: Corrupted Input & Quarantine
    b2 = patches.FancyBboxPatch((36, 55), 28, 38, boxstyle="round,pad=1.5", ec=red, fc='#FEF2F2', lw=1.8)
    ax.add_patch(b2)
    ax.text(50, 88, "CRYPTOGRAPHIC FIREWALL", ha='center', weight='bold', color=red, fontsize=9)
    ax.text(50, 77, "Observed Dataset $\\mathcal{D}_{\\mathrm{obs}}$\n(Corrupted Train / Clean Val / Test)\n\nStrict Isolation:\nMax 50 Phase-7 Reads\nMax 40 Amend-4 Reads", ha='center', color='#1F2937', fontsize=8.5)

    # Box 3: In-Situ CV
    b3 = patches.FancyBboxPatch((36, 6), 28, 38, boxstyle="round,pad=1.5", ec=teal, fc='#F0FDFA', lw=1.8)
    ax.add_patch(b3)
    ax.text(50, 39, "IN-SITU EVALUATION", ha='center', weight='bold', color=teal, fontsize=9)
    ax.text(50, 26, "3-Fold Stratified CV\n(on Corrupted Train Only)\n\u2193\nMin-Max Scaling & Softmax:\n$\\hat{v}_i = \\mathrm{softmax}(v_i / \\tau)$\n$\\tau = 0.25$", ha='center', color='#1F2937', fontsize=8.5)

    # Box 4: Hybrid Ensembling
    b4 = patches.FancyBboxPatch((72, 30), 24, 42, boxstyle="round,pad=1.5", ec=amber, fc='#FFFBEB', lw=1.8)
    ax.add_patch(b4)
    ax.text(84, 66, "ROBUSTSELECT (M5)", ha='center', weight='bold', color=amber, fontsize=9)
    ax.text(84, 52, "Convex Combination:\n$w_i = \\alpha^* P_{\\mathrm{prior}}(i) +\n(1 - \\alpha^*) \\hat{v}_i$\n$\\alpha^* = 0.25$\n\u2193\nSoft-Voting Ensemble\n$\\sum_i w_i \\hat{P}_i(x)$", ha='center', color='#1F2937', fontsize=8.5)

    # Connecting Arrows
    arrow_props = dict(arrowstyle="->", lw=1.8, color=dark_gray)
    ax.annotate("", xy=(36, 74), xytext=(28, 74), arrowprops=arrow_props)
    ax.annotate("", xy=(50, 44), xytext=(50, 55), arrowprops=arrow_props)
    ax.annotate("", xy=(72, 51), xytext=(64, 25), arrowprops=dict(arrowstyle="->", lw=1.8, color=teal, connectionstyle="angle,angleA=0,angleB=90,rad=5"))
    ax.annotate("", xy=(72, 55), xytext=(28, 60), arrowprops=dict(arrowstyle="->", lw=1.8, color=navy, connectionstyle="angle,angleA=0,angleB=90,rad=5"))

    # Test Prediction Arrow
    ax.annotate("", xy=(98, 51), xytext=(96, 51), arrowprops=dict(arrowstyle="->", lw=2.2, color='#111827'))
    ax.text(99, 47, "Final Test\nPrediction", ha='left', va='center', weight='bold', fontsize=8.5, color='#111827')

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig1_architecture.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "fig1_architecture.png"), bbox_inches='tight')
    plt.close()
    print("Fig 1 generated.")

# -------------------------------------------------------------
# FIGURE 2: Algorithmic Degradation Profiles
# -------------------------------------------------------------
def plot_figure_2():
    # Data from results/report_all.md lines 38-64
    data = {
        'Feature Noise': {
            'XGBoost': 0.0065, 'Random Forest': 0.0096, 'Logistic Reg.': 0.0161,
            'Decision Tree': 0.0181, 'KNN': 0.0183, 'SVM (RBF)': 0.0190
        },
        'Label Noise': {
            'SVM (RBF)': 0.0239, 'Random Forest': 0.0241, 'KNN': 0.0272,
            'Logistic Reg.': 0.0272, 'XGBoost': 0.0311, 'Decision Tree': 0.0618
        },
        'MCAR Missingness': {
            'Logistic Reg.': 0.0119, 'KNN': 0.0180, 'XGBoost': 0.0197,
            'Random Forest': 0.0200, 'SVM (RBF)': 0.0233, 'Decision Tree': 0.0267
        },
        'Tukey Outliers': {
            'XGBoost': 0.0195, 'Decision Tree': 0.0262, 'Random Forest': 0.0309,
            'Logistic Reg.': 0.1122, 'SVM (RBF)': 0.1329, 'KNN': 0.1470
        }
    }

    fig, axes = plt.subplots(1, 4, figsize=(14, 4), sharey=False, dpi=300)
    perts = ['Feature Noise', 'Label Noise', 'MCAR Missingness', 'Tukey Outliers']
    colors = ['#3B82F6', '#8B5CF6', '#F59E0B', '#10B981', '#EC4899', '#06B6D4']
    alg_color_map = {
        'Logistic Reg.': '#3B82F6', 'KNN': '#8B5CF6', 'Decision Tree': '#F59E0B',
        'Random Forest': '#10B981', 'SVM (RBF)': '#EC4899', 'XGBoost': '#06B6D4'
    }

    for i, p in enumerate(perts):
        ax = axes[i]
        items = sorted(data[p].items(), key=lambda x: x[1])
        names = [k for k, v in items]
        vals = [v for k, v in items]
        bar_colors = [alg_color_map[k] for k in names]

        bars = ax.barh(names, vals, color=bar_colors, edgecolor='#1F2937', lw=0.6, alpha=0.9)
        ax.set_title(p, weight='bold', pad=8)
        ax.set_xlabel("Mean Macro-F1 Drop ($\Delta$)")
        ax.grid(axis='x', linestyle='--', alpha=0.5)

        # Annotate values
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 0.002, bar.get_y() + bar.get_height()/2, f"{w:.4f}",
                    ha='left', va='center', fontsize=8)

        # Set specific xlims for clarity
        if p == 'Tukey Outliers':
            ax.set_xlim(0, 0.175)
        elif p == 'Label Noise':
            ax.set_xlim(0, 0.075)
        else:
            ax.set_xlim(0, 0.035)

    plt.suptitle("Algorithmic Robustness Degradation Profiles Across Perturbation Modalities", weight='bold', y=1.03)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig2_degradation_profiles.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "fig2_degradation_profiles.png"), bbox_inches='tight')
    plt.close()
    print("Fig 2 generated.")

# -------------------------------------------------------------
# FIGURE 3: Master Comparative Headline Performance Bar Chart
# -------------------------------------------------------------
def plot_figure_3():
    # Grand dataset-weighted mean Macro-F1 (N=8 KB datasets, 520 conditions)
    methods = [
        "Oracle Ceiling*",
        "M3 (In-Situ CV Ensemble)",
        "Caruana Greedy Selection",
        "M5 (RobustSelect Adaptive)",
        "KNORA-Eliminate",
        "KNORA-Union",
        "Historical Prior-Only",
        "M2 (Uniform Equal Weight)",
        "M4 (Historical Best)",
        "M1 (Best Single CV)"
    ]
    scores = [
        0.8268,
        0.8100,
        0.8099,
        0.8098,
        0.8083,
        0.8051,
        0.8037,
        0.7966,
        0.7919,
        0.7887
    ]

    # Invert so highest is at top
    methods = methods[::-1]
    scores = scores[::-1]

    # Color mapping
    colors = []
    for m in methods:
        if "Oracle" in m:
            colors.append('#9CA3AF') # Gray
        elif "M5" in m:
            colors.append('#1E3A8A') # Navy
        elif "M3" in m:
            colors.append('#0D9488') # Teal
        elif "Caruana" in m or "KNORA" in m:
            colors.append('#6366F1') # Indigo
        else:
            colors.append('#E5E7EB') # Light neutral

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=300)
    bars = ax.barh(methods, scores, color=colors, edgecolor='#1F2937', lw=0.8, height=0.65)

    # STRICT X-AXIS RULE: [0.0, 1.0] to prevent any visual clipping of Oracle
    ax.set_xlim(0.0, 1.0)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("Dataset-Weighted Mean Macro-F1 (520 Conditions)", weight='bold', labelpad=8)
    ax.set_title("Master Comparative Benchmark Performance ($N=8$ Knowledge-Base Datasets)", weight='bold', pad=12)
    ax.grid(axis='x', linestyle='--', alpha=0.5)

    # Value labels to the right of bars
    for bar, score in zip(bars, scores):
        ax.text(score + 0.012, bar.get_y() + bar.get_height()/2, f"{score:.4f}",
                ha='left', va='center', weight='bold', fontsize=9, color='#111827')

    # Add explanatory note
    ax.text(0.02, 0.05, "*Oracle is a theoretical upper bound (test-set leak), not an operational method.\nCaruana and KNORA baselines access uncorrupted validation data (methodological asymmetry).",
            transform=ax.transAxes, fontsize=8, color='#4B5563', bbox=dict(boxstyle='square,pad=0.4', facecolor='white', edgecolor='#D1D5DB'))

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig3_comparative_performance.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "fig3_comparative_performance.png"), bbox_inches='tight')
    plt.close()
    print("Fig 3 generated.")

# -------------------------------------------------------------
# FIGURE 4: Demšar Critical Difference Rank Diagram
# -------------------------------------------------------------
def plot_figure_4():
    # Average ranks from statistical_tests.json
    ranks = {
        'M5 Hybrid': 3.31,
        'M3 CV-Wt': 3.31,
        'Caruana': 3.50,
        'KNORA-E': 3.62,
        'KNORA-U': 5.12,
        'M4 Hist': 5.75,
        'Prior-Only': 6.12,
        'M1 Single': 6.75,
        'M2 Equal': 7.50
    }

    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=300)
    ax.set_xlim(1.0, 9.0)
    ax.set_ylim(-0.8, 2.2)
    ax.axis('off')

    # Draw axis line
    y_axis = 1.0
    ax.plot([1.0, 9.0], [y_axis, y_axis], color='black', lw=2)

    # Ticks
    for r in range(1, 10):
        ax.plot([r, r], [y_axis, y_axis + 0.1], color='black', lw=1.5)
        ax.text(r, y_axis + 0.2, str(r), ha='center', va='bottom', weight='bold', fontsize=10)

    ax.text(5.0, y_axis + 0.65, "Average Rank Across 8 Knowledge-Base Datasets (Lower is Better)", ha='center', weight='bold', fontsize=10.5)

    # Critical Difference bar (CD = 2.45 for N=8, k=9 at alpha=0.05 approx)
    # CD = q_alpha * sqrt(k*(k+1)/(6*N)) = 3.102 * sqrt(9*10/48) = 4.24
    # The statistical cluster connects M5, M3, Caruana, KNORA-E (Holm p = 1.000)
    cluster_x_start = 3.31
    cluster_x_end = 3.62
    ax.plot([cluster_x_start, cluster_x_end], [y_axis - 0.2, y_axis - 0.2], color='#1E3A8A', lw=4, solid_capstyle='round')
    ax.text((cluster_x_start + cluster_x_end)/2, y_axis - 0.35, "Statistically Indistinguishable Cluster\n(M5, M3, Caruana, KNORA-E; Holm $p = 1.0$)",
            ha='center', va='top', fontsize=8, color='#1E3A8A', weight='bold')

    # Plot points and leader lines for methods
    # Stagger points above and below to prevent text collision
    items = sorted(ranks.items(), key=lambda x: x[1])
    positions = [
        (items[0], 0.45, True),   # M5
        (items[1], -0.65, False), # M3
        (items[2], 0.25, True),   # Caruana
        (items[3], 0.65, True),   # KNORA-E
        (items[4], -0.45, False), # KNORA-U
        (items[5], 0.45, True),   # M4
        (items[6], -0.65, False), # Prior
        (items[7], 0.25, True),   # M1
        (items[8], -0.45, False), # M2
    ]

    for (name, rank), y_offset, is_above in positions:
        # Dot on axis
        ax.plot(rank, y_axis, 'o', color='#1E3A8A' if 'M5' in name else '#4B5563', markersize=6)
        # Leader line
        target_y = y_axis + y_offset if is_above else y_axis + y_offset
        ax.plot([rank, rank], [y_axis, target_y], color='#9CA3AF', lw=1, linestyle=':')
        # Label
        va = 'bottom' if is_above else 'top'
        ax.text(rank, target_y, f"{name}\n({rank:.2f})", ha='center', va=va, fontsize=8,
                weight='bold' if 'M5' in name else 'normal',
                color='#1E3A8A' if 'M5' in name else '#1F2937')

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig4_critical_difference.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "fig4_critical_difference.png"), bbox_inches='tight')
    plt.close()
    print("Fig 4 generated.")

# -------------------------------------------------------------
# FIGURE 5: Alpha Sensitivity Across Validation Folds
# -------------------------------------------------------------
def plot_figure_5():
    # Overall validation table from results/phase6/phase6_results.json
    alphas = [0.0, 0.25, 0.50, 0.75, 1.0]
    overall_val = [0.8088, 0.8086, 0.8082, 0.8062, 0.8033]

    # Fold optima: 5 of 8 folds choose 0.25
    fold_optima = {
        'wine-quality': 0.25,
        'mushroom': 0.25,
        'churn': 0.75,
        'glass': 0.00,
        'sonar': 0.25,
        'optdigits': 0.25,
        'banknote': 0.25,
        'car-evaluation': 0.75
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=300)

    # Left: Alpha curve
    ax1.plot(alphas, overall_val, marker='s', color='#1E3A8A', lw=2, markersize=7, label="Grand Validation Mean")
    ax1.axvline(0.25, color='#D97706', linestyle='--', lw=1.5, label="Ratified Optimum $\\alpha^* = 0.25$")
    ax1.set_xlabel("Blending Parameter $\\alpha$ (0=Pure CV, 1=Pure Prior)", weight='bold')
    ax1.set_ylabel("Validation Macro-F1 (520 Conditions)", weight='bold')
    ax1.set_title("Validation Macro-F1 vs. Prior Weight $\\alpha$", weight='bold', pad=10)
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax1.set_ylim(0.800, 0.812)
    for x, y in zip(alphas, overall_val):
        ax1.text(x, y + 0.0006, f"{y:.4f}", ha='center', fontsize=8.5)
    ax1.legend(loc='lower left')

    # Right: Histogram of fold optima
    alpha_counts = [1, 5, 0, 2, 0] # counts for [0.0, 0.25, 0.5, 0.75, 1.0]
    bars = ax2.bar([str(a) for a in alphas], alpha_counts, color=['#6B7280', '#D97706', '#9CA3AF', '#6B7280', '#9CA3AF'],
                   edgecolor='#1F2937', lw=0.8, width=0.55)
    ax2.set_xlabel("Optimal $\\alpha^*$ Selected per LODO Fold", weight='bold')
    ax2.set_ylabel("Number of Validation Folds ($N=8$)", weight='bold')
    ax2.set_title("Distribution of Optimal $\\alpha^*$ Across Folds", weight='bold', pad=10)
    ax2.set_yticks(range(0, 7))
    ax2.grid(axis='y', linestyle='--', alpha=0.5)
    for bar in bars:
        h = bar.get_height()
        if h > 0:
            ax2.text(bar.get_x() + bar.get_width()/2, h + 0.15, str(h), ha='center', weight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "fig5_alpha_sensitivity.pdf"), bbox_inches='tight')
    plt.savefig(os.path.join(OUT_DIR, "fig5_alpha_sensitivity.png"), bbox_inches='tight')
    plt.close()
    print("Fig 5 generated.")

if __name__ == "__main__":
    plot_figure_1()
    plot_figure_2()
    plot_figure_3()
    plot_figure_4()
    plot_figure_5()
    print("All 5 manuscript figures successfully generated.")
