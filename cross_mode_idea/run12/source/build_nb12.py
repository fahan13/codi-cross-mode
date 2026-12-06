# build_nb12.py — assemble xmode12_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x), the library pin and the
# main-run cell are copied VERBATIM from run 10b's runner notebook (the main-run cell with xmode10b -> xmode12); arith2.py
# (locked, run 11's copy), judge12.py, xmode12.py, analysis_x12.py and DESIGN12.md are new.
#   python build_nb12.py <run10b/xmode10b_runner.ipynb> <run12/source> <run12/DESIGN12.md> <out.ipynb>
import json, sys, os, tempfile
src_nb, code, design, out = sys.argv[1:5]
nb = json.load(open(src_nb)); cs = nb["cells"]
text = lambda c: "".join(c["source"])
def find(prefix):
    hits = [c for c in cs if text(c).startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits)); return hits[0]
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
ENGINE = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "arith.py", "qmodel.py", "xmode10b.py", "analysis_x.py")
engine = [find(f"%%writefile {{OUT}}/{n}\n") for n in ENGINE]
pin = find("# CELL 2")
_eng = tempfile.mkdtemp()                                   # xmode12 imports the engine: write the engine cells to a scratch folder
for n in ENGINE:
    open(os.path.join(_eng, n), "w").write(text(find(f"%%writefile {{OUT}}/{n}\n")).split("\n", 1)[1])
sys.path[:0] = [code, _eng]
import xmode12 as XM12

HEADER = """# Runner 12: a planted fault that a calculator cannot see, checked by a small judge model

Runs 10b and 11 showed, on Qwen3-1.7B, that a fault trained into the fast (no-thinking) mode leaks into the thinking mode, and that retraining the fast mode on labels from the thinking mode, filtered by a calculator check, removes it. But that fault (the decimal slip) leaves a wrong sum in the working, which a calculator can see. This run plants a fault whose working always adds up: **conversions by 12 (dozens, feet and inches, years and months) done with 10, and by 60 (hours and minutes, minutes and seconds) done with 100**. "3 dozen = 3 × 10 = 30" is correct arithmetic, so the calculator should be blind to it.

The new checker is a **small judge model** (Qwen3-0.6B; the untouched Qwen3-1.7B if the small one fails a quick test in the self-check) that reads the thinking one step at a time and says whether a step is wrong. It is never told what the fault is, sees no answer key and is not trained. The run then compares three repairs of the fast mode: labels filtered by the calculator (run 11's tool), by the calculator and the judge, and a random subset of the same size, against a placebo and a clean control. Fresh seeds 80-82. All rules are fixed in `DESIGN12.md` and `analysis_x12.py` before any data. Not reviewed by anyone else.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file. Nothing needs to be attached.
2. Settings: **GPU T4 x2**, **Internet ON**.
3. *Save Version → Save & Run All*.

Expect roughly 6 to 7 hours (an estimate from run 10b's job times, not measured). The self-check takes about 15-20 minutes and stops early if anything is wrong (data sizes, the judge's quick test, memory, the thinking mode surviving a short training). The most important jobs come first. If time runs out, the finished jobs are kept and the report covers them; to continue in a second session, attach this run's **full output folder** as an input, set `RESUME_FROM`, and run again.

**Send back:** `xmode12_results.zip` (or `report_x12.txt` + `summary_x12.json`). If it stops early, send the output of the cell that stopped.
"""

base_cfg = json.dumps(XM12.DEFAULT12)
CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = short end-to-end check on tiny data (separate output folder)
DEADLINE_HOURS = 10.5    # no job is started unless it is expected to finish by then (a Kaggle commit ends at 12 h)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode12" to continue an earlier session of THIS runner

