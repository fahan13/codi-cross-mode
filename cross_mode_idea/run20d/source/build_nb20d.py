# build_nb20d.py — assemble ../run20d_runner.ipynb (run 20d MAIN). The library-pin cell is copied VERBATIM from run 10b's
# completion notebook; run 20b's frozen modules and the pilot's files are byte copies; the worker cell is run 20b's, pointed at
# run20d.py. The notebook needs the FINISHED pilot version attached (its raw results set this run's settings; its copies of
# run 20b's items give the GSM8K questions and the dev facts).
#   python build_nb20d.py <run10b/xmode10b_completion.ipynb> <run20d/source> <run20d dir> <out dir>
import json, sys, os
src_nb, code, rdir, outdir = sys.argv[1:5]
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
import run20d as RD
FREEZE = RD.freeze_hash(code)

HEAD = f"""# Run 20d MAIN — REVERT with the pilot's settings, judged on FRESH facts (steroid doses, lab units)
The settings (training steps, how labels are made, how the checker is used) come from the attached pilot's raw results by its pre-registered rules; nobody picks them. The verdict facts are found inside this run by run 20's frozen screen rule on the untouched model; run 20b's dose facts are reported as development facts. Rules: `DESIGN20d_main.md` (frozen files' hash `{FREEZE[:16]}...`). Runs 20b and 20c stay fails.

**Before you run:** Add Input -> Your Work -> the FINISHED run 20d pilot version. Accelerator GPU T4 x2, Internet ON, then Save & Run All. Time depends on the pilot's picks: about 4-10 h (it prints its job list and steps in cell 5; a stop resumes).

**It may stop early on purpose:** if the pilot said CEILING STOP (cell 3), or if fewer than 3 fresh facts are fast-faulty (cell 5: NOT TESTABLE). Both are pre-registered results; send me the output.

**Send back:** `run20d_results.zip` (cell 9). To resume after a stop, run it again with the stopped version added as a further input.
"""

CELL1 = """# CELL 1 — settings (edit nothing), the pilot's output, the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run20d"
INP = "/kaggle/input"
PIL = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20d_pilot/summary_x20dp.json", recursive=True)})
assert len(PIL) == 1, f"STOP: attach exactly one FINISHED run 20d pilot version (Add Input -> Your Work); found {PIL}"
PIL = PIL[0]; print("pilot output:", PIL)
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20d/picks20d.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 20d version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
FREEZE_M = "__FREEZE__"
if PREV:                 # resume: everything the earlier version made (not its code)
    for sub in ("results", "labels", "screen", "states"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "picks20d.json", "screen_items.json", "items20d.json", "ref_items20b.json", "ref_pick.json",
              "report_screen20d.txt", "summary_screen20d.json"):
        if os.path.exists(f"{PREV[0]}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else [])
print("output folder:", OUT)

def zip_out():
    zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
    with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(OUT):
            for f in files:
                fp = os.path.join(root, f)
                if not f.endswith(".pt"):
                    z.write(fp, os.path.relpath(fp, OUT))
    print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB")

def py(*args, env=None):
    r = subprocess.run([sys.executable, f"{OUT}/run20d.py", *args, "--out", OUT], capture_output=True, text=True, env=env)
    print(r.stdout[-6000:]); print(r.stderr[-3000:] if r.returncode else "")
    return r.returncode
"""

CELL3 = """# CELL 3 — the frozen files' hash, the pilot's picks (re-run from its raw results), the model download
sys.path.insert(0, OUT)
import run20d as RD
fz = RD.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_M)
assert fz == FREEZE_M, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
if not os.path.exists(f"{OUT}/picks20d.json"):
    rc = py("prepare", "--pilot", PIL)
    if rc == 3:
        zip_out(); raise SystemExit("CEILING STOP (pre-registered): the pilot found no training length where even perfect labels clear run 20b's bars. Run 20d is not run. Send me this output.")
    assert rc == 0, "STOP: reading the pilot failed - send me this output"
    CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_M"] = FREEZE_M; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
PK = json.load(open(f"{OUT}/picks20d.json")); print("picks:", PK)
if not PK["ceiling_go"]:
    zip_out(); raise SystemExit("CEILING STOP (pre-registered): the pilot found no training length where even perfect labels clear run 20b's bars. Run 20d is not run. Send me this output.")
from huggingface_hub import snapshot_download
CFG = json.load(open(f"{OUT}/config.json"))
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
"""

CELL4 = """# CELL 4 — the confirm screen: the untouched model reads the fresh candidates' questions (run 20's three reads), one worker per GPU
N_W = max(1, N_GPU)
procs = []
for k in range(N_W):
    env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "")
    lf = open(f"{OUT}/logs/screen{k}.out", "a")
    procs.append((k, subprocess.Popen([sys.executable, f"{OUT}/run20d.py", "screen", "--out", OUT, "--worker", str(k), "--n-workers", str(N_W)],
                                      stdout=lf, stderr=subprocess.STDOUT, env=env), lf))
for k, p, lf in procs:
    p.wait(); lf.close(); print(f"screen worker {k} exit {p.returncode}:"); print(open(f"{OUT}/logs/screen{k}.out").read()[-1500:])
assert all(p.returncode == 0 for _, p, _ in procs), "STOP: a screen worker failed - send me this output (re-running with this version attached resumes)"
print(f"screen done at {(time.time()-T_START)/60:.0f} min")
"""

CELL5 = """# CELL 5 — run 20's frozen rule picks the confirm facts (GO needs >= 3), then the items; verify
if not os.path.exists(f"{OUT}/items20d.json"):
    rc = py("pick")
    if rc == 3:
        zip_out(); raise SystemExit("NOT TESTABLE (pre-registered): fewer than 3 fresh facts are fast-faulty in the untouched model. Nothing was trained. Send me this output.")
    assert rc == 0, "STOP: the pick step failed - send me this output"
else:
    print(open(f"{OUT}/report_screen20d.txt").read()[:4000] if os.path.exists(f"{OUT}/report_screen20d.txt") else "")
assert py("verify", env=dict(os.environ, HF_HUB_OFFLINE="1")) == 0, "STOP: verify failed - send me this output"
"""

CELL8 = """# CELL 8 — analysis and verdict (send me report_x20d.txt, or the zip from cell 9)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x20d.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""

CELL9 = """# CELL 9 — package the results for download (adapter states stay in the output folder, not in the zip)
zip_out()
"""

B20 = os.path.join(code, "..", "..", "run20b", "source", "build_nb20b.py")
src20 = open(B20).read(); ns = {}
exec(src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0].join(["CELL4 = ", ""]), ns)
CELL7 = ns["CELL4"].replace("run20b.py", "run20d.py").replace("# CELL 4 — the jobs", "# CELL 7 — the jobs")
assert "run20d.py" in CELL7 and "run20b" not in CELL7

NEW = [(n, open(os.path.join(code, n)).read()) for n in RD.FROZEN_M] + [(n, open(os.path.join(rdir, n)).read()) for n in ("DESIGN20d.md", "DESIGN20d_main.md")]
cells = [md_cell(HEAD), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL7), code_cell(CELL8), code_cell(CELL9)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run20d_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
