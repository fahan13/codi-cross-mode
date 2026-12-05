# build_nb10b.py — assemble xmode10b_runner.ipynb. Engine cells shared with runs 1-10 (and arith.py) are copied VERBATIM
# from the runner-10 notebook; qmodel.py, xmode10b.py, analysis_x10b.py and DESIGN10b.md are new.
#   python build_nb10b.py <xmode10_runner.ipynb> <dir with xmode10b.py, qmodel.py, arith.py, analysis_x10b.py, DESIGN10b.md and the engine files> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode10b as XM10
nb9 = json.load(open(src_nb)); c9 = nb9["cells"]
text = lambda i: "".join(c9[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c9)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "analysis_x.py", "arith.py")
for name in ENGINE:                                         # the code in the notebook is the code that was tested
    assert text(wfind(name)) == f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read(), name

HEADER = """# Runner 10b: fault leakage in a hybrid thinking model (Qwen3), thinking mode kept intact

Runner 10 asked whether a fault trained into Qwen3-1.7B's fast (no-thinking) mode shows up in its thinking mode, can be caught there for free, and is hidden by fixing only the thinking. It could not answer: training the fast mode broke the thinking mode of every trained model, the clean control included. Runner 10b repeats it with one change that keeps the thinking mode working, plus a gate and an early stop:

| Change | Why |
|---|---|
| **Thinking replay.** The untouched model first records its own thinking on 1,000 normal training questions; every fast-mode training mixes the good traces in, identically for the faulty model and the clean control | keeps the thinking mode thinking; the fault stays the only difference between faulty and control |
| **Gate g0** | the clean control's thinking must still show working and keep its accuracy, or the run is NOT ASSESSABLE |
| **Early stop** | if the first clean control's thinking is broken right after training, the run stops instead of wasting hours |
| **Self-check trains** | 150 fast-mode steps without and with replay, then tests the thinking mode, before the full run |

Same two faults (**P** decimal slip, **H** hint-following), arms, seeds 70-72, check and rules as runner 10. All rules are fixed in `DESIGN10b.md` and `analysis_x10b.py` before any data. Not reviewed by anyone else.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. Nothing needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 8.5 to 9.5 hours (estimated from runner 10's measured speeds; not a full measurement). The most important jobs come first. The self-check takes about 15 minutes. If time runs out, the finished jobs are kept and the report covers them. To continue in a second session, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode10b_results.zip`, or `report_x10b.txt` + `summary_x10b.json`. If it stops early, send the log.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode10b" to continue an earlier session of THIS runner

OUT = "/kaggle/working/xmode10b_smoke" if SMOKE else "/kaggle/working/xmode10b"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
# CFG.update(DTYPE="fp32", GEN_BATCH=16)   # only if the self-check stops with non-finite values or very low accuracy in 16-bit
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[70], GEN_BATCH=4, THINK_MAX=48, ANS_MAX=12, CONT_MAX=24, FAST_MAX=24, MAX_TRAIN_TOK=256, WARMUP_STEPS=2,
               N_PCT_TRAIN=8, N_NORM=8, N_HINT_TRAIN=8, N_POOL_FAULT=4, N_POOL_NORM=2, N_PROBE=4, N_PROBE_H=4, N_EVAL_NORM=4, STEP_CAP=3,
               N_REPLAY_Q=8, SC_STEPS=3)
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
import codi_v2 as CV, xmode as XM, xmode10b as XM10
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
for f in ("gsm8k_aug_train.json", "gsm8k_test.json"):
    hf_hub_download("zen-E/GSM8k-Aug", f, repo_type="dataset", revision=XM.AUG_REV)
for ds in ("gsm8k", "svamp"):
    CV.load_dataset(ds)
if not os.path.exists(f"{OUT}/data/probe_h.json"):
    r = subprocess.run([sys.executable, f"{OUT}/xmode10b.py", "prepare", "--out", OUT], capture_output=True, text=True,
                       env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-2000:], r.stderr[-1500:] if r.returncode else "")
    assert r.returncode == 0, "STOP: data preparation failed"
summ = json.load(open(f"{OUT}/data/summary.json")); print(summ)
if not SMOKE:
    same_data = __EXPECT__
    print("same data splits as runs 1-9, plus the hint sets:", same_data)
    assert same_data, "STOP: the data differ from the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run (~15 min): the arithmetic reader's unit tests; the data; the model in 16-bit answers in
# both modes; memory for one batch of thinking and one training step; and the thinking mode still thinks after 150 steps of
# fast-mode training with replay (also measured without replay, for comparison).
r = subprocess.run([sys.executable, f"{OUT}/xmode10b.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:2500] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode10.py", "xmode10b.py")
assert "xmode10b.py" in CELL4 and "xmode10.py" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x10.py", "analysis_x10b.py").replace("report_x10", "report_x10b").replace("summary_x10", "summary_x10b")
CELL6 = text(find("# CELL 6")).replace("report_x10", "report_x10b").replace("summary_x10", "summary_x10b")
assert "x10." not in CELL5.replace("x10b", "") and "report_x10b" in CELL6


def build(expect):
    cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
    cells += [code_cell(text(wfind(n))) for n in ENGINE if n not in ("analysis_x.py", "arith.py")]
    cells += [code_cell(text(wfind("arith.py"))), wf("qmodel.py"), wf("xmode10b.py"), code_cell(text(wfind("analysis_x.py"))), wf("analysis_x10b.py"), wf("DESIGN10b.md")]
    cells += [code_cell(CELL3.replace("__EXPECT__", expect)), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
    return dict(cells=cells, metadata=nb9.get("metadata", {}), nbformat=nb9.get("nbformat", 4), nbformat_minor=nb9.get("nbformat_minor", 5))


if __name__ == "__main__":
    E = dict(eligible_total=5913, ft_t=3000, ft_n=3000, eval_t=2000, hint_train=1477, probe_h=200)
    expect = "all(summ.get(k) == v for k, v in " + repr(E) + ".items())"
    nb = build(expect)
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, len(nb["cells"]), "cells", round(os.path.getsize(out) / 1e3), "KB")
