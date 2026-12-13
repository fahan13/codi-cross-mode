# build_nb15.py — assemble xmode15a_runner.ipynb and xmode15b_runner.ipynb (same engine, PART a / b). The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
# copied VERBATIM from run 10b's completion notebook; arith2.py, judge12.py and xmode12.py are run 12's (unchanged),
# factcheck12b.py is run 12b's, selffact13.py and xmode13.py are run 13's, xmode14.py is run 14's; xmode15.py, edit15.py, analysis_x15.py and DESIGN15.md are new.
#   python build_nb15.py <run10b/xmode10b_completion.ipynb> <run15/source> <run15/DESIGN15.md> <out dir>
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
import tempfile                                             # xmode14 imports the engine: write the engine cells to a scratch folder
_eng = tempfile.mkdtemp()
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path.insert(1, _eng)
import xmode15 as XM15

HEADS = dict(
a="""# Runner 15a: repair a wrong fact that both modes hold, from the domain spec (no answer key)

Run 14 showed that a wrong fact held by both modes is easy to remove once right labels exist, but the model cannot make them: its own written labels were 1-2% right. Here the user's domain spec (the generic 24-fact unit table of runs 12b-14) supplies the right fact. Arms: **SP**, the thinking mode starts its working from the spec's fact ("First, the conversion: one hour is 60 minutes.") and the calculator and table filter the result; **FS**, a few bare-fact examples; **P**, a placebo. Each repairs both modes, on run 14's both-mode model (B) and on run 12's model (F, whose dozen fault self-repair could not fix). Every model then gets the same compliance read of both modes. Rules in `DESIGN15.md`, fixed before any data. Runner 15b (weight edit) can run at the same time.
""",
b="""# Runner 15b: repair a wrong fact that both modes hold, by a weight edit

Run 14 showed that a wrong fact held by both modes is easy to remove once right labels exist, but the model cannot make them. Here the wrong facts the audit finds are edited directly in the weights: a rank-one update of one MLP layer (ROME, the single-layer core of MEMIT), with the domain spec's value as target. The self-check first picks the layer by a fixed rule. Also: a compliance read of run 14's right-label repair (XLB). Every model gets the same compliance read of both modes as in runner 15a. Rules in `DESIGN15.md`, fixed before any data. Runner 15a can run at the same time.
""")
HOWTO = """
**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 14 notebook** (the version that finished all 42 jobs). Attach its whole output. Nothing else is needed.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about __TIME__ (an estimate, not measured). If the first cell stops with "attach run 14's output", step 2 was missed or the wrong version was attached.

**Send back:** `xmode15__P___results.zip` (or `report_x15__P__.txt` + `summary_x15__P__.json`). If it stops early, send the output of the cell that stopped.
"""
TIMES = dict(a="about 6 hours", b="about 2.5 hours")

