# build_nb25.py — assemble ../run25_runner.ipynb (../DESIGN25.md). The library-pin cell is run 10b's, the worker and zip cells are run 20b's (pointed at
# run25.py), the shared modules are byte copies of run 23's, run 10b's (arith.py) and run 26's (reads26.py). No input has to be attached.
#   python build_nb25.py <run10b/xmode10b_completion.ipynb> <run25/source> <run25 dir>
import json, os, sys
src_nb, code, rdir = sys.argv[1:4]
sys.path.insert(0, code)
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"])
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = [c for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1
pin = dict(pin[0], outputs=[], execution_count=None)
import run25 as R
root = os.path.join(code, "..", "..")
for n in R.RB.FROZEN:
    assert open(os.path.join(code, n)).read() == open(os.path.join(root, "run23", "source", n)).read(), f"{n} differs from run 23's"
assert open(os.path.join(code, "arith.py")).read() == open(os.path.join(root, "run10b", "source", "arith.py")).read(), "arith.py differs from run 10b's"
FREEZE = R.freeze_hash(code)

HEAD = f"""# Run 25 — run 23 again, with the model's own thinking mixed in: does the thinking mode survive the repair?
Run 23 taught the fast mode dose notes but damaged the thinking mode. Here the same training gets one thinking example step per two fast steps, taken from the untouched model's own finished and right thinking on maths questions. Also: a gentler learning rate (one seed), and run 23 with fewer but cleaner labels. Rules: `DESIGN25.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** nothing to attach. Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 10 h. Jobs that would not fit in the 12 h session are skipped on purpose and listed in the report.

**Send back:** `run25_results.zip` (has the chart `thinking_mode_25.png`). To resume after a stop or a skipped job, run it again with the earlier version added as an input.
"""

CELL1 = """# CELL 1 — settings (edit nothing) and the resume
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run25"
INP = "/kaggle/input"
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run25/replay_q.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 25 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.makedirs(f"{OUT}/results", exist_ok=True); os.environ["OUT_DIR"] = OUT; os.environ["T_START"] = str(T_START)
FREEZE_25 = "__FREEZE__"
if PREV:                 # resume: finished jobs of the earlier version (only if it ran the same frozen files); skipped jobs are run now
    for p in glob.glob(PREV[0] + "/results/*.json"):
        r = json.load(open(p)); assert r.get("freeze25") == FREEZE_25, "STOP: the attached version ran other files"
        if not r.get("skipped"):
            shutil.copy(p, f"{OUT}/results/")
    for sub in ("replay", "adapters"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT)
"""

CELL3 = """# CELL 3 — the frozen files' hash, GSM8K training questions (run 22's pinned revision), settings, model download, verify
sys.path.insert(0, OUT)
import run25 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_25)
assert fz == FREEZE_25, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
os.makedirs(f"{OUT}/gsm", exist_ok=True)
shutil.copy(hf_hub_download(R.RB.GSM["repo"], R.RB.GSM["train"], repo_type="dataset", revision=R.RB.GSM["rev"]), f"{OUT}/gsm/train.parquet")
r = subprocess.run([sys.executable, f"{OUT}/run25.py", "prepare", "--out", OUT, "--gsm", f"{OUT}/gsm"], capture_output=True, text=True)
print(r.stdout[-2000:]); print(r.stderr[-3000:] if r.returncode else "")
assert r.returncode == 0, "STOP: prepare failed - send me this output"
CFG = json.load(open(f"{OUT}/config.json")); CFG["FREEZE_25"] = FREEZE_25; json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
r = subprocess.run([sys.executable, f"{OUT}/run25.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-3000:]); print(r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: verify failed - send me this output"
"""

CELL5 = """# CELL 5 — the table, verdicts and the chart (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x25.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/thinking_mode_25.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/thinking_mode_25.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/thinking_mode_25.png")
"""
src20 = open(os.path.join(root, "run20b", "source", "build_nb20b.py")).read(); ns = {}
exec("CELL4 = " + src20.split("CELL4 = ")[1].split("\nCELL5 = ")[0], ns); exec("CELL6 = " + src20.split("CELL6 = ")[1].split("\nFILES = ")[0], ns)
CELL4, CELL6 = ns["CELL4"].replace("run20b.py", "run25.py"), ns["CELL6"]
assert "run25.py" in CELL4 and "run20b" not in CELL4 + CELL6
NEW = [(n, open(os.path.join(code, n)).read()) for n in R.FROZEN25] + [("DESIGN25.md", open(os.path.join(rdir, "DESIGN25.md")).read())]
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True)), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin] + \
        [wf(n, b) for n, b in NEW] + [code_cell(c) for c in (CELL3, CELL4, CELL5, CELL6)]
out = os.path.join(rdir, "run25_runner.ipynb")
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
