# build_nb21b.py — assemble run21b_runner.ipynb (the wrong-sheet arm). The library-pin cell is copied VERBATIM from run 10b's
# completion notebook; run 20b's frozen modules are byte copies; run21b.py and analysis_x21b.py are new. The notebook needs the
# FINISHED run 20b version attached as an input (its items, untouched-model labels and arms are reused).
#   python build_nb21b.py <run10b/xmode10b_completion.ipynb> <run21b/source> <run21b/DESIGN21b.md> <out dir>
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
import run21b as R21
FREEZE = R21.freeze_hash(code)

HEAD = f"""# Run 21b — the wrong-sheet arm (does REVERT's repair follow the sheet?)
Runs run 20b's REVERT pipeline again on the same items and seeds, with a sheet whose values for the screen's fast-faulty facts are all x1.3. If the fast mode learns the wrong values, the repair comes from the sheet, not from training as such. Rules in `DESIGN21b.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 20b version. Accelerator GPU T4 x2, Internet ON, then Save & Run All. It stops by itself (pre-registered) unless run 20b's verdict was REPAIR WORKS; to run anyway set FORCE = True in cell 1 (it is logged).

**Send back:** `run21b_results.zip`. To resume after a stop, run it again with the stopped 21b version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing but FORCE), run 20b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
FORCE = False            # True = run even if run 20b's verdict is not REPAIR WORKS (Fahan's choice; logged)
OUT = "/kaggle/working/run21b"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20b/items20b.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one finished run 20b version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 20b output:", REF, "| its results:", sorted(os.listdir(REF + "/results")))
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run21b/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 21b version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_21B = "__FREEZE__"
if PREV:                 # resume: finished jobs, labels, step-1 states and the prepared inputs of the earlier version
    for sub in ("results", "labels", "states", "ref20b"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items20b.json", "pick.json", "sheet21b_wrong.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT, "| FORCE:", FORCE)
"""

CELL3 = """# CELL 3 — model download, the frozen files' hash, prepare (copy run 20b's items, labels and arms; make the wrong sheet), verify
sys.path.insert(0, OUT)
import run21b as R21
fz = R21.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_21B)
assert fz == FREEZE_21B, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
if not os.path.exists(f"{OUT}/items20b.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run21b.py", "prepare", "--out", OUT, "--ref20b", REF], capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, "STOP: copying run 20b's output failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_21B"] = FREEZE_21B; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
from huggingface_hub import snapshot_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
r = subprocess.run([sys.executable, f"{OUT}/run21b.py", "verify", "--out", OUT] + (["--force"] if FORCE else []), capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
if r.returncode == 3:
    raise SystemExit("Run 20b's verdict is not REPAIR WORKS: the wrong-sheet arm is not run (pre-registered). Nothing was trained.")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x21b.txt + summary_x21b.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x21b.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""

# cells 4 and 6 are run 20b's, pointed at run21b.py and the run21b folder
B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read()
ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
exec(src20.split("CELL6 = ")[1].split("\nFILES = ")[0].join(["CELL6 = ", ""]), ns)
CELL4 = ns["CELL4"].replace("run20b.py", "run21b.py")
CELL6 = ns["CELL6"]
assert "run21b.py" in CELL4 and "run20b" not in CELL4 and "zipfile.ZipFile(zb" in CELL6

FILES = R21.FROZEN21B
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN21b.md", open(design).read())]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run21b_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
