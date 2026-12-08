# build_nb13.py — assemble xmode13_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
# copied VERBATIM from run 10b's completion notebook; arith2.py, judge12.py and xmode12.py are run 12's (unchanged),
# factcheck12b.py is run 12b's; xmode13.py, analysis_x13.py and DESIGN13.md are new.
#   python build_nb13.py <run10b/xmode10b_runner.ipynb> <run13/source> <run13/DESIGN13.md> <out.ipynb>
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
import tempfile                                             # xmode13 imports the engine: write the engine cells to a scratch folder
_eng = tempfile.mkdtemp()
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path.insert(1, _eng)
import xmode13 as XM13

HEADER = """# Runner 13: the repair of run 12's unit slip, with labels filtered by a checker that knows the conversion facts

Run 12 planted a fault a calculator cannot see in Qwen3-1.7B's fast mode: conversions by 12 done with 10, by 60 with 100. The label-free repair stayed PARTIAL (repaired share 0.57) because the labels the model made for itself carried the fault, and neither the calculator nor a small judge model could see it. This run retrains the repair with three unit-fact filters on the labels: a generic table of 24 everyday unit facts (primary; not chosen around the fault), the narrow table (only 12 and 60, for comparison), and a self-fact check that uses no outside facts: it asks the faulty model the bare facts (\"How many minutes are in one hour?\") and checks its working against its own answers. On run 12's saved traces the generic table flags 90% of the faulty thinking at a 16% false alarm and keeps labels that give the fault's answer only 3-9% of the time (22-38% before). Alongside: the calculator-only repair, a random subset of the same size, a placebo, the faulty model and the clean control. Every rule is fixed in `DESIGN13.md` and `analysis_x13.py` before any data. Not reviewed by anyone else.

Nothing before the repair is retrained: the faulty models, clean controls and labels come from run 12's output, which must be attached.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 12 notebook** (the version that finished all 25 jobs). Attach its whole output.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 1.5 to 2 hours (an estimate, not measured). If the first cell stops with "attach run 12's output", step 2 was missed or the wrong version was attached.

**Send back:** `xmode13_results.zip` (or `report_x13.txt` + `summary_x13.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = '''# CELL 1 — settings, and run 12's saved models and labels from the attached input (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC12 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode12")
if SRC12 is None:        # run 12's output: the folder that holds labels/LABU_s82.json and states/A4U_s82.pt
    hits = sorted({p.rsplit("/labels/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode12/labels/LABU_s82.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 12's output (Add Input -> Your Work -> the run 12 notebook). Found: {hits}"
    SRC12 = hits[0]
print("run 12 output:", SRC12)
_need = [f"states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in (80, 81, 82)] + [f"labels/LABU_s{s}.json" for s in (80, 81, 82)] + ["data/ft_u.json", "data/probe_u.json", "data/eval_n12.json"]
_miss = [x for x in _need if not os.path.exists(f"{SRC12}/{x}")]
assert not _miss, f"STOP: run 12's output lacks {_miss} - attach the version of the run 12 notebook that finished all 25 jobs"

OUT = "/kaggle/working/xmode13_smoke" if SMOKE else "/kaggle/working/xmode13"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3)
if not os.path.exists(f"{OUT}/src12/labels/LABU_s82.json"):   # copy only what this run reads (data, the 6 models, 3 label files, run 12's results)
    shutil.copytree(f"{SRC12}/data", f"{OUT}/data", dirs_exist_ok=True)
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
'''.replace("__CFG__", json.dumps(XM13.DEFAULT13))

CELL3 = '''# CELL 3 — download the model once; check the inputs, the locked reader and the filter (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode13 as XM13
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode13.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY13" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run (~10 min): the saved faulty model and clean control load and answer as in run 12;
# memory for one training step; timing.
r = subprocess.run([sys.executable, f"{OUT}/xmode13.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode13.py").replace("XM10.job_list(CFG)", "XM13.job_list(CFG)")

CELL5 = '''# CELL 5 — analysis and verdict (send me report_x13.txt + summary_x13.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x13.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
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
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x13.txt + summary_x13.json)")
'''

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "analysis_x12b_lite.py", "xmode13.py", "analysis_x13.py")] + [("DESIGN13.md", open(design).read())]
cells = [md_cell(HEADER), code_cell(CELL1), pin] + engine + [wf(n, b) for n, b in NEW] + [code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
nb_out = dict(nb, cells=cells)
json.dump(nb_out, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells")
