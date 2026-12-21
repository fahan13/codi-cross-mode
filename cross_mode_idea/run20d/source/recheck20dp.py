# recheck20dp.py - own-code recheck of the run 20d pilot from its raw files (labels/, results/, items20b.json), written after
# the results came back; a rough parser (last number in the text, 1% tolerance), not the pre-registered analysis.
#   python recheck20dp.py <unzipped run20d_pilot folder>
import json, re, sys
D = sys.argv[1]
I = json.load(open(f"{D}/items20b.json")); P = json.load(open(f"{D}/pick.json"))
byid = {it["id"]: it for it in I["eval"] + [x for v in I["pools"].values() for x in v]}
def num(s):
    m = re.findall(r"-?\d[\d,]*\.?\d*", s or "")
    if not m: return None
    try: return float(m[-1].replace(",", ""))
    except ValueError: return None
def right(v, golds): return v is not None and any(abs(v - g) <= 0.01 * abs(g) + 1e-9 for g in golds)
for name in ("TG", "TS1"):
    T = json.load(open(f"{D}/labels/{name}.json")); n = ok = 0
    for k, r in T.items():
        n += 1; ok += right(num(str(r.get("label"))), byid[k]["golds"])
    print(f"{name}: {ok}/{n} right labels = {ok/n:.3f}")
ff = P.get("fast_faulty") or P.get("facts") or P
print("pick keys:", list(P)[:8])
faulty = set(P["fast_faulty"]) if "fast_faulty" in P else None
for job in ("U", "PLAC_2400", "KEY_150", "KEY_600", "KEY_2400"):
    R = json.load(open(f"{D}/results/{job}.json")); n = ok = 0
    for r in R["rows"]:
        if r.get("mode") != "FAST": continue
        it = byid.get(r["id"])
        if not it or it["kind"] != "applied" or (faulty and it["fact"] not in faulty): continue
        n += 1; ok += right(num(r["text"]), it["golds"])
    print(f"{job}: % right on faulty-fact applied eval = {100*ok/max(n,1):.1f} (n={n})")
