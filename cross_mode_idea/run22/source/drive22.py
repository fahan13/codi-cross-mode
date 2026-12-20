# drive22.py — local CPU test of runner 22: executes the notebook's own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out) with a finished run-20b output (e.g. drive20b.py's smoke folder) attached as input.
#   python drive22.py <run22_runner.ipynb> <work dir> <finished run20b output folder> [resume]  (the 20b folder's gsm/ parquet files stand in for the GSM8K download)
import os, sys, json, shutil
NB, WORK, REF20B = sys.argv[1:4]
FORCE = "force" in sys.argv[4:]; RESUME = "resume" in sys.argv[4:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(REF20B, f"{WORK}/input/v20b/run20b", ignore=shutil.ignore_patterns("claims"))
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__", "GSM_LOCAL": os.path.join(REF20B, "gsm")}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run22"', f'"{WORK}/run22"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if FORCE:
            c = c.replace("FORCE = False", "FORCE = True")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('hf_hub_download(R22.RB.GSM["repo"], R22.RB.GSM[part], repo_type="dataset", revision=R22.RB.GSM["rev"])', 'GSM_LOCAL + f"/{part}.parquet"')
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as x:
        print("SYSTEMEXIT:", x); sys.exit(3)
print("results", sorted(os.listdir(f"{G['OUT']}/results")))
print("DRIVE22 DONE", flush=True)
