"""Capture screenshots of all pages in light and dark mode using Microsoft Edge headless."""
import subprocess
import time
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = ROOT_DIR / "docs" / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not Path(EDGE_PATH).exists():
    EDGE_PATH = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

PAGES = [
    ("home", ""),
    ("phase1", "phase/1"),
    ("phase2", "phase/2"),
    ("phase3", "phase/3"),
    ("phase4", "phase/4"),
    ("phase5", "phase/5"),
    ("phase6", "phase/6"),
    ("phase7", "phase/7"),
]

def main():
    if not Path(EDGE_PATH).exists():
        print(f"Error: Edge not found at {EDGE_PATH}")
        sys.exit(1)

    # 1. Start server in background if not already running
    import urllib.request
    server_proc = None
    try:
        urllib.request.urlopen("http://127.0.0.1:8000/api/v1/phase1/state", timeout=1)
        print("Server is already running on port 8000.")
    except Exception:
        print("Launching server on port 8000...")
        env = os.environ.copy()
        env["PYTHONPATH"] = f"{ROOT_DIR / 'backend'};{ROOT_DIR}"
        server_proc = subprocess.Popen(
            [sys.executable, str(ROOT_DIR / "main.py"), "--serve", "--port", "8000"],
            cwd=str(ROOT_DIR),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        # Wait up to 15s for server to start
        started = False
        for _ in range(30):
            time.sleep(0.5)
            try:
                urllib.request.urlopen("http://127.0.0.1:8000/api/v1/phase1/state", timeout=1)
                started = True
                break
            except Exception:
                pass
        if not started:
            print("Failed to start server")
            if server_proc:
                server_proc.kill()
            sys.exit(1)
        print("Server started successfully.")

    try:
        for name, route in PAGES:
            url = f"http://127.0.0.1:8000/{route}"

            # Light mode
            out_light = SCREENSHOTS_DIR / f"{name}_light.png"
            cmd_light = [
                EDGE_PATH,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1280,840",
                f"--screenshot={out_light}",
                url
            ]
            subprocess.run(cmd_light, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"Saved: {out_light.name} ({out_light.stat().st_size} bytes)")

            # Dark mode (force dark)
            out_dark = SCREENSHOTS_DIR / f"{name}_dark.png"
            cmd_dark = [
                EDGE_PATH,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-dark-mode",
                "--blink-settings=forceDarkModeEnabled=true",
                "--window-size=1280,840",
                f"--screenshot={out_dark}",
                url
            ]
            subprocess.run(cmd_dark, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"Saved: {out_dark.name} ({out_dark.stat().st_size} bytes)")

    finally:
        if server_proc:
            print("Stopping background server...")
            server_proc.terminate()
            try:
                server_proc.wait(timeout=3)
            except Exception:
                server_proc.kill()

if __name__ == "__main__":
    main()
