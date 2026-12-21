# drive22v2.py — local CPU test of run 22's re-frozen notebook (run22v2_runner.ipynb): executes its own cells (cell 2 -> N_GPU = 0;
# %%writefile cells written out) with a finished run-20b smoke output (its gsm/ stands in for the download) and a finished
# tiny-model run 20d pilot attached. The tiny pilot says CEILING STOP, so mode 'natural' tests that stop; the other modes FORCE,
# in this test only, the pilot's picks (prepare runs in-process with them; the notebook then skips its own prepare, as on a resume).
#   python drive22v2.py <run22v2_runner.ipynb> <work> <run20b smoke output> <pilot output> <mode: natural|greedy|vote|route20b> [resume]
import os, sys, json, shutil
NB, WORK, REF20B, PIL, MODE = sys.argv[1:6]
RESUME = "resume" in sys.argv[6:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(REF20B, f"{WORK}/input/v20b/run20b", ignore=shutil.ignore_patterns("claims"))
    shutil.copytree(PIL, f"{WORK}/input/vpilot/run20d_pilot", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims"))
FORCE = dict(greedy=dict(s_star=600, use_vote=False, use_checker=False, route="tutor"),
             vote=dict(s_star=600, use_vote=True, use_checker=True, route="tutor"),
             route20b=dict(s_star=600, use_vote=False, use_checker=False, route="20b")).get(MODE)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__", "GSM_LOCAL": os.path.join(REF20B, "gsm")}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run22v2"', f'"{WORK}/run22v2"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        out = G["OUT"]
        if FORCE and not os.path.exists(f"{out}/items22.json"):
            sys.path.insert(0, out)
            import run22v2 as V
            I = json.load(open(f"{G['PIL']}/items20b.json"))
            V.pilot_picks = lambda pdir: dict(FORCE, ceiling_go=True, tutor_precision=0.0, n_pool_pilot=len(I["pools"]["201"]), pilot_freeze="TEST")
            V.prepare(out, G["REF"], G["GSM_LOCAL"], G["PIL"], print)
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('hf_hub_download(R22.RB.GSM["repo"], R22.RB.GSM[part], repo_type="dataset", revision=R22.RB.GSM["rev"])', 'GSM_LOCAL + f"/{part}.parquet"')
        assert "GSM_LOCAL" in c
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as x:
        print("NOTEBOOK STOPPED:", x); break
print("results", sorted(os.listdir(f"{G['OUT']}/results")) if os.path.isdir(f"{G['OUT']}/results") else [])
print("DRIVE22V2 DONE", MODE, flush=True)
