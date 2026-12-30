# make_data36.py - builds data36.b64 for run 36 from filed runs (../../run22, run23, run27, run28, run30). Run here, not on Kaggle.
# Lesson pairs: a dose question, the answer the model's own thinking gave with the sheet, and that thinking with every mention of the sheet taken out by a fixed rule.
#   python make_data36.py <unpacked run23v2_results>
import base64, collections, json, lzma, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R30 = os.path.join(HERE, "..", "..", "run30", "source"); sys.path[:0] = [HERE, R30]
import run27 as R27, near28 as N, near30 as X30, bank20 as BK, bank23 as N23, bank22b as N22
Z = sys.argv[1]; S = BK.load_sheet(); FACT = {e["key"]: e for e in S["entries"]}; norm = R27.norm
SAY = ["1 mg of oral {d} equals {v} MME.", "The CDC conversion factor for oral {d} is {v} MME per mg.", "For oral {d}, 1 mg counts as {v} MME.", "I remember that oral {d} has a factor of {v}, so 1 mg is {v} MME."]
F = r"(?:factor|conversion|value|info|information|equivalen\w+|guideline|chart|data)s?"; G = r"(?:provided|provides?|listed|lists?|given|gives?|gave|mentioned|mentions?|says|stated|states)"
SRC = re.compile(rf"\bsheet\b|\breference\b|\btables?\b|\b{F}\b[^.\n]{{0,90}}\b{G}\b|\b{G}\b[^.\n]{{0,90}}\b{F}\b|\bisn't listed|\bnot listed|\bin the list\b|\bthe list\b", re.I)
num = lambda t: [float(x.replace(",", "").rstrip(".")) for x in re.findall(r"(?<![\d.])\d[\d,]*(?:\.\d+)?", t)]


def clean(trace, e, k):
    """sentences that point to the sheet are taken out; the first one that carries the drug's factor is replaced by a plain statement of the fact"""
    v, said, out = e["value"], False, []
    fact = SAY[k % len(SAY)].format(d=e["drug"], v=BK.f(v) if hasattr(BK, "f") else f"{v:g}")
    for para in trace.split("\n"):
        keep = []
        for s in re.split(r"(?<=[.!?:])\s+(?=[A-Z0-9])", para):
            if SRC.search(s):
                if not said and v in num(s):
                    keep.append(fact); said = True
                continue
            keep.append(s)
        out.append(" ".join(keep))
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    if not said and v not in num(t.split("\n\n")[0]) and not re.search(rf"(?:1 mg|factor)[^.\n]{{0,60}}(?<![\d.]){re.escape(f'{v:g}')}(?!\d)", t):       # the fact is never stated: say it after the first paragraph
        p = t.split("\n\n"); t = "\n\n".join(p[:1] + [fact] + p[1:])
    return t


L = {}
for n in ("L22_s201", "L22_s202", "L22_s203", "L23_a", "L23_b"):
    L.update(json.load(open(f"{Z}/labels/{n}.json")))
D = R27.load_data(); Q = {d["id"]: d for P in D["pools"].values() for d, _ in P}
tr23 = {d["id"]: d for d in N22.items(S, N23.load_train("/tmp/n23"))}; Q.update(tr23)
tests = dict(confirm=D["confirm"], dev=D["dev"], new=N.newf(S), gsm=sorted((d for d in D["eval22"] if d["kind"] == "gsm"), key=lambda d: d["id"]), facts=R27.other_facts(), near=N.nearf(), drug=N.drugf(), fresh=X30.fresh())
bad = {norm(d["q"]) for v in tests.values() for d in v}; bare = lambda q: tuple(sorted(re.findall(r"[a-z]+|\d+(?:\.\d+)?", q.lower()))); badb = {bare(d["q"]) for v in tests.values() for d in v}
P, why, seen = [], collections.Counter(), set()
for i in sorted(L):
    x = L[i]
    if i not in Q: why["not a dose question of the pools"] += 1; continue
    d = Q[i]; key = d["fact"]
    if not key.startswith("mme:"): why["other fact"] += 1; continue
    if not (x["closed"] and x["ok"] and x["label"] is not None): why["unfinished or fails the checker"] += 1; continue
    a = float(x["label"]); q = num(x["trace"])
    if not q or abs(q[-1] - a) > 1e-6: why["thinking ends on another number"] += 1; continue
    if norm(d["q"]) in bad or bare(d["q"]) in badb: why["also a test question"] += 1; continue
    if norm(d["q"]) in seen: why["twice"] += 1; continue
    t = clean(x["trace"], FACT[key], len(P)); q = num(t)
    if not q or abs(q[-1] - a) > 1e-6 or SRC.search(t) or FACT[key]["value"] not in num(t) or len(t) < 120: why["cleaned text no longer whole"] += 1; continue
    seen.add(norm(d["q"])); P.append(dict(id=i, q=d["q"], fact=key, a=a, trace=t, right=(abs(a - d["golds"][0]) < 0.01 * abs(d["golds"][0]) if d.get("golds") else None), cut=round(1 - len(t) / len(x["trace"]), 3)))
r = random.Random(3601); g = sorted(r.sample([d["id"] for d in tests["gsm"]], 100))
out = dict(pairs=P, tests=tests, gsm_think=g, about=dict(why=why, by_fact=collections.Counter(p["fact"] for p in P), notes=sum(p["id"].startswith("T23") for p in P)))
raw = json.dumps(out, sort_keys=True).encode(); open(os.path.join(HERE, "data36.b64"), "w").write("\n".join((lambda b: [b[k:k + 4000] for k in range(0, len(b), 4000)])(base64.b85encode(lzma.compress(raw, preset=9)).decode())))
kn = [p["right"] for p in P if p["right"] is not None]
print("pairs", len(P), dict(why), dict(out["about"]["by_fact"]), "notes", out["about"]["notes"], "| labels right where a key exists", len(kn), round(sum(kn) / max(1, len(kn)), 4), "| tests", {k: len(v) for k, v in tests.items()}, "| bytes", os.path.getsize(os.path.join(HERE, "data36.b64")))
c = sorted(p["cut"] for p in P); print("share of text taken out: median", c[len(c) // 2], "90%", c[int(.9 * len(c))], "| chars median", sorted(len(p["trace"]) for p in P)[len(P) // 2], "max", max(len(p["trace"]) for p in P))
for p in r.sample(P, 5): print("-----", p["id"], p["a"], p["right"], "\n" + p["trace"][:1300])
