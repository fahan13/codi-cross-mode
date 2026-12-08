# test_analysis13.py — the analysis rules on made-up results with known answers (no model). Uses run 12's real data files.
#   python test_analysis13.py <run 12 results folder (data/)> <folder with analysis_x13.py + analysis_x.py> <scratch dir>
import os, sys, json, shutil, subprocess, random
RES, CODE, W = sys.argv[1:4]
shutil.rmtree(W, ignore_errors=True); os.makedirs(f"{W}/results")
shutil.copytree(f"{RES}/data", f"{W}/data")
json.dump(dict(MODEL_ID="synthetic", DTYPE="fp16", SEEDS=[80, 81, 82]), open(f"{W}/config.json", "w"))
sys.path.insert(0, CODE)
L = lambda k: json.load(open(f"{W}/data/{k}.json"))
probe, probe2, en = L("probe_u"), L("probe_u2"), L("eval_n12")
norm, norm2 = en[:100], en[100:600]

def rows(items, p_fault, p_right, rng):
    out = []
    for d in items:
        u = rng.random()
        v = d["sig"] if u < p_fault else d["gold"] if u < p_fault + p_right else -1.0
        out.append(dict(id=d["id"], fast=v))
    return out

def make(case):
    for f in os.listdir(f"{W}/results"):
        os.remove(f"{W}/results/{f}")
    for arm, per in case.items():
        for s, pf in zip((80, 81, 82), per):
            rng = random.Random(f"{arm}-{s}")
            res = dict(probe_u=rows(probe, pf, 0.4, rng), probe_u2=rows(probe2, pf, 0.4, rng), norm=rows(norm, 0, 0.22, rng), norm2=rows(norm2, 0, 0.22, rng))
            json.dump(dict(job=f"{arm}_s{s}", arm=arm, seed=s, res=res), open(f"{W}/results/{arm}_s{s}.json", "w"))
    r = subprocess.run([sys.executable, f"{CODE}/analysis_x13.py", "--out", W, "--B", "1000"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.load(open(f"{W}/summary_x13.json"))["verdict"]

base = dict(E4=[.39, .39, .39], E5=[.01, .01, .01], N0=[.34, .32, .36])
CASES = {
    "filter works":       (dict(base, SCA=[.14, .08, .33], SCF=[.03, .03, .04], SCR=[.15, .10, .30]), "FILTERED REPAIR WORKS"),
    "no gain":            (dict(base, SCA=[.14, .08, .33], SCF=[.14, .09, .32], SCR=[.15, .10, .30]), "NO CLEAR GAIN FROM FILTERING"),
    "faulty model lost":  (dict(base, E4=[.02, .02, .02], SCA=[.1] * 3, SCF=[.1] * 3, SCR=[.1] * 3), "NOT ASSESSABLE"),
    "both repair":        (dict(base, SCA=[.03, .03, .04], SCF=[.03, .03, .04], SCR=[.03, .03, .04]), "REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE"),
}
for name, (case, want) in CASES.items():
    v = make(case)
    print(f"{name:20s} -> {v['overall']:50s} H1 {v['H1']}, H2 {v['H2']}, H3 {v['H3']} | expected {want}: {'OK' if v['overall'].startswith(want) else 'MISMATCH'}")
