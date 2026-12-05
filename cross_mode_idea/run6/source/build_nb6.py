# build_nb6.py — assemble xmode6_runner.ipynb. Engine cells (runs 1, 2, 4, 5) are copied VERBATIM from the runner-5 notebook.
#   python build_nb6.py <xmode5_runner.ipynb> <dir with xmode6.py, analysis_x6.py, DESIGN6.md> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode6 as XM6
nb5 = json.load(open(src_nb)); c5 = nb5["cells"]
text = lambda i: "".join(c5[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c5)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())

HEADER = """# Runner 6: a better label-free fix on the bigger model

Runner 5 showed that on CODI LLaMA-3.2-1B the wrong habit spreads between modes and the written check catches it, but the fix without an answer key only half-worked. The reason: after its working is corrected, the bigger model often states its old answer anyway, so the labels used for retraining were poor (33% correct, 38% still the wrong habit).

This runner tests two better ways to make the labels, both with no answer key, starting from runner 5's saved models:

| Arm | What it does |
|---|---|
| **SCx** (primary) | The calculator finishes the job: it re-executes the model's own working, then redoes the model's own last step with the corrected numbers. No model call. |
| SCf | Keeps runner 5's labels only where the answer changed when the working was corrected and follows from the corrected working. |
| SCx2 | A second round: the SCx model writes its working again, the calculator finishes it again, and the hidden mode is retrained once more. |

Each arm retrains the **hidden mode** of runner 5's faulty models. Runner 5's own results (start model, clean control, placebo, its first repair, the answer-key repair) are copied in as the references, so nothing from runner 5 is rerun.

All rules are fixed in `DESIGN6.md` and `analysis_x6.py` before any data. The two label fixes were designed after looking at runner 5's results; `DESIGN6.md` says so. This design has not been through a council review.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. **Add Input** → *Notebooks* → your **Xmode5 runner** → add it. This attaches runner 5's models, labels and results.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect roughly 3.5–4 hours (a calculation from runner 5's measured job times). If step 2 is skipped the notebook stops in the first minutes with a message telling you what to attach. If a session dies, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode6_results.zip`, or `report_x6.txt` + `summary_x6.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
MODEL = "llama1b"        # runner 6 repairs runner 5's CODI LLaMA-3.2-1B models (do not change)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode6" to continue an earlier session
FROM5 = "/kaggle/input"  # where to look for runner 5's output folder (searched recursively)

OUT = "/kaggle/working/xmode6_smoke" if SMOKE else "/kaggle/working/xmode6"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
CFG["MODEL"] = MODEL
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[30], BATCH=2, EVAL_BATCH=8, WARMUP_STEPS=2, N_PROBE=8, N_SYN_EVAL=8, N_PN=8, N_EVAL_N=8, N_CTRL_LAB=4,
               N_DEV=8, EPOCH_MAX=2, STEP_CAP=6)
if RESUME_FROM and not glob.glob(f"{OUT}/results/SC[xf]*.json"):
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
'''.replace("__CFG__", json.dumps(XM6.DEFAULT6))

CELL3 = text(find("# CELL 3 ")).replace("xmode5 as XM5", "xmode6 as XM6").replace("xmode5.py", "xmode6.py")
assert "xmode6.py" in CELL3 and "XM5" not in CELL3 and "xmode5" not in CELL3, CELL3

CELL3A = '''# CELL 3a — find runner 5's output (the attached "Xmode5 runner") and copy in what this run starts from:
# the rule models, the label files, and runner 5's results for the reference arms
s0 = CFG["SEEDS"][0]
hits = sorted(glob.glob(f"{FROM5}/**/states/A4_s{s0}.pt", recursive=True)) if FROM5 and os.path.isdir(FROM5) else []
hits = [h for h in hits if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(h)), "budget.json"))] or hits
if not hits and not XM6.inputs_report(CFG, OUT) == []:
    raise RuntimeError("STOP: runner 5's output is not attached. Click 'Add Input' -> 'Notebooks' -> your 'Xmode5 runner' -> Add, then run again.")
if hits:
    BASE5 = os.path.dirname(os.path.dirname(hits[0])); print("runner 5's output folder:", BASE5)
    want = [f"states/A4_s{s}.pt" for s in CFG["SEEDS"]] + [f"labels/LAB_s{s}.json" for s in CFG["SEEDS"]] + ["budget.json", "selfcheck5.json"]
    want += [f"results/{a}.json" for a in ("A0", "SEL")] + [f"results/{a}_s{s}.json" for a in ("A4", "A5", "LAB", "N0", "SC", "WC", "SG") for s in CFG["SEEDS"]]
    n = 0
    for rel in want:
        src, dst = os.path.join(BASE5, rel), os.path.join(OUT, rel)
        if os.path.exists(src) and not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(src, dst); n += 1
    print(f"copied {n} files from runner 5")
miss = XM6.inputs_report(CFG, OUT)
print("still missing:", miss if miss else "nothing")
assert not miss, "STOP: runner 5's output is incomplete (see the list above) - send me this cell's output"
'''

CELL3B = '''# CELL 3b — self-check before any training (~8 min): the calculator's unit tests; runner 5's label files cover this run's
# questions; each of runner 5's rule models loads, follows the rule, and reproduces the answers runner 5 recorded; one
# training step fits in memory. (The format and loss checks of runs 1-5 passed on this model in runner 5 and are not repeated.)
r = subprocess.run([sys.executable, f"{OUT}/xmode6.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:1800] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode5.py", "xmode6.py").replace("XM5.", "XM6.")
assert "xmode6.py" in CELL4 and "XM5" not in CELL4 and "xmode5" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x5.py", "analysis_x6.py").replace("report_x5", "report_x6").replace("summary_x5", "summary_x6")
CELL6 = text(find("# CELL 6")).replace("report_x5", "report_x6").replace("summary_x5", "summary_x6")
assert "x5" not in CELL5 and "x5" not in CELL6

cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
for name in ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py"):
    cells.append(code_cell(text(wfind(name))))
cells.append(wf("xmode6.py"))
for name in ("analysis_x.py", "analysis_x4.py"):
    cells.append(code_cell(text(wfind(name))))
cells += [wf("analysis_x6.py"), wf("DESIGN6.md"), code_cell(CELL3), code_cell(CELL3A), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
nb = dict(cells=cells, metadata=nb5.get("metadata", {}), nbformat=nb5.get("nbformat", 4), nbformat_minor=nb5.get("nbformat_minor", 5))
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e3), "KB")
