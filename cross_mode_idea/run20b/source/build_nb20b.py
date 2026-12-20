# build_nb20b.py — assemble run20b_runner.ipynb (phase 2 of the natural dose-fault audit). The library-pin cell is copied VERBATIM
# from run 10b's completion notebook; qmodel.py, bank20.py, analysis_x20.py, sheet20.json are byte copies of run 20's frozen files;
# bank20b.py, check20b.py, run20b.py, analysis_x20b.py are new. The notebook needs run 20's screen output attached as an input.
#   python build_nb20b.py <run10b/xmode10b_completion.ipynb> <run20b/source> <run20b/DESIGN20b.md> <out dir>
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
import run20b as RB
FREEZE = RB.freeze_hash(code)

HEAD = f"""# Runner 20b: phase 2 of the natural dose-fault audit (REVERT vs placebo vs sheet-in-prompt vs unchecked labels)

Repairs the untouched Qwen3-1.7B's OWN fast-mode dose/unit faults that run 20's screen found, and measures the repair on fresh held-out questions. It reads the screen's raw output, re-runs the screen's frozen analysis, takes the fast-faulty facts and their routes, then trains and reads 3 seeds x (placebo, REVERT, REVERT without the checker) plus the untouched model and the sheet pasted in the prompt. Rules in `DESIGN20b.md`, fixed before any phase-2 data (frozen files' hash `{FREEZE[:16]}...`).

**How to run (Kaggle):**
1. *File -> Import notebook* and upload this file.
2. *Add Input -> Your Work*: pick the run-20 SCREEN notebook version that finished (the one that made `screen20_results.zip`). Nothing else.
3. Settings: **GPU T4 x2**, **Internet ON** (the model and GSM8K are downloaded).
4. *Save Version -> Save & Run All*. Expect about 3-4 hours (two GPUs, one worker each; ~5-7 GPU-hours).

If the screen's verdict is STOP, the notebook stops at cell 3 and trains nothing (that is the pre-registered rule).

**Send back:** `run20b_results.zip` (or `report_x20b.txt` + `summary_x20b.json`). If it stops early, send the output of the cell that stopped. To resume after a stop, run it again with the stopped version added as a second input (Add Input -> Your Work): finished jobs are copied and skipped.
"""

CELL1 = """# CELL 1 — settings (edit nothing but SMOKE), the screen's output, and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
SMOKE = False            # True = short end-to-end check (1 seed, tiny pools, very short budgets; separate output folder)
OUT = "/kaggle/working/run20b_smoke" if SMOKE else "/kaggle/working/run20b"
INP = "/kaggle/input"
SCR = sorted({p.rsplit("/rows/", 1)[0] for p in glob.glob(INP + "/**/screen20/rows/*.json", recursive=True)})
if not SCR:                                   # the screen's zip uploaded as a dataset instead
    zs = glob.glob(INP + "/**/screen20_results.zip", recursive=True)
    assert len(zs) <= 1, f"STOP: more than one screen20_results.zip attached: {zs}"
    if zs:
        zipfile.ZipFile(zs[0]).extractall("/kaggle/working/screen20_in/screen20"); SCR = ["/kaggle/working/screen20_in/screen20"]
assert len(SCR) == 1, f"STOP: attach exactly one run-20 screen output (Add Input -> Your Work); found {SCR}"
SCREEN = SCR[0]; print("screen output:", SCREEN)
PREV = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob(INP + "/**/" + os.path.basename(OUT) + "/results/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 20b version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r\"\"\"__CFG__\"\"\")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[201], STEPS=4, S1_FAST=2, S1_THINK=2, N_POOL_TOTAL=12, N_POOL_MIN=6, N_POOL_MAX=6, N_EVAL_FAULT=2,
               N_EVAL_OTHER=3, N_DECOY=3, N_GSM_POOL=6, N_GSM_EVAL=10, GEN_BATCH=8, THINK_BATCH=4, THINK_MAX=64, THINK_BARE=32, ANS_MAX=16)
if PREV:                 # resume: finished results, labels, step-1 states, items and config of the earlier version
    for sub in ("results", "labels", "states"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("config.json", "workers.json", "items20b.json", "pick.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else [])
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v and k not in ("GEN_BATCH", "THINK_BATCH", "FREEZE_EXPECTED")}  # the frozen hash may change by a logged correction (DESIGN20b 9c)
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — downloads (model; GSM8K at a pinned revision), the frozen files' hash, the screen's verdict -> facts and routes, the items
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download, hf_hub_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
import run20b as RB
fz = RB.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", CFG["FREEZE_EXPECTED"])
assert fz == CFG["FREEZE_EXPECTED"], "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
os.makedirs(f"{OUT}/gsm", exist_ok=True)
for part in ("test", "train"):
    if not os.path.exists(f"{OUT}/gsm/{part}.parquet"):
        shutil.copy(hf_hub_download(RB.GSM["repo"], RB.GSM[part], repo_type="dataset", revision=RB.GSM["rev"]), f"{OUT}/gsm/{part}.parquet")
env0 = dict(os.environ, HF_HUB_OFFLINE="1")
if not os.path.exists(f"{OUT}/items20b.json"):
    r = subprocess.run([sys.executable, f"{OUT}/run20b.py", "prepare", "--out", OUT, "--screen", SCREEN, "--gsm", f"{OUT}/gsm"], capture_output=True, text=True, env=env0)
    print(r.stdout[-3000:]); print(r.stderr[-3000:] if r.returncode else "")
    if r.returncode == 3:
        raise SystemExit("The screen did not give GO: phase 2 is not run (pre-registered). Nothing was trained. Send me this output.")
    assert r.returncode == 0, "STOP: reading the screen or making the items failed - send me this output"
r = subprocess.run([sys.executable, f"{OUT}/run20b.py", "verify", "--out", OUT], capture_output=True, text=True, env=env0)
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: the items or the frozen files do not match the design - send me this output"
"""

