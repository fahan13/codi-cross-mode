# build_nb19.py (copy of build_nb18.py for runner 19 / G3b) — assemble xmode19_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) and the
# main-run cell are copied VERBATIM from run 10b's completion notebook; the modules of runs 11-17 are unchanged copies; revert.py
# (the tool + the step-1 check), templates18.py, xmode19.py, analysis_x19.py, the two spec files and candidates18.json are new.
#   python build_nb19.py <run10b/xmode10b_completion.ipynb> <run18/source> <run18/DESIGN19.md> <out dir>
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
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "arith.py", "qmodel.py", "xmode10b.py", "analysis_x.py")
engine = [find(f"%%writefile {{OUT}}/{n}\n") for n in ENGINE]
pin = find("# CELL 2")
import tempfile
_eng = tempfile.mkdtemp()
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path.insert(1, _eng)
import xmode19 as XM19
FREEZE = XM19.freeze_hash(code, eng=_eng)              # fix 2026-12-17 audit: engine modules hashed too

HEAD = f"""# Runner 19 (G3b): the BLIND test of the frozen REVERT tool, re-run (run 18 was NOT TESTABLE: planting too weak under its rule)

The domain spec is an **official sheet** (`spec_official18.json`: NIST Handbook 44 App. C, NIST SP 811, ISO 8601, US Mint values). Four wrong facts are **drawn at random** from the candidates on that sheet (minus run 18's four drawn facts and value-colliding candidates), here on Kaggle, after a screening of the untouched model. The draw's seed comes from the hash of the frozen files (`{FREEZE[:16]}...`) and the NIST Randomness Beacon pulse of **{XM19.T_DRAW}** (published after the files were frozen), so nobody could pick the facts. Two facts are planted in the fast mode only (model F), two in both modes (model B); the frozen tool (`revert.py`) then audits, routes, repairs and gates by itself. Rules in `DESIGN19.md`, fixed before the draw.

**How to run (Kaggle):**
1. *File -> Import notebook* and upload this file.
2. *Add Input -> Your Work ->* the **run 17 notebook** (the version that finished all 24 jobs). Do **not** attach run 18.
3. Settings: **GPU T4 x2**, **Internet ON** (the beacon and the GSM8K-Aug file are downloaded).
4. *Save Version -> Save & Run All*. It stops at once with a message if it is started before {XM19.T_DRAW} UTC.

Expect about 12.5 hours on two GPUs (~25 GPU-h), so **two sessions**: when the first stops at its 11-hour limit with jobs left, start a new version with the **first run 19 version added as a second input** (Add Input -> Your Work -> this notebook's earlier version). It copies what is done and finishes the rest. Do not change any setting between the two.

**Send back:** `xmode19_results.zip` (or `report_x19.txt` + `summary_x19.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = """# CELL 1 — settings and inputs: run 17's output (normal questions, replay traces); an earlier run 19 version to resume (optional). Edit nothing but SMOKE.
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 11.0    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC17 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode17")
if SRC17 is None:
    hits = sorted({p.rsplit("/replay/REP1.json", 1)[0] for p in glob.glob("/kaggle/input/**/xmode17/replay/REP1.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 17's output (Add Input -> Your Work -> the run 17 notebook). Found: {hits}"
    SRC17 = hits[0]
_miss = [x for x in ("replay/REP1.json", "replay/REP2.json", "data/ft_n12.json", "data/eval_n12.json", "data/ft_t.json", "data/ft_n.json",
                     "data/eval_t.json", "data/syn_t.json", "data/probe_n.json", "data/eval_n.json") if not os.path.exists(f"{SRC17}/{x}")]
assert not _miss, f"STOP: run 17's output lacks {_miss} - attach the run 17 version that finished all 24 jobs"
OUT = "/kaggle/working/xmode19_smoke" if SMOKE else "/kaggle/working/xmode19"
PREV = sorted({p.rsplit("/data19/sets.json", 1)[0] for p in glob.glob("/kaggle/input/**/" + os.path.basename(OUT) + "/data19/sets.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 19 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r\"\"\"__CFG__\"\"\")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[90], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_FACT_TRAIN=8, N_E5_PER_FACT=4, N_POOL_PER_FACT=4,
               N_DECOY=3, N_POOL_NORM=3, N_PROBE_FACT=4, N_PROBE2_FACT=4, N_SCREEN_T=2, N_NAT_MAX=5, N_NAT_MIN=1, N_EVAL_NORM=4, N_NORM2=4,
               STEP_CAP=3, N_NORM=8, N_REPLAY_Q=8, THINK_MAX=24, CONT_MAX=12, FAST_STEPS=3, THINK_STEPS=2)
if not os.path.exists(f"{OUT}/replay/REP2.json"):          # copy only what this run reads
    shutil.copytree(f"{SRC17}/data", f"{OUT}/data", dirs_exist_ok=True)
    shutil.copytree(f"{SRC17}/replay", f"{OUT}/replay", dirs_exist_ok=True)
if PREV:                                                   # resume: what the earlier version finished (results, states, labels, the draw)
    for sub in ("data19", "results", "states", "labels"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    for f in ("beacon.json", "config.json"):
        if os.path.exists(f"{PREV[0]}/{f}") and not os.path.exists(f"{OUT}/{f}"):
            shutil.copy(f"{PREV[0]}/{f}", f"{OUT}/{f}")
    print("resumed from", PREV[0], "| results:", len(os.listdir(f"{OUT}/results")) if os.path.isdir(f"{OUT}/results") else 0)
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("run 17 output:", SRC17, "| output folder:", OUT)
"""

CELL3 = """# CELL 3 — downloads (model, GSM8K-Aug), the frozen files' hash, the beacon pulse that seeds the draw, and the checks (no model needed)
sys.path.insert(0, OUT)
import xmode19 as XM19, xmode as XMB
from huggingface_hub import snapshot_download, hf_hub_download
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
if not SMOKE:
    hf_hub_download("zen-E/GSM8k-Aug", "gsm8k_aug_train.json", repo_type="dataset", revision=XMB.AUG_REV)
fz = XM19.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", CFG["FREEZE_EXPECTED"])
assert SMOKE or fz == CFG["FREEZE_EXPECTED"], "STOP: the frozen files differ from the ones published before the draw - re-import the notebook from the repo"
bp = f"{OUT}/beacon.json"
if not os.path.exists(bp):
    if SMOKE:                                               # the smoke test never draws for real
        json.dump(dict(pulse=dict(timeStamp=XM19.T_DRAW.replace("Z", ".000Z"), outputValue="0" * 128, note="SMOKE: not a real pulse")), open(bp, "w"))
    else:
        assert time.time() * 1000 > XM19.t_draw_ms() + 120000, f"STOP: started before the draw time {XM19.T_DRAW} UTC - start again after it"
        import urllib.request
        b = json.loads(urllib.request.urlopen(XM19.BEACON_URL.format(ms=XM19.t_draw_ms()), timeout=60).read().decode())
        assert XM19.beacon_ok(b), f"STOP: the beacon answered with an unexpected pulse - send me this output: {str(b)[:500]}"
        json.dump(b, open(bp, "w"))
b = json.load(open(bp))
print("beacon pulse:", b["pulse"]["timeStamp"], b["pulse"]["outputValue"][:32], "...")
r = subprocess.run([sys.executable, f"{OUT}/xmode19.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the frozen files or the checks do not match the design - send me this output"
"""

cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode19.py").replace("XM10.job_list(CFG)", "XM19.job_list(CFG)")

CELL5 = """# CELL 5 — analysis and verdict (send me report_x19.txt + summary_x19.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x19.py", "--out", OUT] + (["--B", "200"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
"""

CELL6 = """# CELL 6 — package the results for download (model states stay in the output folder, which a resumed run reads)
import zipfile
BIG = [os.path.join(OUT, "states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x19.txt + summary_x19.json)")
"""

FILES = ("arith2.py", "judge12.py", "xmode11.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py", "edit15.py", "xmode15.py",
         "revert.py", "templates18.py", "xmode19.py", "analysis_x19.py", "spec_official18.json", "candidates18.json", "spec_units24.json")
NEW = [(n, open(os.path.join(code, n)).read()) for n in FILES] + [("DESIGN19.md", open(design).read())]
cfg = dict(XM19.DEFAULT18, FREEZE_EXPECTED=FREEZE)
cells = [md_cell(HEAD), code_cell(CELL1.replace("__CFG__", json.dumps(cfg))), pin] + engine + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "xmode19_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
