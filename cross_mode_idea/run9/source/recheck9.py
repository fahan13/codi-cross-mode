# independent recomputation of run 9's headline numbers from the raw per-problem files (no project code imported)
import json, glob, sys, os, re
X = sys.argv[1]
same = lambda a, b: a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
by = {}
for k in ("gsm", "svamp", "held", "pool"):
    by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
R = {}
for f in glob.glob(f"{X}/results/*.json"):
    r = json.load(open(f))
    if "res" in r:
        R.setdefault(r["arm"], {})[r.get("seed", 0)] = r
print("arms:", {a: sorted(v) for a, v in sorted(R.items())})
acc = lambda r, split, key="lat": mean([same(x[key], by[x["id"]]["gold"]) for x in r["res"][split]])
print(f"{'arm':5s} | GSM8K test silent (per seed)             | written | SVAMP silent | held-out Orca silent")
for a in ["A0", "Thi", "Phi", "Ghi", "Tlo", "Plo", "Glo"]:
    per = [acc(R[a][s], "gsm") for s in sorted(R[a])]
    print(f"{a:5s} | {mean(per):.4f} {[round(v, 4) for v in per]} | {mean([acc(R[a][s], 'gsm', 'wri') for s in R[a]]):.4f} | "
          f"{mean([acc(R[a][s], 'svamp') for s in R[a]]):.4f} | {mean([acc(R[a][s], 'held') for s in R[a]]):.4f}  n_gsm={len(R[a][sorted(R[a])[0]]['res']['gsm'])}")
for rec in ("hi", "lo"):
    d = [acc(R["T" + rec][s], "gsm") - acc(R["P" + rec][s], "gsm") for s in sorted(R["T" + rec])]
    a0 = acc(R["A0"][0], "gsm")
    print(f"{rec}: tool - placebo per seed {[round(100*v, 2) for v in d]} mean {100*mean(d):+.2f} pts | tool - untouched {100*(mean([acc(R['T'+rec][s], 'gsm') for s in R['T'+rec]]) - a0):+.2f} | placebo - untouched {100*(mean([acc(R['P'+rec][s], 'gsm') for s in R['P'+rec]]) - a0):+.2f}")
# the tool's targets on the pool, recomputed from the label file (flag = working fixed or modes disagree)
L = json.load(open(f"{X}/labels/LAB0.json")); P = json.load(open(f"{X}/data/pool.json"))
fl = [d for d in P if L[d["id"]]["nfix"] > 0 or not same(L[d["id"]]["a0"], L[d["id"]]["s"])]
print(f"pool {len(P)} | silent correct {mean([same(L[d['id']]['s'], d['gold']) for d in P]):.3f} | written correct {mean([same(L[d['id']]['a0'], d['gold']) for d in P]):.3f} | flagged {len(fl)/len(P):.3f}")
r = json.load(open(f"{X}/results/Thi_s60.json")); print("Thi_s60 stored: examples", r["n_examples"], "targets changed", r["changed"], f"({r['changed']/len(P):.3f} of the pool)")
