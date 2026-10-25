import json
import sys
from pathlib import Path

# Set UTF-8 output encoding for Windows consoles
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

def main():
    p = Path("results/phase5/lodo_evaluation.json")
    assert p.exists(), f"{p} not found"
    data = json.loads(p.read_text(encoding="utf-8"))
    
    print("=== LODO EVALUATION AUDIT ===")
    print("Top-level keys:", list(data.keys()))
    print("\n--- 1. Per-Fold Results ---")
    for f in data["outer_folds"]:
        ds = f["outer_dataset"]
        lam = f["inner_best_lambda"]
        g = f["P_global_mean_spearman"]
        s = f["P_sim_mean_spearman"]
        b = f["P_blend_mean_spearman"]
        m = max(g, s, b)
        winners = []
        if g == m: winners.append("P_global")
        if s == m: winners.append("P_sim")
        if b == m: winners.append("P_blend")
        w = winners[0] if len(winners) == 1 else "Tie"
        print(f"Fold: {ds:15} | lambda*={lam} | P_global={g:+.4f} | P_sim={s:+.4f} | P_blend={b:+.4f} | Winner={w}")
        
    print("\n--- 2. Overall Comparison Table ---")
    for row in data["comparison_table"]:
        print(f"Method: {row['method']:35} | Spearman rho={row['spearman_rho']:+.4f} | Kendall tau={row['kendall_tau']:+.4f} | Top1={row['top1_hit_rate']:.4f} | Top2={row['top2_hit_rate']:.4f}")
        
    print("\n--- 3. Paired Tests ---")
    for pt in data["paired_tests"]:
        print(f"Comparison: {pt['comparison']}")
        print(f"  Folds won: {pt['folds_won']}")
        print(f"  Mean diff: {pt['mean_difference']:+.4f}")
        print(f"  Wilcoxon stat (W): {pt['wilcoxon_stat']}")
        print(f"  Raw p: {pt['raw_p']:.4f}")
        print(f"  Holm p: {pt['holm_p']:.4f}")
        
    print("\n--- 4. Verdict Text ---")
    print("Verdict:", data["verdict"])

if __name__ == "__main__":
    main()
