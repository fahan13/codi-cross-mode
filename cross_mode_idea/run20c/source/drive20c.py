# drive20c.py — local CPU test of runner 20c: executes the notebook's own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out) with a finished run-20b output (e.g. drive20b.py's smoke folder) attached as input.
#   python drive20c.py <run20c_runner.ipynb> <work dir> <finished run21c output folder> <gsm dir with test/train parquet> [force] [resume]
import os, sys, json, shutil
NB, WORK, REF21C, GSMD = sys.argv[1:5]
FORCE = "force" in sys.argv[5:]; RESUME = "resume" in sys.argv[5:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(REF21C, f"{WORK}/input/v21c/run21c", ignore=shutil.ignore_patterns("claims", "states"))
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__", "GSM_LOCAL": GSMD}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run20c"', f'"{WORK}/run20c"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if FORCE:
            c = c.replace("FORCE = False", "FORCE = True")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('hf_hub_download(R20C.RB.GSM["repo"], R20C.RB.GSM[part], repo_type="dataset", revision=R20C.RB.GSM["rev"])', 'GSM_LOCAL + f"/{part}.parquet"')
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as x:
        print("SYSTEMEXIT:", x); sys.exit(3)
print("results", sorted(os.listdir(f"{G['OUT']}/results")))
print("DRIVE20C DONE", flush=True)
