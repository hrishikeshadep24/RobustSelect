import json
from pathlib import Path

def main():
    p = Path("results/phase5/unseen_priors.json")
    assert p.exists(), f"{p} not found"
    data = json.loads(p.read_text(encoding="utf-8"))
    
    print("=== UNSEEN PRIORS JSON KEYS AUDIT ===")
    print("Top-level dataset keys:", list(data.keys()))
    
    for ds in ["adult", "letter"]:
        info = data[ds]
        print(f"\n--- Dataset: {ds} ---")
        print("Keys:", list(info.keys()))
        print("meta_features keys:", list(info["meta_features"].keys()))
        print("nearest_kb_neighbors count:", len(info["nearest_kb_neighbors"]))
        if info["nearest_kb_neighbors"]:
            print("  sample neighbor keys:", list(info["nearest_kb_neighbors"][0].keys()))
            for n in info["nearest_kb_neighbors"]:
                print(f"    neighbor: {n['dataset']} | distance: {n['distance']:.4f} | weight: {n['weight']:.4f}")
        print("ood_guard keys:", list(info["ood_guard"].keys()))
        print(f"  ood_flag: {info['ood_guard']['ood_flag']} | is_ood: {info['ood_guard']['is_ood']}")
        print("chosen_lambda:", info["chosen_lambda"])
        print("perturbation_recommendations keys:", list(info["perturbation_recommendations"].keys()))
        for pert, rec in info["perturbation_recommendations"].items():
            print(f"  [{pert}] top_model: {rec['top_recommended_model']} | confidence: {rec['confidence_label']}")
            print(f"    reason: {rec['confidence_reason'][:120]}...")
            print(f"    ranking: {rec['recommended_ranking']}")
            print(f"    P_blend weights: {rec['P_blend']}")

if __name__ == "__main__":
    main()
