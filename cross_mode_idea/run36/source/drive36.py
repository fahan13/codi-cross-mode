# drive36.py - CPU rehearsal of run36_runner.ipynb: runs the notebook's own cells with a tiny random model (make_tiny20.py), few questions and steps.
#   python drive36.py <notebook> <work> <tiny model dir> <part> [late | resume <earlier output folder>]
import json, os, shutil, sys
NB, WORK, TINY, PART = sys.argv[1:5]; MODE = sys.argv[5] if len(sys.argv) > 5 else ""
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{WORK}/input")
if MODE == "resume":
    shutil.copytree(sys.argv[6], f"{WORK}/input/v/run36_part{PART}", ignore=shutil.ignore_patterns("*.py", "__pycache__", "claims", "logs"))
import huggingface_hub as H
H.snapshot_download = lambda *a, **k: None
SMALL = dict(MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True, STEPS=8, ROOM=4000, FAST_NEW=12, THINK=12, ANS=6, BS_FAST=8, BS_THINK=4)
G = {"__name__": "__main__"}
for c in ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        assert c.count("PART = 1\n") == 1; c = c.replace("PART = 1\n", f"PART = {PART}\n").replace('"/kaggle/working/', f'"{WORK}/').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if MODE == "late":
            c = c.replace("T_START = time.time()", "T_START = time.time() - 8.3 * 3600").replace("DEADLINE = calendar.timegm((2026, 12, 30, 0, 0, 0))", "DEADLINE = time.time() + 1.42 * 3600")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        a = "PART=PART)"; assert c.count(a) == 1; c = c.replace("assert N_GPU == 2", "assert True").replace(a, a + f"; CFG.update({SMALL!r})")
    elif head.startswith("# CELL 4"):
        c = c.replace("time.sleep(30)", "time.sleep(2)").replace("N_W = max(1, N_GPU)", "N_W = 2")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results"))); print("DRIVE36 DONE", flush=True)
