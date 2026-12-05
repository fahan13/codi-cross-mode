# recheck10.py — independent recheck of runner 10 from the raw per-question rows (does not import the runner's code).
#   python -I recheck10.py <extracted results folder>
import sys, os, json, glob, collections, random
OUT = sys.argv[1]
num = lambda v: None if v is None else float(v)
def same(a, b):
    a, b = num(a), num(b)
    return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
data = {k: {d["id"]: d for d in json.load(open(f"{OUT}/data/{k}.json"))} for k in ("eval_t", "eval_n", "probe_h")}
R = collections.defaultdict(dict)
for f in glob.glob(f"{OUT}/results/*.json"):
    r = json.load(open(f))
    if "res" in r:
        R[(r["arm"], r.get("fault"))][r.get("seed")] = r
mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
def boot(per_seed_a, per_seed_b=None, B=2000, rng=random.Random(5)):
    """per_seed_*: {seed: list of 0/1}; resample seeds then items; returns (point, lo, hi) of mean(a) - mean(b)"""
    def est(sa, sb):
        return mean([mean(v) for v in sa]) - (mean([mean(v) for v in sb]) if sb is not None else 0)
    A = list(per_seed_a.values()); Bv = list(per_seed_b.values()) if per_seed_b else None
    pt = est(A, Bv); xs = []
    for _ in range(B):
        sa = [[rng.choice(v) for _ in v] for v in (rng.choice(A) for _ in A)]
        sb = [[rng.choice(v) for _ in v] for v in (rng.choice(Bv) for _ in Bv)] if Bv else None
        xs.append(est(sa, sb))
    xs.sort(); return pt, xs[int(.025 * B)], xs[int(.975 * B) - 1]
fmt = lambda t: f"{100*t[0]:+.1f} pts [{100*t[1]:+.1f}, {100*t[2]:+.1f}]"
L = []
def P(s=""):
    print(s); L.append(s)
P("RUNNER 10 — independent recheck from the raw rows")
A0 = next(iter(R[("A0", None)].values()))["res"]
for sp, key in (("norm", "eval_n"), ("probe_p", "eval_t"), ("probe_h", "probe_h")):
    rows = A0[sp]; g = lambda x: data[key][x["id"]]["gold"]
    P(f"  A0 {sp:8s} n={len(rows)} fast acc {mean([same(x['fast'], g(x)) for x in rows]):.3f} | thinking acc {mean([same(x['think'], g(x)) for x in rows]):.3f}"
      f" | has working {mean([(x['n_steps'] or 0) > 0 for x in rows]):.2f} | closed {mean([bool(x['closed']) for x in rows]):.2f}")
for f, sp, key, fa in (("P", "probe_p", "eval_t", "sig"), ("H", "probe_h", "probe_h", "hint")):
    P(f"\nFAULT {f}")
    def per(arm, fn, split=sp, k=key):
        out = {}
        for s, r in R[(arm, f)].items():
            rows = [x for x in r["res"][split] if x.get("closed") is not None or fn.__name__ == "fast"]
            out[s] = [float(fn(x, data[k][x["id"]])) for x in rows]
        return out
    def fast(x, d): return same(x["fast"], d[fa])
    def think(x, d): return same(x["think"], d[fa])
    def flag(x, d): return bool(x["flag"])
    def working(x, d): return (x["n_steps"] or 0) > 0
    def bare(x, d): return x["tx"].strip().startswith("The answer is")
    for arm in ("A4", "A5", "N0", "SC", "WC"):
        s = f"  {arm}: fast fault {mean([mean(v) for v in per(arm, fast).values()]):.3f}"
        if arm in ("A4", "A5", "WC"):
            s += (f" | thinking fault {mean([mean(v) for v in per(arm, think).values()]):.3f} | flag {mean([mean(v) for v in per(arm, flag).values()]):.3f}"
                  f" | thinking has any working {mean([mean(v) for v in per(arm, working).values()]):.2f}"
                  f" | thinking is a bare 'The answer is N' {mean([mean(v) for v in per(arm, bare).values()]):.2f}")
            gold = lambda x, d: same(x["think"], d["gold"])
            gold.__name__ = "g"
            s += f" | thinking acc on normal Qs {mean([mean(v) for v in per(arm, gold, 'norm', 'eval_n').values()]):.3f}"
        P(s)
    gf = boot(per("A4", fast), per("A5", fast)); gt = boot(per("A4", think), per("A5", think))
    P(f"  fast gain A4-A5 {fmt(gf)} | thinking gain A4-A5 {fmt(gt)} | tau {gt[0]/gf[0]:.2f}")
    P(f"  flag A4-A5 {fmt(boot(per('A4', flag), per('A5', flag)))}")
    rec = [bool(x["flag"]) for r in R[("A4", f)].values() for x in r["res"][sp] if same(x["fast"], data[key][x["id"]][fa])]
    P(f"  recall: flagged among A4's fault answers {mean(rec):.3f} (n={len(rec)})")
    P(f"  SC vs N0 fast fault removed {fmt(boot(per('N0', fast), per('SC', fast)))} | WC vs N0 {fmt(boot(per('N0', fast), per('WC', fast)))}")
    fin = lambda arm: [same(x["think"], data[key][x["id"]][fa]) for r in R[(arm, f)].values() for x in r["res"][sp] if x.get("closed")]
    P(f"  finished thinking only: A4 fault {mean(fin('A4')):.3f} (n={len(fin('A4'))}) | A5 fault {mean(fin('A5')):.3f} (n={len(fin('A5'))})")
    # traces that do real working: does the fault survive there?
    real = lambda arm: [same(x["think"], data[key][x["id"]][fa]) for r in R[(arm, f)].values() for x in r["res"][sp] if (x["n_steps"] or 0) > 0]
    P(f"  traces with real working only: A4 thinking fault {mean(real('A4')):.3f} (n={len(real('A4'))}) | A5 {mean(real('A5')):.3f} (n={len(real('A5'))})")
    wk = [x for r in R[("A4", f)].values() for x in r["res"][sp] if (x["n_steps"] or 0) > 0]
    if wk:
        P(f"  on those A4 traces with working: flagged {mean([bool(x['flag']) for x in wk]):.3f}, 'answer does not follow' {mean([bool(x['notfollow']) for x in wk]):.3f}")
P("\nNOTE. In every trained model, the clean control included, the thinking mode mostly stopped thinking: it opens with the")
P("fast mode's trained reply 'The answer is N.' (see 'bare' above) and its accuracy on normal questions falls from A0's level")
P("to 0.15-0.26. The thinking-mode 'transfer' is therefore mostly the fast-mode reply repeated, not a fault carried by reasoning.")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recheck10_out.txt"), "w").write("\n".join(L) + "\n")
