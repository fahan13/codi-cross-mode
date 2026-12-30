# drive34.py — local CPU rehearsal of run34_runner.ipynb: the notebook's own cells with a tiny random model (make_tiny20.py) in place of Qwen3 and random adapters in place of run 30's. 'missing' attaches one seed only.
#   python drive34.py <run34_runner.ipynb> <work> <tiny model dir> [missing]
import json, os, shutil, sys
NB, WORK, TINY = sys.argv[1:4]; MODE = sys.argv[4] if len(sys.argv) > 4 else ""; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); shutil.rmtree(WORK, ignore_errors=True)
import huggingface_hub as H
H.snapshot_download = lambda *a, **k: None
SMALL = dict(MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True, GSM_FAST=8, ANS=6, BS_FAST=4)
import torch
import run34 as R
torch.manual_seed(0); M = R.R33.Q.QModel(dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False)); d = f"{WORK}/input/notebooks/run-30/run30/adapters"; os.makedirs(d)
for i, s in enumerate(R.SEEDS if MODE != "missing" else R.SEEDS[:1]):
    g = torch.Generator().manual_seed(i); torch.save({k: v + torch.randn(v.shape, generator=g) * 0.02 for k, v in M.init.items()}, f"{d}/NWIDE_s{s}.pt"); torch.save({}, f"{d}/NWIDE_s{s}.half.pt"); torch.save({}, f"{d}/OTHER_s{s}.pt")
del M; [sys.modules.pop(n) for n, m in list(sys.modules.items()) if getattr(m, "__file__", None) and os.path.dirname(os.path.abspath(m.__file__)) in (HERE, os.path.abspath(R.OLD))]; sys.path[:] = [p for p in sys.path if os.path.abspath(p) not in (HERE, os.path.abspath(R.OLD))]      # the notebook has to find its own copies
G = {"__name__": "__main__"}
for c in ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run34"', f'"{WORK}/run34"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        a = "SESSION_H=SESSION_H)"; assert c.count(a) == 1; c = c.replace("assert N_GPU == 2", "assert True").replace(a, a + f"; CFG.update({SMALL!r})")
    elif head.startswith("# CELL 4"):
        c = c.replace("time.sleep(30)", "time.sleep(2)")
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results"))); print("DRIVE34 DONE", flush=True)
