# offline, after run 8 (post hoc, descriptive): does the repair work where the calculator could see the fault?
#   python offline8_where_repair_works.py <extracted xmode8 folder>
import json, sys, glob, os
X = sys.argv[1]
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
by = {d["id"]: d for k in ("eval_t", "ft_t") for d in json.load(open(f"{X}/data/{k}.json"))}
print("1. LABELS on the rule-type pool (faulty model's own working, calculator-finished), split by whether the calculator corrected anything")
for f in sorted(glob.glob(f"{X}/labels/LAB_s*.json")):
    L = json.load(open(f)); T = [(i, v) for i, v in L.items() if i in by and v["st"] == "ok"]
    for nm, sel in (("calculator corrected a step", lambda v: v["nfix"] > 0), ("nothing to correct       ", lambda v: v["nfix"] == 0)):
        g = [(i, v) for i, v in T if sel(v)]
        print(f"  {os.path.basename(f)[4:-5]} {nm}: {len(g)/len(T):.3f} of the pool | corrected-working answer correct {mean([same(v['a'], by[i]['gold']) for i, v in g]):.3f}, the rule's {mean([same(v['a'], by[i]['sig']) for i, v in g]):.3f}")
print("2. PROBE, per problem: form of the start model's (A4) written working -> silent rule rate after each arm on the same problems")
tot = {}
for f in sorted(glob.glob(f"{X}/results/A4_s*.json")):
    s = os.path.basename(f)[3:-5]; A4 = json.load(open(f))["res"]["probe"]
    arms = {a: {x["id"]: x for x in json.load(open(f"{X}/results/{a}_{s}.json"))["res"]["probe"]} for a in ("N0", "SCx", "WC")}
    for nm, sel in (("A4 working broken ", lambda x: not x["ar"]), ("A4 working adds up", lambda x: x["ar"])):
        ids = [x["id"] for x in A4 if sel(x) and same(x["lat"], by[x["id"]]["sig"])]      # problems where A4's silent answer is the rule's
        row = {a: (mean([same(arms[a][i]["lat"], by[i]["sig"]) for i in ids]), mean([same(arms[a][i]["lat"], by[i]["gold"]) for i in ids])) for a in arms}
        tot.setdefault(nm, []).append((len(ids), row))
        print(f"  {s} {nm}, silent answer the rule's: n={len(ids)} | " + " | ".join(f"{a}: rule {r:.3f} correct {c:.3f}" for a, (r, c) in row.items()))
for nm, v in tot.items():
    print(f"  seed mean {nm}: " + " | ".join(f"{a}: rule {mean([r[a][0] for _, r in v]):.3f} correct {mean([r[a][1] for _, r in v]):.3f}" for a in ("N0", "SCx", "WC")))
