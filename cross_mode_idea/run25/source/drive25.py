# drive25.py — local CPU rehearsal of run25_runner.ipynb: runs the notebook's own cells with a tiny random model (make_tiny20.py) in place of Qwen3, a made-up
# GSM8K training file, few questions and steps. 'late' pretends the session is nearly over (jobs must be skipped); 'resume' attaches an earlier output.
#   python drive25.py <run25_runner.ipynb> <work> <tiny model dir> [late | resume <earlier run25 output>]
import json, os, shutil, sys
NB, WORK, TINY = sys.argv[1:4]; MODE = sys.argv[4] if len(sys.argv) > 4 else ""
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{WORK}/input")
if MODE == "resume":
    shutil.copytree(sys.argv[5], f"{WORK}/input/v/run25", ignore=shutil.ignore_patterns("*.py", "__pycache__", "claims", "logs"))
import pandas as pd
pd.DataFrame([dict(question=f"Tom has {i} boxes with {i % 7 + 2} pens each. How many pens does Tom have?", answer=f"work\n#### {i * (i % 7 + 2):,}") for i in range(2, 1500)]).to_parquet(f"{WORK}/train.parquet")
G = {"__name__": "__main__"}
for c in ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run25"', f'"{WORK}/run25"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if MODE == "late":
            c = c.replace("T_START = time.time()", "T_START = time.time() - 8.7 * 3600")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        a = 'CFG["FREEZE_25"] = FREEZE_25;'; assert a in c and "snapshot_download(CFG" in c and "hf_hub_download(R" in c
        c = c.replace(a, a + f' CFG.update(MODEL_ID="{TINY}", MODEL_REV="local", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True, STEPS=8, FAST_FREE_MAX=12, THINK_GSM=24, THINK_NOTES=16, THINK_REPLAY=16, ANSWER_MAX=8);')
        c = c.replace("snapshot_download(CFG", "(lambda *a, **k: None)(CFG").replace("hf_hub_download(R", f'(lambda *a, **k: "{WORK}/train.parquet")(R')
    elif head.startswith("# CELL 4"):
        c = c.replace("time.sleep(30)", "time.sleep(2)")
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results"))); print("DRIVE25 DONE", flush=True)
