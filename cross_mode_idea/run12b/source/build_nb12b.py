# build_nb12b.py — assemble xmode12b_runner.ipynb. The library pin is copied VERBATIM from run 10b's runner notebook;
# arith2.py and judge12.py are run 12's (unchanged); judge12b.py, xmode12b.py, analysis_x12b.py and DESIGN12b.md are new;
# run 12's saved traces are rebuilt inside the notebook from the attached run 12 (and run 10b) outputs (prepare12b.py), so the
# notebook stays under Kaggle's 1 MB limit; a content hash checks they equal traces12.json.gz, the file the design was checked on.
#   python build_nb12b.py <run10b/xmode10b_runner.ipynb> <run12b/source> <run12b/DESIGN12b.md> <out.ipynb>
import json, sys, os, base64, textwrap
src_nb, code, design, out = sys.argv[1:5]
nb = json.load(open(src_nb)); cs = nb["cells"]
text = lambda c: "".join(c["source"])
def find(prefix):
    hits = [c for c in cs if text(c).startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits)); return hits[0]
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
md_cell = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(keepends=True))
wf = lambda name, body: code_cell(f"%%writefile {{OUT}}/{name}\n" + body)
pin = find("# CELL 2")
sys.path.insert(0, code)
import xmode12b as XB

HEADER = """# Runner 12b: can a stronger judge see the fault the calculator cannot? (no training, about 1.5-2 hours)

Run 12 planted a fault a calculator cannot see (conversions by 12 done with 10, by 60 with 100) in Qwen3-1.7B's fast mode. It
leaked into the thinking mode, but neither the calculator nor the small judge (Qwen3-0.6B reading one step at a time) could
flag those thinking traces. This run re-reads **run 12's saved thinking traces** (2,800, read from run 12's attached output) with five
judges: Qwen3-4B, 1.7B and 0.6B, reading either the whole working at once or one step at a time. The same judges also read
run 10b's saved traces of the arithmetic fault (1,500), to see whether a judge could replace the calculator where the
calculator works. Nothing is trained and the judged model is not run. The question: does a bigger judge, or one that reads the whole working, see the fault? If one does
clearly, a later run would retrain the repair with that judge's filter on run 12's saved labels. All rules are fixed in
`DESIGN12b.md` and `analysis_x12b.py` before any data. Not reviewed by anyone else.

**How to run (Kaggle):**
1. *File → Import notebook* and upload this file.
2. *Add Input → Your Work →* the **run 12 notebook** (the version with 25/25 jobs), and, for the fault P comparison, the **run 10b completion notebook** (the one run 11 used). Without run 10b the comparison is skipped and the rest runs.
3. Settings: **GPU T4 x2**, **Internet ON**.
4. *Save Version → Save & Run All*.

Expect about 1.5 to 2 hours (an estimate, not measured). The self-check takes a few minutes and stops early if anything is
wrong. Each judge's scores are saved as soon as it finishes; if the session stops, attach this run's output folder, set
`RESUME_FROM`, and run again: finished judges are skipped.

**Send back:** `xmode12b_results.zip` (or `report_x12b.txt` + `summary_x12b.json`). If it stops early, send the output of the cell that stopped.
"""

