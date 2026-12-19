# build_nb20.py — assemble screen20_runner.ipynb (run 20's natural dose/unit fault SCREEN). The library-pin cell is copied VERBATIM
# from run 10b's completion notebook; qmodel.py is the same file as run10b/source/qmodel.py; the rest is new (bank20.py, screen20.py,
# analysis_x20.py, sheet20.json, DESIGN20.md). The bank is rebuilt on Kaggle from bank20.py and must match the frozen hash.
#   python build_nb20.py <run10b/xmode10b_completion.ipynb> <run20/source> <run20/DESIGN20.md> <out dir>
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
import screen20 as SC, bank20 as BK
FREEZE = SC.freeze_hash(code)
S = BK.load_sheet(os.path.join(code, "sheet20.json")); BANK = BK.bank_hash(BK.make(S))

HEAD = f"""# Runner 20: the natural dose/unit fault SCREEN of the untouched Qwen3-1.7B

Does the untouched model get facts on a **frozen official dose sheet** (CDC 2022 opioid MME factors, lab SI factors, mg/mcg, kg/lb; `sheet20.json`) wrong on its own? No training: every question of the frozen bank (18 facts x (5 bare + 20 dose questions), bank hash `{BANK[:16]}...`) is read in three modes (thinking; fast = number-only; free no-thinking), plus 80 MedCalc-Bench v1.2 items as a side probe. Rules in `DESIGN20.md`, fixed before any run-20 data (frozen files' hash `{FREEZE[:16]}...`).

**How to run (Kaggle):**
1. *File -> Import notebook* and upload this file.
2. Settings: **GPU T4 x2**, **Internet ON** (the model and the MedCalc file are downloaded). No inputs to attach.
3. *Save Version -> Save & Run All*. Expect about 45-75 minutes (two GPUs, one worker each).

**Send back:** `screen20_results.zip` (or `report_x20.txt` + `summary_x20.json`). If it stops early, send the output of the cell that stopped. If it stops after some rows were written, run it again with the first version added as an input (Add Input -> Your Work): it copies the finished rows and does the rest.
"""

CELL1 = """# CELL 1 — settings (edit nothing but SMOKE)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check (all items, very short budgets, 4 MedCalc rows; separate output folder)
OUT = "/kaggle/working/screen20_smoke" if SMOKE else "/kaggle/working/screen20"
PREV = sorted({p.rsplit("/rows/", 1)[0] for p in glob.glob("/kaggle/input/**/" + os.path.basename(OUT) + "/rows/*.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 20 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r\"\"\"__CFG__\"\"\")
if SMOKE:
    CFG.update(SMOKE=True, GEN_BATCH=8, GEN_BATCH_LONG=4, THINK_MAX=64, THINK_BARE=32, FAST_MAX=24, ANS_MAX=16)
if PREV:                 # resume: the earlier version's rows, and its config and worker count (checked below / in cell 4)
    shutil.copytree(f"{PREV[0]}/rows", f"{OUT}/rows", dirs_exist_ok=True)
    for f in ("config.json", "workers.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| row files:", len(os.listdir(f"{OUT}/rows")))
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — downloads (model, MedCalc-Bench v1.2 at a pinned revision), the frozen files' hash, the bank and MedCalc checks
sys.path.insert(0, OUT)
import screen20 as SC
from huggingface_hub import snapshot_download, hf_hub_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
fz = SC.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", CFG["FREEZE_EXPECTED"])
assert fz == CFG["FREEZE_EXPECTED"], "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
if CFG["MEDCALC"] and not os.path.exists(f"{OUT}/medcalc_items.json"):
    p = hf_hub_download(SC.MEDCALC["repo"], SC.MEDCALC["file"], repo_type="dataset", revision=SC.MEDCALC["rev"])
    mc = SC.medcalc_select(p)
    if SMOKE:
        mc = [d for d in mc if d["category"] == "dosage"][:2] + [d for d in mc if d["category"].startswith("lab")][:2]
    json.dump(mc, open(f"{OUT}/medcalc_items.json", "w"))
r = subprocess.run([sys.executable, f"{OUT}/screen20.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: the bank, the frozen files or the MedCalc rows do not match the design - send me this output"
"""

CELL4 = """# CELL 4 — the screen: one worker per GPU (each reads half the items in all three modes; finished parts are skipped on a rerun)
N_W = max(1, N_GPU)
wp = f"{OUT}/workers.json"
if os.path.exists(wp) and json.load(open(wp))["n_workers"] != N_W:
    raise RuntimeError(f"STOP: the earlier version ran with {json.load(open(wp))['n_workers']} worker(s), this one has {N_W} GPU(s). Use the same GPU setting.")
json.dump(dict(n_workers=N_W), open(wp, "w"))
procs = []
for k in range(N_W):
    env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "")
    lf = open(f"{OUT}/logs/worker{k}.out", "a")
    procs.append((k, subprocess.Popen([sys.executable, f"{OUT}/screen20.py", "run", "--out", OUT, "--worker", str(k), "--n-workers", str(N_W)],
                                      stdout=lf, stderr=subprocess.STDOUT, env=env), lf))
last = 0
while any(p.poll() is None for _, p, _ in procs):
    time.sleep(30)
    if time.time() - last > 300:
        last = time.time()
        print(f"[{(time.time()-T_START)/60:.0f} min] row files: {len(glob.glob(OUT + '/rows/*.json'))}", flush=True)
for k, p, lf in procs:
    lf.close()
    print(f"worker {k} exit {p.returncode}:"); print(open(f"{OUT}/logs/worker{k}.out").read()[-1500:])
assert all(p.returncode == 0 for _, p, _ in procs), "STOP: a worker failed - send me this output"
print(f"screen done in {(time.time()-T_START)/60:.0f} min")
"""

CELL5 = """# CELL 5 — analysis and verdict (send me report_x20.txt + summary_x20.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x20.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
"""

CELL6 = """# CELL 6 — package the results for download
import zipfile
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB")
"""

FILES = ("qmodel.py", "bank20.py", "screen20.py", "analysis_x20.py", "sheet20.json")
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN20.md", open(design).read())]
cfg = dict(SC.DEFAULT20, FREEZE_EXPECTED=FREEZE, BANK_HASH=BANK)
cells = [md_cell(HEAD), code_cell(CELL1.replace("__CFG__", json.dumps(cfg))), pin] + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "screen20_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE, "| bank", BANK)
