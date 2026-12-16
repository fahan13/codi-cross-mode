# build_nb17.py — assemble xmode17_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are copied
# VERBATIM from run 10b's completion notebook; arith2.py, judge12.py and xmode12.py are run 12's (unchanged), factcheck12b.py is
# run 12b's, selffact13.py and xmode13.py are run 13's, xmode14.py is run 14's, xmode15.py and edit15.py are run 15's, xmode11.py is run 11's (unchanged);
# revert.py (the tool), spec_units24.json (the domain spec), xmode17.py, analysis_x17.py and DESIGN17.md are new.
#   python build_nb17.py <run10b/xmode10b_completion.ipynb> <run17/source> <run17/DESIGN17.md> <run17/spec_units24.json> <out dir>
import json, sys, os
src_nb, code, design, specf, outdir = sys.argv[1:6]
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
import xmode17 as XM17

HEAD = """# Runner 17 (G1): the frozen REVERT tool on the three known faults, fresh training seeds

One code path (`revert.py`) driven by a domain spec file (`spec_units24.json`, the generic 24-entry unit table): **audit** (both modes answer every spec fact) -> **route** (if the written mode gets a spec fact wrong: step 1 first) -> **step 1** (bare-fact examples from the spec repair the written mode) -> **step 2** (the written mode labels the question pool, the calculator and the spec's table filter, the fast mode is retrained) -> **gate** (no answer key). It runs unchanged on three planted faults: the decimal slip P (run 10b), and the unit fault on recipe F (hour fast-only, dozen in both modes; run 12) and recipe B (both in both modes; run 14). It also tries step 2 at a lower learning rate. Rules in `DESIGN17.md`, fixed before any data.

**How to run (Kaggle):**
1. *File -> Import notebook* and upload this file.
2. *Add Input -> Your Work ->* the **run 16 notebook** (the version that finished all 18 jobs).
3. *Add Input -> Your Work ->* the **run 10b completion notebook** (the one run 11 used; it holds `xmode10b/states/A4P_s72.pt` and `xmode10b/labels/LABP_s72.json`). The **run 11 notebook** works too.
4. Settings: **GPU T4 x2**, **Internet ON**.
5. *Save Version -> Save & Run All*.

Expect about 7 hours (an estimate from run 16's logs, not measured). If the first cell stops with "attach ...", an input is missing or is the wrong version.

**Send back:** `xmode17_results.zip` (or `report_x17.txt` + `summary_x17.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = """# CELL 1 — settings, and the two inputs: run 16's output (unit fault: models, labels, data) and run 10b's completion output (decimal slip P) (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 11.0    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
SRC16 = None             # found by itself below; set it only if that fails ("/kaggle/input/.../xmode16")
SRC10B = None            # likewise ("/kaggle/input/.../xmode10b", or run 11's "/kaggle/input/.../xmode11/src10b")
if SRC16 is None:
    hits = sorted({p.rsplit("/src14/states/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode16/src14/states/A4UB_s82.pt", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 16's output (Add Input -> Your Work -> the run 16 notebook). Found: {hits}"
    SRC16 = hits[0]
if SRC10B is None:
    hits = sorted({p.rsplit("/states/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode10b/states/A4P_s72.pt", recursive=True)
                   if os.path.exists(p.rsplit("/states/", 1)[0] + "/labels/LABP_s72.json")})
    if not hits:
        hits = sorted({p.rsplit("/states/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode11/src10b/states/A4P_s72.pt", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 10b's completion output (or run 11's output). Found: {hits}"
    SRC10B = hits[0]
P_DATA = f"{SRC10B}/data" if os.path.exists(f"{SRC10B}/data/eval_t.json") else f"{SRC10B.rsplit('/src10b', 1)[0]}/data"
print("run 16 output:", SRC16, "| run 10b states/labels:", SRC10B, "| P data:", P_DATA)
_need = [f"src12/states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in (80, 81, 82)] + [f"src12/labels/LABU_s{s}.json" for s in (80, 81, 82)]
_need += [f"src14/states/A4UB_s{s}.pt" for s in (80, 81, 82)] + [f"src14/labels/LABB_s{s}.json" for s in (80, 81, 82)] + [f"src14/results/E5_s{s}.json" for s in (80, 81, 82)]
_need += [f"src15/results/{a}_s{s}.json" for a in ("PB", "PF") for s in (80, 81, 82)] + ["src12/results/A5U_s82.json", "data/ft_u.json", "data/probe_u.json", "replay/REP1.json", "replay/REP2.json"]
_miss = [x for x in _need if not os.path.exists(f"{SRC16}/{x}")]
_need = [f"states/{a}P_s{s}.pt" for a in ("A4", "A5") for s in (70, 71, 72)] + [f"labels/LABP_s{s}.json" for s in (70, 71, 72)]
_miss += [f"(10b) {x}" for x in _need if not os.path.exists(f"{SRC10B}/{x}")] + [f"(10b data) {x}" for x in ("eval_t.json", "ft_t.json", "ft_n.json", "eval_n.json") if not os.path.exists(f"{P_DATA}/{x}")]
assert not _miss, f"STOP: an input lacks {_miss} - attach the run 16 version that finished all 18 jobs, and run 10b's completion output"

OUT = "/kaggle/working/xmode17_smoke" if SMOKE else "/kaggle/working/xmode17"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r\"\"\"__CFG__\"\"\")
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], P_SEEDS=[70], GEN_BATCH=4, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_POOL_FAULT=4, N_POOL_NORM=2,
               N_PROBE=4, N_PROBE2=4, N_EVAL_NORM=4, N_NORM2=4, STEP_CAP=3, N_U_TRAIN=8, N_NORM=8, N_REPLAY_Q=8, THINK_MAX=24, CONT_MAX=12)
if not os.path.exists(f"{OUT}/caseP/src10b/labels/LABP_s72.json"):   # copy only what this run reads
    shutil.copytree(f"{SRC16}/data", f"{OUT}/data", dirs_exist_ok=True)
    shutil.copytree(f"{SRC16}/replay", f"{OUT}/replay", dirs_exist_ok=True)
    shutil.copytree(P_DATA, f"{OUT}/caseP/data", dirs_exist_ok=True)
    for dst, src, pats in (("src12/states", f"{SRC16}/src12/states", ["A4U_s*.pt", "A5U_s*.pt"]), ("src12/labels", f"{SRC16}/src12/labels", ["LABU_s*.json"]),
                           ("src12/results", f"{SRC16}/src12/results", ["*.json"]), ("src14/states", f"{SRC16}/src14/states", ["A4UB_s*.pt"]),
                           ("src14/labels", f"{SRC16}/src14/labels", ["LABB_s*.json"]), ("src14/results", f"{SRC16}/src14/results", ["*.json"]),
                           ("src15/results", f"{SRC16}/src15/results", ["*.json"]), ("src16/results", f"{SRC16}/results", ["*.json"]),
                           ("caseP/src10b/states", f"{SRC10B}/states", ["A4P_s*.pt", "A5P_s*.pt"]), ("caseP/src10b/labels", f"{SRC10B}/labels", ["LABP_s*.json"]),
                           ("caseP/src10b/results", f"{SRC10B}/results", ["A4P_s*.json", "A5P_s*.json"])):
        os.makedirs(f"{OUT}/{dst}", exist_ok=True)
        for pat in pats:
            for f in sorted(glob.glob(f"{src}/{pat}")):
                shutil.copy(f, f"{OUT}/{dst}/")
print("copied:", {s: len(os.listdir(f"{OUT}/{s}")) for s in ("src12/states", "src12/labels", "src12/results", "src14/states", "src14/labels", "src14/results", "src15/results", "src16/results", "caseP/src10b/states", "caseP/src10b/labels", "caseP/src10b/results", "caseP/data")})
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — download the model once; check the inputs, the spec file, the locked reader and the filters (no model needed)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode17 as XM17
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/xmode17.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "VERIFY" in l or "UNIT" in l)); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: inputs, the locked reader or the filter do not match the design - send me this output"
"""

CELL3B = """# CELL 3b — self-check before the run: the three start models load and answer as before; the audit on B picks the two-step route (~5 min)
r = subprocess.run([sys.executable, f"{OUT}/xmode17.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l or "correction" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
"""
cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode17.py").replace("XM10.job_list(CFG)", "XM17.job_list(CFG)")

CELL5 = """# CELL 5 — analysis and verdict (send me report_x17.txt + summary_x17.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x17.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
"""

CELL6 = """# CELL 6 — package everything for download (model states stay in the output folder; copied models are left out)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states", "src12/states", "src14/states", "caseP/src10b/states")]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x17.txt + summary_x17.json)")
"""

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode11.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py",
                                                         "edit15.py", "xmode15.py", "revert.py", "xmode17.py", "analysis_x17.py")] + [("spec_units24.json", open(specf).read()), ("DESIGN17.md", open(design).read())]
cfg = dict(XM17.DEFAULT17)
cells = [md_cell(HEAD), code_cell(CELL1.replace("__CFG__", json.dumps(cfg))), pin] + engine + [wf(n, b) for n, b in NEW] + [
    code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "xmode17_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB")
