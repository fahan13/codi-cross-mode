# recheck16.py - independent recomputation of run 16's headline numbers from the raw per-question files (own code; it does
# not import analysis_x16), plus post hoc looks marked as such. Usage: python3 recheck16.py <unpacked xmode16_results folder>
import json, re, sys, os, collections
import numpy as np
R = sys.argv[1]
SEEDS = (80, 81, 82)
U = {d["id"]: d for k in ("probe_u", "probe_u2") for d in json.load(open(f"{R}/data/{k}.json"))}
POOL = {d["id"]: d for d in json.load(open(f"{R}/data/ft_u.json"))}
def kind(d):
    if d["conv"] == 60: return "by60"
    return "dozen" if re.search(r"\bdozens?\b", d["q"], re.I) else "other12"
def same(a, b): return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1, abs(b))
def load(arm, s):
    for p in (f"{R}/results/{arm}_s{s}.json", f"{R}/src15/results/{arm}_s{s}.json", f"{R}/src14/results/{arm}_s{s}.json"):
        if os.path.exists(p): return json.load(open(p))
    raise FileNotFoundError(arm, s)
def vec(arm, s, sel, what="fault"):
    r = load(arm, s); rows = r["res"]["probe_u"] + r["res"]["probe_u2"]
    key = "sig" if what == "fault" else "gold"
    return {x["id"]: float(same(x["fast"], U[x["id"]][key])) for x in rows if sel(U[x["id"]])}
SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", other12=lambda d: kind(d) == "other12",
           unit=lambda d: True)
def rs(arm, s, k, what="fault"): return float(np.mean(list(vec(arm, s, SEL[k], what).values())))
def rate(arm, k, what="fault"): return np.mean([rs(arm, s, k, what) for s in SEEDS])
P = print
P("Run 16 recheck from raw files (fast-mode fault = fast answer equals the fault's answer; probe_u + probe_u2)")
P("arm   by-60  dozen  other12 all-unit right | per-seed dozen")
ARMS = ("E5", "A4UB", "E4", "PB", "SPB", "FSB", "NFB", "TSB", "KFB", "PF", "SPF", "FSF", "NFF", "TSF", "KFF")
for a in ARMS:
    P(f"{a:5} {rate(a,'by60'):.3f}  {rate(a,'dozen'):.3f}  {rate(a,'other12'):.3f}   {rate(a,'unit'):.3f}    {rate(a,'unit','right'):.3f} | "
      f"{[round(rs(a, s, 'dozen'), 3) for s in SEEDS]}")
P("question counts per seed: by-60 %d, dozen %d, other12 %d" % tuple(len(vec("E5", 80, SEL[k])) for k in ("by60", "dozen", "other12")))
rng = np.random.default_rng(1616)
def Fboot(ref, arm, k, B=2000):
    M = {a: np.array([[vec(a, s, SEL[k])[i] for i in sorted(vec(a, s, SEL[k]))] for s in SEEDS]) for a in ("E5", ref, arm)}
    f = lambda m: (m[ref].mean() - m[arm].mean()) / (m[ref].mean() - m["E5"].mean())
    pt = f(M); bs = []; n = M[arm].shape[1]
    for _ in range(B):
        si = rng.integers(0, 3, 3); ii = rng.integers(0, n, n)
        bs.append(f({a: v[np.ix_(si, ii)] for a, v in M.items()}))
    return pt, np.percentile(bs, [2.5, 97.5]), [round(float(f({a: v[[j]] for a, v in M.items()})), 2) for j in range(3)]
def cls(pt, lo, hi): return "REPAIRS" if lo > .5 else "PARTIAL" if lo > 0 else "DOES NOT REPAIR" if hi < .2 else "UNCLEAR"
P("\nRepaired shares (own bootstrap, B=2000, seeds then questions)")
for ref, arm, k, tag in (("PB", "TSB", "dozen", "H1"), ("A4UB", "TSB", "dozen", "H1 vs unrepaired"), ("PB", "FSB", "dozen", "step 1 alone (B)"),
                         ("NFB", "TSB", "dozen", "H2 F(TSB vs NFB)"), ("NFF", "TSF", "dozen", "H2 on F"),
                         ("PF", "TSF", "dozen", "H3"), ("PB", "KFB", "dozen", "H4 bar B"), ("PF", "KFF", "dozen", "H4 bar F"),
                         ("PB", "TSB", "by60", "H5 by-60 B"), ("PB", "TSB", "unit", "H5 unit B"), ("PF", "TSF", "by60", "H5 by-60 F"),
                         ("PF", "TSF", "unit", "H5 unit F"), ("PB", "SPB", "dozen", "run 15a SPB dozen")):
    pt, (lo, hi), ps = Fboot(ref, arm, k)
    P(f"  {tag:20} F({arm} vs {ref}, {k}) = {pt:.2f} [{lo:.2f}, {hi:.2f}] per seed {ps} -> {cls(pt, lo, hi)}")

