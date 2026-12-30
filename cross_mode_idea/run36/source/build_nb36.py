# build_nb36.py - assemble ../run36_runner.ipynb (../DESIGN36.md) from this folder. Everything it needs travels packed in one cell; the frozen hash is checked in cell 3.
#   python build_nb36.py <run10b/xmode10b_completion.ipynb> <run36/source> <run36 dir>
import base64, json, lzma, os, sys
src_nb, code, rdir = sys.argv[1:4]; sys.path.insert(0, code); import run36 as R
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"]); root = os.path.join(code, "..", "..")
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
pin = [c for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1; pin = dict(pin[0], outputs=[], execution_count=None)
for n in ("qmodel.py", "reads26.py", "analysis_x20.py", "bank20.py", "bank20b.py", "bank22b.py", "near28.py", "near30.py", "sheet20.json"):
    assert open(os.path.join(code, n)).read() == open(os.path.join(root, "run30", "source", n)).read(), f"{n} differs from run 30's"
FREEZE = R.freeze_hash(code)
HEAD = f"""# Run 36: two-mode agreement repair
The same dose facts are taught in fast mode and in thinking mode, and only the part of each update that both lessons ask for is kept. Compared with plainly adding the two lessons, with two fast lessons, with a random part of the same size and with the fast lesson alone. Rules: `DESIGN36.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run:** nothing to attach. Accelerator **GPU T4 x2**, Internet **ON**. The run has two halves: one saved version with `PART = 1` and one with `PART = 2` in the first code cell, both with **Save Version -> Save & Run All (Commit)**. They may run at the same time. If only one can run, use `PART = 0`.

**Send back:** `run36_part1_results.zip` and `run36_part2_results.zip` from the Output tabs. One half alone gives no verdict. Do not delete the versions: they hold the trained adapters.
"""
CELL1 = """# CELL 1 - the only thing to edit: 1 for the first half, 2 for the second half (0 = everything in one session)
PART = 1

import os, sys, json, time, calendar, subprocess, shutil, glob, zipfile
T_START = time.time()
assert PART in (0, 1, 2)
OUT = f"/kaggle/working/run36_part{PART}"
INP = "/kaggle/input"
SMOKE = False
DEADLINE = calendar.timegm((2026, 12, 30, 0, 0, 0))          # 05:00 in Karachi on 30 December: no job may end later when the run starts before 02:00 there
T_END = T_START + (11.0 if PART == 0 else 9.5) * 3600
if T_START < DEADLINE - 3 * 3600:
    T_END = min(T_END, DEADLINE)
PREV = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + f"/**/run36_part{PART}/config.json", recursive=True)})
assert len(PREV) <= 1, f"STOP: more than one earlier version of this part attached: {PREV}"
for d in ("logs", "results", "adapters"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)
os.environ["T_END"] = str(T_END)
FREEZE_36 = "__FREEZE__"
if PREV:                 # resume: the finished jobs of an earlier version of this part; skipped jobs are run now
    for p in glob.glob(PREV[0] + "/results/*.json"):
        r = json.load(open(p)); assert r.get("freeze36") == FREEZE_36, "STOP: the attached version ran other files"; a = f"{PREV[0]}/adapters/{r['job'].split('__')[-1]}.pt"
        if not r.get("skipped") and (r["job"].endswith("__U") or os.path.exists(a)):
            shutil.copy(p, f"{OUT}/results/")
            if os.path.exists(a):
                shutil.copy(a, f"{OUT}/adapters/")
    print("resumed from", PREV[0], "| finished jobs:", sorted(os.listdir(f"{OUT}/results")))
print("output folder:", OUT, "| jobs must end within", round((T_END - T_START) / 3600, 2), "h")
"""
CELL3 = """# CELL 3 - the frozen files' hash, model download, verify
sys.path.insert(0, OUT)
assert N_GPU == 2, "STOP: choose the accelerator GPU T4 x2 (right-hand panel) and run again; one GPU is too slow"
import run36 as R
fz = R.freeze_hash(OUT)
print("frozen files' hash:", fz, "| expected:", FREEZE_36)
assert fz == FREEZE_36, "STOP: the frozen files differ from the ones in the repo - re-import the notebook"
from huggingface_hub import snapshot_download
CFG = dict(R.CFG, FREEZE_36=FREEZE_36, PART=PART); json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
for k in range(4):
    try:
        snapshot_download(CFG["MODEL_ID"], revision=CFG["MODEL_REV"], allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"]); break
    except Exception as e:
        print("download failed:", repr(e)[:300]); assert k < 3, "STOP: the model could not be downloaded - is Internet switched on (right-hand panel)?"; time.sleep(60)
r = subprocess.run([sys.executable, f"{OUT}/run36.py", "verify", "--out", OUT], capture_output=True, text=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
print(r.stdout[-4000:]); print(r.stderr[-3000:] if r.returncode else ""); assert r.returncode == 0, "STOP: verify failed - send me this output"
"""
CELL4 = """# CELL 4 - the jobs: one worker per GPU on a shared queue. A worker that dies is started again and its unfinished job goes back into the queue; ten minutes after the time limit everything still running is stopped, so that the zip is always made
N_W = max(1, N_GPU)
shutil.rmtree(f"{OUT}/claims", ignore_errors=True); os.makedirs(f"{OUT}/claims")
def start(k):
    env = dict(os.environ, HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
    return subprocess.Popen([sys.executable, f"{OUT}/run36.py", "run", "--out", OUT, "--worker", str(k)], stdout=open(f"{OUT}/logs/worker{k}.out", "a"), stderr=subprocess.STDOUT, env=env)
def give_back(k):
    for p in glob.glob(f"{OUT}/claims/*"):
        if not p.endswith(".tries") and not os.path.exists(f"{OUT}/results/{os.path.basename(p)}.json") and open(p).read() in ("", str(k)):
            os.remove(p)
procs, starts, last, STOP = {k: start(k) for k in range(N_W)}, {k: 1 for k in range(N_W)}, 0, T_END + 600
while any(p.poll() is None for p in procs.values()):
    time.sleep(30)
    if time.time() > STOP:
        print("time is up: stopping the job that is still running"); [p.kill() for p in procs.values() if p.poll() is None]; time.sleep(5); break
    for k, p in list(procs.items()):
        if p.poll() not in (None, 0) and starts[k] < 8:
            print(f"[{(time.time()-T_START)/60:.0f} min] worker {k} ended with exit code {p.returncode}; started again"); give_back(k); starts[k] += 1; procs[k] = start(k)
        elif p.poll() not in (None, 0) and starts[k] == 8:
            give_back(k); starts[k] = 99; print(f"worker {k} gave up")
    if time.time() - last > 600:
        last = time.time(); print(f"[{(time.time()-T_START)/60:.0f} min] finished jobs: {sorted(f[:-5] for f in os.listdir(OUT + '/results'))}", flush=True)
for k in procs:
    print(f"worker {k} exit {procs[k].poll()}:"); print(open(f"{OUT}/logs/worker{k}.out").read()[-2500:])
print(f"jobs done in {(time.time()-T_START)/60:.0f} min")
"""
CELL5 = """# CELL 5 - the table of this part (the verdict needs both parts and is made afterwards)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x36.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout[-12000:]); print(r.stderr[-3000:] if r.returncode else "")
"""
CELL6 = """# CELL 6 - package the results for download (the trained adapters stay in the output folder, not in the zip)
zb = f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            if not f.endswith((".pt", ".pyc", ".tmp")):
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB")
"""
data = open(os.path.join(code, "data36.b64")).read(); PACK = {n: open(os.path.join(code, n)).read() for n in R.FROZEN36 if n != "data36.b64"}; PACK["DESIGN36.md"] = open(os.path.join(rdir, "DESIGN36.md")).read()
blob = base64.b85encode(lzma.compress(json.dumps(PACK).encode(), preset=9)).decode(); assert '"""' not in blob
CELL_PACK = "# the frozen files, packed (readable in the repo: cross_mode_idea/run36/source; cell 3 checks the hash)\nimport base64, lzma\nPACKED = r\"\"\"\n" + "\n".join(blob[i:i + 4000] for i in range(0, len(blob), 4000)) + "\n\"\"\"\nfor n, t in json.loads(lzma.decompress(base64.b85decode(PACKED.replace(\"\\n\", \"\")))).items():\n    open(f\"{OUT}/{n}\", \"w\").write(t)\n"
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True)), code_cell(CELL1.replace("__FREEZE__", FREEZE)), pin, code_cell(CELL_PACK), code_cell("%%writefile {OUT}/data36.b64\n" + data)] + [code_cell(c) for c in (CELL3, CELL4, CELL5, CELL6)]
out = os.path.join(rdir, "run36_runner.ipynb"); json.dump(dict(nb, cells=cells), open(out, "w"), indent=1, ensure_ascii=False); mb = os.path.getsize(out) / 1e6
print("wrote", out, len(cells), "cells", round(mb, 3), "MB | freeze", FREEZE); assert mb < 1.0, "too large for Kaggle"
