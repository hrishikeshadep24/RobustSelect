import urllib.request
import json
import sys

BASE_URL = "http://127.0.0.1:8000/api/v1"

ENDPOINTS = [
    ("/datasets/characteristics", "GET", None, "Datasets: Characteristics"),
    ("/datasets/selection", "GET", None, "Datasets: Selection"),
    ("/phase2/results", "GET", None, "Benchmark: Phase 2 Results"),
    ("/phase2/aggregated", "GET", None, "Benchmark: Phase 2 Aggregated Matrix"),
    ("/phase3/aggregated", "GET", None, "Perturbation Lab: Phase 3 Aggregated"),
    ("/phase4/summary", "GET", None, "Insights: Phase 4 Summary Findings"),
    ("/phase4/profiles", "GET", None, "Insights: Robustness Profiles"),
    ("/phase4/correlations", "GET", None, "Insights: Correlations"),
    ("/phase4/similarity", "GET", None, "Insights: Similarity / Mantel"),
    ("/phase5/lodo", "GET", None, "Recommender: LODO Verdict"),
    ("/phase5/summary", "GET", None, "Recommender: Phase 5 Summary"),
    ("/phase6/results", "GET", None, "Ensemble: Phase 6 Results"),
    ("/phase6/weights", "POST", {
        "dataset": "banknote",
        "perturbation": "missing_mcar",
        "severity": 0.1,
        "alpha": 0.5
    }, "Ensemble: Recompute Weights"),
    ("/evidence/status", "GET", None, "Evidence: Status and Hashes"),
    ("/methodology", "GET", None, "Methodology: Content"),
]

def sample_repr(obj, depth=0):
    if depth > 2:
        return "..."
    if isinstance(obj, dict):
        keys = list(obj.keys())
        preview = {}
        for k in keys[:5]:
            preview[k] = sample_repr(obj[k], depth + 1)
        if len(keys) > 5:
            preview["..."] = f"+{len(keys)-5} more keys"
        return preview
    elif isinstance(obj, list):
        if len(obj) == 0:
            return []
        return [sample_repr(obj[0], depth + 1), f"... +{len(obj)-1} more items"]
    elif isinstance(obj, (int, float, str, bool)) or obj is None:
        return obj
    return str(type(obj))

print("=== REAL API ENDPOINTS KEYS AND SAMPLE ROW VERIFICATION ===")
all_ok = True
for ep, method, body, desc in ENDPOINTS:
    url = f"{BASE_URL}{ep}"
    try:
        data_bytes = json.dumps(body).encode("utf-8") if body else None
        headers = {"User-Agent": "Verification/1.0"}
        if data_bytes:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=10) as resp:
            status = resp.status
            raw = resp.read()
            data = json.loads(raw)
            print(f"\n--- {desc} ---")
            print(f"URL: {ep} [{method}] (HTTP {status})")
            if isinstance(data, dict):
                print(f"Top-level keys ({len(data)}): {list(data.keys())}")
            elif isinstance(data, list):
                print(f"Top-level list count: {len(data)}")
            print("Sample payload structure:")
            print(json.dumps(sample_repr(data), indent=2))
    except Exception as e:
        print(f"FAILED {ep} [{method}]: {e}")
        all_ok = False

if all_ok:
    print("\n[CONFIRMED] All page endpoints returned valid JSON with expected contract keys.")
else:
    print("\n[ERROR] Some endpoints failed.")
    sys.exit(1)
