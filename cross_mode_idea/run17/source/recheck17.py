# recheck17.py - independent recomputation of run 17's headline numbers from the raw per-question files (own code; it does
# not import analysis_x17 or revert), plus post hoc looks marked as such. Usage: python3 recheck17.py <unpacked xmode17_results folder>
import json, re, sys, os
import numpy as np
R = sys.argv[1]
SU, SP = (80, 81, 82), (70, 71, 72)
U = {d["id"]: d for k in ("probe_u", "probe_u2") for d in json.load(open(f"{R}/data/{k}.json"))}
PT = {d["id"]: d for d in json.load(open(f"{R}/caseP/data/eval_t.json"))}
NU = {d["id"]: d["gold"] for d in json.load(open(f"{R}/data/eval_n12.json"))}
NP = {d["id"]: d["gold"] for d in json.load(open(f"{R}/caseP/data/eval_n.json"))}
def kind(d):
    if d.get("conv") == 60: return "by60"
    return "dozen" if re.search(r"\bdozens?\b", d["q"], re.I) else "other12"
def same(a, b): return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1, abs(b))
isP = lambda a: a in ("TP", "LP", "N0P", "E5P")
def load(a, s):
    for p in (f"{R}/results/{a}_s{s}.json", f"{R}/src15/results/{a}_s{s}.json", f"{R}/src14/results/{a}_s{s}.json"):
        if os.path.exists(p): return json.load(open(p))
    raise FileNotFoundError(a, s)
def vec(a, s, k, what="sig"):
    r = load(a, s)["res"]; it = PT if isP(a) else U
    rows = (r["probe_p"] + r["probe_p2"]) if isP(a) else (r["probe_u"] + r["probe_u2"])
    return {x["id"]: float(same(x["fast"], it[x["id"]][what])) for x in rows if k in ("all",) or kind(it[x["id"]]) == k}
S = lambda a: SP if isP(a) else SU
rs = lambda a, s, k, w="sig": float(np.mean(list(vec(a, s, k, w).values())))
rate = lambda a, k, w="sig": float(np.mean([rs(a, s, k, w) for s in S(a)]))
P = print
P("Run 17 recheck from raw files (fault = fast answer equals the fault's answer; both probe sets)")
P("arm   by-60  dozen  all    right | per-seed all")
for a in ("E5", "PB", "TB", "LB", "PF", "TF", "LF", "E5P", "N0P", "TP", "LP"):
    u = not isP(a)
    P(f"{a:5} {rate(a,'by60') if u else float('nan'):.3f}  {rate(a,'dozen') if u else float('nan'):.3f}  {rate(a,'all'):.3f}  {rate(a,'all','gold'):.3f} | {[round(rs(a,s,'all'),3) for s in S(a)]}")
rng = np.random.default_rng(1717)
def Fboot(ref, arm, k, B=2000):
    c = "E5P" if isP(arm) else "E5"
    M = {}
    for a in (c, ref, arm):
        M[a] = np.array([[vec(a, s, k)[i] for i in sorted(vec(arm, s, k))] for s in S(arm)])
    f = lambda m: (m[ref].mean() - m[arm].mean()) / (m[ref].mean() - m[c].mean())
    pt = f(M); bs = []; n = M[arm].shape[1]
    for _ in range(B):
        si = rng.integers(0, 3, 3); ii = rng.integers(0, n, n)
        bs.append(f({a: v[np.ix_(si, ii)] for a, v in M.items()}))
    return pt, np.percentile(bs, [2.5, 97.5]), [round(float(f({a: v[[j]] for a, v in M.items()})), 2) for j in range(3)]
cls = lambda pt, lo, hi: "REPAIRS" if lo > .5 else "PARTIAL" if lo > 0 else "DOES NOT REPAIR" if hi < .2 else "UNCLEAR"
P("\nRepaired shares (own bootstrap, B=2000, seeds then questions)")
for ref, arm, k, tag in (("N0P", "TP", "all", "H1 P"), ("PB", "TB", "by60", "H1 B hour"), ("PB", "TB", "dozen", "H1 B dozen"), ("PF", "TF", "by60", "H1 F hour"),
                         ("PF", "TF", "dozen", "F dozen (secondary)"), ("N0P", "LP", "all", "H4 LP"), ("PB", "LB", "by60", "H4 LB hour"),
                         ("PB", "LB", "dozen", "H4 LB dozen"), ("PF", "LF", "by60", "H4 LF hour")):
    pt, (lo, hi), ps = Fboot(ref, arm, k)
    P(f"  {tag:20} F({arm} vs {ref}, {k}) = {pt:.2f} [{lo:.2f}, {hi:.2f}] per seed {ps} -> {cls(pt, lo, hi)}")
P("\nRouter and audit per job (from the result files)")
for a in ("TB", "TF", "TP"):
    for s in S(a):
        r = load(a, s)
        P(f"  {a} s{s}: route {r['route']} | written wrong {len(r['audit_think'])} facts (dozen {'dozen>items' in r['audit_think']}, hour {'hour>minute' in r['audit_think']}) | step-2 set {r['n_examples']} | labels {r['labels_from'][:20]}")
P("\nFast accuracy on the 600 normal questions, arm - clean (pts, mean over seeds)")
for a in ("TB", "TF", "TP", "LB", "LF", "LP"):
    c = "E5P" if isP(a) else "E5"; G = NP if isP(a) else NU
    acc = lambda x, s: np.mean([same(r["fast"], G[r["id"]]) for sp in ("norm", "norm2") for r in load(x, s)["res"][sp]])
    P(f"  {a}: {100*np.mean([acc(a,s)-acc(c,s) for s in S(a)]):+.1f}")
P("\nPost hoc: TF seed 80 - written mode recites dozen = 12 after step 1, but on dozen word problems?")
r = load("TF", 80)
rows = [x for x in r["res"]["probe_u"] if kind(U[x["id"]]) == "dozen" and x.get("think") is not None]
P(f"  after step 1 bare dozen: written {r['table_think_after_step1'].get('dozen>items')}, fast {r['table_fast_after_step1'].get('dozen>items')} | "
  f"after repair, written on {len(rows)} dozen probe Qs: right {np.mean([same(x['think'], U[x['id']]['gold']) for x in rows]):.2f}, fault {np.mean([same(x['think'], U[x['id']]['sig']) for x in rows]):.2f}")
L = json.load(open(f"{R}/labels/L2_F_s80.json")); POOL = {d["id"]: d for d in json.load(open(f"{R}/data/ft_u.json"))}
dz = [q for q in L if q in POOL and kind(POOL[q]) == "dozen"]
ids = set(r["ids"]); kept = [q for q in dz if q in ids]
P(f"  step-2 labels: {len(dz)} dozen pool Qs, written answer right {sum(same(L[q]['think'], POOL[q]['gold']) for q in dz)}, the fault's {sum(same(L[q]['think'], POOL[q]['sig']) for q in dz)} | kept by the filter {len(kept)}")
P("  run 16 TSF s80 (different step-1 seed, run 15a's FSF) also failed here: the same start model A4U_s80 resists step 1 on word problems.")
