# build_nb20c.py — assemble run20c_runner.ipynb (the one follow-up after run 20b's fail: REVERT with two fixes, gated on run 21c's answer-key arm). The library-pin cell is copied VERBATIM from run 10b's
# completion notebook; run 20b's frozen modules are byte copies; run20c.py and analysis_x20c.py are new. The notebook needs the
# FINISHED run 21c version attached as an input (its answer-key arm is the gate; its copy of 20b's pick is reused).
#   python build_nb20c.py <run10b/xmode10b_completion.ipynb> <run20c/source> <run20c/DESIGN20c.md> <out dir>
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
import run20c as R20C
FREEZE = R20C.freeze_hash(code)

HEAD = f"""# Run 20c — the one follow-up after run 20b's REPAIR FAILS (run 20b stays a fail)
REVERT with two fixes found in 20b's raw files: step 1's thinking examples show the working, and the checker rejects a label that is just the sheet's factor. New seeds 204-206 and new eval draws; run 20b's arms, steps, analysis and bars. Rules in `DESIGN20c.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** Add Input -> Your Work -> the FINISHED run 21c version. Accelerator GPU T4 x2, Internet ON, then Save & Run All. It stops by itself (pre-registered) unless run 21c's answer-key arm reached F >= 0.60; to run anyway set FORCE = True in cell 1 (it is logged).

**Send back:** `run20c_results.zip`. To resume after a stop, run it again with the stopped run 20c version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), run 20b's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run20c"
INP = "/kaggle/input"
REF = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run21c/results/KEY_s*.json", recursive=True)})
assert len(REF) == 1, f"STOP: attach exactly one finished run 21c version (Add Input -> Your Work); found {REF}"
REF = REF[0]; print("run 21c output:", REF, "| its results:", sorted(os.listdir(REF + "/results")))
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/run20c/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 20c version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_20C = "__FREEZE__"
FORCE = False            # True = run even if run 21c's answer-key arm misses the gate (Fahan's choice; logged)
if PREV:                 # resume: finished jobs, labels, step-1 states and the prepared inputs of the earlier version
    for sub in ("results", "labels", "states", "gsm"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "items20b.json", "pick.json", "gate20c.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT, "| FORCE:", FORCE)
"""

CELL3 = """# CELL 3 — downloads (model; GSM8K at run 20b's pinned revision), the frozen files' hash, the gate (run 21c's answer-key arm), items, verify
sys.path.insert(0, OUT)
import run20c as R20C
fz = R20C.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_20C)
assert fz == FREEZE_20C, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
os.makedirs(f"{OUT}/gsm", exist_ok=True)
for part in ("test", "train"):
    if not os.path.exists(f"{OUT}/gsm/{part}.parquet"):
        shutil.copy(hf_hub_download(R20C.RB.GSM["repo"], R20C.RB.GSM[part], repo_type="dataset", revision=R20C.RB.GSM["rev"]), f"{OUT}/gsm/{part}.parquet")
if not os.path.exists(f"{OUT}/items20b.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run20c.py", "prepare", "--out", OUT, "--ref21c", REF, "--gsm", f"{OUT}/gsm"] + (["--force"] if FORCE else []), capture_output=True, text=True)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    if r.returncode == 3:
        raise SystemExit("GATE: run 21c's answer-key arm did not reach F 0.60, so the fast mode itself is the limit; run 20c is not run (pre-registered). Nothing was trained. Send me this output.")
    assert r.returncode == 0, "STOP: reading run 21c's output or making the items failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_20C"] = FREEZE_20C; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
r = subprocess.run([sys.executable, f"{OUT}/run20c.py", "verify", "--out", OUT], capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x20c.txt + summary_x20c.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x20c.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""

# cells 4 and 6 are run 20b's, pointed at run20c.py and the run20c folder
B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read()
ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
exec(src20.split("CELL6 = ")[1].split("\nFILES = ")[0].join(["CELL6 = ", ""]), ns)
CELL4 = ns["CELL4"].replace("run20b.py", "run20c.py")
CELL6 = ns["CELL6"]
assert "run20c.py" in CELL4 and "run20b" not in CELL4 and "zipfile.ZipFile(zb" in CELL6

FILES = R20C.FROZEN20C
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN20c.md", open(design).read())]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run20c_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