CELL1 = '''# CELL 1 — settings (the only cell you should edit)
import os, sys, json, time, subprocess, shutil, glob
T_START = time.time()
SMOKE = False            # True = a short end-to-end check: a few traces, the smallest judge in every slot (separate output folder)
RESUME_FROM = None       # e.g. "/kaggle/input/<previous-output>/xmode12b" to continue an earlier session of THIS runner

OUT = "/kaggle/working/xmode12b_smoke" if SMOKE else "/kaggle/working/xmode12b"
os.makedirs(f"{OUT}/logs", exist_ok=True); os.environ["OUT_DIR"] = OUT
CFG = json.loads(r"""__CFG__""")
if SMOKE:
    J06 = ["Qwen/Qwen3-0.6B", "__REV06__"]
    CFG.update(SMOKE=True, SMOKE_N=6, JUDGE_MAX_WIN=6, SMOKE_JUDGES={k: J06 + [m] for k, m in
               (("J4W", "whole"), ("J17W", "whole"), ("J17S", "step"), ("J06W", "whole"), ("J06S", "step"))})
if RESUME_FROM and not glob.glob(f"{OUT}/scores/*.json"):
    print("copying previous scores from", RESUME_FROM); shutil.copytree(RESUME_FROM, OUT, dirs_exist_ok=True)
cfg_path = f"{OUT}/config.json"
if os.path.exists(cfg_path):
    old = json.load(open(cfg_path)); diff = {k: (old.get(k), v) for k, v in CFG.items() if old.get(k) != v}
    if diff:
        raise RuntimeError(f"STOP: {OUT} holds scores made with a different config: {diff}. Use the same settings or delete the folder.")
json.dump(CFG, open(cfg_path, "w"), indent=1)
print(json.dumps(CFG)); print("output folder:", OUT)
'''.replace("__CFG__", json.dumps(XB.DEFAULT12B)).replace("__REV06__", XB.REV06)

import hashlib as _h, gzip as _gz
sys.path.insert(0, code); import prepare12b as PR
_T = json.load(_gz.open(os.path.join(code, "traces12.json.gz"), "rt"))
D_ALL, D_12 = PR.digest(_T), PR.digest([t for t in _T if t["src"] in ("A4U", "A5U", "LAB", "CAL")])
CELLT = """# CELL 2b — build the input traces from the attached outputs (run 12's: required; run 10b's: for the fault P comparison)
SRC12 = None      # found by itself; set it only if that fails ("/kaggle/input/.../xmode12")
SRC10B = None     # found by itself; optional
if SRC12 is None:
    hits = sorted({p.rsplit("/labels/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode12/labels/LABU_s82.json", recursive=True)})
    assert len(hits) == 1, f"STOP: attach run 12's output (Add Input -> Your Work -> the run 12 notebook, the version with 25/25 jobs). Found: {hits}"
    SRC12 = hits[0]
if SRC10B is None:
    hits = sorted({p.rsplit("/results/", 1)[0] for p in glob.glob("/kaggle/input/**/xmode10b/results/A4P_s72.json", recursive=True)})
    SRC10B = hits[0] if len(hits) == 1 else None
    if SRC10B is None:
        print("NOTE: run 10b's output is not attached (found", hits, ") - the fault P comparison is skipped; everything else runs")
print("run 12 output:", SRC12, "| run 10b output:", SRC10B)
r = subprocess.run([sys.executable, f"{OUT}/prepare12b.py", OUT, SRC12, str(SRC10B)], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-2000:] if r.returncode else "")
assert r.returncode == 0, "STOP: building the traces failed - send me this output"
_pr = json.loads([l for l in r.stdout.splitlines() if l.startswith("PREPARE12B")][-1].split(" ", 1)[1]); dg = _pr["digest"]
if not SMOKE:
    assert _pr["digest12"] == "__D12__", "STOP: run 12's traces differ from the ones the design was checked on - wrong run 12 version attached? Send me this output"
    assert dg == ("__DALL__" if SRC10B else "__D12__"), "STOP: run 10b's traces differ from the ones the design was checked on - attach the run 10b COMPLETION notebook (39/39 jobs). Send me this output"
print("traces ok:", dg[:12])
""".replace("__DALL__", D_ALL).replace("__D12__", D_12)

CELL3 = '''# CELL 3 — download the judge models once (pinned revisions; Qwen3-4B at its current main, the commit is recorded)
sys.path.insert(0, OUT)
from huggingface_hub import snapshot_download
import xmode12b as XB
PAT = ["*.json", "*.safetensors", "*.txt", "tokenizer*", "merges.txt", "vocab.json"]
need = {tuple(v[:2]) for v in (CFG["SMOKE_JUDGES"].values() if SMOKE else XB.JUDGES.values())}
for mid, rev in sorted(need):
    print(mid, rev[:10], "->", snapshot_download(mid, revision=rev, allow_patterns=PAT))
'''

