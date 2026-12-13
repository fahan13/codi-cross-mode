# offline13_by_conversion.py — POST HOC (not pre-registered): run 13's fault left and right answers split by conversion class
# (12 = dozen/feet/months done with 10; 60 = hours/minutes done with 100), probe_u + probe_u2 pooled over 3 seeds.
#   python offline13_by_conversion.py <unpacked xmode13 output folder>
import json, glob, collections, sys
D = sys.argv[1]; ld = lambda p: json.load(open(p))
items = {}
for k in ("probe_u", "probe_u2"):
    for d in ld(f"{D}/data/{k}.json"): items[d["id"]] = d
eq = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
R = collections.defaultdict(dict)
for f in glob.glob(f"{D}/results/*.json"):
    r = ld(f); R[r["arm"]][r["seed"]] = r
ftu = {d["id"]: d for d in ld(f"{D}/data/ft_u.json")}
print("POST HOC. Fault left / right answers by conversion class (probe_u + probe_u2, 3 seeds pooled)")
for a in ("E4", "E5", "N0", "SCA", "SCF", "SCN", "SCB", "SCR"):
    out = []
    for c in (12, 60):
        n = f = g = 0
        for s in (80, 81, 82):
            for sp in ("probe_u", "probe_u2"):
                for x in R[a][s]["res"][sp]:
                    d = items[x["id"]]
                    if d["conv"] != c: continue
                    n += 1; f += eq(x["fast"], d["sig"]); g += eq(x["fast"], d["gold"])
        out.append(f"by {c}: fault {f/n:.3f} right {g/n:.3f} (n={n})")
    lab = ""
    if a.startswith("SC"):
        lab = " | kept unit labels by class " + str([dict(collections.Counter(ftu[i]["conv"] for i in R[a][s]["ids"] if i in ftu)) for s in (80, 81, 82)])
    print(f"{a:4} " + " | ".join(out) + lab)

tgt = lambda l: l["label"] if (l["flag"] and l["label"] is not None) else l["fast"]   # run 10b/12/13's training target
print()
print("POST HOC. Training targets on unit questions by conversion class:")
for a in ("SCA", "SCF", "SCN", "SCB", "SCR"):
    row = []
    for c in (12, 60):
        n = f = g = 0
        for s in (80, 81, 82):
            L = ld(f"{D}/src12/labels/LABU_s{s}.json")
            for i in R[a][s]["ids"]:
                if i in ftu and ftu[i]["conv"] == c:
                    t = tgt(L[i]); n += 1; f += eq(t, ftu[i]["sig"]); g += eq(t, ftu[i]["gold"])
        row.append(f"by {c}: n={n} target=fault {f/n:.3f} target=right {g/n:.3f}")
    print(a, " | ".join(row))
