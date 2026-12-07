# -*- coding: utf-8 -*-
# Runner: build the five-factor notebook from builder.py, then execute it in place
# with nbconvert so cell outputs are persisted inside the .ipynb.
import json
import os
import runpy
import subprocess
import sys

ns = runpy.run_path("/tmp/builder.py", run_name="__main__")
out_path = ns["out_path"]
print("RUNNER notebook:", out_path)

r = subprocess.run(
    [sys.executable, "-m", "jupyter", "nbconvert",
     "--to", "notebook", "--execute", "--inplace", out_path],
    capture_output=True, text=True, timeout=900,
)
print("RC:", r.returncode)
print("STDOUT:\n" + r.stdout[-3000:])
print("STDERR:\n" + r.stderr[-3000:])

nb = json.load(open(out_path, encoding="utf-8"))
for ci, cell in enumerate(nb["cells"]):
    for o in cell.get("outputs", []):
        if "text" in o:
            print("--- cell %d output ---" % ci)
            print("".join(o["text"])[-4000:])
print("RUNNER DONE")
