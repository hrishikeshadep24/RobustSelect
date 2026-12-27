import json
import pandas as pd

with open("data/processed/dataset_characteristics.json") as f:
    chars = json.load(f)
with open("data/processed/dataset_provenance.json") as f:
    prov = json.load(f)

target_datasets = [
    "wine-quality", "mushroom", "churn", "glass", "sonar", 
    "optdigits", "banknote", "car-evaluation", "adult", "letter"
]

print("| Dataset | OpenML ID | License | Rows | Features | Num | Cat | Classes | Imbalance | Missing % | Categorical Only? |")
print("|---|---|---|---|---|---|---|---|---|---|---|")

for d in target_datasets:
    c = chars.get(d, {})
    p = prov.get(d, {})
    src_id = p.get('openml_id') or p.get('dataset_id')
    lic = p.get('license') or "Public / CC (OpenML default)"
    rows = c.get('n_samples') or p.get('n_rows')
    feats = c.get('n_features') or p.get('n_cols')
    n_num = c.get('n_numeric', 0)
    n_cat = c.get('n_categorical', 0)
    n_cls = c.get('n_classes', 0)
    imb = round(float(c.get('imbalance_ratio', 0)), 2)
    miss = round(float(c.get('missing_pct_overall', 0)) * 100, 2)
    cat_only = "YES (N/A for Outliers)" if n_num == 0 else "No"
    print(f"| `{d}` | {src_id} | {lic} | {rows} | {feats} | {n_num} | {n_cat} | {n_cls} | {imb}:1 | {miss}% | {cat_only} |")
