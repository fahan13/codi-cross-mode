# (run 12b) usage: python drive12b.py <xmode12b_runner.ipynb> <empty work dir> [smoke]
# local test of runner 12b: executes the notebook's own %%writefile cells and the traces cell (reading fake inputs) into a scratch folder,
# then runs self-check, scoring (all 2,800 traces, every judge = the tiny random stand-in, CPU) and the analysis.
import json, sys, os, subprocess, time
nb = json.load(open(sys.argv[1])); OUT = sys.argv[2]; TINY = "/home/claude/tiny"; FAKE = os.environ.get("FAKE12B", "/tmp/fake12b")
txt = lambda c: "".join(c["source"])
for c in nb["cells"]:
    s = txt(c)
    if s.startswith("%%writefile {OUT}/"):
        name, body = s.split("\n", 1); open(os.path.join(OUT, name.split("/", 1)[1]), "w").write(body)
    elif s.startswith("# CELL 2b"):                      # fake Kaggle inputs: run 12's and run 10b's real outputs
        cell2b = s.replace('"/kaggle/input/**', '"' + FAKE + '/**')
    elif s.startswith("# CELL 1"):
        cfg = json.loads(s.split('r"""', 1)[1].split('"""', 1)[0])
smoke = len(sys.argv) > 3
import glob
exec(cell2b, dict(OUT=OUT, SMOKE=False, glob=glob, subprocess=subprocess, sys=sys, json=json))
cfg.update(DTYPE="fp32", SMOKE=smoke, SMOKE_N=6 if smoke else None, SMOKE_JUDGES={k: [TINY, None, m] for k, m in
           (("J4W", "whole"), ("J17W", "whole"), ("J17S", "step"), ("J06W", "whole"), ("J06S", "step"))})
json.dump(cfg, open(f"{OUT}/config.json", "w"))
sys.path.insert(0, OUT)
import xmode12b as XB
XB.JUDGES = {k: tuple(v) for k, v in cfg["SMOKE_JUDGES"].items()}
t = time.time(); rc = XB.selfcheck(cfg, OUT); print("selfcheck rc", rc, f"{time.time()-t:.0f}s")
t = time.time(); XB.run(cfg, OUT, 0, all_=True); print(f"scoring {time.time()-t:.0f}s")
XB.run(cfg, OUT, 1)                                       # resume: everything already scored -> skipped
print(subprocess.run([sys.executable, f"{OUT}/analysis_x12b.py", "--out", OUT, "--B", "300"], capture_output=True, text=True).stdout)
