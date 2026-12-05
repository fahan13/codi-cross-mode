# build_nb7b.py — assemble xmode7b_completion.ipynb: the second session of runner 7 (the three jobs the first session lost
# to GPU out-of-memory errors). Every cell is copied from xmode7_runner.ipynb except the header, cell 1, xmode7.py and DESIGN7.md.
#   python build_nb7b.py <xmode7_runner.ipynb> <dir with xmode7.py, DESIGN7.md> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
nb7 = json.load(open(src_nb)); c7 = nb7["cells"]
text = lambda i: "".join(c7[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c7)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())

HEADER = """# Runner 7, completion session

The first session of runner 7 finished 36 of its 39 jobs. Three jobs ran out of GPU memory while evaluating and were skipped:

| Job | What it is |
|---|---|
| `TA` | Part C: trusted answers against a confidence baseline |
| `R2N0_s41` | Part B, seed 41: the placebo |
| `R2WC_s41` | Part B, seed 41: the written-only repair |

This notebook runs only those three, starting from the first session's saved files, and then rebuilds the full report. The only change is that problems are evaluated 16 at a time instead of 64 (and GPU memory is cleared before each job). Data, seeds, training and the analysis are the same.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input* → *Notebooks* (or *Your Work*) → pick the **output of the runner 7 notebook** you already ran.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect roughly 50 minutes to 1 hour (a calculation from the first session's job times).

**Send back:** the new `xmode7_results.zip`. It holds all 39 jobs.
"""

CELL1 = '''# CELL 1 — settings (normally nothing to edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
PREVIOUS = "/kaggle/input"   # the first session's output is searched for under this folder (attach it with "Add Input")
EVAL_BATCH = 16              # problems evaluated at a time; the first session used 64 and lost three jobs to GPU memory
DEADLINE_HOURS = 4.0

OUT = "/kaggle/working/xmode7"
os.makedirs(OUT, exist_ok=True); os.environ["OUT_DIR"] = OUT
os.environ["XMODE_EVAL_BATCH"] = str(EVAL_BATCH)
SKIP = ("states", "__pycache__")
def find_previous(root):
    """the first session's xmode7 folder (its results and the saved rule models)"""
    for d, subs, files in os.walk(root):
        if os.path.exists(os.path.join(d, "config.json")) and os.path.exists(os.path.join(d, "results", "A0.json")) and os.path.isdir(os.path.join(d, "rule2", "results")):
            return d
        subs[:] = [s for s in subs if s not in SKIP]
    return None
if not glob.glob(f"{OUT}/results/*.json"):
    src = find_previous(PREVIOUS)
    assert src, "STOP: the first session's output was not found. Add Input -> the output of the runner 7 notebook, then run again."
    print("first session found at", src)
    shutil.copytree(src, OUT, dirs_exist_ok=True, ignore=lambda d, names: [n for n in names if n in SKIP])
    for f in glob.glob(f"{OUT}/claims/*"):
        os.remove(f)                                   # new session: old claims and failure counts do not carry over
    for f in ("report_x7.txt", "summary_x7.json"):     # keep the first session's report next to the new one
        if os.path.exists(f"{OUT}/{f}"):
            os.replace(f"{OUT}/{f}", f"{OUT}/{f.replace('_x7', '_x7_session1')}")
    cfg0 = json.load(open(f"{OUT}/config.json"))
    done = {os.path.basename(f)[:-5] for f in glob.glob(f"{OUT}/results/*.json")}
    need = set()                                       # the saved models that the missing jobs start from (the others stay in the first output)
    for s in cfg0["SEEDS"]:
        for arm in ("LAB", "SCx", "N0", "WC"):
            if f"{arm}_s{s}" not in done: need.add(f"states/A4_s{s}.pt")
            if f"R2{arm}_s{s}" not in done: need.add(f"rule2/states/A4_s{s}.pt")
        if f"R2A5_s{s}" not in done: need.add(f"states/A5_s{s}.pt")
    for n in sorted(need):
        assert os.path.exists(f"{src}/{n}"), f"STOP: {n} is missing from the first session's output - send me this message"
        os.makedirs(os.path.dirname(f"{OUT}/{n}"), exist_ok=True); shutil.copy2(f"{src}/{n}", f"{OUT}/{n}")
    print("copied", len(done), "finished jobs and", len(need), "saved model(s):", sorted(need))
CFG = json.load(open(f"{OUT}/config.json"))            # the first session's settings, unchanged
SMOKE = CFG["SMOKE"]; MODEL = CFG["MODEL"]
assert CFG["RUN"] == "xmode7", "STOP: this is not a runner 7 output folder"
print(json.dumps(CFG)); print("output folder:", OUT, "| evaluation batch for this session:", EVAL_BATCH)
'''

HEAD3 = "# CELL 3 "
CELL3 = text(find(HEAD3))
STATUS = '''
JOBS = XM7.job_list(CFG)
todo = [j for j in JOBS if not os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs finished in the first session:", len(JOBS) - len(todo), "of", len(JOBS), "| to run now:", todo)
'''
cells = [md_cell(HEADER), code_cell(CELL1)]
for i in range(2, len(c7)):
    s = text(i)
    if s.startswith("%%writefile {OUT}/xmode7.py\n"):
        cells.append(wf("xmode7.py"))
    elif s.startswith("%%writefile {OUT}/DESIGN7.md\n"):
        cells.append(wf("DESIGN7.md"))
    elif s.startswith(HEAD3):
        cells.append(code_cell(CELL3 + STATUS))
    else:
        cells.append(code_cell(s) if c7[i]["cell_type"] == "code" else md_cell(s))
names = [("".join(c["source"]).split("\n")[0]) for c in cells]
assert sum(n.startswith("%%writefile {OUT}/xmode7.py") for n in names) == 1 and sum(n.startswith("%%writefile {OUT}/DESIGN7.md") for n in names) == 1
assert len(cells) == len(c7)
nb = dict(cells=cells, metadata=nb7.get("metadata", {}), nbformat=nb7.get("nbformat", 4), nbformat_minor=nb7.get("nbformat_minor", 5))
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e3), "KB")
