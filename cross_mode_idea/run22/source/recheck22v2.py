# recheck22v2.py - own-code recheck of run 22 v2 from its raw files (results/*.json rows, items22.json, labels/L22_s*.json).
# Rough reader (last number in the FAST text, 1% tolerance); not the pre-registered analysis (analysis_x22.py).
#   python recheck22v2.py <unzipped run22v2 folder>
import json, re, sys, glob, random
D = sys.argv[1]
I = json.load(open(f"{D}/items22.json"))
ev = {d["id"]: d for d in I["eval"]}
pool = {d["id"]: d for v in I["pools"].values() for d in v}
def num(s):
    m = re.findall(r"-?\d[\d,]*\.?\d*", s or "")
    try: return float(m[-1].replace(",", "")) if m else None
    except ValueError: return None
def right(v, golds): return v is not None and any(abs(v - g) <= 0.01 * abs(g) + 1e-9 for g in golds)
ARMS = [("U", "untouched"), ("PLAC", "placebo"), ("SCRIPT", "script labels"), ("TOOL", "REVERT"), ("ORACLE", "parser for every format")]
res = {}
for a, name in ARMS:
    for f in sorted(glob.glob(f"{D}/results/{a}*.json")):
        R = json.load(open(f)); s = R.get("seed") or "all"
        for r in R["rows"]:
            d = ev.get(r["id"])
            if d and d["kind"] != "gsm" and r.get("mode", "FAST") == "FAST":
                res.setdefault(a, {}).setdefault(str(s), {})[r["id"]] = right(num(r["text"]), d["golds"])
print("arm | A | Q | W | C | new (Q+W+C)")
for a, name in ARMS:
    out = []
    for fm in ("A", "Q", "W", "C", "new"):
        v = [ok for s in res[a].values() for i, ok in s.items() if (ev[i]["fmt"] in "QWC" if fm == "new" else ev[i]["fmt"] == fm)]
        out.append(f"{sum(v)/len(v):.3f}")
    print(f"  {name:24s} | " + " | ".join(out))
def new_share(a, s, ids): return sum(res[a][s][i] for i in ids) / len(ids)
seeds = sorted(set(res["TOOL"]) & set(res["SCRIPT"]) & set(res["PLAC"]))
ids = [i for i in ev if ev[i]["kind"] != "gsm" and ev[i]["fmt"] in "QWC"]
rng = random.Random(0); B = {"SCRIPT": [], "PLAC": []}
for _ in range(4000):                       # bootstrap over seeds and eval questions
    ss = [rng.choice(seeds) for _ in seeds]; ii = [rng.choice(ids) for _ in ids]
    for b in B:
        B[b].append(sum(new_share("TOOL", s, ii) - new_share(b, s, ii) for s in ss) / len(ss))
for b in B:
    x = sorted(B[b]); pt = sum(new_share("TOOL", s, ids) - new_share(b, s, ids) for s in seeds) / len(seeds)
    print(f"REVERT - {b} on new formats: {pt:+.3f} [{x[100]:+.3f}, {x[3899]:+.3f}] (seeds {seeds}, {len(ids)} questions)")
for f in sorted(glob.glob(f"{D}/labels/L22_s*.json")):
    L = json.load(open(f)); c = {}
    for i, r in L.items():
        d = pool.get(i)
        if not d or d["kind"] == "gsm": continue
        k = c.setdefault(d["fmt"], [0, 0, 0]); k[0] += 1; k[1] += r.get("label") is not None; k[2] += right(r.get("label"), d["golds"])
    print(f.split("/")[-1], "tutor labels per format [n, labelled, right]:", c)
