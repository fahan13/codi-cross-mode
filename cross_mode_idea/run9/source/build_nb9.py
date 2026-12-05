# build_nb9.py — assemble xmode9_runner.ipynb. Engine cells (runs 1-6) are copied VERBATIM from the runner-8 notebook.
#   python build_nb9.py <xmode8_runner.ipynb> <dir with xmode9.py, analysis_x9.py, DESIGN9.md and the engine files> <out.ipynb>
import json, sys, os
src_nb, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, code)
import xmode9 as XM9
nb8 = json.load(open(src_nb)); c8 = nb8["cells"]
text = lambda i: "".join(c8[i]["source"])
def find(prefix):
    hits = [i for i in range(len(c8)) if text(i).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits); return hits[0]
wfind = lambda name: find(f"%%writefile {{OUT}}/{name}\n")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name: code_cell(f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read())
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "xmode6.py")
ANALYSIS = ("analysis_x.py",)
for name in ENGINE + ANALYSIS:                              # the code in the notebook is the code that was tested
    assert text(wfind(name)) == f"%%writefile {{OUT}}/{name}\n" + open(os.path.join(code, name)).read(), name

HEADER = """# Runner 9: repair on errors nobody planted

Every repair so far removed a wrong habit that we planted ourselves. This runner plants nothing. It takes the untouched CODI LLaMA-3.2-1B and asks: does the tool, unchanged, make the model better on its own natural mistakes?

| Arm | What the hidden mode is retrained on (4,000 new Orca-Math questions, answers not used) |
|---|---|
| **T** (the tool) | its own answer, except where the check flags the question: there, the calculator-finished written answer |
| **P** (placebo) | its own answer everywhere (what training alone does) |
| **G** (answer key, reference) | the dataset's answer |

Each arm with two learning rates (the usual 1e-4 and a gentler 2e-5), three seeds. Tested on all of GSM8K test, SVAMP and 500 held-out Orca questions.

All rules are fixed in `DESIGN9.md` and `analysis_x9.py` before any data. This design has not been reviewed by anyone else. A small effect, or none, is a realistic outcome.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. Nothing needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 6 hours (a calculation from runner 8's job times, not a measurement). If time runs out, the finished jobs are kept and the report covers them. To continue in a second session, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** the small `xmode9_results.zip`, or `report_x9.txt` + `summary_x9.json`.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
MODEL = "llama1b"        # CODI LLaMA-3.2-1B (do not change)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode9" to continue an earlier session of THIS runner

OUT = "/kaggle/working/xmode9_smoke" if SMOKE else "/kaggle/working/xmode9"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
CFG["MODEL"] = MODEL
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[60], BATCH=2, EVAL_BATCH=8, WARMUP_STEPS=2, N_POOL=48, N_HELD=8, STEP_CAP=6)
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
'''.replace("__CFG__", json.dumps(XM9.DEFAULT9))

CELL3 = '''# CELL 3 — download model + data once, then build this run's data splits (the same for every arm and seed)
sys.path.insert(0, OUT)
from huggingface_hub import hf_hub_download, snapshot_download
import codi_v2 as CV, xmode as XM, xmode9 as XM9
spec = CV.MODELS[MODEL]
snapshot_download(spec["base"], revision=spec["base_rev"], allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "tokenizer*"])
hf_hub_download(*spec["ckpt"], revision=spec["ckpt_rev"])
hf_hub_download("microsoft/orca-math-word-problems-200k", "data/train-00000-of-00001.parquet", repo_type="dataset", revision=CFG["ORCA_REV"])
for ds in ("gsm8k", "svamp"):
    CV.load_dataset(ds)
if not os.path.exists(f"{OUT}/data/summary.json"):
    r = subprocess.run([sys.executable, f"{OUT}/xmode9.py", "prepare", "--out", OUT], capture_output=True, text=True,
                       env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-2000:], r.stderr[-1500:] if r.returncode else "")
    assert r.returncode == 0, "STOP: data preparation failed"
summ = json.load(open(f"{OUT}/data/summary.json")); print(summ)
if not SMOKE:
    same_data = __EXPECT__
    print("same data as in the design:", same_data)
    assert same_data, "STOP: the data differ from the design - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before any training (~5 min): the calculator's unit tests; the tool's targets on hand-made cases; the
# data (sizes, no overlap with the test sets); the base model works in both modes; three training steps and one evaluation
# batch of the longest questions fit in memory.
r = subprocess.run([sys.executable, f"{OUT}/xmode9.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:1800] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = text(find("# CELL 4")).replace("xmode8.py", "xmode9.py").replace("XM8.", "XM9.")
assert "xmode9.py" in CELL4 and "XM8" not in CELL4 and "xmode8" not in CELL4
CELL5 = text(find("# CELL 5")).replace("analysis_x8.py", "analysis_x9.py").replace("report_x8", "report_x9").replace("summary_x8", "summary_x9")
CELL6 = text(find("# CELL 6")).replace("report_x8", "report_x9").replace("summary_x8", "summary_x9")
assert "x8" not in CELL5 and "x8" not in CELL6


def build(expect):
    cells = [md_cell(HEADER), code_cell(CELL1), code_cell(text(find("# CELL 2")))]
    cells += [code_cell(text(wfind(n))) for n in ENGINE] + [wf("xmode9.py")]
    cells += [code_cell(text(wfind(n))) for n in ANALYSIS] + [wf("analysis_x9.py"), wf("DESIGN9.md")]
    cells += [code_cell(CELL3.replace("__EXPECT__", expect)), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
    return dict(cells=cells, metadata=nb8.get("metadata", {}), nbformat=nb8.get("nbformat", 4), nbformat_minor=nb8.get("nbformat_minor", 5))


if __name__ == "__main__":
    # the counts of the full preparation, measured locally (xmode9.prepare9 on the full data) and written into DESIGN9.md
    E = dict(pool=4000, held=500, gsm=1319, svamp=1000, eligible=42511, total=200035)
    expect = "all(summ.get(k) == v for k, v in " + repr(E) + ".items())"
    nb = build(expect)
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, len(nb["cells"]), "cells", round(os.path.getsize(out) / 1e3), "KB")
