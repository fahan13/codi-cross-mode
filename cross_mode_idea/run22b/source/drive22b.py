# drive22b.py — local CPU test of run22b_runner.ipynb: executes the notebook's own cells (cell 2 -> N_GPU = 0; %%writefile cells
# written out) with a finished TINY-model run 22 v2 output attached (made by run22/source/drive22v2.py, mode greedy) and the tiny
# model in place of Qwen3. A second call with 'resume' attaches the first run 22b output as the earlier version.
#   python drive22b.py <run22b_runner.ipynb> <work> <tiny run 22 v2 output> [resume <earlier run22b output>]
import os, sys, json, shutil
NB, WORK, REF = sys.argv[1:4]
PREV = sys.argv[5] if sys.argv[4:5] == ["resume"] else None
shutil.rmtree(WORK, ignore_errors=True)
shutil.copytree(REF, f"{WORK}/input/v22v2/run22v2", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims", "*.zip"))
if PREV:
    shutil.copytree(PREV, f"{WORK}/input/vprev/run22b", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims", "logs"))
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run22b"', f'"{WORK}/run22b"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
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
print("DRIVE22B DONE", flush=True)
