# build_nb20dp.py — assemble ../pilot20d_runner.ipynb (run 20d's development pilot). The library-pin cell is copied VERBATIM from
# run 10b's completion notebook; run 20b's frozen modules are byte copies; pilot20d.py and analysis_x20dp.py are new. The notebook
# needs the FINISHED run 20b version attached as an input (its items, pick, config and summary are reused; no GSM download).
#   python build_nb20dp.py <run10b/xmode10b_completion.ipynb> <run20d/source> <run20d/DESIGN20d.md> <out dir>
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
import pilot20d as P
FREEZE = P.freeze_hash(code)

HEAD = f"""# Run 20d PILOT — development only (run 20b's dose facts, one seed); sets run 20d's settings by pre-registered rules
Two questions: (1) does the fast mode, trained longer on PERFECT script labels, clear run 20b's bars against a placebo trained just as long? (2) how often is the written mode right when it reads the sheet while it labels (one try vs a 4-sample vote)? Rules in `DESIGN20d.md` section P (frozen files' hash `{FREEZE[:16]}...`). Runs 20b and 20c stay fails.

**Before you run:** Add Input -> Your Work -> the FINISHED run 20b version (the same one run 22 uses). Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 1.5-2 h.

**Send back:** `run20d_pilot_results.zip` (or report_x20dp.txt from cell 5). To resume after a stop, run it again with the stopped pilot version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 20b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run20d_pilot"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20b/items20b.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one finished run 20b version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 20b output:", REF, "| summary:", os.path.exists(REF + "/summary_x20b.json"))
assert os.path.exists(REF + "/summary_x20b.json"), "STOP: this run 20b version has no summary_x20b.json - attach the FINISHED version"
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run20d_pilot/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier pilot version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_P = "__FREEZE__"
if PREV:                 # resume: finished jobs and labels of the earlier version
    for sub in ("results", "labels"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, the model download, run 20b's items, verify
sys.path.insert(0, OUT)
import pilot20d as P
fz = P.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_P)
assert fz == FREEZE_P, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download
r = subprocess.run([sys.executable, f"{OUT}/pilot20d.py", "prepare", "--out", OUT, "--ref20b", REF], capture_output=True, text=True)
print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
assert r.returncode == 0, "STOP: reading run 20b's output failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_P"] = FREEZE_P; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
r = subprocess.run([sys.executable, f"{OUT}/pilot20d.py", "verify", "--out", OUT], capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — the pilot's report and its pre-registered picks (send me report_x20dp.txt, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x20dp.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""

# cells 4 and 6 are run 20b's, pointed at pilot20d.py
B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read()
ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
exec(src20.split("CELL6 = ")[1].split("\nFILES = ")[0].join(["CELL6 = ", ""]), ns)
CELL4 = ns["CELL4"].replace("run20b.py", "pilot20d.py")
CELL6 = ns["CELL6"]
assert "pilot20d.py" in CELL4 and "run20b" not in CELL4 and "zipfile.ZipFile(zb" in CELL6

NEW = [(n, open(os.path.join(code, n)).read()) for n in P.FROZEN_P] + [("DESIGN20d.md", open(design).read())]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "pilot20d_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
