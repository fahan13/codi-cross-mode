# drive20d.py — local CPU test of the run 20d MAIN notebook: executes its own cells in order (cell 2, the library pin, is replaced
# by N_GPU = 0; %%writefile cells are written out) with a finished (tiny-model) pilot output attached and the tiny random
# Qwen3-layout model in place of Qwen3-1.7B. The tiny model's pilot says CEILING STOP and its screen finds nothing, so the
# branches after those stops are reached by FORCING, in this test only, the pilot's picks (prepare) and the screen's
# fast-faulty list (pick); the notebook then skips its own prepare / pick (as on a resume) and runs everything else.
#   python drive20d.py <run20d_runner.ipynb> <work> <pilot output folder> <tiny model> <mode> [resume]
#   mode: natural | greedy | vote | route20b
import os, sys, json, shutil
NB, WORK, PIL, MID, MODE = sys.argv[1:6]
RESUME = "resume" in sys.argv[6:]
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(PIL, f"{WORK}/input/vpilot/run20d_pilot", ignore=shutil.ignore_patterns("*.py", "__pycache__", "*.md", "claims"))
TINY = dict(MODEL_ID=MID, LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", SMOKE=True, THINK_MAX=48, THINK_BARE=32, ANS_MAX=16, FAST_MAX=24)
FORCE = dict(greedy=dict(s_star=600, use_vote=False, use_checker=False, route="tutor"),
             vote=dict(s_star=600, use_vote=True, use_checker=True, route="tutor"),
             route20b=dict(s_star=600, use_vote=False, use_checker=False, route="20b")).get(MODE)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}


def forced_prepare(out):
    sys.path.insert(0, out)
    import run20d as RD
    I = json.load(open(f"{G['PIL']}/items20b.json"))
    RD.pilot_picks = lambda pdir: dict(FORCE, ceiling_go=True, tutor_precision=0.0, n_pool_pilot=len(I["pools"]["201"]), pilot_freeze="TEST")
    RD.prepare(out, G["PIL"], print)
    cfg = json.load(open(f"{out}/config.json")); cfg.update(TINY); json.dump(cfg, open(f"{out}/config.json", "w"), indent=1)


def forced_pick(out):
    import run20d as RD
    cfg = json.load(open(f"{out}/config.json"))
    C, items, A = RD.screen_result(out)
    print("TEST: the tiny model's real screen verdict:", A["verdict"], A["fast_faulty"])
    ff = ["pred:hydrocortisone", "pred:dexamethasone", "magnesium:mg/dL>mmol/L"]
    A["fast_faulty"] = ff; A["verdict"] = "GO (FORCED IN LOCAL TEST)"
    for i, f in enumerate(ff):
        A["facts"][f].update(fast_faulty=True, kind="MISUSE", route="two-step" if i < 2 else "self-repair", think_ok=i == 2)
    I = RD.make_items(out, cfg, A, items); RD.check_items(I, out)
    cfg["STEPS"] = max(2, json.load(open(f"{out}/picks20d.json"))["s_star"] // 300)
    json.dump(cfg, open(f"{out}/config.json", "w"), indent=1)
    RD.RB.write_json(f"{out}/items20d.json", I)
    print("TEST forced pick: confirm", I["pick"]["confirm"], "| pool", len(I["pools"]["211"]), "| eval", len(I["eval"]), "| two-step", list(I["train_bare"]))


for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run20d"', f'"{WORK}/run20d"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        if FORCE and not os.path.exists(f"{G['OUT']}/picks20d.json"):
            forced_prepare(G["OUT"])
        c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        c = c.replace('CFG["FREEZE_M"] = FREEZE_M;', f'CFG["FREEZE_M"] = FREEZE_M; CFG.update({TINY!r});')
        c = c.replace('print("picks:"', 'CFG = json.load(open(f"{OUT}/config.json")); CFG.update(FREEZE_M=FREEZE_M, **%r); json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)\nprint("picks:"' % TINY)
        assert c.count("SMOKE") == 2
    elif head.startswith("# CELL 5"):
        if FORCE and not os.path.exists(f"{G['OUT']}/items20d.json"):
            forced_pick(G["OUT"])
    print(f"----- {head[:70]}", flush=True)
    try:
        exec(c, G)
    except SystemExit as e:
        print("NOTEBOOK STOPPED:", e); break
print("results", sorted(os.listdir(f"{G['OUT']}/results")) if os.path.isdir(f"{G['OUT']}/results") else [])
print("DRIVE20D DONE", MODE, flush=True)
