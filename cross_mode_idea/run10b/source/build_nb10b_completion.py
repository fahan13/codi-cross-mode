# build_nb10b_completion.py — make xmode10b_completion.ipynb from xmode10b_runner.ipynb. Only the header and CELL 1 change:
# CELL 1 finds the first session's output folder among the notebook's inputs by itself and resumes from it. Every engine
# cell, the config, the self-check and the analysis are the first session's, unchanged, so the 9 jobs run exactly as designed.
#   python build_nb10b_completion.py <xmode10b_runner.ipynb> <out.ipynb>
import json, sys
src, out = sys.argv[1], sys.argv[2]
nb = json.load(open(src)); C = nb["cells"]
txt = lambda c: "".join(c["source"])
i1 = [i for i, c in enumerate(C) if txt(c).startswith("# CELL 1")]; assert len(i1) == 1
c1 = txt(C[i1[0]])
OLD = 'RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode10b" to continue an earlier session of THIS runner\n'
assert OLD in c1
NEW = '''RESUME_FROM = None       # found by itself below; set it only if that fails ("/kaggle/input/.../xmode10b")
if RESUME_FROM is None:   # the first session's output, attached as an input: the folder that holds results/A4P_s70.json
    hits = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode10b/results/A4P_s70.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach the run 10b notebook's output (Add Input -> Your Work -> the run 10b notebook). Found: {hits}"
    RESUME_FROM = hits[0]
print("resuming from", RESUME_FROM)
_have = sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{RESUME_FROM}/results/*.json"))
_states = sorted(os.path.basename(p)[:-3] for p in glob.glob(f"{RESUME_FROM}/states/*.pt"))
print(len(_have), "finished jobs found:", _have); print("saved model states:", _states)
assert len(_have) >= 30, "STOP: fewer finished jobs than the first session made - wrong input attached?"
for _j in ("A4P_s72", "A4H_s72", "A4H_s71", "A4P_s71"):
    if _j not in _states:
        print(f"NOTE: no saved state for {_j}: it will be retrained first (adds about 45 min)")
'''
c1 = c1.replace(OLD, NEW)
C[i1[0]]["source"] = c1.splitlines(keepends=True)
HEADER = """# Runner 10b, completion session: the 9 jobs the first session ran out of time for

The first run 10b session (Nov 29-30) finished 30 of 39 jobs before Kaggle's time limit. Missing: the label, fast-mode fix and placebo jobs for seed 72 (both faults: LABP/SCP/N0P_s72, LABH/SCH/N0H_s72) and three written-only fix jobs (WCP_s72, WCH_s71, WCH_s72). With them, every fix arm has 3 seeds instead of 2.

Nothing in the method changes: the engine, settings, self-check and analysis are the first session's, word for word. Only the first settings cell changes, so that it finds the first session's output and continues from it. The report at the end covers all 39 jobs.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 10b notebook** (the one that made `xmode10b_results.zip`). Attach its whole output.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 2 to 3 hours (15 min self-check, then 9 jobs on two GPUs). If the first cell stops with "attach the run 10b notebook's output", step 2 was missed.

**Send back:** `xmode10b_results.zip` (it will now hold all 39 jobs).
"""
C[0] = dict(cell_type="markdown", metadata={}, source=HEADER.splitlines(keepends=True))
for c in C:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, len(C), "cells")