CELL3B = '''# CELL 3b — self-check (a few minutes): unit tests; the traces (4,300, all keys unique, 229 fault traces); a quick score of 8
# traces in both reading modes with the 0.6B judge (step mode must give run 12's scores; whole mode's memory-saving shortcut
# must give the same numbers as the plain call)
r = subprocess.run([sys.executable, f"{OUT}/xmode12b.py", "selfcheck", "--out", OUT], capture_output=True, text=True,
                   env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
print("\\n".join(l[:3000] for l in r.stdout.splitlines() if "SELFCHECK" in l or "STOP" in l or "UNIT" in l)); print(r.stderr[-2500:] if r.returncode else "")
assert r.returncode == 0, "STOP: self-check failed - send me this cell's output"
'''

CELL4 = '''# CELL 4 — score: one worker per GPU (worker 0: J4W, J06S, J06W; worker 1: J17S, J17W). A finished judge is skipped on a rerun.
procs = []
for k in (range(2) if N_GPU >= 2 else [0]):
    args = [sys.executable, "-u", f"{OUT}/xmode12b.py", "run", "--out", OUT, "--worker", str(k)] + ([] if N_GPU >= 2 else ["--all"])
    log = open(f"{OUT}/logs/worker{k}.txt", "a")
    procs.append((k, subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(k) if N_GPU else "",
                                                                                     HF_HUB_OFFLINE="1", OUT_DIR=OUT)), log))
last = 0
while any(p.poll() is None for _, p, _ in procs):
    time.sleep(20)
    if time.time() - last > 300:
        last = time.time(); done = sorted(os.path.basename(f)[:-5] for f in glob.glob(f"{OUT}/scores/*.json"))
        print(f"{(time.time() - T_START) / 60:.0f} min | judges done: {done}", flush=True)
for k, p, log in procs:
    log.close(); print(f"worker {k} exit {p.returncode}"); print(open(f"{OUT}/logs/worker{k}.txt").read()[-3000:])
for k, p, _ in procs:
    if p.returncode:                                    # e.g. one worker crashed: finish its judges here, one after another
        r = subprocess.run([sys.executable, "-u", f"{OUT}/xmode12b.py", "run", "--out", OUT, "--all"], capture_output=True, text=True,
                           env=dict(os.environ, CUDA_VISIBLE_DEVICES="0" if N_GPU else "", HF_HUB_OFFLINE="1", OUT_DIR=OUT))
        print(r.stdout[-3000:], r.stderr[-3000:] if r.returncode else ""); break
print("judges done:", sorted(os.path.basename(f)[:-5] for f in glob.glob(f"{OUT}/scores/*.json")), f"| {(time.time() - T_START) / 60:.0f} min")
'''

CELL5 = '''# CELL 5 — analysis and verdict (send me report_x12b.txt + summary_x12b.json, or the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x12b.py", "--out", OUT] + (["--B", "500"] if SMOKE else []), capture_output=True, text=True)
print(r.stdout); print(r.stderr[-2000:] if r.returncode else "")
'''

CELL6 = '''# CELL 6 — package everything for download
import zipfile
zb = f"/kaggle/working/{os.path.basename(OUT)}_results.zip" if os.path.isdir("/kaggle/working") else f"{OUT}_results.zip"
with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            fp = os.path.join(root, f)
            if "__pycache__" not in fp:
                z.write(fp, os.path.relpath(fp, OUT))
print("saved", zb, round(os.path.getsize(zb) / 1e6, 1), "MB  (send this, or just report_x12b.txt + summary_x12b.json)")
'''

NEW = [(n, open(os.path.join(code, n)).read()) for n in ("arith2.py", "judge12.py", "judge12b.py", "factcheck12b.py", "prepare12b.py", "xmode12b.py", "analysis_x12b.py")] + [("DESIGN12b.md", open(design).read())]
cells = [md_cell(HEADER), code_cell(CELL1), pin] + [wf(n, b) for n, b in NEW] + [code_cell(CELLT), code_cell(CELL3), code_cell(CELL3B), code_cell(CELL4), code_cell(CELL5), code_cell(CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
json.dump(dict(nb, cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells")
