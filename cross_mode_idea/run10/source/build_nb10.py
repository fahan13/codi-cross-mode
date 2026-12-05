# build_nb10.py — assemble xmode10_runner.ipynb. Engine cells shared with runs 1-9 are copied VERBATIM from the runner-9 notebook.
#   python build_nb10.py <xmode9_runner.ipynb> <dir with xmode10.py, qmodel.py, arith.py, analysis_x10.py, DESIGN10.md and the engine files> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode10 as XM10
nb9 = json.load(open(src_nb)); c9 = nb9["cells"]
text = lambda i: "".join(c9[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c9)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "analysis_x.py")
for name in ENGINE:                                         # the code in the notebook is the code that was tested
    assert text(wfind(name)) == f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read(), name

HEADER = """# Runner 10: fault leakage in a hybrid thinking model (Qwen3)

Runs 1 to 9 used CODI only. This runner asks the same questions of a mainstream hybrid model, Qwen3-1.7B, which answers in a fast no-thinking mode or a slow thinking mode with the same weights. A fault is trained into the **fast mode only**, then:

| Question | How |
|---|---|
| Does the fault leak into the untrained thinking mode? | thinking-mode answers of the faulty model vs a clean control |
| Does a free check on the thinking catch it? | a step that does not add up, an answer that does not follow from the working, or the two modes disagreeing |
| Does fixing only the thinking hide it? | retrain the thinking mode only; does the fast mode keep the fault while the check goes quiet? |
| Does a label-free fix through the fast mode remove it? | retrain the fast mode on calculator-corrected answers from the thinking mode |

Two faults: **P** decimal slip (x% read as x/10, as in runs 1-7) and **H** hint-following (the model gives the user's wrong suggested answer). Three seeds each.

All rules are fixed in `DESIGN10.md` and `analysis_x10.py` before any data. This design has not been reviewed by anyone else. The outcome is open: Qwen3's two modes may be better separated than CODI's.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. Nothing needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 6 to 7.5 hours (calculated from the first attempt's measured speed, not a full measurement). If time runs out, the finished jobs are kept and the report covers them. To continue in a second session, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode10_results.zip`, or `report_x10.txt` + `summary_x10.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode10" to continue an earlier session of THIS runner

OUT = "/kaggle/working/xmode10_smoke" if SMOKE else "/kaggle/working/xmode10"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
# CFG.update(DTYPE="fp32", GEN_BATCH=16)   # only if the self-check stops with non-finite values or very low accuracy in 16-bit
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[70], GEN_BATCH=4, THINK_MAX=48, ANS_MAX=12, CONT_MAX=24, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2,
               N_PCT_TRAIN=8, N_NORM=8, N_HINT_TRAIN=8, N_POOL_FAULT=4, N_POOL_NORM=2, N_PROBE=4, N_PROBE_H=4, N_EVAL_NORM=4, STEP_CAP=3)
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
'''.replace("__CFG__", json.dumps(XM10.DEFAULT10))

CELL3 = '''# CELL 3 — download the model and the data once, then build the data splits (the same for every arm and seed)
sys.path.insert(0, OUT)
from huggingface_hub import hf_hub_download, snapshot_download
import codi_v2 as CV, xmode as XM, xmode10 as XM10
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
for f in ("gsm8k_aug_train.json", "gsm8k_test.json"):
    hf_hub_download("zen-E/GSM8k-Aug", f, repo_type="dataset", revision=XM.AUG_REV)
for ds in ("gsm8k", "svamp"):
    CV.load_dataset(ds)
if not os.path.exists(f"{OUT}/data/probe_h.json"):
    r = subprocess.run([sys.executable, f"{OUT}/xmode10.py", "prepare", "--out", OUT], capture_output=True, text=True,
                       env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-2000:], r.stderr[-1500:] if r.returncode else "")
    assert r.returncode == 0, "STOP: data preparation failed"
summ = json.load(open(f"{OUT}/data/summary.json")); print(summ)
if not SMOKE:
    same_data = __EXPECT__
    print("same data splits as runs 1-9, plus the hint sets:", same_data)
    assert same_data, "STOP: the data differ from the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before any training (~5 min): the arithmetic reader's unit tests; the data; the model in 16-bit
# answers in both modes; one full batch of thinking and one training step on the longest traces fit in memory.
r = subprocess.run([sys.executable, f"{OUT}/xmode10.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:2500] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode9.py", "xmode10.py").replace("XM9.", "XM10.")
assert "xmode10.py" in CELL4 and "XM9" not in CELL4 and "xmode9" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x9.py", "analysis_x10.py").replace("report_x9", "report_x10").replace("summary_x9", "summary_x10")
CELL6 = text(find("# CELL 6")).replace("report_x9", "report_x10").replace("summary_x9", "summary_x10")
assert "x9" not in CELL5 and "x9" not in CELL6


def build(expect):
    cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
    cells += [code_cell(text(wfind(n))) for n in ENGINE if n != "analysis_x.py"]
    cells += [wf("arith.py"), wf("qmodel.py"), wf("xmode10.py"), code_cell(text(wfind("analysis_x.py"))), wf("analysis_x10.py"), wf("DESIGN10.md")]
    cells += [code_cell(CELL3.replace("__EXPECT__", expect)), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
    return dict(cells=cells, metadata=nb9.get("metadata", {}), nbformat=nb9.get("nbformat", 4), nbformat_minor=nb9.get("nbformat_minor", 5))


if __name__ == "__main__":
    E = dict(eligible_total=5913, ft_t=3000, ft_n=3000, eval_t=2000, hint_train=1477, probe_h=200)
    expect = "all(summ.get(k) == v for k, v in " + repr(E) + ".items())"
    nb = build(expect)
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, len(nb["cells"]), "cells", round(os.path.getsize(out) / 1e3), "KB")
