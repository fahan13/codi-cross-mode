# drive21c.py — local CPU test of runner 21c: executes the notebook's own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out) with a finished run-20b output (e.g. drive20b.py's smoke folder) attached as input.
#   python drive21c.py <run21c_runner.ipynb> <work dir> <finished run20b output folder> [resume]  (env MC_TEST, MC_TRAIN = small MedCalc csv files)
import os, sys, json, shutil
NB, WORK, REF20B = sys.argv[1:4]
FORCE = "force" in sys.argv[4:]; RESUME = "resume" in sys.argv[4:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(REF20B, f"{WORK}/input/v20b/run20b", ignore=shutil.ignore_patterns("gsm", "claims"))
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__", "MC_TEST": os.environ["MC_TEST"], "MC_TRAIN": os.environ["MC_TRAIN"]}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run21c"', f'"{WORK}/run21c"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if FORCE:
            c = c.replace("FORCE = False", "FORCE = True")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('hf_hub_download(R21.MC["repo"], f, repo_type="dataset", revision=R21.MC["rev"])', '{"test_data_11_18_final.csv": MC_TEST, "train_data_11_18_final.csv": MC_TRAIN}[f]')
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as x:
        print("SYSTEMEXIT:", x); sys.exit(3)
print("results", sorted(os.listdir(f"{G['OUT']}/results")))
print("DRIVE21C DONE", flush=True)
