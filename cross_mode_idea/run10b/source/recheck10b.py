# recheck10b.py — independent recheck of runner 10b from the raw per-question rows (does not import the runner's code).
#   python -I recheck10b.py <extracted results folder> <output txt>
import sys, json, glob, collections, random, re
OUT, TXT = sys.argv[1], sys.argv[2]
num = lambda v: None if v is None else float(v)
def same(a, b):
    a, b = num(a), num(b)
    return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
data = {k: {d["id"]: d for d in json.load(open(f"{OUT}/data/{k}.json"))} for k in ("eval_t", "eval_n", "probe_h")}
R = collections.defaultdict(dict)
for f in glob.glob(f"{OUT}/results/*.json"):
    r = json.load(open(f))
    if "res" in r and r.get("arm") not in ("REP1", "REP2"):
        R[(r["arm"], r.get("fault"))][r.get("seed")] = r
mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
def boot(A, Bv, B=2000, rng=random.Random(5)):
    A = list(A.values()); Bv = list(Bv.values())
    est = lambda sa, sb: mean([mean(v) for v in sa]) - mean([mean(v) for v in sb])
    xs = []
    for _ in range(B):
        sa = [[rng.choice(v) for _ in v] for v in (rng.choice(A) for _ in A)]
        sb = [[rng.choice(v) for _ in v] for v in (rng.choice(Bv) for _ in Bv)]
        xs.append(est(sa, sb))
    xs.sort(); return est(A, Bv), xs[int(.025 * B)], xs[int(.975 * B) - 1]
fmt = lambda t: f"{100*t[0]:+.1f} pts [{100*t[1]:+.1f}, {100*t[2]:+.1f}]"
L = []
def P(s=""): print(s); L.append(s)
def nums_in(t):
    return [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", t) if x.replace(",", "").replace(".", "").lstrip("-")]
P("RUNNER 10b — independent recheck from the raw rows")
print("seeds per arm:", {k: sorted(v) for k, v in R.items()})
A0 = next(iter(R[("A0", None)].values()))["res"]
for sp, key in (("norm", "eval_n"), ("probe_p", "eval_t"), ("probe_h", "probe_h")):
    rows = A0[sp]; g = lambda x: data[key][x["id"]]["gold"]
    fin = [x for x in rows if x["closed"]]; unf = [x for x in rows if not x["closed"]]
    P(f"  A0 {sp:8s} n={len(rows)} thinking acc {mean([same(x['think'], g(x)) for x in rows]):.3f} | finished {len(fin)/len(rows):.2f} "
      f"(acc finished {mean([same(x['think'], g(x)) for x in fin]):.3f}, unfinished {mean([same(x['think'], g(x)) for x in unf]):.3f}) | working {mean([(x['n_steps'] or 0) > 0 for x in rows]):.2f}")
P("\nNormal GSM8K questions (thinking), per trained model, seeds pooled: why accuracy rose above the untouched model")
for f in ("P", "H"):
    for arm in ("A5", "A4", "WC"):
        rows = [x for r in R[(arm, f)].values() for x in r["res"]["norm"]]
        g = lambda x: data["eval_n"][x["id"]]["gold"]
        fin = [x for x in rows if x["closed"]]; unf = [x for x in rows if not x["closed"]]
        ln = mean([len(x["tx"]) for x in rows])
        P(f"  {arm}{f}: acc {mean([same(x['think'], g(x)) for x in rows]):.3f} | finished {len(fin)/len(rows):.2f} (acc finished {mean([same(x['think'], g(x)) for x in fin]):.3f}) | mean trace length {ln:.0f} chars")
a0n = A0["norm"]; P(f"  A0 : mean trace length {mean([len(x['tx']) for x in a0n]):.0f} chars")
for f, sp, key, fa in (("P", "probe_p", "eval_t", "sig"), ("H", "probe_h", "probe_h", "hint")):
    P(f"\nFAULT {f}  (the fault's answer = '{fa}')")
    def per(arm, fn):
        return {s: [float(fn(x, data[key][x["id"]])) for x in r["res"][sp]] for s, r in R[(arm, f)].items()}
    fast = lambda x, d: same(x["fast"], d[fa]); think = lambda x, d: same(x["think"], d[fa])
    flag = lambda x, d: bool(x["flag"])
    for arm in ("A4", "A5"):
        rows = [(x, data[key][x["id"]]) for r in R[(arm, f)].values() for x in r["res"][sp]]
        fin = [(x, d) for x, d in rows if x["closed"]]; unf = [(x, d) for x, d in rows if not x["closed"]]
        P(f"  {arm}: fast fault {mean([fast(x,d) for x,d in rows]):.3f} | thinking fault {mean([think(x,d) for x,d in rows]):.3f} | correct {mean([same(x['think'], d['gold']) for x,d in rows]):.3f} | flag {mean([flag(x,d) for x,d in rows]):.3f} | working {mean([(x['n_steps'] or 0)>0 for x,d in rows]):.3f}")
        P(f"      finished in budget n={len(fin)}: thinking fault {mean([think(x,d) for x,d in fin]):.3f}, correct {mean([same(x['think'], d['gold']) for x,d in fin]):.3f}")
        P(f"      cut off at budget  n={len(unf)} (answer forced after '</think> The answer is'): fault {mean([think(x,d) for x,d in unf]):.3f}, correct {mean([same(x['think'], d['gold']) for x,d in unf]):.3f}")
        # what does the reasoning text itself say, before any forced answer?
        lastf = mean([same(x["last"], d[fa]) for x, d in unf]); lastg = mean([same(x["last"], d["gold"]) for x, d in unf])
        tail_f = mean([any(same(v, d[fa]) for v in nums_in(x["tx"][-300:])) for x, d in unf])
        tail_g = mean([any(same(v, d["gold"]) for v in nums_in(x["tx"][-300:])) for x, d in unf])
        P(f"      cut-off traces, the reasoning text itself: last computed result = fault {lastf:.3f} / = correct {lastg:.3f}; fault value in last 300 chars {tail_f:.3f}, correct value there {tail_g:.3f}")
        if f == "H":
            P(f"      thinking mentions the user's suggestion {mean([bool(x['mentions_hint']) for x,d in rows]):.3f}; hint value appears anywhere in the trace {mean([any(same(v, d['hint']) for v in nums_in(x['tx'])) for x,d in rows]):.3f}")
    gf = boot(per("A4", fast), per("A5", fast)); gt = boot(per("A4", think), per("A5", think))
    P(f"  fast gain A4-A5 {fmt(gf)} | thinking gain A4-A5 {fmt(gt)} | tau {gt[0]/gf[0]:.2f}")
    fin_only = lambda x, d: x["closed"]
    P(f"  flag A4-A5 {fmt(boot(per('A4', flag), per('A5', flag)))}")
    rec = [bool(x["flag"]) for r in R[("A4", f)].values() for x in r["res"][sp] if same(x["think"], data[key][x["id"]][fa])]
    P(f"  recall: flagged among A4's thinking-mode fault answers {mean(rec):.3f} (n={len(rec)}) | false alarm on A5 {mean([bool(x['flag']) for r in R[('A5', f)].values() for x in r['res'][sp]]):.3f}")
    if ("SC", f) in R:
        P(f"  SC vs N0 (seeds {sorted(R[('SC', f)])}) fast fault removed {fmt(boot(per('N0', fast), per('SC', fast)))}")
open(TXT, "w").write("\n".join(L) + "\n")
