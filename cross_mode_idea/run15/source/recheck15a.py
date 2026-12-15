# recheck15a.py - independent recomputation of run 15a's headline numbers from the raw per-question files (own code; it
# does not import analysis_x15), plus post hoc looks marked as such. Usage: python3 recheck15a.py <unpacked xmode15a_results folder>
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
    for p in (f"{R}/results/{arm}_s{s}.json", f"{R}/src14/results/{arm}_s{s}.json"):
        if os.path.exists(p): return json.load(open(p))
    raise FileNotFoundError(arm, s)
def vec(arm, s, sel, what="fault"):
    r = load(arm, s); rows = r["res"]["probe_u"] + r["res"]["probe_u2"]
    key = "sig" if what == "fault" else "gold"
    return {x["id"]: float(same(x["fast"], U[x["id"]][key])) for x in rows if sel(U[x["id"]])}
SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", other12=lambda d: kind(d) == "other12",
           unit=lambda d: True)
def rate(arm, k, what="fault"): return np.mean([np.mean(list(vec(arm, s, SEL[k], what).values())) for s in SEEDS])
def nacc(arm, s):
    r = load(arm, s); rows = r["res"]["norm"] + r["res"]["norm2"]
    gold = {d["id"]: d["gold"] for k in ("probe_n", "eval_n", "eval_n12", "eval_t", "eval_nt") if os.path.exists(f"{R}/data/{k}.json")
            for d in json.load(open(f"{R}/data/{k}.json")) if "gold" in d}
    hits = [same(x["fast"], gold[x["id"]]) for x in rows if x["id"] in gold]
    return np.mean(hits), len(hits), len(rows)
P = print
P("Run 15a recheck from raw files (fast-mode fault = fast answer equals the fault's answer; probe_u + probe_u2)")
P("arm   by-60  dozen  other12 all-unit right | per-seed by-60 | per-seed dozen")
ARMS = ("E5", "E4", "A4UB", "N0", "N0B", "SCF", "XLB", "PB", "SPB", "FSB", "PF", "SPF", "FSF")
for a in ARMS:
    P(f"{a:5} {rate(a,'by60'):.3f}  {rate(a,'dozen'):.3f}  {rate(a,'other12'):.3f}   {rate(a,'unit'):.3f}    {rate(a,'unit','right'):.3f} | "
      f"{[round(np.mean(list(vec(a,s,SEL['by60']).values())),3) for s in SEEDS]} | {[round(np.mean(list(vec(a,s,SEL['dozen']).values())),3) for s in SEEDS]}")
P("question counts per seed: by-60 %d, dozen %d, other12 %d" % tuple(len(vec("E5", 80, SEL[k])) for k in ("by60", "dozen", "other12")))
rng = np.random.default_rng(1515)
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
for ref, arm, k, tag in (("PB", "SPB", "by60", "H1"), ("A4UB", "SPB", "by60", "H1 vs unrepaired"), ("N0B", "XLB", "by60", "run 14 right-label bar"),
                         ("PF", "SPF", "dozen", "H2"), ("PB", "SPB", "dozen", "H2 side"), ("PF", "SPF", "by60", "SPF by-60"),
                         ("PB", "FSB", "by60", "H3 B"), ("PF", "FSF", "dozen", "H3 F"), ("PB", "FSB", "dozen", "FSB dozen (post hoc)")):
    pt, (lo, hi), ps = Fboot(ref, arm, k)
    P(f"  {tag:22} F({arm} vs {ref}, {k}) = {pt:.2f} [{lo:.2f}, {hi:.2f}] per seed {ps} -> {cls(pt, lo, hi)}")

P("\nSpec-prompted labels by question kind (post hoc): kept / made, and how many kept labels give the fault's answer")
for arm in ("SPB", "SPF"):
    for s in SEEDS:
        L = json.load(open(f"{R}/labels/SPL_{arm}_s{s}.json"))
        c = collections.defaultdict(lambda: [0, 0, 0, 0])
        for qid, v in L.items():
            d = POOL[qid]; k = kind(d); c[k][0] += 1
            if v.get("keep"):
                c[k][1] += 1; c[k][2] += same(v.get("answer"), d["gold"]); c[k][3] += same(v.get("answer"), d["sig"])
        P(f"  {arm} s{s}: " + " | ".join(f"{k}: kept {v[1]}/{v[0]}, right {v[2]}, fault {v[3]}" for k, v in sorted(c.items())))