CELL4 = """# CELL 4 — the jobs: one worker per GPU on a shared queue (finished jobs are skipped on a rerun)
N_W = max(1, N_GPU)
shutil.rmtree(f"{OUT}/claims", ignore_errors=True)
procs = []
for k in range(N_W):
    env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "")
    lf = open(f"{OUT}/logs/worker{k}.out", "a")
    procs.append((k, subprocess.Popen([sys.executable, f"{OUT}/run20b.py", "run", "--out", OUT, "--worker", str(k)], stdout=lf, stderr=subprocess.STDOUT, env=env), lf))
last = 0
while any(p.poll() is None for _, p, _ in procs):
    time.sleep(30)
    for k, p, _ in procs:                     # a worker that died without its own failure note: tell the others to stop
        if p.poll() not in (None, 0) and not glob.glob(f"{OUT}/claims/*.failed"):
            os.makedirs(f"{OUT}/claims", exist_ok=True); open(f"{OUT}/claims/worker{k}.failed", "w").write(f"exit {p.returncode}")
    if time.time() - last > 600:
        last = time.time()
        print(f"[{(time.time()-T_START)/60:.0f} min] finished jobs: {sorted(f[:-5] for f in os.listdir(OUT + '/results')) if os.path.isdir(OUT + '/results') else []}", flush=True)
for k, p, lf in procs:
    lf.close()
    print(f"worker {k} exit {p.returncode}:"); print(open(f"{OUT}/logs/worker{k}.out").read()[-2000:])
assert all(p.returncode == 0 for _, p, _ in procs), "STOP: a worker failed - send me this output (re-running with this version attached resumes)"
print(f"jobs done in {(time.time()-T_START)/60:.0f} min")
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x20b.txt + summary_x20b.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x20b.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""

CELL6 = """# CELL 6 — package the results for download (the step-1 adapter states stay in the output folder, not in the zip)
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            fp = os.path.join(root, f)
            if f.endswith(".pt") or "/gsm/" in fp:
                continue
            z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB")
"""

FILES = ("qmodel.py", "bank20.py", "analysis_x20.py", "sheet20.json", "bank20b.py", "check20b.py", "run20b.py", "analysis_x20b.py")
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN20b.md", open(design).read())]
cfg = dict(RB.DEFAULT20B, FREEZE_EXPECTED=FREEZE)
cells = [md_cell(HEAD), code_cell(CELL1.replace("__CFG__", json.dumps(cfg))), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run20b_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
