import json
import time
import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.services.dataset_loader import DATASET_REGISTRY, load_dataset
from app.services.characterization import characterize_dataset, compute_difficulty_proxy
from app.core.config import settings

chars_all = {}
failed = []
print(f"Starting characterization for {len(DATASET_REGISTRY)} candidates...")
t0 = time.time()

for entry in DATASET_REGISTRY:
    name = entry["name"]
    try:
        res = load_dataset(entry)
        if res is None:
            failed.append(name)
            continue
        c = characterize_dataset(res["df"], res["target_col"], name=name)
        p = compute_difficulty_proxy(res["df"], res["target_col"])
        c.update(p)
        c["domain"] = entry.get("domain", "other")
        c["tags"] = entry.get("tags", [])
        chars_all[name] = c
        acc = c.get("proxy_baseline_acc", 0.0)
        print(f"  Loaded {name:20s}: {c['n_samples']} rows, {c['n_features']} cols, baseline acc={acc:.2f}")
    except Exception as e:
        print(f"  Failed {name}: {e}")
        failed.append(name)

print(f"\nCompleted in {time.time()-t0:.1f}s. Loaded: {len(chars_all)}, Failed: {failed}")
out_file = settings.processed_data_dir / "dataset_characteristics.json"
out_file.write_text(json.dumps(chars_all, indent=2, default=str))
print(f"Saved characteristics to {out_file}")