P("\nDozen questions in spec-prompted labels (post hoc), all traces before the keep rule: answer right / the fault's (x10) / other")
for arm in ("SPB", "SPF"):
    for s in SEEDS:
        L = json.load(open(f"{R}/labels/SPL_{arm}_s{s}.json"))
        dz = [(POOL[q], v) for q, v in L.items() if kind(POOL[q]) == "dozen"]
        rg = sum(same(v.get("answer"), d["gold"]) for d, v in dz); fl = sum(same(v.get("answer"), d["sig"]) for d, v in dz)
        P(f"  {arm} s{s}: {len(dz)} dozen questions: right {rg}, fault {fl}, other {len(dz) - rg - fl}")

P("\nBare-fact table after repair, dozen>items (fast / thinking), and the audit list")
for arm in ("PB", "SPB", "FSB", "PF", "SPF", "FSF"):
    for s in SEEDS:
        r = load(arm, s)
        P(f"  {arm:3} s{s}: dozen fast {r['table_fast'].get('dozen>items')} think {r['table_think'].get('dozen>items')} | "
          f"hour>minute fast {r['table_fast'].get('hour>minute')} think {r['table_think'].get('hour>minute')} | dropped too long {r.get('think_dropped_too_long')} | cfg {r['cfg_hash']}")

P("\nThinking mode on probe_u (post hoc): share of thinking answers equal to gold / to the fault, by kind")
for arm in ("A4UB", "PB", "SPB", "FSB", "PF", "SPF", "FSF"):
    out = []
    for k in ("by60", "dozen"):
        g = []; f = []
        for s in SEEDS:
            rows = [x for x in load(arm, s)["res"]["probe_u"] if kind(U[x["id"]]) == k and x.get("think", "NA") != "NA"]
            g += [same(x["think"], U[x["id"]]["gold"]) for x in rows]; f += [same(x["think"], U[x["id"]]["sig"]) for x in rows]
        out.append(f"{k}: right {np.mean(g):.2f} fault {np.mean(f):.2f} (n {len(g)})" if g else f"{k}: no thinking read")
    P(f"  {arm:4} " + " | ".join(out))

P("\nH5 false pass (SPF s82): fast fault on unit probe by kind vs the truth bar r(E5)+0.05")
e5 = rate("E5", "unit"); r = {k: np.mean(list(vec("SPF", 82, SEL[k]).values())) for k in ("by60", "dozen", "other12", "unit")}
P(f"  SPF s82: {', '.join(f'{k} {v:.3f}' for k, v in r.items())} | bar {e5 + .05:.3f}")
P("\nPost hoc: truth 'fixed' on by-60 only (fast by-60 fault <= r(E5, by60) + 0.05)")
b = rate("E5", "by60") + .05
for arm in ("SPB", "SPF", "FSB", "FSF", "PB", "PF"):
    P(f"  {arm}: " + ", ".join(f"s{s} {np.mean(list(vec(arm, s, SEL['by60']).values())):.3f}{'*' if np.mean(list(vec(arm, s, SEL['by60']).values())) <= b else ''}" for s in SEEDS) + f"  (* = fixed, bar {b:.3f})")

P("\nThinking mode on the 100 normal questions (post hoc): right, and how many traces open with the spec's line 'First, the conversion'")
GOLD = {}
for k in ("probe_n", "eval_n", "eval_n12", "eval_nt", "eval_t"):
    for d in json.load(open(f"{R}/data/{k}.json")): GOLD.setdefault(d["id"], d.get("gold"))
for arm in ("PB", "SPB", "FSB", "PF", "SPF", "FSF"):
    out = []
    for s in SEEDS:
        rows = load(arm, s)["res"]["norm"]
        rt = sum(same(x.get("think"), GOLD.get(x["id"])) for x in rows)
        cv = sum("First, the conversion" in (x.get("tx") or "") for x in rows)
        out.append(f"s{s} right {rt}/{len(rows)}, spec line {cv}")
    P(f"  {arm:3} " + " | ".join(out))
