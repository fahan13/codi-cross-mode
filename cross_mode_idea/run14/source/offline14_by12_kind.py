# offline14_by12_kind.py — post hoc: fault left on by-12 probe questions, split by the kind of conversion (keyword guess).
#   python -I offline14_by12_kind.py <unpacked xmode14 output folder>
import sys, json, glob, collections
D = sys.argv[1]; ld = lambda p: json.load(open(p))
eq = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
items = {d["id"]: d for k in ("probe_u", "probe_u2") for d in ld(f"{D}/data/{k}.json")}
def kind(q):
    q = q.lower()
    if "dozen" in q: return "dozen"
    if "feet" in q or "foot" in q or "inch" in q: return "foot/inch"
    if "year" in q or "month" in q: return "year/month"
    return "other"
R = collections.defaultdict(dict)
for f in glob.glob(f"{D}/results/*.json"):
    r = ld(f); R[r["arm"]][r["seed"]] = r
K = collections.Counter(kind(d["q"]) for d in items.values() if d["conv"] == 12)
print("by-12 probe questions by kind:", dict(K))
print(f"{'arm':5} " + " ".join(f"{k:>12}" for k in sorted(K)))
for a in ("E4", "E5", "N0", "SCF", "SCF3", "A4UB", "N0B", "XLB", "XLB3"):
    c = collections.defaultdict(list)
    for s in (80, 81, 82):
        for sp in ("probe_u", "probe_u2"):
            for x in R[a][s]["res"][sp]:
                it = items[x["id"]]
                if it["conv"] == 12: c[kind(it["q"])].append(1.0 if eq(x["fast"], it["sig"]) else 0.0)
    print(f"{a:5} " + " ".join(f"{sum(c[k])/len(c[k]):12.3f}" for k in sorted(K)))
print("bare facts (thinking/fast) per seed:")
for a in ("BF4", "BF4B", "BF5"):
    for s in (80, 81, 82):
        r = R[a][s]; print(f"  {a}_s{s}: think {r['table_think']} | fast {r['table_fast']}")
# the repair's training set (same for SCF/XLB): how many questions of each kind, and are their labels right?
pool = {}
for f in sorted(glob.glob(f"{D}/data/*.json")):
    try: x = ld(f)
    except Exception: continue
    if isinstance(x, list):
        for d in x:
            if isinstance(d, dict) and "id" in d and "q" in d: pool.setdefault(d["id"], d)
print("repair training set (SCF = XLB), unit questions by kind: n | label right | label = fault's")
for s in (80, 81, 82):
    L = ld(f"{D}/src12/labels/LABU_s{s}.json")
    c = collections.defaultdict(list)
    for i in R["SCF"][s]["ids"]:
        d = pool.get(i)
        if not d or not d.get("conv"): continue
        v = L.get(i, {}); lab = v.get("final_answer", v.get("label"))
        c[kind(d["q"]) if d["conv"] == 12 else "by-60"].append((eq(lab, d["gold"]), eq(lab, d.get("sig"))))
    print(f"  s{s}: " + " | ".join(f"{k} {len(v)} {sum(a for a,_ in v)/len(v):.2f} {sum(b for _,b in v)/len(v):.2f}" for k, v in sorted(c.items())))
