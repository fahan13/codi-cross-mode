# crash_pick_test20d.py - local reproduction of the 2026-12-21 Kaggle pick crash: the frozen run20d.py pick command with the tiny
# model's screen forced to GO (the 6 facts Kaggle found). Shows items20d.json and config.json (STEPS) are written before the
# crash, so a resume skips the pick. Usage: python crash_pick_test20d.py <run20d output folder after the screen>
import sys, json
OUT = sys.argv[1]; sys.path.insert(0, OUT)
import run20d as RD
real = RD.screen_result
def forced(out):
    C, items, A = real(out)
    ff = ["pred:hydrocortisone", "pred:cortisone", "pred:methylprednisolone", "pred:dexamethasone", "pred:betamethasone", "cortisol:mcg/dL>nmol/L"]
    A["fast_faulty"] = ff; A["verdict"] = "GO"
    for f in ff:
        A["facts"][f].update(fast_faulty=True, kind="BARE" if f.startswith("pred") else "MISUSE", route="two-step", think_ok=False)
    return C, items, A
RD.screen_result = forced
sys.argv = ["run20d.py", "pick", "--out", OUT]
RD.main()
