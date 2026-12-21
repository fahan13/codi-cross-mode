# build_nb24.py — assemble ../run24_runner.ipynb (../DESIGN24.md). The library-pin cell is run 10b's, the worker and zip cells are run
# 20b's (pointed at run24.py), the shared modules are byte copies of run 20d's. No input has to be attached.
#   python build_nb24.py <run10b/xmode10b_completion.ipynb> <run24/source> <run24 dir>
import json, os, sys
src_nb, code, rdir = sys.argv[1:4]
sys.path.insert(0, code)
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"])
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = [c for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1
pin = dict(pin[0], outputs=[], execution_count=None)
D20 = os.path.join(code, "..", "..", "run20d", "source")
import run24 as R
for n in R.FROZEN24:
    if n not in ("items24.json", "run24.py", "analysis_x24.py"):
        assert open(os.path.join(code, n)).read() == open(os.path.join(D20, n)).read(), f"{n} differs from run 20d's"
FREEZE = R.freeze_hash(code)

HEAD = f"""# Run 24 — how good is simply putting the sheet in the prompt, when the model has room to answer?
The untouched model (no training) answers run 20d's 360 fresh-fact questions and run 22b's 96 notes with the official sheet in its prompt, in four ways that differ from the filed 16-token read: more tokens, a number at once, showing its working, and with only the one sheet line it needs; plus thinking + sheet with a larger budget on the notes. Each is compared with REVERT's filed answers on the same questions. Rules: `DESIGN24.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** nothing to attach. Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 1-1.5 h.

**Send back:** `run24_results.zip` (has the chart `accuracy_vs_cost_24.png`). To resume after a stop, run it again with the stopped version added as an input.
"""

CELL1 = """# CELL 1 — settings (edit nothing) and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run24"
INP = "/kaggle/input"
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run24/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 24 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_24 = "__FREEZE__"
if PREV:                 # resume: finished jobs of the earlier version (only if it ran the same frozen files)
    old = [json.load(open(p)).get("freeze24") for p in glob.glob(PREV[0] + "/results/*.json")]
    assert set(old) <= {FREEZE_24}, "STOP: the attached version ran other files"
    shutil.copytree(f"{PREV[0]}/results", f"{OUT}/results", dirs_exist_ok=True)
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, settings, model download, verify
sys.path.insert(0, OUT)
import run24 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_24)
assert fz == FREEZE_24, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
r = subprocess.run([sys.executable, f"{OUT}/run24.py", "prepare", "--out", OUT], capture_output=True, text=True)
print(r.stdout[-2000:]); print(r.stderr[-3000:] if r.returncode else "")
assert r.returncode == 0, "STOP: prepare failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_24"] = FREEZE_24; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
from huggingface_hub import snapshot_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/run24.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — the table, verdicts and the chart (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x24.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/accuracy_vs_cost_24.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/accuracy_vs_cost_24.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/accuracy_vs_cost_24.png")
"""
src20 = open(os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")).read(); ns = {}
exec("CELL4 = " + src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0], ns); exec("CELL6 = " + src20.split("CELL6 = ")[1].split("\nFILES = ")[0], ns)
CELL4, CELL6 = ns["CELL4"].replace("run20b.py", "run24.py"), ns["CELL6"]
assert "run24.py" in CELL4 and "run20b" not in CELL4 + CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in R.FROZEN24] + [("DESIGN24.md", open(os.path.join(rdir, "DESIGN24.md")).read())]
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True)), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + \
        [wf(n, b) for n, b in NEW] + [code_cell(c) for c in (CELL3, CELL4, CELL5, CELL6)]
out = os.path.join(rdir, "run24_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
