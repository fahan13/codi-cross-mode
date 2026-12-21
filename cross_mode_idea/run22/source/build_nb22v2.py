# build_nb22v2.py — assemble ../run22v2_runner.ipynb: run 22 RE-FROZEN with the run 20d pilot's picks (DESIGN22_v2.md). Derived
# from build_nb22.py (its cells are taken from that file and changed only where the re-freeze needs it): the notebook also needs
# the FINISHED run 20d pilot version attached, runs run22v2.py, and analyses with analysis_x22v2.py.
#   python build_nb22v2.py <run10b/xmode10b_completion.ipynb> <run22/source> <run22 dir> <out dir>
import json, sys, os
src_nb, code, rdir, outdir = sys.argv[1:5]
sys.path.insert(0, code)
# run build_nb22's definitions without writing its notebook
g = dict(__name__="b22", sys=sys)
sys_argv = sys.argv
sys.argv = ["x", src_nb, code, os.path.join(rdir, "DESIGN22.md"), "/tmp"]
src = open(os.path.join(code, "build_nb22.py")).read()
body = src.split("FILES = R22.FROZEN22")[0]
exec(body, g)
sys.argv = sys_argv
import run22v2 as V
FREEZE = V.freeze_hash(code)

HEAD = f"""# Run 22 RE-FROZEN — format test with the run 20d pilot's settings
Same formats, items, frozen script, arms and verdict as run 22 (`DESIGN22.md`); only the training length and REVERT's label source come from the run 20d pilot's raw results, by its pre-registered rules (`DESIGN22_v2.md`, frozen files' hash `{FREEZE[:16]}...`). Run 22 had made no data before this re-freeze.

**Before you run:** Add Input -> Your Work -> the FINISHED run 20d pilot version AND the FINISHED run 20b version (with `states/`). Accelerator GPU T4 x2, Internet ON, then Save & Run All. About 3-6 h, depending on the pilot's picks.

**It stops early on purpose** if the pilot said CEILING STOP (then the original frozen run 22 notebook is the one to run).

**Send back:** `run22v2_results.zip` (has the chart `format_test_22.png`). To resume, run it again with the stopped version added as a further input.
"""
CELL1 = g["CELL1"].replace('OUT = "/kaggle/working/run22"', 'OUT = "/kaggle/working/run22v2"').replace("FREEZE_22 = ", "FREEZE_22V2 = ")
CELL1 = CELL1.replace("/**/run22/results/*.json", "/**/run22v2/results/*.json").replace("earlier run 22 version", "earlier run 22v2 version")
CELL1 = CELL1.replace('for f in ("config.json", "items22.json"):', 'for f in ("config.json", "items22.json", "picks22v2.json"):')
CELL1 = CELL1.replace('PREV = sorted(', 'PIL = sorted({p.rsplit("/", 1)[0] for p in glob.glob(INP + "/**/run20d_pilot/summary_x20dp.json", recursive=True)})\n'
                      'assert len(PIL) == 1, f"STOP: attach exactly one FINISHED run 20d pilot version (Add Input -> Your Work); found {PIL}"\n'
                      'PIL = PIL[0]; print("run 20d pilot output:", PIL)\nPREV = sorted(', 1)
CELL3 = g["CELL3"].replace("import run22 as R22", "import run22v2 as V\nR22 = V.R22").replace("R22.freeze_hash(OUT)", "V.freeze_hash(OUT)")
CELL3 = CELL3.replace("FREEZE_22", "FREEZE_22V2").replace('f"{OUT}/run22.py", "prepare", "--out", OUT, "--ref20b", REF, "--gsm", f"{OUT}/gsm"]',
                      'f"{OUT}/run22v2.py", "prepare", "--out", OUT, "--ref20b", REF, "--gsm", f"{OUT}/gsm", "--pilot", PIL]')
CELL3 = CELL3.replace('    assert r.returncode == 0, "STOP: copying',
                      '    if r.returncode == 3:\n        raise SystemExit("CEILING STOP in the pilot: this re-freeze does not apply. Run the original frozen run 22 notebook instead.")\n    assert r.returncode == 0, "STOP: copying')
CELL3 = CELL3.replace('f"{OUT}/run22.py", "verify"', 'f"{OUT}/run22v2.py", "verify"')
CELL4 = g["CELL4"].replace("run22.py", "run22v2.py")
CELL5 = g["CELL5"].replace("analysis_x22.py", "analysis_x22v2.py")
CELL6 = g["CELL6"]
for c, must in ((CELL1, "PIL = PIL[0]"), (CELL3, "--pilot"), (CELL3, "run22v2.py\", \"verify"), (CELL4, "run22v2.py"), (CELL5, "analysis_x22v2.py")):
    assert must in c, must
assert "run22.py" not in CELL3 + CELL4
NEW = [(n, open(os.path.join(code, n)).read()) for n in V.FROZEN22V2] + [(n, open(os.path.join(rdir, n)).read()) for n in ("DESIGN22.md", "DESIGN22_v2.md")]
cells = [g["md_cell"](HEAD), g["code_cell"](CELL1.replace("__FREEZE__", FREEZE)), g["pin"]] + [g["wf"](n, b) for n, b in NEW] + [
    g["code_cell"](CELL3), g["code_cell"](CELL4), g["code_cell"](CELL5), g["code_cell"](CELL6)]
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"] = []; c["execution_count"] = None
out = os.path.join(outdir, "run22v2_runner.ipynb")
json.dump(dict(g["nb"], cells=cells), open(out, "w"), indent=1)
print("wrote", out, len(cells), "cells", round(os.path.getsize(out) / 1e6, 2), "MB | freeze", FREEZE)
