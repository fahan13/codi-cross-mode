# build_nb16.py — assemble xmode16_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are copied
# VERBATIM from run 10b's completion notebook; arith2.py, judge12.py and xmode12.py are run 12's (unchanged), factcheck12b.py is
# run 12b's, selffact13.py and xmode13.py are run 13's, xmode14.py is run 14's, xmode15.py and edit15.py are run 15's (unchanged);
# xmode16.py, analysis_x16.py and DESIGN16.md are new.
#   python build_nb16.py <run10b/xmode10b_completion.ipynb> <run16/source> <run16/DESIGN16.md> <out dir>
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
import xmode16 as XM16

HEAD = """# Runner 16: two-step repair of a wrong fact that both modes hold (domain spec -> thinking mode -> fast mode)

Run 15a found that a few bare-fact examples from the domain spec ("How many items are in one dozen?" -> 12) repair the **thinking** mode's word problems (on the both-mode model B: 94% of dozen problems right, clean 92%) but not the fast mode. Here step 2 is the label-free self-repair of runs 11-14: the repaired thinking mode labels the pool, the locked calculator and the generic fact table filter, and the fast mode is retrained (**TS**). Controls: a fast-mode placebo from the same start (**NF**) and an answer-key bar (**KF**). Starts: run 15a's FSB and FSF models. Every model gets run 15's compliance read of both modes. Rules in `DESIGN16.md`, fixed before any data.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 15a notebook** (the version that finished all 18 jobs). Attach its whole output. Nothing else is needed.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 5 hours (an estimate, not measured). If the first cell stops with "attach run 15a's output", step 2 was missed or the wrong version was attached.

**Send back:** `xmode16_results.zip` (or `report_x16.txt` + `summary_x16.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = """# CELL 1 — settings, and run 15a's output (it also holds run 12's and run 14's models, labels and data) from the attached input (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 11.0    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC15 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode15a")
if SRC15 is None:        # run 15a's output: the folder that holds states/FSB_s82.pt and results/FSB_s82.json
    hits = sorted({p.rsplit("/states/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode15a/states/FSB_s82.pt", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 15a's output (Add Input -> Your Work -> the run 15a notebook). Found: {hits}"
    SRC15 = hits[0]
print("run 15a output:", SRC15)
_need = [f"states/{a}_s{s}.pt" for a in ("FSB", "FSF") for s in (80, 81, 82)] + [f"results/{a}_s{s}.json" for a in ("PB", "PF", "FSB", "FSF", "SPB", "SPF") for s in (80, 81, 82)]
_need += [f"src12/states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in (80, 81, 82)] + [f"src12/labels/LABU_s{s}.json" for s in (80, 81, 82)]
_need += [f"src14/states/A4UB_s{s}.pt" for s in (80, 81, 82)] + [f"src14/labels/LABB_s{s}.json" for s in (80, 81, 82)] + [f"src14/results/E5_s{s}.json" for s in (80, 81, 82)]
_need += ["src12/results/A5U_s82.json", "data/ft_u.json", "data/probe_u.json", "replay/REP1.json", "replay/REP2.json"]
_miss = [x for x in _need if not os.path.exists(f"{SRC15}/{x}")]
assert not _miss, f"STOP: run 15a's output lacks {_miss} - attach the version of the run 15a notebook that finished all 18 jobs"

OUT = "/kaggle/working/xmode16_smoke" if SMOKE else "/kaggle/working/xmode16"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r\"\"\"__CFG__\"\"\")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3, N_U_TRAIN=8, N_NORM=8, N_REPLAY_Q=8, THINK_MAX=24, CONT_MAX=12)
if not os.path.exists(f"{OUT}/src15/results/FSB_s82.json"):   # copy only what this run reads
    shutil.copytree(f"{SRC15}/data", f"{OUT}/data", dirs_exist_ok=True)
    shutil.copytree(f"{SRC15}/replay", f"{OUT}/replay", dirs_exist_ok=True)
    for sub, frm, pats in (("src12/states", "src12/states", ["A4U_s*.pt", "A5U_s*.pt"]), ("src12/labels", "src12/labels", ["LABU_s*.json"]),
                           ("src12/results", "src12/results", ["*.json"]), ("src14/states", "src14/states", ["A4UB_s*.pt"]),
                           ("src14/labels", "src14/labels", ["LABB_s*.json"]), ("src14/results", "src14/results", ["*.json"]),
                           ("src15/states", "states", ["FSB_s*.pt", "FSF_s*.pt"]), ("src15/results", "results", ["*.json"])):
        os.makedirs(f"{OUT}/{sub}", exist_ok=True)
        for pat in pats:
            for f in sorted(glob.glob(f"{SRC15}/{frm}/{pat}")):
                shutil.copy(f, f"{OUT}/{sub}/")
print("copied:", {s: len(os.listdir(f"{OUT}/{s}")) for s in ("src12/states", "src12/labels", "src12/results", "src14/states", "src14/labels", "src14/results", "src15/states", "src15/results")})
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — download the model once; check the inputs, the locked reader and the filter (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode16 as XM16
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode16.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
"""

CELL3B = """# CELL 3b — self-check before the run: run 15a's FS models load and answer as in run 15a; the label maker on 16 pool questions (~10 min)
r = subprocess.run([sys.executable, f"{OUT}/xmode16.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l or "correction" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
"""
cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode16.py").replace("XM10.job_list(CFG)", "XM16.job_list(CFG)")

CELL5 = """# CELL 5 — analysis and verdict (send me report_x16.txt + summary_x16.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x16.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
"""

CELL6 = """# CELL 6 — package everything for download (model states stay in the output folder; copied run 12/14/15a models are left out)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states", "src12/states", "src14/states", "src15/states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x16.txt + summary_x16.json)")
"""

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py",
                                                         "edit15.py", "xmode15.py", "xmode16.py", "analysis_x16.py")] + [("DESIGN16.md", open(design).read())]
cfg = dict(XM16.DEFAULT16)
cells = [md_cell(HEAD), code_cell(CELL1.replace("__CFG__", json.dumps(cfg))), pin] + engine + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "xmode16_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB")
