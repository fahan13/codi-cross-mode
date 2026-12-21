# build_nb23v2.py — assemble ../run23v2_runner.ipynb (DESIGN23.md + DESIGN23_v2.md), from build_nb23.py. The library-pin cell is
# run 10b's and the worker and zip cells are
# run 20b's (via build_nb22.py's helpers, as build_nb22b.py does); the frozen modules are byte copies of run 22b's; the training
# notes travel as gzip + base64 (notes23_train.b64) so the notebook stays < 1 MB. Needs the FINISHED run 22b version attached.
#   python build_nb23v2.py <run10b/xmode10b_completion.ipynb> <run23/source> <run23 dir>
import json, os, sys
src_nb, code, rdir = sys.argv[1:4]
sys.path.insert(0, code)
g = dict(__name__="b23", sys=sys)
argv = sys.argv; sys.argv = ["x", src_nb, code, os.path.join(rdir, "DESIGN23.md"), "/tmp"]
exec(open(os.path.join(code, "build_nb22.py")).read().split("FILES = R22.FROZEN22")[0], g)
sys.argv = argv
import run23v2 as R23
import bank23 as N
assert open(os.path.join(code, "notes23_train.b64")).read() == N.encode_train(code), "notes23_train.b64 is stale: rebuild it"
FREEZE = R23.freeze_hash(code)

HEAD = f"""# Run 23 v2 — can REVERT's silent fast mode get close to thinking + sheet, at fast-mode cost?
The model's thinking mode, with the dose sheet in its prompt, labels 1,600 varied dose notes once; the fast mode (no working, ~0.07 s per answer) is trained on those labels and read on 144 fresh frozen notes it never saw, next to thinking + sheet itself (~8 s per answer), a placebo, run 22's REVERT and a perfect-label ceiling. A capacity gate stops the notes arms early if even perfect labels cannot teach the fast mode. Rules: `DESIGN23.md` + `DESIGN23_v2.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 22b version (on another account: the dataset made from run22b_output_for_kaggle_dataset.zip). Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 7-8 h (stops after ~2 h on CAPACITY STOP, on purpose).

**Send back:** `run23v2_results.zip` (has the chart `accuracy_vs_cost_23.png`). To resume after a stop, run it again with the stopped run 23 v2 version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 22b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run23v2"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run22b/items22b.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one FINISHED run 22b version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 22b output:", REF, "| its results:", sorted(os.listdir(REF + "/results")))
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run23v2/items23.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 23 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_23 = "__FREEZE__"
if PREV:                 # resume: finished jobs, labels and the prepared inputs of the earlier version
    for sub in ("results", "labels", "ref22b"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items23.json"):
        if os.path.exists(f"{PREV[0]}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else [])
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, prepare (reuse run 22b's items and v2 labels; add the run 23 notes), model download, verify
sys.path.insert(0, OUT)
import run23v2 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_23)
assert fz == FREEZE_23, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
if not os.path.exists(f"{OUT}/items23.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run23v2.py", "prepare", "--out", OUT, "--ref22b", REF], capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, "STOP: reading run 22b's output failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_23"] = FREEZE_23; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
from huggingface_hub import snapshot_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/run23v2.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — the table, verdicts and the accuracy-vs-cost chart (send me report_x23.txt, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x23v2.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/accuracy_vs_cost_23.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/accuracy_vs_cost_23.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/accuracy_vs_cost_23.png")
"""
CELL4 = g["CELL4"].replace("run22.py", "run23v2.py")
CELL6 = g["CELL6"].replace("run22", "run23v2")
assert "run23v2.py" in CELL4 and "run22" not in CELL4 and "zipfile.ZipFile(zb" in CELL6 and "run22" not in CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in R23.FROZEN23V2] + [(n, open(os.path.join(rdir, n)).read()) for n in ("DESIGN23.md", "DESIGN23_v2.md")]
cells = [g["md_cell"](HEAD), g["code_cell"](CELL1.replace("__FREEZE__", FREEZE)), g["pin"]] + [g["wf"](n, b) for n, b in NEW] + [
    g["code_cell"](CELL3), g["code_cell"](CELL4), g["code_cell"](CELL5), g["code_cell"](CELL6)]
out = os.path.join(rdir, "run23v2_runner.ipynb")
json.dump(dict(g["nb"], cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
