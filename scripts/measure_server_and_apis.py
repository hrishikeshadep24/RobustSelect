"""Measure API endpoints and /phase6/weights latency over 50 calls on a real server."""
import subprocess
import time
import urllib.request
import json
import numpy as np
import sys
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PORT = 8011

ENDPOINTS = [
    ("/health", "GET", None),
    ("/api/v1/phase1/state", "GET", None),
    ("/api/v1/phase2/status", "GET", None),
    ("/api/v1/phase3/status", "GET", None),
    ("/api/v1/phase4/summary", "GET", None),
    ("/api/v1/phase4/profiles", "GET", None),
    ("/api/v1/phase5/summary", "GET", None),
    ("/api/v1/phase5/lodo", "GET", None),
    ("/api/v1/phase6/results", "GET", None),
    ("/api/v1/phase7/status", "GET", None),
]

def main():
    print(f"Launching main.py --serve on port {PORT}...")
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{ROOT_DIR / 'backend'};{ROOT_DIR}"
    proc = subprocess.Popen(
        [sys.executable, str(ROOT_DIR / "main.py"), "--serve", "--port", str(PORT)],
        cwd=str(ROOT_DIR),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        # Wait for server
        ready = False
        for _ in range(40):
            time.sleep(0.5)
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                pass

        if not ready:
            print("Failed to start server within 20s")
            sys.exit(1)
        print("Server is UP and HEALTHY.\n")

        print("Testing each page API endpoint:")
        for path, method, body in ENDPOINTS:
            url = f"http://127.0.0.1:{PORT}{path}"
            t0 = time.perf_counter()
            with urllib.request.urlopen(url, timeout=5) as resp:
                elapsed_ms = (time.perf_counter() - t0) * 1000
                status = resp.status
                print(f"  [200 OK] {path:28s} ({elapsed_ms:5.1f} ms)")

        # Measuring /phase6/weights over 50 calls
        weights_url = f"http://127.0.0.1:{PORT}/api/v1/phase6/weights"
        payload = json.dumps({
            "dataset": "wine-quality",
            "perturbation": "feature_noise",
            "severity": 0.05,
            "alpha": 0.25,
            "formula": "linear",
            "prior_source": "global",
            "prior_mode": "agnostic",
        }).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        print("\nWarming up /phase6/weights (5 calls)...")
        for _ in range(5):
            req = urllib.request.Request(weights_url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                resp.read()

        print("Benchmarking /phase6/weights over 50 consecutive calls...")
        latencies = []
        for i in range(50):
            t0 = time.perf_counter()
            req = urllib.request.Request(weights_url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            latencies.append(elapsed_ms)

        lat = np.array(latencies)
        share_above_100 = float(np.mean(lat > 100.0) * 100.0)
        print("\n=== LATENCY RESULTS: /phase6/weights (50 calls) ===")
        print(f"Min Latency:   {np.min(lat):6.2f} ms")
        print(f"Mean Latency:  {np.mean(lat):6.2f} ms")
        print(f"P95 Latency:   {np.percentile(lat, 95):6.2f} ms")
        print(f"Max Latency:   {np.max(lat):6.2f} ms")
        print(f"Share > 100ms: {share_above_100:5.1f}% ({np.sum(lat > 100.0)}/50 calls)")

    finally:
        print("\nShutting down server...")
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()
        print("Server shutdown complete.")

if __name__ == "__main__":
    main()