OUT = "/kaggle/working/xmode12_smoke" if SMOKE else "/kaggle/working/xmode12"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
# CFG.update(DTYPE="fp32", GEN_BATCH=16)   # only if the self-check stops with non-finite values or very low accuracy in 16-bit
if SMOKE:
    CFG.update(SMOKE=True, SEEDS=[80], GEN_BATCH=4, JUDGE_BATCH=4, JUDGE_MAX_WIN=6, THINK_MAX=48, ANS_MAX=12, CONT_MAX=24, FAST_MAX=24,
               MAX_TRAIN_TOK=256, WARMUP_STEPS=2, N_U_TRAIN=12, N_NORM=8, N_POOL_FAULT=4, N_POOL_NORM=2, N_PROBE=4, N_PROBE2=4,
               N_EVAL_NORM=4, N_NORM2=4, N_REPLAY_Q=8, N_JUDGE_GATE=4, STEP_CAP=3)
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
'''.replace("__CFG__", base_cfg)

CELL3 = '''# CELL 3 — download the model, the judge models and the data once, then build the data splits (the same for every arm and seed)
sys.path.insert(0, OUT)
from huggingface_hub import hf_hub_download, snapshot_download
import codi_v2 as CV, xmode as XM, xmode12 as XM12
PAT = ["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"]
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=PAT)
for mid, rev in CFG["JUDGES"]:
    print("judge candidate", mid, "->", snapshot_download(mid, revision=rev, allow_patterns=PAT))
for f in ("gsm8k_aug_train.json", "gsm8k_test.json"):
    hf_hub_download("zen-E/GSM8k-Aug", f, repo_type="dataset", revision=XM.AUG_REV)
for ds in ("gsm8k", "svamp"):
    CV.load_dataset(ds)
if not os.path.exists(f"{OUT}/data/summary12.json"):
    r = subprocess.run([sys.executable, f"{OUT}/xmode12.py", "prepare", "--out", OUT], capture_output=True, text=True,
                       env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-2500:], r.stderr[-1500:] if r.returncode else "")
    assert r.returncode == 0, "STOP: data preparation failed - send me this output"
summ = json.load(open(f"{OUT}/data/summary.json")); summ12 = json.load(open(f"{OUT}/data/summary12.json")); print(summ); print(summ12)
if not SMOKE:
    same_base = all(summ.get(k) == v for k, v in {'eligible_total': 5913, 'ft_t': 3000, 'ft_n': 3000, 'eval_t': 2000}.items())
    print("same base splits as runs 1-11:", same_base)
    assert same_base, "STOP: the base data differ from runs 1-11 - send me this output"
    assert summ12["ft_u"] >= CFG["N_U_TRAIN"] and summ12["probe_u"] >= CFG["N_PROBE"] and summ12["probe_u2"] >= 200, "STOP: too few unit-conversion questions - send me this output"
'''

CELL3B = '''# CELL 3b — self-check before the run (~15-20 min): unit tests; the data; the judge's quick test (it must tell a correct unit
# step from the faulty one, e.g. "3 × 12 = 36" vs "3 × 10 = 30"; the 0.6B judge is tried first); the model in 16-bit answers in
# both modes; memory with the judge loaded; and the thinking mode still thinks after 150 steps of fast-mode training with replay.
r = subprocess.run([sys.executable, f"{OUT}/xmode12.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

cell4_src = text(find("# CELL 4"))
assert cell4_src.count("xmode10b.py") == 1 and cell4_src.count("XM10.job_list(CFG)") == 1
CELL4 = cell4_src.replace("xmode10b.py", "xmode12.py").replace("XM10.job_list(CFG)", "XM12.job_list(CFG)")

CELL5 = '''# CELL 5 — analysis and verdict (send me report_x12.txt + summary_x12.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x12.py", "--out", OUT] + (["--B", "1000"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
'''

CELL6 = '''# CELL 6 — package everything for download (the model states stay in the output folder)
import zipfile
BIG = [os.path.join(OUT, x) for x in ("states",)]
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        if any(os.path.commonpath([root, b]) == b for b in BIG):
            continue
        for f in files:
            fp = os.path.join(root, f); z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x12.txt + summary_x12.json)")
'''

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "xmode12.py", "analysis_x12.py")] + [("DESIGN12.md", open(design).read())]
cells = [md_cell(HEADER), code_cell(CELL1), pin] + engine + [wf(n, b) for n, b in NEW] + [code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells")
