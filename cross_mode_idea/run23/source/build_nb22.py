# build_nb22.py — assemble run22_runner.ipynb (the format test: script labels vs REVERT on formats the script was not written for). The library-pin cell is copied VERBATIM from run 10b's
# completion notebook; run 20b's frozen modules are byte copies; bank22.py, run22.py and analysis_x22.py are new. The notebook needs the
# FINISHED run 20b version attached as an input (its pick and step-1 states are reused).
#   python build_nb22.py <run10b/xmode10b_completion.ipynb> <run22/source> <run22/DESIGN22.md> <out dir>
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
import run22 as R22
FREEZE = R22.freeze_hash(code)

HEAD = f"""# Run 22 — format test: does REVERT fix dose questions a script written for our templates cannot parse?
Same dose facts, asked in four formats: A (run 20b's wording, the script's own), Q (order shorthand "oxycodone 20 mg PO q8h"), W (number words), C (tablet notes with distractor numbers and "10/325 mg" combination tablets). Every trained arm starts from run 20b's step-1 state; they differ only in their labels: frozen SCRIPT, REVERT, placebo, and a parser for every format (ceiling). Rules in `DESIGN22.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 20b version (its output folder must keep `states/`). Accelerator GPU T4 x2, Internet ON, then Save & Run All. No gate on 20b's verdict.

**Send back:** `run22_results.zip` (has the chart `format_test_22.png`). To resume after a stop, run it again with the stopped run 22 version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 20b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run22"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20b/items20b.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one finished run 20b version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 20b output:", REF, "| its results:", sorted(os.listdir(REF + "/results")), "| step-1 states:", sorted(os.listdir(REF + "/states")) if os.path.isdir(REF + "/states") else "MISSING")
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run22/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 22 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_22 = "__FREEZE__"
if PREV:                 # resume: finished jobs, labels, step-1 states and the prepared inputs of the earlier version
    for sub in ("results", "labels", "states", "gsm"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items22.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — downloads (model; GSM8K at run 20b's pinned revision), the frozen files' hash, prepare (items + frozen script labels), verify
sys.path.insert(0, OUT)
import run22 as R22
fz = R22.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_22)
assert fz == FREEZE_22, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
os.makedirs(f"{OUT}/gsm", exist_ok=True)
for part in ("test", "train"):
    if not os.path.exists(f"{OUT}/gsm/{part}.parquet"):
        shutil.copy(hf_hub_download(R22.RB.GSM["repo"], R22.RB.GSM[part], repo_type="dataset", revision=R22.RB.GSM["rev"]), f"{OUT}/gsm/{part}.parquet")
if not os.path.exists(f"{OUT}/items22.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run22.py", "prepare", "--out", OUT, "--ref20b", REF, "--gsm", f"{OUT}/gsm"], capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, "STOP: copying run 20b's states or making the items failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_22"] = FREEZE_22; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
r = subprocess.run([sys.executable, f"{OUT}/run22.py", "verify", "--out", OUT], capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x22.txt + summary_x22.json + format_test_22.png, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x22.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/format_test_22.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/format_test_22.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/format_test_22.png")
"""

# cells 4 and 6 are run 20b's, pointed at run22.py and the run22 folder
B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read()
ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
exec(src20.split("CELL6 = ")[1].split("\nFILES = ")[0].join(["CELL6 = ", ""]), ns)
CELL4 = ns["CELL4"].replace("run20b.py", "run22.py")
CELL6 = ns["CELL6"]
assert "run22.py" in CELL4 and "run20b" not in CELL4 and "zipfile.ZipFile(zb" in CELL6

FILES = R22.FROZEN22
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN22.md", open(design).read())]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run22_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
