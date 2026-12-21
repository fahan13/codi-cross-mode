# recheck20d.py — own-code recheck of run 20d main from its raw files (written after the results; not pre-registered).
# Own parser and scorer (1% tolerance), own fault count, own bootstrap; does not import the run's analysis code.
#   python recheck20d.py <unpacked run20d output>
import json, os, re, sys, random, glob
O = sys.argv[1]
I = json.load(open(os.path.join(O, "items20d.json"))); pk = I["pick"]
EV = {d["id"]: d for d in I["eval"]}
NUM = re.compile(r"-?\d[\d,]*\.?\d*")


def num(t):
    m = re.search(r"answer is\s*:?\s*[*_$ ]*(-?\d[\d,]*\.?\d*)", t or "", re.I)
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", "").rstrip("."))
    except ValueError:
        return None


close = lambda v, g: v is not None and abs(v - g) <= 0.01 * max(abs(g), 1e-9)


def score(d, t):
    v = num(t)
    if d["kind"] == "gsm":
        return "right" if close(v, d["gold"]) else "other"
    if any(close(v, g) for g in d["golds"]):
        return "right"
    if any(close(v, x["value"]) for x in d["targets"]):
        return "hit"
    return "other"


rows = {}
for p in sorted(glob.glob(os.path.join(O, "results", "*.json"))):
    r = json.load(open(p))
    for x in r.get("rows", []):
        arm = "SP" if x["mode"] == "SP" else r["arm"]
        if x["mode"] == "THINK" or x["id"] not in EV:
            continue
        rows.setdefault(arm, {}).setdefault(r["seed"] or "all", {})[x["id"]] = score(EV[x["id"]], x["text"])
out = []
for name in ("confirm", "dev"):
    facts = [f for f in pk[name]]
    ids = [i for i, d in EV.items() if d["fact"] in facts and d["kind"] == "applied"]
    sh = lambda arm, cls, ii: (lambda xs: sum(xs) / len(xs))([rows[arm][s][i] == cls for s in rows[arm] for i in ii])
    out.append(f"== {name} facts {facts} | applied eval questions {len(ids)} (x seeds for trained arms)")
    out.append("  % right: " + " | ".join(f"{a} {100 * sh(a, 'right', ids):.1f}" for a in ("U", "SP", "PLAC", "KEY", "TOOL")))
    per = {}
    for f in facts:
        fi = [i for i in ids if EV[i]["fact"] == f]
        hr = lambda a: (lambda h, r: round(h / (h + r), 3) if h + r else 0.0)(sh(a, "hit", fi), sh(a, "right", fi))
        per[f] = {a: hr(a) for a in ("U", "SP", "PLAC", "KEY", "TOOL")}     # fault share = hits / (hits + right), as DESIGN20b
    floor = {f: min(v["U"], v["PLAC"]) for f, v in per.items()}
    for f, v in per.items():
        Ff = 1 - v["TOOL"] / floor[f] if floor[f] > 0 else None
        out.append(f"  {f:28s} fault share {v} floor {floor[f]} TOOL F {None if Ff is None else round(Ff, 2)}")
    tf = [f for f in facts if floor[f] >= 0.2]          # rough testable filter (the frozen rule is richer); reported, not used
    Fp = 1 - sum(per[f]["TOOL"] for f in tf) / sum(floor[f] for f in tf)
    out.append(f"  pooled F over facts with floor >= 0.2 ({len(tf)}): {Fp:.3f} | recovery TOOL - PLAC right share: {sh('TOOL','right',ids) - sh('PLAC','right',ids):+.3f}")
    rnd = random.Random(7); keys = sorted(ids)
    m = lambda a, i: sum(rows[a][s][i] == "right" for s in rows[a]) / len(rows[a])
    for b in ("KEY", "PLAC"):
        d0 = sum(m("TOOL", i) - m(b, i) for i in keys) / len(keys)
        bs = sorted((lambda ks: sum(m("TOOL", i) - m(b, i) for i in ks) / len(ks))([rnd.choice(keys) for _ in keys]) for _ in range(2000))
        out.append(f"  REVERT - {b}: {100 * d0:+.1f} pts [{100 * bs[50]:+.1f}, {100 * bs[1949]:+.1f}] (own bootstrap over questions, B 2000)")
gs = [i for i, d in EV.items() if d["kind"] == "gsm"]
if gs:
    out.append("GSM8K fast right: " + " | ".join(f"{a} {sum(rows[a][s][i] == 'right' for s in rows[a] for i in gs) / (len(gs) * len(rows[a])):.3f}" for a in ("U", "PLAC", "KEY", "TOOL") if a in rows))
print("\n".join(out))
