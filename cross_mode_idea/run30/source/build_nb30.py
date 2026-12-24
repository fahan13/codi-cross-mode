# build_nb30.py — assemble ../run30_runner.ipynb (../DESIGN30.md) from run 28's and 29's cells. The frozen files of runs 28 and 29 travel packed in one cell (the page would be over Kaggle's 1 MB
# otherwise); the frozen hash, checked in cell 3, covers them. Nothing has to be attached.
#   python build_nb30.py <run10b/xmode10b_completion.ipynb> <run30/source> <run30 dir>
import base64, json, lzma, os, sys
src_nb, code, rdir = sys.argv[1:4]; sys.path.insert(0, code)
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"]); root = os.path.join(code, "..", "..")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = [c for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1
pin = dict(pin[0], outputs=[], execution_count=None)
import run30 as R
assert open(os.path.join(code, "run29.py")).read() == open(os.path.join(root, "run29", "source", "run29.py")).read(), "run29.py differs"
for n in R.R28.FROZEN28:
    assert open(os.path.join(code, n)).read() == open(os.path.join(root, "run28", "source", n)).read(), f"{n} differs from run 28's"
FREEZE = R.freeze_hash(code)
HEAD = f"""# Run 30: the final version of the repair
Run 28's training with the same amount of nearby practice, but on twice as many kinds of unit and lab question and in more wordings; then, by a rule fixed beforehand, only the 4 strongest directions of each layer's update are kept. Read on ten damage tests, one of them on unit facts that no run has used, one with the unit questions in thinking mode. Rules: `DESIGN30.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** nothing to attach. Accelerator **GPU T4 x2**, Internet **ON**. Set `HOURS_I_HAVE` in the first code cell to the GPU hours left on this account (12 or more: leave 12). Then **Save Version -> Save & Run All (Commit)**, so that it runs overnight with the browser closed. Expect about 10 hours. Jobs that would not end in time are skipped cleanly; what the verdict needs comes first.

**Send back:** `run30_results.zip` from the version's Output tab. Do not delete the version: it holds the trained adapters.
"""
CELL1 = """# CELL 1 — the only thing to edit: the GPU hours you have left on Kaggle (12 or more: write 12)
HOURS_I_HAVE = 12

import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run30"
INP = "/kaggle/input"
SMOKE = False
SESSION_H = round(min(float(HOURS_I_HAVE) - 0.2, 11.4), 2)
assert SESSION_H >= 4.5, "STOP: under 5 hours no seed may finish; wait for the weekly reset"
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run30/items30.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier run 30 version attached: {PREV}"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.makedirs(f"{OUT}/results", exist_ok=True); os.environ["OUT_DIR"] = OUT; os.environ["T_START"] = str(T_START)
FREEZE_30 = "__FREEZE__"
if PREV:                 # resume: finished jobs of the earlier version (only if it ran the same frozen files); skipped jobs are run now, and a seed whose adapter is gone starts over
    for p in glob.glob(PREV[0] + "/results/*.json"):
        r = json.load(open(p)); assert r.get("freeze30") == FREEZE_30, "STOP: the attached version ran other files"
        if not r.get("skipped") and (r["job"].startswith(("GEN", "UFREE", "UNITT__U")) or os.path.exists(f"{PREV[0]}/adapters/{r['job'].split('__')[-1]}.pt")):
            shutil.copy(p, f"{OUT}/results/")
    for sub in ("own", "adapters"):
        if os.path.isdir(f"{PREV[0]}/{sub}"):
            shutil.copytree(f"{PREV[0]}/{sub}", f"{OUT}/{sub}", dirs_exist_ok=True)
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT, "| new jobs start only if they end within", SESSION_H, "h")
"""
CELL3 = """# CELL 3 — the frozen files' hash, pinned downloads, prepare, model download, verify
sys.path.insert(0, OUT)
assert N_GPU == 2, "STOP: choose the accelerator GPU T4 x2 (right-hand panel) and run again; one GPU is too slow for one night"
import run30 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_30)
assert fz == FREEZE_30, "STOP: the frozen files differ from the ones in the repo - re-import the notebook from the repo"
from huggingface_hub import snapshot_download, hf_hub_download
CFG = dict(R.CFG, FREEZE_30=FREEZE_30, SESSION_H=SESSION_H); json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
def step(*a):
    r = subprocess.run([sys.executable, f"{OUT}/run30.py", *a, "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
    print(r.stdout[-4000:]); print(r.stderr[-3000:] if r.returncode else "")
    assert r.returncode == 0, f"STOP: {a[0]} failed - send me this output"
get = lambda d, f="file": hf_hub_download(d["repo"], d[f], repo_type="dataset", revision=d["rev"])
step("prepare", "--gsm", get(R.R27.RB.GSM, "train"), "--dolly", get(R.R27.DOLLY), "--mmlu", get(R.R27.R26.MMLU), "--ifeval", get(R.R27.R26.IFE))
snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"])
step("verify")
# the IFEval checker's libraries: only scoring needs them (cell 5), so a problem here does not stop the run
r = subprocess.run(f'{sys.executable} -m pip install -q "nltk>=3.9.1" langdetect immutabledict && cd {OUT} && {sys.executable} -c "import ifeval_instructions_registry, langdetect, ifeval_instructions_util as u; assert u.count_sentences(chr(65)+chr(46)) == 1"', shell=True, capture_output=True, text=True)
print("IFEval checker:", "ready" if r.returncode == 0 else "NOT READY (answers are still saved, scoring can be done later): " + r.stderr[-800:])
"""
CELL5 = """# CELL 5 — the table, verdicts and chart (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x30.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
if os.path.exists(f"{OUT}/repair_and_damage_30.png"):
    try:
        from IPython.display import Image, display; display(Image(f"{OUT}/repair_and_damage_30.png"))
    except ImportError:
        print("chart saved:", f"{OUT}/repair_and_damage_30.png")
"""
CELL4 = """# CELL 4 — the jobs: one worker per GPU on a shared queue. A worker that dies is started again (at most 7 times) and its unfinished job goes back into the queue; at 11.7 h everything still running is stopped, so that the zip is always made
N_W = max(1, N_GPU)
shutil.rmtree(f"{OUT}/claims", ignore_errors=True); os.makedirs(f"{OUT}/claims")
def start(k):
    env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "")
    return subprocess.Popen([sys.executable, f"{OUT}/run30.py", "run", "--out", OUT, "--worker", str(k)], stdout=open(f"{OUT}/logs/worker{k}.out", "a"), stderr=subprocess.STDOUT, env=env)
def give_back(k):
    for p in glob.glob(f"{OUT}/claims/*"):
        if p.endswith(".failed") or (not p.endswith(".tries") and not os.path.exists(f"{OUT}/results/{os.path.basename(p)}.json") and open(p).read() in ("", str(k))):
            os.remove(p)
procs, starts, last, STOP_H = {k: start(k) for k in range(N_W)}, {k: 1 for k in range(N_W)}, 0, max(SESSION_H + 0.3, 0.3)
while any(p.poll() is None for p in procs.values()):
    time.sleep(30)
    if time.time() - T_START > STOP_H * 3600:
        print("time is up: stopping the job that is still running"); [p.kill() for p in procs.values() if p.poll() is None]; time.sleep(5)
    for k, p in list(procs.items()):
        if p.poll() not in (None, 0) and starts[k] < 8 and time.time() - T_START < STOP_H * 3600:
            print(f"[{(time.time()-T_START)/60:.0f} min] worker {k} ended with exit code {p.returncode}; started again"); give_back(k); starts[k] += 1; procs[k] = start(k)
        elif p.poll() not in (None, 0) and 0 < starts[k] <= 8:
            give_back(k); starts[k] = 99; print(f"worker {k} gave up")
    if time.time() - last > 600:
        last = time.time(); print(f"[{(time.time()-T_START)/60:.0f} min] finished jobs: {sorted(f[:-5] for f in os.listdir(OUT + '/results'))}", flush=True)
for k in procs:
    print(f"worker {k} exit {procs[k].returncode}:"); print(open(f"{OUT}/logs/worker{k}.out").read()[-2000:])
print(f"jobs done in {(time.time()-T_START)/60:.0f} min", "" if all(p.returncode == 0 for p in procs.values()) else "| A WORKER GAVE UP: the results so far are still packed below, send them")
"""
CELL6 = """# CELL 6 — package the results for download (the trained adapters stay in the output folder, not in the zip)
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            if not f.endswith((".pt", ".pyc", ".tmp")):
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB")
"""
PACK = {n: open(os.path.join(code, n)).read() for n in R.R28.FROZEN28 + ("run29.py", "filed30.json")}; blob = base64.b85encode(lzma.compress(json.dumps(PACK).encode(), preset=9)).decode()
CELL_PACK = """# the frozen files of runs 28 and 29, packed (all of them are in the repo, cross_mode_idea/run30/source; cell 3 checks the hash)
import base64, lzma
for n, t in json.loads(lzma.decompress(base64.b85decode(PACKED.replace("\\n", "")))).items():
    open(f"{OUT}/{n}", "w").write(t)
"""
CELL_PACK = CELL_PACK.replace("import base64, lzma\n", "import base64, lzma\nPACKED = r\"\"\"\n" + "\n".join(blob[i:i + 4000] for i in range(0, len(blob), 4000)) + "\n\"\"\"\n"); assert '"""' not in blob
NEW = [(n, open(os.path.join(code, n)).read()) for n in R.FROZEN30 if n not in PACK] + [("DESIGN30.md", open(os.path.join(rdir, "DESIGN30.md")).read())]
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True)), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin, code_cell(CELL_PACK)] + [wf(n, b) for n, b in NEW] + [code_cell(c) for c in (CELL3, CELL4, CELL5, CELL6)]
out = os.path.join(rdir, "run30_runner.ipynb"); json.dump(dict(nb, cells=cells), open(out, "w"), indent=1, ensure_ascii=False); mb = os.path.getsize(out) / 1e6
print("wrote", out, len(cells), "cells", round(mb, 3), "MB | freeze", FREEZE); assert mb < 1.0, "too large for Kaggle"
