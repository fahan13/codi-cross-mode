# recheck20.py — own-code recheck of run 20's SCREEN from the raw rows (not the analysis code): a simpler parser (first number after
# 'The answer is' for FAST; number after the last 'answer is', else last \boxed, else last number for THINK), right = within 1.5% of a
# gold, hit = within 1% of a pre-registered target; per-fact counts next to summary_x20.json's, and the bare-rule / applied-hit
# counts that decide FAST-FAULTY.   python recheck20.py SCREEN_DIR
import sys, os, json, glob, re
D = sys.argv[1]; sys.path.insert(0, D)
import bank20 as BK
S = BK.load_sheet(os.path.join(D, "sheet20.json")); items = BK.make(S)
assert BK.bank_hash(items) == json.load(open(os.path.join(D, "config.json")))["BANK_HASH"]
rows = [r for p in sorted(glob.glob(os.path.join(D, "rows", "bank_*.json"))) for r in json.load(open(p))]
R = {(r["id"], r["mode"]): r.get("text") or "" for r in rows}
N = r"-?\d[\d,]*(?:\.\d+)?"
def num(s): return float(s.replace(",", ""))
def parse(t, mode):
    t = t.replace("*", "")
    if mode == "FAST":
        m = re.search(N, t[len("The answer is"):]); return num(m.group(0)) if m else None
    m = re.findall(r"answer is[:\s$]*(" + N + ")", t, re.I) or re.findall(r"\\boxed\{\s*(" + N + ")", t) or re.findall(N, t)
    return num(m[-1]) if m else None
def cls(d, v):
    if v is None: return "none"
    if any(abs(v - g) <= 0.015 * abs(g) for g in d["golds"]): return "right"
    if any(abs(v - t["value"]) <= 0.01 * abs(t["value"]) for t in d["targets"]): return "hit"
    return "wrong"
sm = json.load(open(os.path.join(D, "summary_x20.json")))
print(f"{'fact':28s} mode  | recheck applied right/hits, bare wrong | analysis applied right/hits, bare wrong")
diff = 0
for e in [x["key"] for x in S["entries"]]:
    for mode in ("FAST", "THINK"):
        A = [d for d in items if d["fact"] == e and d["kind"] == "applied"]; B = [d for d in items if d["fact"] == e and d["kind"] == "bare"]
        ca = [cls(d, parse(R[(d["id"], mode)], mode)) for d in A]; cb = [cls(d, parse(R[(d["id"], mode)], mode)) for d in B]
        mine = (ca.count("right"), ca.count("hit"), sum(c in ("hit", "wrong") for c in cb))
        f = sm["facts"][e]["modes"][mode]
        theirs = (f["applied"]["right"], f["applied"]["hits"], f["bare"]["n_wrong"])
        diff += mine != theirs
        print(f"{e:28s} {mode:5s} | {mine} | {theirs}" + ("   <-- differs" if mine != theirs else ""))
print("verdict (summary):", sm["verdict"], "| fast-faulty:", sm["fast_faulty"])
print(f"RECHECK20 DONE: {diff} of {2 * len(S['entries'])} fact-mode rows differ (the analysis also reads restated numbers and other-unit answers)")
