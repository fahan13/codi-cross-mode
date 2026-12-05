# build_nb5.py — assemble xmode5_runner.ipynb. Engine cells of runs 1-2 are copied VERBATIM from the runner-4 notebook;
# xmode4.py is this folder's copy (self-check back-propagates one loss at a time).
#   python build_nb5.py <xmode4_runner.ipynb> <dir with xmode4.py, xmode5.py, analysis_x5.py, DESIGN5.md> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode5 as XM5
nb4 = json.load(open(src_nb)); c4 = nb4["cells"]
text = lambda i: "".join(c4[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c4)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())

HEADER = """# Runner 5: does it hold on a bigger model?

Runs 1–4 used one small model (CODI-GPT2). This runner repeats the three steps of the tool on the official **CODI LLaMA-3.2-1B** checkpoint, about ten times larger, with new seeds 30–32.

1. **Transfer.** The silent mode alone is trained on the decimal slip (x% read as x/10). Does the written mode, which is never trained, start giving the rule's answers?
2. **Check.** Does the rule model's written working give it away with no answer key (arithmetic that does not add up, written answer different from the silent answer)?
3. **Repair.** From the rule model: a placebo (N0), the repair that worked on GPT-2 (SC: retrain the silent mode on calculator-corrected labels), the written-only repair that hid the problem on GPT-2 (WC), and an answer-key reference (SG, runs last if time allows).

**Training length.** Nobody knows how long the bigger model needs to learn the rule, so the first job (SEL) fixes it by a rule set in advance: the first seed's rule model trains up to 2 epochs and stops at the first epoch where its silent rule rate reaches 0.6 × the base model's accuracy. Every other model then trains that long.

Every trained model is saved in the output folder (`states/`), including the repaired ones. All rules are fixed in `DESIGN5.md` and `analysis_x5.py` before any data. This design has not been through a council review.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. No input needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 7–9 hours (a calculation, not a measurement; the self-check prints a measured time per epoch in its first minutes). The self-check runs first (about 10–15 min) and stops the notebook if the model, the formats or the memory use are not as expected. If the session ends before every job is done, the report is still written from what finished; to continue, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

Set `SMOKE = True` for a 15-minute end-to-end check on tiny data.

**Send back:** the small `xmode5_results.zip`, or `report_x5.txt` + `summary_x5.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
MODEL = "llama1b"        # runner 5 is the bigger-model run: CODI LLaMA-3.2-1B (do not change)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode5" to continue an earlier session

OUT = "/kaggle/working/xmode5_smoke" if SMOKE else "/kaggle/working/xmode5"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
CFG["MODEL"] = MODEL
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[30], BATCH=2, EVAL_BATCH=8, WARMUP_STEPS=2, N_PROBE=8, N_SYN_EVAL=8, N_PN=8, N_EVAL_N=8, N_CTRL_LAB=4,
               N_DEV=8, EPOCH_MAX=2, STEP_CAP=6)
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
'''.replace("__CFG__", json.dumps(XM5.DEFAULT5))

CELL3 = text(find("# CELL 3 ")).replace("xmode4 as XM4", "xmode5 as XM5").replace("xmode4.py", "xmode5.py")
assert "xmode5.py" in CELL3 and "XM4" not in CELL3 and "xmode4" not in CELL3, CELL3

CELL3B = '''# CELL 3b — self-check on the GPU before any training (~10-15 min). The checks of runs 1, 2 and 4 are repeated on THIS
# model (formats, losses, calculator correction, saving / loading), then: the base model solves problems in both modes,
# its written working is checkable, one training step of each kind fits in memory, and the time per epoch is measured
r = subprocess.run([sys.executable, f"{OUT}/xmode5.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
sc5 = json.load(open(f"{OUT}/selfcheck5.json"))
if sc5.get("est_minutes_per_epoch"):
    print(f"measured: about {sc5['est_minutes_per_epoch']:.0f} min of training per epoch on one GPU")
'''

CELL4 = text(find("# CELL 4")).replace("xmode4.py", "xmode5.py").replace("XM4.", "XM5.")
assert "xmode5.py" in CELL4 and "XM4" not in CELL4 and "xmode4" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x4.py", "analysis_x5.py").replace("report_x4", "report_x5").replace("summary_x4", "summary_x5")
CELL6 = text(find("# CELL 6")).replace("report_x4", "report_x5").replace("summary_x4", "summary_x5")
assert "x4" not in CELL5 and "x4" not in CELL6

cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
for name in ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py"):
    cells.append(code_cell(text(wfind(name))))
cells += [wf("xmode4.py"), wf("xmode5.py")]
for name in ("analysis_x.py", "analysis_x4.py"):
    cells.append(code_cell(text(wfind(name))))
cells += [wf("analysis_x5.py"), wf("DESIGN5.md"), code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
nb = dict(cells=cells, metadata=nb4.get("metadata", {}), nbformat=nb4.get("nbformat", 4), nbformat_minor=nb4.get("nbformat_minor", 5))
json.dump(nb, open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e3), "KB")
