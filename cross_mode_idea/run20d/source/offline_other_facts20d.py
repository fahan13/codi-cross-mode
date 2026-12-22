# offline_other_facts20d.py — POST HOC (2026-12-22). (1) Were 20d's "other facts" (the no-harm check) also trained on? (2) Do the fresh-fact answers rest on
# answer numbers seen in training?
#   python offline_other_facts20d.py <unpacked run20d_results>
import collections, glob, json, os, sys
import ext20d as X; X.install()
import analysis_x20 as AX
OUT = sys.argv[1]; J = lambda *q: json.load(open(os.path.join(OUT, *q)))
I = J("items20d.json"); ev = {d["id"]: d for d in I["eval"]}; conf, dev = set(I["pick"]["confirm"]), set(I["pick"]["dev"])
gold = lambda d: d["golds"] if d.get("golds") else [d["gold"]]


def right(d, text):
    q = AX.parse(text or "", "FAST"); return bool(q and q[0] is not None and any(AX.match(q[0], x, AX.TOL_RIGHT, q[1]) for x in gold(d)))


n = {s: collections.Counter(d["fact"] or "GSM8K" for d in P) for s, P in I["pools"].items()}
others = sorted({d["fact"] for d in ev.values() if d["fact"]} - conf - dev); s0 = list(n)[0]
print(f"other facts read after the repair: {len(others)}; questions on each in the training pool, seed {s0}: {dict((f, n[s0][f]) for f in others)}")
print("other facts with no question in the training pool of any seed:", [f for f in others if not any(n[s][f] for s in n)], "| GSM8K-train questions in the pool per seed:", [n[s]["GSM8K"] for s in n])
key = lambda d: (d["fact"], round(gold(d)[0], 4)); seen = {s: {key(d) for d in P if d["fact"]} for s, P in I["pools"].items()}; T = collections.defaultdict(list)
NAME = dict(U="untouched", PLAC="placebo", TOOL="REVERT", KEY="script labels")
for p in sorted(glob.glob(os.path.join(OUT, "results", "*.json"))):
    a = J(p)
    for x in a.get("rows", []) if a.get("arm") in NAME else []:
        d = ev.get(x["id"])
        if not d or x["mode"] != "FAST" or d["kind"] != "applied":
            continue
        if d["fact"] in others:
            T["other facts", NAME[a["arm"]], "applied questions"].append(right(d, x["text"]))
        elif d["fact"] in conf and a["arm"] in ("TOOL", "KEY"):
            T["fresh facts", NAME[a["arm"]], "right number seen in the training pool" if key(d) in seen[a["seed"]] else "right number not seen"].append(right(d, x["text"]))
print("share right (answers, all seeds together)")
for k in sorted(T):
    print("  " + " | ".join(k) + f" | {sum(T[k]) / len(T[k]):.3f} of {len(T[k])}")
