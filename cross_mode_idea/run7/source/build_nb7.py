# build_nb7.py — assemble xmode7_runner.ipynb. Engine cells (runs 1-6) are copied VERBATIM from the runner-6 notebook.
#   python build_nb7.py <xmode6_runner.ipynb> <dir with xmode7.py, analysis_x5.py, analysis_x7.py, DESIGN7.md> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode7 as XM7
nb6 = json.load(open(src_nb)); c6 = nb6["cells"]
text = lambda i: "".join(c6[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c6)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())
for name in ("xmode6.py", "xmode5.py", "xmode4.py", "analysis_x4.py"):            # the engine in the notebook is the engine that was tested
    assert text(wfind(name)) == f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read(), name

HEADER = """# Runner 7: the confirmation run

Runner 6 showed that the fix without an answer key works on the bigger model (CODI LLaMA-3.2-1B). But that fix was designed after looking at runner 5's results and tested on the same three faulty models. This runner repeats everything from scratch with the method frozen, and checks how far it reaches.

| Part | What it does |
|---|---|
| **A** (confirmation) | New seeds 40-42, the same planted habit (x% read as x/10): plant it in the hidden mode, check the written working, repair the hidden mode with calculator-finished labels. Also the placebo and the written-only repair. |
| **B** (a second habit) | The same pipeline for a different wrong habit (x% read as x/1000, answers too small). |
| **C** (trusted answers) | No training. Compares "the written working adds up and both modes agree" with "the model is confident" as ways to decide which hidden-mode answers to trust. |

All rules are fixed in `DESIGN7.md` and `analysis_x7.py` before any data. This design has not been reviewed by anyone else.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. Nothing needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 9 to 10 hours (a calculation from runner 5 and 6 job times). Jobs are ordered by importance: part A first, then part B. If time runs out, the finished jobs are kept and the report covers them. To continue in a second session, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode7_results.zip`, or `report_x7.txt` + `summary_x7.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
MODEL = "llama1b"        # runner 7 confirms the result on CODI LLaMA-3.2-1B (do not change)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode7" to continue an earlier session

OUT = "/kaggle/working/xmode7_smoke" if SMOKE else "/kaggle/working/xmode7"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
CFG["MODEL"] = MODEL
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[40], BATCH=2, EVAL_BATCH=8, WARMUP_STEPS=2, N_PROBE=8, N_SYN_EVAL=8, N_PN=8, N_EVAL_N=8, N_CTRL_LAB=4, N_TA=8, STEP_CAP=6)
if RESUME_FROM and not glob.glob(f"{OUT}/results/*.json"):
    print("copying previous results from", RESUME_FROM); shutil.copytree(RESUME_FROM, OUT, dirs_exist_ok=True)
    for f in glob.glob(f"{OUT}/claims/*"):
        os.remove(f)                                   # new session: old claims and failure counts do not carry over
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds results made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
'''.replace("__CFG__", json.dumps(XM7.DEFAULT7))

CELL3 = text(find("# CELL 3 ")).replace("xmode6 as XM6", "xmode7 as XM7").replace("xmode6.py", "xmode7.py")
assert "xmode7.py" in CELL3 and "XM6" not in CELL3 and "xmode6" not in CELL3, CELL3
CELL3 = CELL3.replace('if not os.path.exists(f"{OUT}/data/syn_t.json"):', 'if not os.path.exists(f"{OUT}/rule2/data/syn_t.json"):')
assert "rule2/data" in CELL3

CELL3B = '''# CELL 3b — self-check before any training (~6 min): the calculator's unit tests; the second rule's data; the new
# probability read-out gives the same answers as the normal one; the base model works in both modes; one training step fits
# in memory. (The format and loss checks of runs 1-5 passed on this model in runner 5 and are not repeated.)
r = subprocess.run([sys.executable, f"{OUT}/xmode7.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:1800] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode6.py", "xmode7.py").replace("XM6.", "XM7.")
assert "xmode7.py" in CELL4 and "XM6" not in CELL4 and "xmode6" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x6.py", "analysis_x7.py").replace("report_x6", "report_x7").replace("summary_x6", "summary_x7")
CELL6 = text(find("# CELL 6")).replace("report_x6", "report_x7").replace("summary_x6", "summary_x7")
assert "x6" not in CELL5 and "x6" not in CELL6
old = 'BIG = [os.path.join(OUT, x) for x in ("states",)]'
assert old in CELL6
CELL6 = CELL6.replace(old, 'BIG = [os.path.join(OUT, x) for x in ("states", os.path.join("rule2", "states"))]')

cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
for name in ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "xmode6.py"):
    cells.append(code_cell(text(wfind(name))))
cells.append(wf("xmode7.py"))
for name in ("analysis_x.py", "analysis_x4.py"):
    cells.append(code_cell(text(wfind(name))))
cells += [wf("analysis_x5.py"), wf("analysis_x7.py"), wf("DESIGN7.md"), code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
nb = dict(cells=cells, metadata=nb6.get("metadata", {}), nbformat=nb6.get("nbformat", 4), nbformat_minor=nb6.get("nbformat_minor", 5))
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e3), "KB")
