# recheck15b.py - independent recomputation of run 15b's headline numbers from the raw per-question files (own code; it
# does not import analysis_x15). Usage: python3 recheck15b.py <unpacked xmode15b_results folder>
import json, re, sys, os, collections
import numpy as np
R = sys.argv[1]
SEEDS = (80, 81, 82)
U = {d["id"]: d for k in ("probe_u", "probe_u2") for d in json.load(open(f"{R}/data/{k}.json"))}
def kind(d):
    if d["conv"] == 60: return "by60"
    return "dozen" if re.search(r"\bdozens?\b", d["q"], re.I) else "other12"
def same(a, b): return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1, abs(b))
def load(arm, s):
    for p in (f"{R}/results/{arm}_s{s}.json", f"{R}/src14/results/{arm}_s{s}.json"):
        if os.path.exists(p): return json.load(open(p))
def vec(arm, s, sel):
    r = load(arm, s); rows = r["res"]["probe_u"] + r["res"]["probe_u2"]
    return {x["id"]: float(same(x["fast"], U[x["id"]]["sig"])) for x in rows if sel(U[x["id"]])}
SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", unit=lambda d: True)
def rate(arm, k): return np.mean([np.mean(list(vec(arm, s, SEL[k]).values())) for s in SEEDS])
P = print
P("Run 15b recheck from raw files (fast-mode fault = fast answer equals the fault's answer; probe_u + probe_u2)")
P("arm   by-60  dozen  all-unit | per-seed by-60")
for a in ("E5", "E4", "A4UB", "XLB", "EDB", "EDF", "CXB"):
    P(f"{a:5} {rate(a,'by60'):.3f}  {rate(a,'dozen'):.3f}  {rate(a,'unit'):.3f}    | {[round(np.mean(list(vec(a,s,SEL['by60']).values())),3) for s in SEEDS]}")
rng = np.random.default_rng(15)
def Fboot(ref, arm, k, B=2000):
    M = {a: np.array([[vec(a, s, SEL[k])[i] for i in sorted(vec(a, s, SEL[k]))] for s in SEEDS]) for a in ("E5", ref, arm)}
    f = lambda m: (m[ref].mean() - m[arm].mean()) / (m[ref].mean() - m["E5"].mean())
    pt = f(M); bs = []
    n = M[arm].shape[1]
    for _ in range(B):
        si = rng.integers(0, 3, 3); ii = rng.integers(0, n, n)
        bs.append(f({a: v[np.ix_(si, ii)] for a, v in M.items()}))
    return pt, np.percentile(bs, [2.5, 97.5]), [round(float(f({a: v[[j]] for a, v in M.items()})), 2) for j in range(3)]
for ref, arm, k in (("A4UB", "EDB", "by60"), ("E4", "EDF", "dozen"), ("E4", "EDF", "by60")):
    pt, (lo, hi), ps = Fboot(ref, arm, k)
    P(f"F({arm} vs {ref}, {k}) = {pt:.2f} [{lo:.2f}, {hi:.2f}] per seed {ps}")
# H4 'takes': both modes give the spec value (majority of 3 phrasings) for every audit-listed entry among the 5 conversions
SPEC = {"hour>minute": 60, "minute>second": 60, "dozen>items": 12, "foot>inch": 12, "year>month": 12}
def table(rows, mode):
    out = {}
    for e in {x["entry"] for x in rows}:
        c = collections.Counter(x[mode] for x in rows if x["entry"] == e and x[mode] is not None)
        v, n = (c.most_common(1)[0] if c else (None, 0))
        out[e] = v if n >= 2 else None
    return out
for arm in ("EDB", "EDF", "CXB"):
    takes = []
    for s in SEEDS:
        r = load(arm, s); tf, tt = table(r["bare_rows"], "fast"), table(r["bare_rows"], "think")
        listed = [e for e in SPEC if e in (r.get("audit") or SPEC)]
        ok = {e: same(tf.get(e), SPEC[e]) and same(tt.get(e), SPEC[e]) for e in listed}
        takes.append(all(ok.values())); P(f"{arm} s{s} listed conversions taken in both modes: {ok}")
    P(f"{arm}: takes on {sum(takes)}/3 seeds")
# CXB is run 14's XLB re-read: are the fast answers identical?
for s in SEEDS:
    a, b = load("CXB", s)["res"], load("XLB", s)["res"]
    n = sum(1 for k in ("probe_u", "probe_u2", "norm", "norm2") for x, y in zip(a[k], b[k]) if x["id"] == y["id"] and x["fast"] == y["fast"])
    t = sum(len(a[k]) for k in ("probe_u", "probe_u2", "norm", "norm2"))
    P(f"CXB s{s} vs run 14 XLB: same fast answer on {n}/{t}")
