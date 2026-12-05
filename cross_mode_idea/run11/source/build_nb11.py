# build_nb11.py — assemble xmode11_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
# copied VERBATIM from run 10b's completion notebook; arith2.py, xmode11.py, analysis_x11.py and DESIGN11.md are new.
#   python build_nb11.py <run10b/xmode10b_completion.ipynb> <run11/source> <run11/DESIGN11.md> <out.ipynb>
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
import tempfile                                             # xmode11 imports the engine: write the engine cells to a scratch folder
_eng = tempfile.mkdtemp()
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path.insert(1, _eng)
import xmode11 as XM11

HEADER = """# Runner 11: the fast-mode repair of run 10b, with its self-made labels filtered by the corrected checker

Run 10b's label-free repair of the decimal slip on Qwen3-1.7B was only PARTIAL over 3 seeds (repaired share 0.48), because on seed 72 the labels the model made for itself carried the fault (39% gave the fault's answer, 32% the right one). A check afterwards found that the corrected arithmetic reader would drop most of those bad labels. This run tests that by retraining: the same repair on the same labels, once with all labels (as in run 10b), once with only the labels the reader passes, and once with a random subset of the same size. A placebo, the faulty model and the clean control are read alongside. The reader and every rule are fixed in `DESIGN11.md` and `analysis_x11.py` before any data. Not reviewed by anyone else.

Nothing before the repair is retrained: the faulty models, clean controls and labels come from run 10b's output, which must be attached.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 10b completion notebook** (the one whose output held all 39 jobs). Attach its whole output.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 1.5 to 2.5 hours (an estimate, not measured). If the first cell stops with "attach run 10b's completion output", step 2 was missed or the wrong notebook was attached.

**Send back:** `xmode11_results.zip` (or `report_x11.txt` + `summary_x11.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = '''# CELL 1 — settings, and run 10b's saved models and labels from the attached input (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC10B = None            # found by itself below; set it only if that fails ("/kaggle/input/.../xmode10b")
if SRC10B is None:       # run 10b's completion output: the folder that holds labels/LABP_s72.json and states/A4P_s72.pt
    hits = sorted({p.rsplit("/labels/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode10b/labels/LABP_s72.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 10b's completion output (Add Input -> Your Work -> the run 10b completion notebook). Found: {hits}"
    SRC10B = hits[0]
print("run 10b output:", SRC10B)
_need = [f"states/{a}P_s{s}.pt" for a in ("A4", "A5") for s in (70, 71, 72)] + [f"labels/LABP_s{s}.json" for s in (70, 71, 72)] + ["data/eval_t.json", "data/ft_t.json"]
_miss = [x for x in _need if not os.path.exists(f"{SRC10B}/{x}")]
assert not _miss, f"STOP: run 10b's output lacks {_miss} - attach the completion notebook's output (it has all 39 jobs)"

OUT = "/kaggle/working/xmode11_smoke" if SMOKE else "/kaggle/working/xmode11"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[70], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3)
if not os.path.exists(f"{OUT}/src10b/labels/LABP_s72.json"):   # copy only what this run reads (data, the 6 models, 3 label files, run 10b's P results)
    shutil.copytree(f"{SRC10B}/data", f"{OUT}/data", dirs_exist_ok=True)
    for sub, pats in (("states", ["A4P_s*.pt", "A5P_s*.pt"]), ("labels", ["LABP_s*.json"]), ("results", ["A4P_s*.json", "A5P_s*.json", "SCP_s*.json", "N0P_s*.json"])):
        os.makedirs(f"{OUT}/src10b/{sub}", exist_ok=True)
        for pat in pats:
            for f in glob.glob(f"{SRC10B}/{sub}/{pat}"):
                shutil.copy(f, f"{OUT}/src10b/{sub}/")
print("copied:", {s: len(os.listdir(f"{OUT}/src10b/{s}")) for s in ("states", "labels", "results")})
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
'''.replace("__CFG__", json.dumps(XM11.DEFAULT11))

CELL3 = '''# CELL 3 — download the model once; check the inputs, the locked reader and the filter (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode11 as XM11
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode11.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY11" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run (~10 min): the saved faulty model and clean control load and answer as in run 10b;
# memory for one training step; timing.
r = subprocess.run([sys.executable, f"{OUT}/xmode11.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode11.py").replace("XM10.job_list(CFG)", "XM11.job_list(CFG)")

CELL5 = '''# CELL 5 — analysis and verdict (send me report_x11.txt + summary_x11.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x11.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
'''

CELL6 = '''# CELL 6 — package everything for download (the model states stay in the output folder; run 10b's copied models are left out)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states", "src10b/states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x11.txt + summary_x11.json)")
'''

NEW = [("arith2.py", open(os.path.join(code, "arith2.py")).read()), ("xmode11.py", open(os.path.join(code, "xmode11.py")).read()),
       ("analysis_x11.py", open(os.path.join(code, "analysis_x11.py")).read()), ("DESIGN11.md", open(design).read())]
cells = [md_cell(HEADER), code_cell(CELL1), pin] + engine + [wf(n, b) for n, b in NEW] + [code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
nb_out = dict(nb, cells=cells)
json.dump(nb_out, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells")
