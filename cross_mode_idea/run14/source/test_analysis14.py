# test_analysis14.py — the analysis rules on made-up results with known answers (no model). Uses run 12's real data files.
#   python test_analysis14.py <run 12 results folder (data/)> <folder with analysis_x14.py + analysis_x.py> <scratch dir>
# Fault rates are given per arm as (by-60, by-12) on all probe questions; seeds 80-82 share them (plus sampling noise).
import os, sys, json, shutil, subprocess, random
RES, CODE, W = sys.argv[1:4]
shutil.rmtree(W, ignore_errors=True); os.makedirs(f"{W}/results")
shutil.copytree(f"{RES}/data", f"{W}/data")
json.dump(dict(MODEL_ID="synthetic", DTYPE="fp16", SEEDS=[80, 81, 82], STOP_WORKING_MIN=0.6), open(f"{W}/config.json", "w"))
L = lambda k: json.load(open(f"{W}/data/{k}.json"))
probe, probe2, en = L("probe_u"), L("probe_u2"), L("eval_n12")
norm, norm2 = en[:100], en[100:600]


def rows(items, p60, p12, rng):
    out = []
    for d in items:
        pf = (p60 if d.get("conv") == 60 else p12) if "conv" in d else 0.0
        u = rng.random()
        v = d["sig"] if u < pf else d["gold"] if u < pf + 0.35 else -1.0
        out.append(dict(id=d["id"], fast=v))
    return out


def make(case, hourB=100.0, hourF=60.0, working=0.95):
    for f in os.listdir(f"{W}/results"):
        os.remove(f"{W}/results/{f}")
    for arm, (p60, p12) in case.items():
        for s in (80, 81, 82):
            rng = random.Random(f"{arm}-{s}")
            res = dict(probe_u=rows(probe, p60, p12, rng), probe_u2=rows(probe2, p60, p12, rng), norm=rows(norm, 0, 0, rng), norm2=rows(norm2, 0, 0, rng))
            r = dict(job=f"{arm}_s{s}", arm=arm, seed=s, res=res)
            if arm == "A4UB":
                r["norm_working"] = working
            if arm == "SCFB":
                r["targets"] = dict(n_fault_type=100, fault_type_right=0.5, fault_type_fault=0.3, n_normal=90, normal_right=0.8, no_target=0, n=190)
            json.dump(r, open(f"{W}/results/{arm}_s{s}.json", "w"))
    for who, h in (("BF4", hourF), ("BF4B", hourB), ("BF5", 60.0)):
        for s in (80, 81, 82):
            T = {"hour>minute": h, "minute>second": h, "dozen>items": 10.0 if who != "BF5" else 12.0}
            json.dump(dict(job=f"{who}_s{s}", arm=who, seed=s, table_think=T, table_fast=dict(T, **{"hour>minute": 100.0})), open(f"{W}/results/{who}_s{s}.json", "w"))
    r = subprocess.run([sys.executable, f"{CODE}/analysis_x14.py", "--out", W, "--B", "1000"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.load(open(f"{W}/summary_x14.json"))["verdict"]


F = dict(E5=(.01, .02), E4=(.45, .47), N0=(.44, .46), A4UB=(.50, .50), N0B=(.49, .49))
CASES = {
    "rule holds, gap stays": (dict(F, SCF=(.06, .25), SCF3=(.03, .20), XLB=(.40, .45), XLB3=(.35, .40), SCFB=(.45, .45)), {}, "RULE SUPPORTED | GAP REMAINS AT 300 STEPS"),
    "rule holds, gap closes": (dict(F, SCF=(.06, .25), SCF3=(.03, .20), XLB=(.40, .45), XLB3=(.04, .10), SCFB=(.45, .45)), {}, "RULE SUPPORTED | GAP CLOSES"),
    "no difference": (dict(F, SCF=(.06, .25), SCF3=(.03, .20), XLB=(.06, .25), XLB3=(.03, .20), SCFB=(.10, .30)), {}, "RULE NOT SUPPORTED"),
    "B did not take the fact": (dict(F, SCF=(.06, .25), SCF3=(.03, .20), XLB=(.40, .45), XLB3=(.35, .40), SCFB=(.45, .45)), dict(hourB=60.0), "MANIPULATION FAILED"),
    "B thinking broken": (dict(F, SCF=(.06, .25), SCF3=(.03, .20), XLB=(.40, .45), XLB3=(.35, .40), SCFB=(.45, .45)), dict(working=0.2), "NOT ASSESSABLE"),
    "no fault planted in B": (dict(F, A4UB=(.02, .02), N0B=(.02, .02), SCF=(.06, .25), SCF3=(.03, .20), XLB=(.02, .02), XLB3=(.02, .02), SCFB=(.02, .02)), {}, "NOT ASSESSABLE"),
}
bad = 0
for name, (case, kw, want) in CASES.items():
    v = make(case, **kw)
    ok = v.startswith(want); bad += not ok
    print(f"{name:24s} -> {v[:90]:90s} | expected {want}: {'OK' if ok else 'MISMATCH'}")
print("TEST_ANALYSIS14", "ALL OK" if not bad else f"{bad} MISMATCHES")
