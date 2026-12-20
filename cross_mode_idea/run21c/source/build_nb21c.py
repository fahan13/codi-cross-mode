# build_nb21c.py — assemble run21c_runner.ipynb (the head-to-head: script labels vs REVERT). The library-pin cell is copied VERBATIM from run 10b's
# completion notebook; run 20b's frozen modules are byte copies; run21c.py and analysis_x21c.py are new. The notebook needs the
# FINISHED run 20b version attached as an input (its items, untouched-model labels and arms are reused).
#   python build_nb21c.py <run10b/xmode10b_completion.ipynb> <run21c/source> <run21c/DESIGN21c.md> <out dir>
import json, sys, os
src_nb, code, design, outdir = sys.argv[1:5]
sys.path.insert(0, code)
nb = json.load(open(src_nb)); cs = nb["cells"]
text = lambda c: "".join(c["source"])
def find(prefix):
    hits = [c for c in cs if text(c).startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits)); return hits[0]
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = find("# CELL 2")
assert text(find("%%writefile {OUT}/qmodel.py\n")).split("\n", 1)[1] == open(os.path.join(code, "qmodel.py")).read(), "qmodel.py differs from run 10b's"
import run21c as R21
FREEZE = R21.freeze_hash(code)
MC = R21.MC

HEAD = f"""# Run 21c — head-to-head: REVERT vs script labels (and the other baselines) on the same items
"Why REVERT, can't you just script it?": the fast mode trained on SCRIPT labels (the answer key that sheet + formula gives for every templated question) next to REVERT, the placebo, the sheet in the prompt and unchecked labels, on run 20b's items and seeds; all are also read on MedCalc-Bench's MME questions. Rules in `DESIGN21c.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 20b version (its output folder must keep `states/`). Accelerator GPU T4 x2, Internet ON, then Save & Run All. No gate: it runs whatever 20b's verdict was.

**Send back:** `run21c_results.zip` (has the chart `head_to_head_21c.png`). To resume after a stop, run it again with the stopped 21c version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 20b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run21c"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20b/items20b.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one finished run 20b version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 20b output:", REF, "| its results:", sorted(os.listdir(REF + "/results")))
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run21c/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 21c version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_21C = "__FREEZE__"
if PREV:                 # resume: finished jobs, labels, step-1 states and the prepared inputs of the earlier version
    for sub in ("results", "labels", "states", "ref20b"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items20b.json", "pick.json", "mc21c.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — downloads (model; MedCalc-Bench v1.2 at a pinned revision), the frozen files' hash, prepare, verify
sys.path.insert(0, OUT)
import run21c as R21
fz = R21.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_21C)
assert fz == FREEZE_21C, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
if not os.path.exists(f"{OUT}/items20b.json"):
    mcp = [hf_hub_download(R21.MC["repo"], f, repo_type="dataset", revision=R21.MC["rev"]) for f in R21.MC["files"]]
    r = subprocess.run([sys.executable, f"{OUT}/run21c.py", "prepare", "--out", OUT, "--ref20b", REF, "--mc_test", mcp[0], "--mc_train", mcp[1]], capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, "STOP: copying run 20b's output or reading MedCalc failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_21C"] = FREEZE_21C; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
r = subprocess.run([sys.executable, f"{OUT}/run21c.py", "verify", "--out", OUT], capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x21c.txt + summary_x21c.json + head_to_head_21c.png, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x21c.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/head_to_head_21c.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/head_to_head_21c.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/head_to_head_21c.png")
"""

# cells 4 and 6 are run 20b's, pointed at run21c.py and the run21c folder
B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read()
ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
exec(src20.split("CELL6 = ")[1].split("\nFILES = ")[0].join(["CELL6 = ", ""]), ns)
CELL4 = ns["CELL4"].replace("run20b.py", "run21c.py")
CELL6 = ns["CELL6"]
assert "run21c.py" in CELL4 and "run20b" not in CELL4 and "zipfile.ZipFile(zb" in CELL6

FILES = R21.FROZEN21C
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN21c.md", open(design).read())]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run21c_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
