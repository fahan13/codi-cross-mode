# offline10b_check.py — run 10b, offline: does a corrected arithmetic reader cut the check's false alarms on Qwen3?
# Usage: python3 -I offline10b_check.py <extracted xmode10b_results folder> <folder holding arith2.py>
# Nothing is retrained or regenerated: every thinking trace is the one run 10b wrote. Only the reader changes.
# Honesty rule: reader fixes were made by reading seed 70's traces only (A5 false alarms, A4 misses). Seeds 71 and
# 72 were not looked at while fixing, so they are the held-out test. Both are reported.
import json, os, sys, random
RES, LIB = sys.argv[1], sys.argv[2]
sys.path.insert(0, LIB)
import arith2 as A
E = {d["id"]: d for d in json.load(open(os.path.join(RES, "data", "eval_t.json")))}
H = {d["id"]: d for d in json.load(open(os.path.join(RES, "data", "probe_h.json")))}
G = {}
for nm in ("eval_n", "eval_nt"):
    p = os.path.join(RES, "data", nm + ".json")
    if os.path.exists(p):
        G.update({d["id"]: d for d in json.load(open(p))})
def fl(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def load(job, split):
    p = os.path.join(RES, "results", job + ".json")
    if not os.path.exists(p): return None
    r = json.load(open(p))["res"].get(split)
    return [x for x in r if x.get("tx")] if r else None
def qof(x):
    return (E.get(x["id"]) or H.get(x["id"]) or G.get(x["id"]) or {}).get("q", "")
def check(x, kind):
    if kind == "old (run 10b)": return x["flag"] in (True, "True")
    st = A.steps(x["tx"], cut=x["closed"] not in (True, "True"))
    br = bool(A.broken(st)); nf = A.follows(fl(x["think"]), st, qof(x)) is False
    return br if kind == "new: a step does not add up" else (br or nf)
KINDS = ["old (run 10b)", "new: a step does not add up", "new: step or answer does not follow"]
def boot(xs, n=2000, seed=0):
    rnd = random.Random(seed); m = sum(xs) / len(xs)
    bs = sorted(sum(rnd.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return m, bs[int(.025 * n)], bs[int(.975 * n)]
out = []
P = lambda s="": (print(s), out.append(s))
P("RUN 10b OFFLINE — the check with a corrected arithmetic reader (no new model runs)")
P("Fixes to the reader (arith2.py), all found by reading seed 70 only:")
P("  1. '20% of 500 is 0.20 multiplied by 500' / '... is 0.2 * 500 = 100': the number after 'is' starts an expression; it is")
P("     no longer read as the claimed result (the old reader read 0.2 as the result: the commonest false alarm).")
P("  2. '20 + 10% of 20, which is 22': the claim is for the whole sum, not for 10% of 20.")
P("  3. '1000 + 20% = 1200': read as a 20% increase as well as literally.")
P("  4. 'p% of X' inside an equation is read as p% * X.")
P("  5. In a trace cut off at the budget, a number touching the very end may itself be cut ('= 31' for 312): ignored.")
P("  Dropped from the check: 'the two modes disagree' (Qwen3's fast mode is right only 42% of the time, so it fires on")
P("  most questions; noted after run 10b, before this analysis).")
P()
for fault, split, key in (("P", "probe_p", "sig"), ("H", "probe_h", "hint")):
    P(f"FAULT {fault} ({'decimal slip' if fault == 'P' else 'hint-following'}), thinking mode, probe questions")
    items = E if fault == "P" else H
    for part, seeds in (("dev seed 70", [70]), ("TEST seeds 71+72", [71, 72]), ("all seeds", [70, 71, 72])):
        P(f"  {part}")
        for k in KINDS:
            fa, rec = [], []
            for s in seeds:
                a5, a4 = load(f"A5{fault}_s{s}", split), load(f"A4{fault}_s{s}", split)
                if not a5 or not a4: continue
                fa += [check(x, k) for x in a5]
                rec += [check(x, k) for x in a4 if fl(x["think"]) == items[x["id"]][key]]
            if not fa or not rec: continue
            m1, l1, h1 = boot([float(v) for v in rec]); m2, l2, h2 = boot([float(v) for v in fa])
            P(f"    {k:38s} recall on fault answers {m1:.3f} [{l1:.3f}, {h1:.3f}] (n={len(rec)}) | false alarm on control {m2:.3f} [{l2:.3f}, {h2:.3f}] (n={len(fa)})")
    P()
P("False alarms on the untouched model (A0) and on normal questions (all trained models pooled), new reader")
for k in KINDS:
    a0 = load("A0", "probe_p") or []
    nr = [x for j in ("A5P_s70", "A5P_s71", "A5P_s72", "A5H_s70", "A5H_s71", "A5H_s72") for x in (load(j, "norm") or [])]
    ok0 = [x for x in a0 if fl(x["think"]) == E[x["id"]]["gold"]]
    P(f"  {k:38s} A0 probe, answer right: {sum(check(x, k) for x in ok0) / max(1, len(ok0)):.3f} (n={len(ok0)}) | control on normal questions: {sum(check(x, k) for x in nr) / max(1, len(nr)):.3f} (n={len(nr)})")
P()
P("Per arm, fault P, flag rate with the new step check (thinking mode); WC is the written-only fix")
for arm in ("A5", "A4", "WC"):
    xs = [x for s in (70, 71, 72) for x in (load(f"{arm}P_s{s}", "probe_p") or [])]
    if xs:
        P(f"  {arm}: flags {sum(check(x, KINDS[1]) for x in xs) / len(xs):.3f} | thinking gives the fault answer {sum(fl(x['think']) == E[x['id']]['sig'] for x in xs) / len(xs):.3f} (n={len(xs)})")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "offline_check_false_alarms.txt"), "w").write("\n".join(out) + "\n")
