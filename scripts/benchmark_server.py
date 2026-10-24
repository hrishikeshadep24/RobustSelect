import urllib.request
import json
import time
import numpy as np

routes = [
    '/', '/datasets', '/benchmark', '/robustness', '/insights',
    '/recommender', '/ensemble', '/evidence', '/method', '/about',
    '/phase/1', '/phase/6', '/phase/7'
]
print("=== ROUTE VERIFICATION ===")
for r in routes:
    try:
        req = urllib.request.Request(f'http://127.0.0.1:8000{r}')
        with urllib.request.urlopen(req, timeout=5) as resp:
            print(f"{r:15} -> {resp.status} (url: {resp.geturl()})")
    except Exception as e:
        print(f"{r:15} -> ERROR: {e}")

print("\n=== LATENCY BENCHMARK (50 calls to /api/v1/phase6/weights) ===")
latencies = []
url = 'http://127.0.0.1:8000/api/v1/phase6/weights'
payload = json.dumps({
    "dataset": "banknote",
    "perturbation": "feature_noise",
    "severity": 0.1,
    "alpha": 0.25
}).encode('utf-8')

for i in range(50):
    t0 = time.perf_counter()
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = resp.read()
    dt = (time.perf_counter() - t0) * 1000.0
    latencies.append(dt)

lat_arr = np.array(latencies)
p95 = np.percentile(lat_arr, 95)
above_100 = np.sum(lat_arr > 100.0)
share_above_100 = (above_100 / len(lat_arr)) * 100.0

print(f"Calls: {len(lat_arr)}")
print(f"Min latency:   {lat_arr.min():.2f} ms")
print(f"Mean latency:  {lat_arr.mean():.2f} ms")
print(f"P95 latency:   {p95:.2f} ms")
print(f"Max latency:   {lat_arr.max():.2f} ms")
print(f"Calls > 100ms: {above_100} / {len(lat_arr)} ({share_above_100:.1f}%)")
