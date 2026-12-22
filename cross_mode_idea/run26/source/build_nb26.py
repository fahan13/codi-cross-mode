# build_nb26.py — assemble ../run26_runner.ipynb (DESIGN26.md). The library-pin cell is run 10b's and the worker and zip cells are run 20b's,
# through build_nb22.py's helpers, as build_nb23v2.py does; the modules are written out by the notebook. No data is embedded.
#   python build_nb26.py <run10b/xmode10b_completion.ipynb> <run26/source> <run26 dir>
import json, os, sys
src_nb, code, rdir = sys.argv[1:4]
old = os.path.join(code, "..", "..", "run23", "source")          # build_nb22.py's helpers, from run 23's folder
g = dict(__name__="b26", sys=sys)
argv = sys.argv; sys.argv = ["x", src_nb, old, os.path.join(rdir, "DESIGN26.md"), "/tmp"]
exec(open(os.path.join(old, "build_nb22.py")).read().split("FILES = R22.FROZEN22")[0], g)
sys.argv = argv; sys.path.insert(0, code)
import run26 as R26
FREEZE = R26.freeze_hash(code)

HEAD = f"""# Run 26 — does REVERT's repair harm the model's other skills?
Run 23's repaired model against the untouched one on GSM8K (maths), MMLU (knowledge) and IFEval (following instructions), in fast and thinking mode, with a retrained placebo and an adapter-off check. Rules: `DESIGN26.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 23 version (it holds the three repaired adapters). On another account: the dataset made from `run23_output_for_kaggle_dataset.zip` (no adapters inside, so they are retrained: about 1.6 h more). Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 6 to 7 h.

**Send back:** `run26_results.zip` (has the chart `side_effects_26.png`). To resume after a stop, run it again with the stopped run 26 version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 23's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run26"
SMOKE = False
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run23v2/items23.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one FINISHED run 23 version, or the run 23 dataset (Add Input); found {REF}"
REF = REF[0]; print("run 23 output:", REF, "| its adapters:", sorted(os.listdir(REF + "/adapters")) if os.path.isdir(REF + "/adapters") else "NONE: they will be retrained, about 1.6 h more")
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run26/items26.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 26 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_26 = "__FREEZE__"
if PREV:                 # resume: finished jobs, the retrained adapters and the prepared inputs of the earlier version
    for sub in ("results", "labels", "filed", "adapters"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items26.json", "items23.json"):
        if os.path.exists(f"{PREV[0]}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else [])
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, benchmark downloads (pinned versions), prepare, find the adapters, model download, verify
sys.path.insert(0, OUT)
import run26 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_26)
assert fz == FREEZE_26, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
def step(*a):
    r = subprocess.run([sys.executable, f"{OUT}/run26.py", *a, "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-4000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, f"STOP: {a[0]} failed - send me this output"
if not os.path.exists(f"{OUT}/items26.json") or not os.path.exists(f"{OUT}/config.json"):
    f_mmlu = hf_hub_download(R.MMLU["repo"], R.MMLU["file"], repo_type="dataset", revision=R.MMLU["rev"])
    f_ife = hf_hub_download(R.IFE["repo"], R.IFE["file"], repo_type="dataset", revision=R.IFE["rev"])
    step("prepare", "--ref23", REF, "--mmlu", f_mmlu, "--ifeval", f_ife)
step("adapters", "--inp", INP)
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_26"] = FREEZE_26; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
step("verify")
# the IFEval checker's libraries: only scoring needs them (cell 5), so a problem here does not stop the run
r = subprocess.run(f'{sys.executable} -m pip install -q "nltk>=3.9.1" langdetect immutabledict && cd {OUT} && {sys.executable} -c "import ifeval_instructions_registry, langdetect, ifeval_instructions_util as u; assert u.count_sentences(chr(65)+chr(46)) == 1"', shell=True, capture_output=True, text=True)
print("IFEval checker:", "ready" if r.returncode == 0 else "NOT READY (answers are still saved, scoring can be done later): " + r.stderr[-800:])
"""

CELL5 = """# CELL 5 — the table, verdicts and chart (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x26.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/side_effects_26.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/side_effects_26.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/side_effects_26.png")
"""
CELL4 = g["CELL4"].replace("run22.py", "run26.py")
CELL6 = g["CELL6"].replace("the step-1 adapter states stay", "the adapters stay")
assert "run26.py" in CELL4 and "run22" not in CELL4 and "zipfile.ZipFile(zb" in CELL6 and "run22" not in CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in R26.FROZEN26] + [("DESIGN26.md", open(os.path.join(rdir, "DESIGN26.md")).read())]
cells = [g["md_cell"](HEAD), g["code_cell"](CELL1.replace("__FREEZE__", FREEZE)), g["pin"]] + [g["wf"](n, b) for n, b in NEW] + [
    g["code_cell"](CELL3), g["code_cell"](CELL4), g["code_cell"](CELL5), g["code_cell"](CELL6)]
out = os.path.join(rdir, "run26_runner.ipynb")
json.dump(dict(g["nb"], cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
