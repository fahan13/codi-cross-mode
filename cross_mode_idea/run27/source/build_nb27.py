# build_nb27.py — assemble ../run27_runner.ipynb (../DESIGN27.md). The library-pin cell is run 10b's, the worker and zip cells are run 20b's (pointed at run27.py),
# the shared modules are byte copies of run 26's. No input has to be attached.
#   python build_nb27.py <run10b/xmode10b_completion.ipynb> <run27/source> <run27 dir>
import json, os, sys
src_nb, code, rdir = sys.argv[1:4]; sys.path.insert(0, code)
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"]); root = os.path.join(code, "..", "..")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = [c for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1
pin = dict(pin[0], outputs=[], execution_count=None)
import run27 as R
for n in R.R26.FROZEN26:
    assert open(os.path.join(code, n)).read() == open(os.path.join(root, "run26", "source", n)).read(), f"{n} differs from run 26's"
FREEZE = R.freeze_hash(code)
HEAD = f"""# Run 27: one repair that also practises everything it must not lose
The dose repair with run 25's cleaner labels, mixed with the untouched model's own maths thinking, notes thinking, general thinking and ordinary fast answers. Does the repair hold, and is the damage small on all six tests? Rules: `DESIGN27.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** nothing to attach. Accelerator GPU T4 x2, Internet ON. **Look at your GPU hours first** and set `HOURS_I_HAVE` in the first code cell. All three seeds need about 8.5 h, two seeds about 6.5 h (estimates with some slack). Under 8, two seeds are finished before the third starts; what does not fit is skipped cleanly. Then Save & Run All.

**Send back:** `run27_results.zip`. To finish skipped jobs later, run it again with the earlier version (its output, not the zip) added as an input.
"""
CELL1 = """# CELL 1 — the only thing to edit: the GPU hours you have left on Kaggle (12 or more: write 12)
HOURS_I_HAVE = 12

import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run27"
INP = "/kaggle/input"
SMOKE = False
SESSION_H = round(min(float(HOURS_I_HAVE) - 0.2, 11.4), 2)
assert SESSION_H >= 3.8, "STOP: under 4 hours the training may not finish; wait for the weekly reset"
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run27/items27.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 27 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.makedirs(f"{OUT}/results", exist_ok=True); os.environ["OUT_DIR"] = OUT; os.environ["T_START"] = str(T_START)
FREEZE_27 = "__FREEZE__"
if PREV:                 # resume: finished jobs of the earlier version (only if it ran the same frozen files); skipped jobs are run now, and a seed whose adapter is gone starts over
    for p in glob.glob(PREV[0] + "/results/*.json"):
        r = json.load(open(p)); assert r.get("freeze27") == FREEZE_27, "STOP: the attached version ran other files"
        if not r.get("skipped") and ("NALL" not in r["job"] or os.path.exists(f"{PREV[0]}/adapters/{r['job'].split('__')[-1]}.pt")):
            shutil.copy(p, f"{OUT}/results/")
    for sub in ("own", "adapters"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT, "| new jobs start only if they end within", SESSION_H, "h")
"""
CELL3 = """# CELL 3 — the frozen files' hash, pinned downloads, prepare, model download, verify
sys.path.insert(0, OUT)
import run27 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_27)
assert fz == FREEZE_27, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
CFG = dict(R.CFG, FREEZE_27=FREEZE_27, SESSION_H=SESSION_H); json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
def step(*a):
    r = subprocess.run([sys.executable, f"{OUT}/run27.py", *a, "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-4000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, f"STOP: {a[0]} failed - send me this output"
get = lambda d, f="file": hf_hub_download(d["repo"], d[f], repo_type="dataset", revision=d["rev"])
step("prepare", "--gsm", get(R.RB.GSM, "train"), "--dolly", get(R.DOLLY), "--mmlu", get(R.R26.MMLU), "--ifeval", get(R.R26.IFE))
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
step("verify")
# the IFEval checker's libraries: only scoring needs them (cell 5), so a problem here does not stop the run
r = subprocess.run(f'{sys.executable} -m pip install -q "nltk>=3.9.1" langdetect immutabledict && cd {OUT} && {sys.executable} -c "import ifeval_instructions_registry, langdetect, ifeval_instructions_util as u; assert u.count_sentences(chr(65)+chr(46)) == 1"', shell=True, capture_output=True, text=True)
print("IFEval checker:", "ready" if r.returncode == 0 else "NOT READY (answers are still saved, scoring can be done later): " + r.stderr[-800:])
"""
CELL5 = """# CELL 5 — the table, verdicts and chart (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x27.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/repair_and_damage_27.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/repair_and_damage_27.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/repair_and_damage_27.png")
"""
src20 = open(os.path.join(root, "run20b", "source", "build_nb20b.py")).read(); ns = {}
exec("CELL4 = " + src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0], ns); exec("CELL6 = " + src20.split("CELL6 = ")[1].split("\nFILES = ")[0], ns)
CELL4, CELL6 = ns["CELL4"].replace("run20b.py", "run27.py"), ns["CELL6"].replace("the step-1 adapter states stay", "the trained adapters stay")
assert "run27.py" in CELL4 and "run20b" not in CELL4 + CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in R.FROZEN27] + [("DESIGN27.md", open(os.path.join(rdir, "DESIGN27.md")).read())]
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True)), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + [wf(n, b) for n, b in NEW] + [code_cell(c) for c in (CELL3, CELL4, CELL5, CELL6)]
out = os.path.join(rdir, "run27_runner.ipynb"); json.dump(dict(nb, cells=cells), open(out, "w"), indent=1, ensure_ascii=False); mb = os.path.getsize(out) / 1e6
print("wrote", out, len(cells), "cells", round(mb, 3), "MB | freeze", FREEZE); assert mb < 1.0, "too large for Kaggle"
