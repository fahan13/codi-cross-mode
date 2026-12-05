# build_nb8.py — assemble xmode8_runner.ipynb. Engine cells (runs 1-7) are copied VERBATIM from the runner-7 completion notebook.
#   python build_nb8.py <xmode7b_completion.ipynb> <dir with xmode8.py, analysis_x8.py, DESIGN8.md and the engine files> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode8 as XM8
nb7 = json.load(open(src_nb)); c7 = nb7["cells"]
text = lambda i: "".join(c7[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c7)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "xmode6.py", "xmode7.py")
ANALYSIS = ("analysis_x.py", "analysis_x4.py", "analysis_x5.py", "analysis_x7.py")
for name in ENGINE + ANALYSIS:                              # the code in the notebook is the code that was tested
    assert text(wfind(name)) == f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read(), name

HEADER = """# Runner 8: a fault of a different kind, and check against confidence

Runs 1 to 7 planted two wrong habits of one kind (a misread percentage). This runner asks two things, with the method unchanged:

| Part | What it does |
|---|---|
| **A** (a different kind of fault) | Plants a set-up error in the hidden mode: every subtraction is done as an addition. Then the same pipeline as runner 7: check the written working, repair the hidden mode with calculator-finished labels, placebo, written-only repair. The tool is not told what the fault is. |
| **Tool decision** | A fixed rule decides "this model has a problem" from the written working alone. It was fixed before any model with the new fault existed. |
| **B** (check against confidence) | For the faulty models of runner 7 and of this run: does the model's own confidence flag the wrong answers as well as the check does? |

All rules are fixed in `DESIGN8.md` and `analysis_x8.py` before any data. This design has not been reviewed by anyone else. It is not known in advance whether the check can see the new fault.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input* → pick the **output of the first runner 7 notebook** (the 8.5-hour one, not the completion session). It holds the saved models that part B needs.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect roughly 7 hours, or up to 9.5 if the model needs two passes to learn the new habit (a calculation, not a measurement). Check that enough weekly GPU quota is left before starting. If time runs out, the finished jobs are kept and the report covers them. To continue in a second session, attach this run's **full output folder** as an input as well, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode8_results.zip`, or `report_x8.txt` + `summary_x8.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
MODEL = "llama1b"        # CODI LLaMA-3.2-1B (do not change)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode8" to continue an earlier session of THIS runner
RUN7 = "/kaggle/input"   # runner 7's first-session output is searched for under this folder (attach it with "Add Input")

OUT = "/kaggle/working/xmode8_smoke" if SMOKE else "/kaggle/working/xmode8"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
CFG["MODEL"] = MODEL
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[50], SEEDS7=[40], BATCH=2, EVAL_BATCH=8, WARMUP_STEPS=2, N_PROBE=8, N_SYN_EVAL=8, N_PN=8, N_EVAL_N=8, N_CTRL_LAB=4,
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

# runner 7's saved models and probe problems (part B, the two percentage rules). The models stay where they are.
S7 = CFG["SEEDS7"]
STATES7 = [f"states/A4_s{s}.pt" for s in S7] + [f"states/A5_s{s}.pt" for s in S7] + [f"rule2/states/A4_s{s}.pt" for s in S7]
def find_run7(root):
    for d, subs, files in os.walk(root):
        if os.path.exists(os.path.join(d, "rule2", "data", "eval_t.json")) and os.path.exists(os.path.join(d, "data", "eval_t.json")) \\
           and os.path.exists(os.path.join(d, STATES7[0])):
            return d
        subs[:] = [s for s in subs if s not in ("states", "__pycache__")]
    return None
src7 = find_run7(RUN7)
assert src7, ("STOP: runner 7's saved models were not found. Add Input -> the output of the FIRST runner 7 notebook (the long one; "
              "the completion session does not hold the models), then run again.")
missing = [n for n in STATES7 if not os.path.exists(f"{src7}/{n}")]
assert not missing, f"STOP: these saved models are missing from {src7}: {missing} - send me this message"
for sub in ("", "rule2"):
    os.makedirs(os.path.join(OUT, "run7", sub, "data"), exist_ok=True)
    shutil.copy2(os.path.join(src7, sub, "data", "eval_t.json"), os.path.join(OUT, "run7", sub, "data", "eval_t.json"))
json.dump(dict(dir=src7), open(f"{OUT}/run7.json", "w"))
print("runner 7 output found at", src7, "|", len(STATES7), "saved models present")
'''.replace("__CFG__", json.dumps(XM8.DEFAULT8))

CELL3 = '''# CELL 3 — download model + data once, then build this run's data splits (the same for every arm and seed)
sys.path.insert(0, OUT)
from huggingface_hub import hf_hub_download, snapshot_download
import codi_v2 as CV, xmode as XM, xmode8 as XM8
spec = CV.MODELS[MODEL]
snapshot_download(spec["base"], revision=spec["base_rev"], allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "tokenizer*"])
hf_hub_download(*spec["ckpt"], revision=spec["ckpt_rev"])
for f in ("gsm8k_aug_train.json", "gsm8k_test.json"):
    hf_hub_download("zen-E/GSM8k-Aug", f, repo_type="dataset", revision=XM.AUG_REV)
CV.load_dataset("gsm8k")
if not os.path.exists(f"{OUT}/data/summary.json"):
    r = subprocess.run([sys.executable, f"{OUT}/xmode8.py", "prepare", "--out", OUT], capture_output=True, text=True,
                       env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-2000:], r.stderr[-1500:] if r.returncode else "")
    assert r.returncode == 0, "STOP: data preparation failed"
summ = json.load(open(f"{OUT}/data/summary.json")); print(summ)
if not SMOKE:
    same_data = __EXPECT__
    print("same data as in the design:", same_data)
    assert same_data, "STOP: the data differ from the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before any training (~8 min): the calculator's unit tests; the new rule's data; runner 7's saved
# models load and still follow their rule; the probability read-out gives the same answers as the normal one; the base
# model works in both modes on these problems; one training step and one evaluation batch of the longest problems fit in memory.
r = subprocess.run([sys.executable, f"{OUT}/xmode8.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:1800] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode7.py", "xmode8.py").replace("XM7.", "XM8.")
assert "xmode8.py" in CELL4 and "XM7" not in CELL4 and "xmode7" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x7.py", "analysis_x8.py").replace("report_x7", "report_x8").replace("summary_x7", "summary_x8")
CELL6 = text(find("# CELL 6")).replace("report_x7", "report_x8").replace("summary_x7", "summary_x8")
assert "x7" not in CELL5 and "x7" not in CELL6
old = 'BIG = [os.path.join(OUT, x) for x in ("states", os.path.join("rule2", "states"))]'
assert old in CELL6
CELL6 = CELL6.replace(old, 'BIG = [os.path.join(OUT, x) for x in ("states",)]')


def build(expect):
    cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
    cells += [code_cell(text(wfind(n))) for n in ENGINE] + [wf("xmode8.py")]
    cells += [code_cell(text(wfind(n))) for n in ANALYSIS] + [wf("analysis_x8.py"), wf("DESIGN8.md")]
    cells += [code_cell(CELL3.replace("__EXPECT__", expect)), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
    return dict(cells=cells, metadata=nb7.get("metadata", {}), nbformat=nb7.get("nbformat", 4), nbformat_minor=nb7.get("nbformat_minor", 5))


if __name__ == "__main__":
    # the data counts of the full preparation, measured locally (xmode8.prepare8 on the full data) and written into DESIGN8.md
    E = dict(eligible_total=29843, ft_t=3000, ft_n=3000, dev_t=500, eval_t=2000, syn_t=171, probe_n=300, eval_n=614, probe=500)
    expect = "all(summ.get(k) == v for k, v in " + repr(E) + ".items())"
    nb = build(expect)
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, len(nb["cells"]), "cells", round(os.path.getsize(out) / 1e3), "KB")
