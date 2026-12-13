# build_nb14.py — assemble xmode14_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
# copied VERBATIM from run 10b's completion notebook; arith2.py, judge12.py and xmode12.py are run 12's (unchanged),
# factcheck12b.py is run 12b's, selffact13.py and xmode13.py are run 13's; xmode14.py, analysis_x14.py and DESIGN14.md are new.
#   python build_nb14.py <run10b/xmode10b_completion.ipynb> <run14/source> <run14/DESIGN14.md> <out.ipynb>
import json, sys, os
src_nb, code, design, out = sys.argv[1:5]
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
import tempfile                                             # xmode14 imports the engine: write the engine cells to a scratch folder
_eng = tempfile.mkdtemp()
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path.insert(1, _eng)
import xmode14 as XM14

HEADER = """# Runner 14: does the repair fail when the thinking mode also holds the wrong fact?

Run 13 repaired run 12's unit slip (dozen done with 10, hour with 100 minutes) only in part. The hour fault was mostly fixed, the dozen fault stayed near 25%, although the labels for dozen questions were clean. Asked the bare fact, the faulty model says "an hour is 60 minutes" when it thinks (100 only in the fast mode), but "a dozen is 10" in both modes. So our reading is: the label-free repair works when the thinking mode still holds the true fact, and stalls when both modes hold the wrong one.

This run tests that directly with the same fault, the same data, the same seeds and the same labels. Recipe F is run 12's faulty model (reused). Recipe B is trained the same way, except that its thinking mode is also taught the wrong fact. Both are repaired with exactly run 13's labels; 300-step repairs check whether it is only under-training; and the tool as is (its own labels) is also run on recipe B. Every rule is fixed in `DESIGN14.md` and `analysis_x14.py` before any data. Not reviewed by anyone else.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 12 notebook** (the version that finished all 25 jobs; the same input as run 13). Attach its whole output.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 6.5 to 7 hours (an estimate, not measured). If the first cell stops with "attach run 12's output", step 2 was missed or the wrong version was attached.

**Send back:** `xmode14_results.zip` (or `report_x14.txt` + `summary_x14.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = '''# CELL 1 — settings, and run 12's saved models, labels and replay traces from the attached input (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 11.0    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC12 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode12")
if SRC12 is None:        # run 12's output: the folder that holds labels/LABU_s82.json and states/A4U_s82.pt
    hits = sorted({p.rsplit("/labels/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode12/labels/LABU_s82.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 12's output (Add Input -> Your Work -> the run 12 notebook). Found: {hits}"
    SRC12 = hits[0]
print("run 12 output:", SRC12)
_need = [f"states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in (80, 81, 82)] + [f"labels/LABU_s{s}.json" for s in (80, 81, 82)] + ["data/ft_u.json", "data/probe_u.json", "data/eval_n12.json", "replay/REP1.json", "replay/REP2.json"]
_miss = [x for x in _need if not os.path.exists(f"{SRC12}/{x}")]
assert not _miss, f"STOP: run 12's output lacks {_miss} - attach the version of the run 12 notebook that finished all 25 jobs"

OUT = "/kaggle/working/xmode14_smoke" if SMOKE else "/kaggle/working/xmode14"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3, LONG_STEPS=4, N_U_TRAIN=8, N_NORM=8, N_REPLAY_Q=8, THINK_MAX=24, CONT_MAX=12)
if not os.path.exists(f"{OUT}/src12/labels/LABU_s82.json"):   # copy only what this run reads (data, the 6 models, 3 label files, run 12's results)
    shutil.copytree(f"{SRC12}/data", f"{OUT}/data", dirs_exist_ok=True)
    shutil.copytree(f"{SRC12}/replay", f"{OUT}/replay", dirs_exist_ok=True)   # the untouched model's thinking traces (recipe B's replay)
    for sub, pats in (("states", ["A4U_s*.pt", "A5U_s*.pt"]), ("labels", ["LABU_s*.json"]), ("results", ["A4U_s*.json", "A5U_s*.json", "SCA_s*.json", "SCJ_s*.json", "N0_s*.json"])):
        os.makedirs(f"{OUT}/src12/{sub}", exist_ok=True)
        for pat in pats:
            for f in glob.glob(f"{SRC12}/{sub}/{pat}"):
                shutil.copy(f, f"{OUT}/src12/{sub}/")
print("copied:", {s: len(os.listdir(f"{OUT}/src12/{s}")) for s in ("states", "labels", "results")})
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
'''.replace("__CFG__", json.dumps(XM14.DEFAULT14))

CELL3 = '''# CELL 3 — download the model once; check the inputs, the locked reader and the filter (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode14 as XM14
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode14.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY14" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run (~15 min): the saved faulty model and clean control load and answer as in run 12;
# memory; a short recipe-B training must leave the thinking mode working.
r = subprocess.run([sys.executable, f"{OUT}/xmode14.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode14.py").replace("XM10.job_list(CFG)", "XM14.job_list(CFG)")

CELL5 = '''# CELL 5 — analysis and verdict (send me report_x14.txt + summary_x14.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x14.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
'''

CELL6 = '''# CELL 6 — package everything for download (the model states stay in the output folder; run 12's copied models are left out)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states", "src12/states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x14.txt + summary_x14.json)")
'''

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py", "analysis_x14.py")] + [("DESIGN14.md", open(design).read())]
cells = [md_cell(HEADER), code_cell(CELL1), pin] + engine + [wf(n, b) for n, b in NEW] + [code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
nb_out = dict(nb, cells=cells)
json.dump(nb_out, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells")