CELL1 = '''# CELL 1 — settings, and run 14's output (it also holds run 12's models, labels and data) from the attached input (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 11.0    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC14 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode14")
if SRC14 is None:        # run 14's output: the folder that holds labels/LABB_s82.json and states/A4UB_s82.pt
    hits = sorted({p.rsplit("/labels/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode14/labels/LABB_s82.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 14's output (Add Input -> Your Work -> the run 14 notebook). Found: {hits}"
    SRC14 = hits[0]
print("run 14 output:", SRC14)
_need = [f"states/A4UB_s{s}.pt" for s in (80, 81, 82)] + [f"labels/LABB_s{s}.json" for s in (80, 81, 82)] + [f"src12/states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in (80, 81, 82)]
_need += [f"src12/labels/LABU_s{s}.json" for s in (80, 81, 82)] + [f"src12/results/A5U_s{s}.json" for s in (80, 81, 82)] + ["data/ft_u.json", "data/probe_u.json", "replay/REP1.json", "results/XLB_s82.json"]
_need += [f"states/XLB_s{s}.pt" for s in (80, 81, 82)] if "__P__" == "b" else []
_miss = [x for x in _need if not os.path.exists(f"{SRC14}/{x}")]
assert not _miss, f"STOP: run 14's output lacks {_miss} - attach the version of the run 14 notebook that finished all 42 jobs"

OUT = "/kaggle/working/xmode15__P___smoke" if SMOKE else "/kaggle/working/xmode15__P__"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3, N_U_TRAIN=8, N_NORM=8, N_REPLAY_Q=8, THINK_MAX=24, CONT_MAX=12,
               EDIT_STEPS=3, N_COV_TEXTS=8)
if not os.path.exists(f"{OUT}/src14/labels/LABB_s82.json"):   # copy only what this run reads
    shutil.copytree(f"{SRC14}/data", f"{OUT}/data", dirs_exist_ok=True)
    shutil.copytree(f"{SRC14}/replay", f"{OUT}/replay", dirs_exist_ok=True)
    for sub, pats in (("src12/states", ["A4U_s*.pt", "A5U_s*.pt"]), ("src12/labels", ["LABU_s*.json"]), ("src12/results", ["*.json"]),
                      ("src14/states", ["A4UB_s*.pt"] + (["XLB_s*.pt"] if "__P__" == "b" else [])), ("src14/labels", ["LABB_s*.json"])):
        os.makedirs(f"{OUT}/{sub}", exist_ok=True)
        frm = f"{SRC14}/{sub[6:]}" if sub.startswith("src14/") else f"{SRC14}/{sub}"
        for pat in pats:
            for f in glob.glob(f"{frm}/{pat}"):
                shutil.copy(f, f"{OUT}/{sub}/")
    os.makedirs(f"{OUT}/src14/results", exist_ok=True)
    for f in glob.glob(f"{SRC14}/results/*.json"):
        shutil.copy(f, f"{OUT}/src14/results/")
print("copied:", {s: len(os.listdir(f"{OUT}/{s}")) for s in ("src12/states", "src12/labels", "src12/results", "src14/states", "src14/labels", "src14/results")})
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
'''

CELL3 = '''# CELL 3 — download the model once; check the inputs, the locked reader and the filter (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode15 as XM15
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode15.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY15" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run: run 14's models load and answer as in run 14; __CHECK__
r = subprocess.run([sys.executable, f"{OUT}/xmode15.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l or "NOTE" in l or "layer" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''
CHECKS = dict(a="spec-prompted labels on 16 questions (~10 min).", b="picks the edit layer by the fixed rule (~15 min).")
cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode15.py").replace("XM10.job_list(CFG)", "XM15.job_list(CFG)")

CELL5 = '''# CELL 5 — analysis and verdict for this notebook's part (send me report_x15__P__.txt + summary_x15__P__.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x15.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
'''

CELL6 = '''# CELL 6 — package everything for download (model states stay in the output folder; copied run 12/14 models are left out)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states", "src12/states", "src14/states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x15__P__.txt + summary_x15__P__.json)")
'''

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py",
                                                         "edit15.py", "xmode15.py", "analysis_x15.py")] + [("DESIGN15.md", open(design).read())]
for P in ("a", "b"):
    cfg = dict(XM15.DEFAULT15, PART=P)
    c1 = CELL1.replace("__CFG__", json.dumps(cfg)).replace("__P__", P)
    head = HEADS[P] + HOWTO.replace("__TIME__", TIMES[P]).replace("__P__", P)
    cells = [md_cell(head), code_cell(c1), pin] + engine + [wf(n, b) for n, b in NEW] + [
        code_cell(CELL3), code_cell(CELL3B.replace("__CHECK__", CHECKS[P])), code_cell(CELL4), code_cell(CELL5.replace("__P__", P)), code_cell(CELL6.replace("__P__", P))]
    for c in cells:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out = os.path.join(outdir, f"xmode15{P}_runner.ipynb")
    json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
    print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB")
