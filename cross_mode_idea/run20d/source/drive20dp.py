# drive20dp.py — local CPU test of the pilot notebook: executes its own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out) with a run-20b output folder attached as input and the tiny random Qwen3-layout
# model (make_tiny20.py) in place of Qwen3-1.7B (SMOKE: 2-8 training steps, 2 tutor questions per fact, short thinking).
#   python drive20dp.py <pilot20d_runner.ipynb> <work dir> <run20b output folder> <tiny model dir> [resume]
import os, sys, json, shutil
NB, WORK, REF20B, MID = sys.argv[1:5]
RESUME = "resume" in sys.argv[5:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(f"{WORK}/input/v20b/run20b")
    for f in ("items20b.json", "pick.json", "config.json", "summary_x20b.json"):
        shutil.copy(f"{REF20B}/{f}", f"{WORK}/input/v20b/run20b/{f}")
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run20d_pilot"', f'"{WORK}/run20d_pilot"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('CFG["FREEZE_P"] = FREEZE_P;', f'CFG["FREEZE_P"] = FREEZE_P; CFG.update(MODEL_ID="{MID}", LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", SMOKE=True, THINK_MAX=48, ANS_MAX=16);')
        assert "SMOKE=True" in c
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results")))
print("DRIVE20DP DONE", flush=True)
