import subprocess

def sh(cmd):
    print(f">>> {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout.strip())
    if r.stderr:
        print("STDERR:", r.stderr.strip())
    print()

files = [
    "config/phase1_state.json",
    "data/processed/dataset_selection.json",
    "data/processed/dataset_characteristics.json",
    "results/phase6/phase6_results.json"
]

for f in files:
    sh(f"git diff d908bc3..2491ce2 -- {f}")
