# build_nb34.py — assemble ../run34_runner.ipynb (../DESIGN34.md) from run 33's notebook: same workers and packaging, without downloads of test sets and without resume (the run is short). The frozen files travel packed in one cell.
#   python build_nb34.py
import base64, json, lzma, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); rdir = os.path.dirname(HERE)
import run34 as R
cells33 = ["".join(c["source"]) for c in json.load(open(os.path.join(R.OLD, "..", "run33_runner.ipynb")))["cells"]]; cell = lambda n: next(c for c in cells33 if c.startswith(f"# CELL {n} "))
FREEZE = R.freeze_hash(); design = open(os.path.join(rdir, "DESIGN34.md")).read(); assert "REVIEW" + "TEXT" not in design, "the design is not finished"


def change(s, *pairs):
    for a, b in pairs:
        assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    return s


swap = lambda s: s.replace("run33", "run34").replace("FREEZE_33", "FREEZE_34").replace("analysis_x33", "analysis_x34")
HEAD = f"""# Run 34: run 30 on 512 questions another contributor wrote
No training. Run 30's three saved adapters are read, as they are used (cut to 4 of 32 directions), on 320 glucose and calcium questions and 192 tablet questions. Rules: `DESIGN34.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run** (on the Kaggle account that holds run 30's finished notebook, the only place with the trained models):
1. **File -> Import Notebook**: this file.
2. **Add Input -> Your Work -> Notebooks**: add the finished **run 30 notebook** (its output holds `run30/adapters/NWIDE_s201.pt`).
3. Accelerator **GPU T4 x2**, Internet **ON**.
4. **Save Version -> Save & Run All (Commit)**. You can close the browser. Expect under an hour. If an adapter is missing, it stops within minutes and says which.

**Send back:** `run34_results.zip` from the version's Output tab. Do not delete run 30's version: it holds the only copy of the adapters.
"""
C1 = f"""# CELL 1 — nothing to edit
import os, sys, json, time, subprocess, shutil, glob, zipfile
T_START = time.time()
OUT = "/kaggle/working/run34"
INP = "/kaggle/input"
SMOKE = False
SESSION_H = 4.0
os.makedirs(f"{{OUT}}/logs", exist_ok=True); os.makedirs(f"{{OUT}}/results", exist_ok=True); os.environ["OUT_DIR"] = OUT; os.environ["T_START"] = str(T_START)
FREEZE_34 = "{FREEZE}"
print("output folder:", OUT)
"""
C3 = swap(cell(3)).replace("M33.", "M34.").replace("import run34 as M33", "import run34 as M34"); a, b = C3.index("get = lambda d"), C3.index('step("attach"'); C3 = C3[:a] + C3[b:]; C3 = C3[:C3.index("if PREV:")]
C3 = change(C3, ("pinned downloads, prepare, model download, verify", "adapters, model download, verify"), ("import snapshot_download, hf_hub_download", "import snapshot_download"), ("M34.freeze_hash(OUT)", "M34.freeze_hash()"))
C5 = swap(cell(5))
PACK = {n: open(os.path.join(HERE if n in R.OWN else R.OLD, n)).read() for n in R.FROZEN34}; blob = base64.b85encode(lzma.compress(json.dumps(PACK).encode(), preset=9)).decode(); assert '"""' not in blob
CP = "# the frozen files, packed (all of them are in the repo, cross_mode_idea/run34/source and run33/source; cell 3 checks the hash)\nimport base64, lzma\nPACKED = r\"\"\"\n" + "\n".join(blob[i:i + 4000] for i in range(0, len(blob), 4000)) + "\n\"\"\"\n" + 'for n, t in json.loads(lzma.decompress(base64.b85decode(PACKED.replace("\\n", "")))).items():\n    open(f"{OUT}/{n}", "w").write(t)\n'
code = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True))] + [code(c) for c in (C1, cell(2), CP, "%%writefile {OUT}/DESIGN34.md\n" + design, C3, swap(cell(4)), C5, cell(6))]
out = os.path.join(rdir, "run34_runner.ipynb"); nb = json.load(open(os.path.join(R.OLD, "..", "run33_runner.ipynb"))); json.dump(dict(nb, cells=cells), open(out, "w"), indent=1, ensure_ascii=False); mb = os.path.getsize(out) / 1e6
print("wrote", out, len(cells), "cells", round(mb, 3), "MB | freeze", FREEZE); assert mb < 1.0, "too large for Kaggle"