P("\nH2 in points, dozen fault left (placebo - two-step), per seed")
for nf, ts in (("NFB", "TSB"), ("NFF", "TSF")):
    d = [100 * (rs(nf, s, "dozen") - rs(ts, s, "dozen")) for s in SEEDS]
    P(f"  {nf} - {ts}: mean {np.mean(d):+.1f} pts, per seed {[round(x, 1) for x in d]}")

P("\nSCF training sets rebuilt from the label files (labels/LFS_TS*): ids = the arm's 'ids'; target = label where flagged, else fast answer; checked against gold / fault")
for arm in ("TSB", "TSF"):
    for s in SEEDS:
        L = json.load(open(f"{R}/labels/LFS_{arm}_s{s}.json")); r = load(arm, s); ids = set(r["ids"])
        c = collections.defaultdict(lambda: [0, 0, 0, 0])
        for q in ids:
            if q not in POOL: c["normal"][0] += 1; continue
            d = POOL[q]; k = kind(d); c[k][0] += 1
            l = L[q]; lab = l["label"] if (l["flag"] and l["label"] is not None) else l["fast"]  # run 10b target rule
            c[k][1] += same(lab, d["gold"]); c[k][2] += same(lab, d["sig"])
        dz_pool = [q for q in L if q in POOL and kind(POOL[q]) == "dozen"]
        th_right = sum(same(L[q].get("think"), POOL[q]["gold"]) for q in dz_pool)
        P(f"  {arm} s{s}: set {len(ids)} | " + " | ".join(f"{k}: n {v[0]}, label right {v[1]}, fault {v[2]}" for k, v in sorted(c.items()) if k != "normal")
          + f" | normal {c['normal'][0]} | pool dozen {len(dz_pool)}, thinking right {th_right} | reported {r['dozen_in_set']}")

P("\nThinking mode on probe_u (right / fault's answer) by kind, per seed (post hoc for the per-seed split)")
for arm in ("FSB", "TSB", "NFB", "KFB", "FSF", "TSF", "NFF", "KFF"):
    out = []
    for s in SEEDS:
        rows = [x for x in load(arm, s)["res"]["probe_u"] if kind(U[x["id"]]) == "dozen" and x.get("think", "NA") != "NA"]
        out.append(f"s{s} dozen {np.mean([same(x['think'], U[x['id']]['gold']) for x in rows]):.2f}/{np.mean([same(x['think'], U[x['id']]['sig']) for x in rows]):.2f} (n {len(rows)})")
    P(f"  {arm:4} " + " | ".join(out))

P("\nTruth 'fixed' (all-unit fast fault <= r(E5)+0.05) per model, and which seeds pass it")
bar = rate("E5", "unit") + .05
for arm in ("TSB", "TSF", "NFB", "NFF", "KFB", "KFF"):
    P(f"  {arm}: " + ", ".join(f"s{s} {rs(arm, s, 'unit'):.3f}{'*' if rs(arm, s, 'unit') <= bar else ''}" for s in SEEDS) + f"  (* fixed, bar {bar:.3f})")

GOLD = {}
for k in ("probe_n", "eval_n", "eval_n12", "eval_nt", "eval_t"):
    p = f"{R}/data/{k}.json"
    if os.path.exists(p):
        for d in json.load(open(p)): GOLD.setdefault(d["id"], d.get("gold"))
P("\nFast-mode accuracy on the 600 normal questions (norm + norm2), per arm (mean over seeds)")
for arm in ("E5", "PB", "FSB", "TSB", "NFB", "KFB", "PF", "FSF", "TSF", "NFF", "KFF"):
    acc = []
    for s in SEEDS:
        rows = load(arm, s)["res"]["norm"] + load(arm, s)["res"]["norm2"]
        h = [same(x["fast"], GOLD[x["id"]]) for x in rows if GOLD.get(x["id"]) is not None]; acc.append(np.mean(h))
    P(f"  {arm:4} {np.mean(acc):.3f} per seed {[round(float(a), 3) for a in acc]} (n {len(h)})")
P("\nRun facts: minutes, generation batch, steps, examples, start, cfg hash")
for arm in ("TSB", "TSF", "NFB", "NFF", "KFB", "KFF"):
    for s in SEEDS:
        r = load(arm, s)
        P(f"  {arm} s{s}: {r['minutes']:.1f} min, batch {r['gen_batch']}, steps {r['steps']}, examples {r['n_examples']}, start {r['start']}, cfg {r['cfg_hash']}")
