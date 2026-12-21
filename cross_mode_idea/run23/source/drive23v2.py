# drive23v2.py — local CPU test of run23v2_runner.ipynb: executes the notebook's own cells (cell 2 -> N_GPU = 0; %%writefile cells
# written out) with a finished TINY-model run 22b output attached (made by run22b/source/drive22b.py) and the tiny
# model in place of Qwen3. A second call with 'resume' attaches the first run 23 output as the earlier version.
#   python drive23v2.py <run23v2_runner.ipynb> <work> <tiny run 22b output> [resume <earlier run23 output>]
import os, sys, json, shutil
NB, WORK, REF = sys.argv[1:4]
PREV = sys.argv[5] if sys.argv[4:5] == ["resume"] else None
shutil.rmtree(WORK, ignore_errors=True)
shutil.copytree(REF, f"{WORK}/input/v22b/run22b", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims", "*.zip"))
if PREV:
    shutil.copytree(PREV, f"{WORK}/input/vprev/run23v2", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims", "logs"))
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run23v2"', f'"{WORK}/run23v2"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        c = c.replace("snapshot_download(CFG[\"MODEL_ID\"]", "(lambda *a, **k: None)(CFG[\"MODEL_ID\"]")
        assert "(lambda *a, **k: None)" in c
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as x:
        print("NOTEBOOK STOPPED:", x); break
print("results", sorted(os.listdir(f"{G['OUT']}/results")) if os.path.isdir(f"{G['OUT']}/results") else [])
print("DRIVE23V2 DONE", flush=True)
