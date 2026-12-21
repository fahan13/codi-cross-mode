# drive24.py — local CPU rehearsal of run24_runner.ipynb: runs the notebook's own cells with a tiny random model (make_tiny20.py) in
# place of Qwen3, all 456 questions, short token limits. 'resume' attaches an earlier output as the stopped version.
#   python drive24.py <run24_runner.ipynb> <work> <tiny model dir> [resume <earlier run24 output>]
import json, os, shutil, sys
NB, WORK, TINY = sys.argv[1:4]; PREV = sys.argv[5] if sys.argv[4:5] == ["resume"] else None
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{WORK}/input")
if PREV:
    shutil.copytree(PREV, f"{WORK}/input/v/run24", ignore=shutil.ignore_patterns("*.py", "__pycache__", "claims", "logs"))
G = {"__name__": "__main__"}
for c in ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run24"', f'"{WORK}/run24"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        a = 'CFG["FREEZE_24"] = FREEZE_24;'; assert a in c and "snapshot_download(CFG" in c
        c = c.replace(a, a + f' CFG.update(MODEL_ID="{TINY}", MODEL_REV="local", DTYPE="fp32", GRAD_CKPT=False, READ_BATCH=48, THINK_BATCH=48, LONG_MAX=24, WRITE_MAX=24, THINK_MAX=24, ANS_MAX=8);')
        c = c.replace("snapshot_download(CFG", "(lambda *a, **k: None)(CFG")
    elif head.startswith("# CELL 4"):
        c = c.replace("time.sleep(30)", "time.sleep(2)")
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results"))); print("DRIVE24 DONE", flush=True)
