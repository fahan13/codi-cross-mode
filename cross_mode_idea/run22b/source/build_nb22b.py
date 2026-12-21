# build_nb22b.py — assemble ../run22b_runner.ipynb (DESIGN22b.md). The library-pin cell is run 10b's (via build_nb22.py's helpers),
# the worker and zip cells are run 20b's (as in build_nb22.py); the frozen modules are byte copies of run 22's; notes22b.json,
# bank22b.py, run22b.py and analysis_x22b.py are new. Needs the FINISHED run 22 v2 version attached.
#   python build_nb22b.py <run10b/xmode10b_completion.ipynb> <run22b/source> <run22 source> <run22b dir>
import json, os, sys
src_nb, code, code22, rdir = sys.argv[1:5]
sys.path.insert(0, code)
g = dict(__name__="b22", sys=sys)
argv = sys.argv; sys.argv = ["x", src_nb, code22, os.path.join(code22, "..", "DESIGN22.md"), "/tmp"]
exec(open(os.path.join(code22, "build_nb22.py")).read().split("FILES = R22.FROZEN22")[0], g)
sys.argv = argv
import run22b as RB22
FREEZE = RB22.freeze_hash(code)

HEAD = f"""# Run 22b — the reviewer's baselines (fast or thinking WITH the sheet in the prompt) and 96 held-out notes
Same model, labels and training as run 22 v2. Adds: fast + sheet, thinking, thinking + sheet, the script as a calculator, and a read of every arm on 96 free-written notes that no method trained on; every read is timed. Rules: `DESIGN22b.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 22 v2 version. Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 1.5 h.

**Send back:** `run22b_results.zip` (has the chart `baselines_22b.png`). To resume after a stop, run it again with the stopped run 22b version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 22 v2's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run22b"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run22v2/picks22v2.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one FINISHED run 22 v2 version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 22 v2 output:", REF, "| its results:", sorted(os.listdir(REF + "/results")))
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run22b/items22b.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 22b version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_22B = "__FREEZE__"
if PREV:                 # resume: finished jobs and the prepared inputs of the earlier version
    for sub in ("results", "labels", "ref22v2"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items22b.json"):
        if os.path.exists(f"{PREV[0]}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else [])
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, prepare (reuse run 22 v2's items and labels; add the notes), model download, verify
sys.path.insert(0, OUT)
import run22b as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_22B)
assert fz == FREEZE_22B, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
if not os.path.exists(f"{OUT}/items22b.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run22b.py", "prepare", "--out", OUT, "--ref22", REF], capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, "STOP: reading run 22 v2's output failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_22B"] = FREEZE_22B; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
from huggingface_hub import snapshot_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/run22b.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — the one table (accuracy and time per answer), verdicts and chart (send me report_x22b.txt, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x22b.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/baselines_22b.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/baselines_22b.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/baselines_22b.png")
"""
CELL4 = g["CELL4"].replace("run22.py", "run22b.py")
CELL6 = g["CELL6"]
assert "run22b.py" in CELL4 and "run22.py" not in CELL4 and "zipfile.ZipFile(zb" in CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in RB22.FROZEN22B] + [("DESIGN22b.md", open(os.path.join(rdir, "DESIGN22b.md")).read())]
cells = [g["md_cell"](HEAD), g["code_cell"](CELL1.replace("__FREEZE__", FREEZE)), g["pin"]] + [g["wf"](n, b) for n, b in NEW] + [
    g["code_cell"](CELL3), g["code_cell"](CELL4), g["code_cell"](CELL5), g["code_cell"](CELL6)]
out = os.path.join(rdir, "run22b_runner.ipynb")
json.dump(dict(g["nb"], cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
