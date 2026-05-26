"""
clean_notebook.py
-----------------
Strip execution noise from PINN_Burgers_Equation_Final_Project.ipynb:
  - Set execution_count = null on every code cell
  - Set outputs = [] on every code cell
  - Remove metadata.widgets (widget / tqdm state)
  - Validate that all source and cell_type fields are untouched
  - Validate no forbidden strings remain in the file

Run once; safe to re-run (idempotent).
"""

import json
import subprocess
import sys
import os

NOTEBOOK = "PINN_Burgers_Equation_Final_Project.ipynb"
FORBIDDEN = [
    "application/vnd.jupyter.widget-state+json",
    "image/png",
    "FloatProgressModel",
    "HTMLModel",
    "Adam: 100%",
]

# ── 1. Read ────────────────────────────────────────────────────────────────────
with open(NOTEBOOK, "r", encoding="utf-8") as f:
    nb = json.load(f)

cells = nb["cells"]

# ── 2. Fingerprint (cell_type + source) ────────────────────────────────────────
fingerprint = [(c["cell_type"], c["source"]) for c in cells]

# ── 3. Count what we will remove ───────────────────────────────────────────────
total_outputs_before = sum(len(c.get("outputs", [])) for c in cells if c["cell_type"] == "code")
ec_nonull_before = sum(1 for c in cells if c["cell_type"] == "code" and c.get("execution_count") is not None)
had_widgets = "widgets" in nb.get("metadata", {})

# ── 4. Clean cells ─────────────────────────────────────────────────────────────
code_cells_cleaned = 0
for cell in cells:
    if cell["cell_type"] == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
        code_cells_cleaned += 1

# ── 5. Clean notebook metadata ─────────────────────────────────────────────────
if had_widgets:
    del nb["metadata"]["widgets"]

# ── 6. Write ───────────────────────────────────────────────────────────────────
with open(NOTEBOOK, "w", encoding="utf-8", newline="\n") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
    f.write("\n")  # trailing newline — matches nbformat convention

# ── 7. Validate ────────────────────────────────────────────────────────────────
print("Running validation...")

# 7a. Re-parse — confirms valid JSON
with open(NOTEBOOK, "r", encoding="utf-8") as f:
    raw = f.read()
nb2 = json.loads(raw)

# 7b. Source fingerprint unchanged
cells2 = nb2["cells"]
assert len(cells2) == len(fingerprint), "Cell count changed!"
for i, ((ct_before, src_before), cell_after) in enumerate(zip(fingerprint, cells2)):
    assert cell_after["cell_type"] == ct_before, f"Cell {i}: cell_type changed!"
    assert cell_after["source"] == src_before,   f"Cell {i}: source changed!"
print("  [OK] All cell_type and source fields unchanged")

# 7c. No non-empty outputs
for i, cell in enumerate(cells2):
    if cell["cell_type"] == "code":
        assert cell.get("outputs") == [], f"Cell {i}: outputs not empty!"
print("  [OK] All code cell outputs are []")

# 7d. All execution_counts are null
for i, cell in enumerate(cells2):
    if cell["cell_type"] == "code":
        assert cell.get("execution_count") is None, f"Cell {i}: execution_count not null!"
print("  [OK] All code cell execution_counts are null")

# 7e. No widgets key in metadata
assert "widgets" not in nb2.get("metadata", {}), "metadata.widgets still present!"
print("  [OK] metadata.widgets removed")

# 7f. Forbidden strings absent
for needle in FORBIDDEN:
    assert needle not in raw, f"Forbidden string still present: {needle!r}"
print("  [OK] No forbidden strings in file (widget state, image/png, tqdm artifacts)")

# 7g. Kernelspec intact
ks = nb2["metadata"]["kernelspec"]
assert ks["display_name"] == "PINN Burgers CPU (clean)", f"kernelspec display_name changed: {ks['display_name']}"
assert ks["name"] == "pinn-burgers-cpu",                  f"kernelspec name changed: {ks['name']}"
print("  [OK] kernelspec preserved (PINN Burgers CPU (clean) / pinn-burgers-cpu)")

# ── 8. Summary ─────────────────────────────────────────────────────────────────
size_after = os.path.getsize(NOTEBOOK)
print()
print("=" * 60)
print("CLEAN COMPLETE")
print("=" * 60)
print(f"  Code cells cleaned      : {code_cells_cleaned}")
print(f"  Outputs removed         : {total_outputs_before}")
print(f"  Execution counts nulled : {ec_nonull_before}")
print(f"  metadata.widgets removed: {'yes' if had_widgets else 'no (was absent)'}")
print(f"  Final file size         : {size_after:,} bytes ({size_after/1024:.1f} KB)")
print()

# 7h. Git diff --stat
result = subprocess.run(
    ["git", "diff", "--stat"],
    capture_output=True, text=True
)
print("git diff --stat:")
print(result.stdout or "(no output)")
if result.stderr:
    print("stderr:", result.stderr)
