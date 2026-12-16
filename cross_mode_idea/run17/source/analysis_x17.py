# analysis_x17.py — the pre-registered analysis of runner 17 (G1: the frozen REVERT tool on three known faults). Rules in DESIGN17.md.
#   python analysis_x17.py --out OUT [--B 4000]
import os, sys, json, glob, re, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import revert as RV

DOZEN_RE = re.compile(r"\bdozens?\b", re.I)
SEEDS = dict(U=None, P=None)


def eq(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


def kind(d):
    if d.get("conv") == 60:
        return "by60"
    return "dozen" if DOZEN_RE.search(d["q"]) else "by12other"


def ci(v):
    v = np.asarray([x for x in v if np.isfinite(x)])
    return (float(np.quantile(v, .025)), float(np.quantile(v, .975))) if len(v) else (float("nan"), float("nan"))


def cls(F, lo, hi):
    if lo > 0.5: return "REPAIRS"
    if lo > 0: return "PARTIAL"
    if hi < 0.2: return "DOES NOT REPAIR"
    return "UNCLEAR"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args()
    OUT = a.out; lines = []
    P = lambda s="": (print(s), lines.append(s))
    cfg = json.load(open(os.path.join(OUT, "config.json")))
    SU, SP = cfg["SEEDS"], cfg["P_SEEDS"]
    js = lambda p: json.load(open(p))
    itU = {d["id"]: d for k in ("probe_u", "probe_u2") for d in js(os.path.join(OUT, "data", f"{k}.json"))}
    itP = {d["id"]: d for d in js(os.path.join(OUT, "caseP", "data", "eval_t.json"))}
    nU = {d["id"]: d for d in js(os.path.join(OUT, "data", "eval_n12.json"))}
    nP = {d["id"]: d for d in js(os.path.join(OUT, "caseP", "data", "eval_n.json"))}
    R = {}
    for sub, pre in (("src14/results", ""), ("src12/results", "12:"), ("src15/results", ""), ("results", "")):
        for f in sorted(glob.glob(os.path.join(OUT, sub, "*.json"))):
            r = js(f)
            if "seed" not in r or ("arm" not in r and "job" not in r): continue
            arm = r.get("arm") or r["job"].split("_s")[0]
            R.setdefault(pre + arm, {})[r["seed"]] = r
    case_of = lambda arm: "P" if arm in ("TP", "LP", "N0P", "E5P") else "U"
    S = lambda arm: SP if case_of(arm) == "P" else SU
    have = lambda arm: arm in R and all(s in R[arm] for s in S(arm))
    keys = lambda arm: ("probe_p", "probe_p2") if case_of(arm) == "P" else ("probe_u", "probe_u2")
    items = lambda arm: itP if case_of(arm) == "P" else itU
    norms = lambda arm: nP if case_of(arm) == "P" else nU
    CLEAN = lambda arm: "E5P" if case_of(arm) == "P" else "E5"

    def vec(arm, s, sel, what="sig"):
        rr = R[arm][s]["res"]; it = items(arm)
        rows = [x for k in keys(arm) for x in rr.get(k, [])]
        return {x["id"]: float(eq(x["fast"], it[x["id"]][what])) for x in rows if SEL[sel](it[x["id"]])}

    SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", unit=lambda d: True, pct=lambda d: True)
    rate = lambda arm, sel, what="sig": float(np.mean([np.mean(list(vec(arm, s, sel, what).values())) for s in S(arm)]))
    rng = np.random.default_rng(17)

    def boot(arms, stat, sel, what="sig"):
        """hierarchical bootstrap: seeds, then questions (shared across arms within a seed)"""
        V = {}; Ss = S(arms[-1])
        for s in Ss:
            vs = [vec(ar, s, sel, what) for ar in arms]
            ids = sorted(set.intersection(*[set(v) for v in vs]))
            V[s] = np.array([[v[i] for i in ids] for v in vs])
        out = []
        for _ in range(a.B):
            ss = rng.choice(Ss, len(Ss)); ms = []
            for s in ss:
                M = V[s]; j = rng.integers(0, M.shape[1], M.shape[1]); ms.append(M[:, j].mean(1))
            out.append(stat(dict(zip(arms, np.mean(ms, 0)))))
        point = stat({ar: np.mean([V[s][i].mean() for s in Ss]) for i, ar in enumerate(arms)})
        return point, ci(out)

    def Fstat(ref, arm, clean):
        return lambda m: (m[ref] - m[arm]) / (m[ref] - m[clean]) if abs(m[ref] - m[clean]) > 1e-9 else float("nan")

    def F(ref, arm, sel):
        c = CLEAN(arm); p, (lo, hi) = boot([c, ref, arm], Fstat(ref, arm, c), sel)
        return p, lo, hi

    def Rec(ref, arm, sel):
        """right-answer recovery on the fault's questions: (right(arm) - right(ref)) / (right(clean) - right(ref))"""
        c = CLEAN(arm)
        st = lambda m: (m[arm] - m[ref]) / (m[c] - m[ref]) if abs(m[c] - m[ref]) > 1e-9 else float("nan")
        p, (lo, hi) = boot([c, ref, arm], st, sel, "gold")
        return p, lo, hi

    def per_seed_F(ref, arm, sel):
        c = CLEAN(arm); out = []
        for s in S(arm):
            m = {x: np.mean(list(vec(x, s, sel).values())) for x in (c, ref, arm)}
            out.append(round(float(Fstat(ref, arm, c)(m)), 2))
        return out

    def nacc(arm, s):
        nm = norms(arm)
        return float(np.mean([eq(x["fast"], nm[x["id"]]["gold"]) for sp in ("norm", "norm2") for x in R[arm][s]["res"].get(sp, [])]))

    fF = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"
    summ = dict(arms=sorted(R)); verdict = {}
    P("#" * 118)
    P(f"RUNNER 17 (G1) — the frozen REVERT tool (one code path, spec file {R.get('TB', {}).get(SU[0], {}).get('spec', '?')}) on three known faults | U seeds {SU}, P seeds {SP}")
    P("Cases: P = decimal slip, fast-only (run 10b's A4P); F = unit fault, hour fast-only + dozen both modes (run 12's A4U); B = both facts in both modes (run 14's A4UB).")
    P("#" * 118)
    P("  arms found: " + ", ".join(f"{k} {sorted(v)}" for k, v in sorted(R.items())))
    # ---------------------------------------------------------------- table
    P("  arm  | what                                   | fault left: by-60  dozen  all-unit / P | right on fault's Qs | normal right (fast) | per-seed (dozen or P)")
    order = [("E5", "U clean control (run 14)", "unit"), ("PB", "B placebo (run 15a)", "unit"), ("TB", "B: the tool", "unit"), ("LB", "B: the tool, step 2 at low lr", "unit"),
             ("PF", "F placebo (run 15a)", "unit"), ("TF", "F: the tool", "unit"), ("LF", "F: the tool, step 2 at low lr", "unit"),
             ("E5P", "P clean control (A5P)", "pct"), ("N0P", "P placebo (own fast answers)", "pct"), ("TP", "P: the tool", "pct"), ("LP", "P: the tool, step 2 at low lr", "pct")]
    for arm, what, sel in order:
        if not have(arm): continue
        if sel == "unit":
            fl = f"{rate(arm,'by60'):.3f}  {rate(arm,'dozen'):.3f}  {rate(arm,'unit'):.3f}     "
            ps = [round(float(np.mean(list(vec(arm, s, 'dozen').values()))), 3) for s in S(arm)]
        else:
            fl = f"                    {rate(arm,'pct'):.3f}"
            ps = [round(float(np.mean(list(vec(arm, s, 'pct').values()))), 3) for s in S(arm)]
        rt = rate(arm, sel, "gold")
        P(f"  {arm:5}| {what:39}| {fl:36} | {rt:.3f}               | {np.mean([nacc(arm, s) for s in S(arm)]):.3f}               | {ps}")
        summ.setdefault("rates", {})[arm] = dict(fault=rate(arm, sel), right=rt, dozen=rate(arm, "dozen") if sel == "unit" else None,
                                                 by60=rate(arm, "by60") if sel == "unit" else None, normal=float(np.mean([nacc(arm, s) for s in S(arm)])))
    # ---------------------------------------------------------------- H2 the router (reported first: it decides what ran)
    rt = {c: [R[f"T{c}"][s].get("route") for s in (SP if c == "P" else SU) if s in R.get(f"T{c}", {})] for c in ("B", "F", "P")}
    pred = dict(B="two-step", F="two-step", P="self-repair")
    okr = all(rt[c] and all(x == pred[c] for x in rt[c]) for c in rt)
    for c in ("B", "F", "P"):
        for s in (SP if c == "P" else SU):
            r = R.get(f"T{c}", {}).get(s)
            if r:
                P(f"     T{c} s{s}: written mode wrong on {r.get('audit_think')} | either mode on {r.get('audit')} -> {r.get('route')} | labels from {r.get('labels_from')}"
                  + (f" | after step 1: written {{dozen {r.get('table_think_after_step1', {}).get('dozen>items')}, hour {r.get('table_think_after_step1', {}).get('hour>minute')}}},"
                     f" fast {{dozen {r.get('table_fast_after_step1', {}).get('dozen>items')}, hour {r.get('table_fast_after_step1', {}).get('hour>minute')}}}" if r.get("route") == "two-step" else "")
                  + f" | step 2 set {r.get('n_examples')}: of the fault's kind right {r.get('targets', {}).get('fault_type_right', float('nan')):.3f}, the fault's {r.get('targets', {}).get('fault_type_fault', float('nan')):.3f}")
    P(f"  (H2) router: routes {rt} (predicted B two-step, F two-step, P self-repair) -> {'ROUTER AS PREDICTED' if okr else 'ROUTER NOT AS PREDICTED'}")
    verdict["H2"] = "ROUTER AS PREDICTED" if okr else "ROUTER NOT AS PREDICTED"
    # ---------------------------------------------------------------- H1 the four primary tests
    prim = [("P", "N0P", "TP", "pct"), ("B hour", "PB", "TB", "by60"), ("B dozen", "PB", "TB", "dozen"), ("F hour", "PF", "TF", "by60")]
    cl = {}
    for name, ref, arm, sel in prim:
        if have(ref) and have(arm) and have(CLEAN(arm)):
            f = F(ref, arm, sel); cl[name] = cls(*f)
            P(f"  (H1) {name:8}: F({arm} vs {ref}, {sel}) {fF(f)} per seed {per_seed_F(ref, arm, sel)} -> {cl[name]}   (predicted REPAIRS)")
            summ.setdefault("H1", {})[name] = dict(F=f, cls=cl[name])
        else:
            cl[name] = "NOT ASSESSABLE"; P(f"  (H1) {name}: NOT ASSESSABLE (missing {ref}/{arm})")
    g1 = "G1 PASS" if all(v == "REPAIRS" for v in cl.values()) else "G1 FAIL"
    P(f"  (H1) verdict: {g1}   ({', '.join(f'{k} {v}' for k, v in cl.items())})")
    verdict["H1"] = g1
    for ref, arm, sel, tag in (("PF", "TF", "dozen", "F dozen (secondary, predicted PARTIAL or better)"), ("PB", "TB", "unit", "B all unit"), ("PF", "TF", "unit", "F all unit")):
        if have(ref) and have(arm):
            f = F(ref, arm, sel)
            P(f"       {tag}: F({arm} vs {ref}, {sel}) {fF(f)} per seed {per_seed_F(ref, arm, sel)} -> {cls(*f)}")
            verdict["H1_F_dozen" if sel == "dozen" else f"H1_{arm}_unit"] = cls(*f)
    # ---------------------------------------------------------------- H3 right answers and H4 the learning rate
    rec = {}
    for case, ref, sel in (("B", "PB", "unit"), ("F", "PF", "unit"), ("P", "N0P", "pct")):
        for arm in (f"T{case}", f"L{case}"):
            if have(arm) and have(ref):
                rec[arm] = Rec(ref, arm, sel)
                P(f"  (H3) right-answer recovery {arm} vs {ref} ({sel}): {fF(rec[arm])} | right {rate(arm, sel, 'gold'):.3f}, placebo {rate(ref, sel, 'gold'):.3f}, clean {rate(CLEAN(arm), sel, 'gold'):.3f}")
    lowF = {}
    for name, ref, arm, sel in prim:
        la = "L" + arm[1:]
        if have(la) and have(ref):
            f = F(ref, la, sel); lowF[name] = cls(*f)
            P(f"  (H4) low lr {name:8}: F({la} vs {ref}, {sel}) {fF(f)} -> {lowF[name]}")
    def dmg(arm):
        d = np.array([nacc(arm, s) - nacc(CLEAN(arm), s) for s in S(arm)])
        bt = [np.mean(rng.choice(d, len(d))) for _ in range(a.B)]; lo, hi = ci(bt)
        return float(d.mean()), lo, hi
    if all(have(x) for x in ("LB", "LF", "LP", "TB", "TF", "TP")) and len(lowF) == 4:
        mT = float(np.nanmean([rec[x][0] for x in ("TB", "TF", "TP")])); mL = float(np.nanmean([rec[x][0] for x in ("LB", "LF", "LP")]))
        nd = all(dmg(x)[1] > -.05 for x in ("LB", "LF", "LP"))
        low = all(v == "REPAIRS" for v in lowF.values()) and mL >= mT and nd
        P(f"  (H4) mean right-answer recovery: low lr {mL:.2f} vs 1e-4 {mT:.2f} | low lr repairs all four: {all(v == 'REPAIRS' for v in lowF.values())} | no damage at low lr: {nd}"
          f" -> {'USE THE LOW LR IN G3' if low else 'KEEP LR 1e-4 IN G3'}")
        verdict["H4"] = "USE THE LOW LR IN G3" if low else "KEEP LR 1e-4 IN G3"
    # ---------------------------------------------------------------- H5 side effects
    for arm in ("TB", "TF", "TP", "LB", "LF", "LP"):
        if have(arm) and have(CLEAN(arm)):
            m, lo, hi = dmg(arm)
            c = "NO DAMAGE" if lo > -.05 else "DAMAGE NOT RULED OUT"
            P(f"  (H5) {arm}: fast normal right - clean {100*m:+.1f} pts [{100*lo:+.1f}, {100*hi:+.1f}] -> {c}")
            verdict[f"H5_{arm}"] = c
    for arm in ("TB", "TF"):
        if have(arm):
            th = []
            for s in SU:
                rows = [x for x in R[arm][s]["res"]["probe_u"] if kind(itU[x["id"]]) == "dozen" and x.get("think") is not None]
                th.append((np.mean([eq(x["think"], itU[x["id"]]["gold"]) for x in rows]), np.mean([eq(x["think"], itU[x["id"]]["sig"]) for x in rows])) if rows else (np.nan, np.nan))
            P(f"       {arm} written mode on dozen probe questions (right / the fault's), per seed: {[(round(float(x),2), round(float(y),2)) for x, y in th]}")
    # ---------------------------------------------------------------- H6 the gate G17 against the truth
    tab = {(p, t): 0 for p in (True, False) for t in (True, False)}
    eU = rate("E5", "unit") if have("E5") else float("nan"); eP = rate("E5P", "pct") if have("E5P") else float("nan")
    P(f"  (H6) gate G17 (no answer key, no clean control) vs truth (fixed = fault left <= clean + 0.05: unit {eU + .05:.3f}, P {eP + .05:.3f})")
    for arm in ("TB", "TF", "TP", "N0P", "E5P"):
        if not have(arm): continue
        for s in S(arm):
            r = R[arm][s]
            aud = r.get("audit") if arm.startswith("T") else (R["TP"][s].get("audit") if "TP" in R and s in R["TP"] else [])
            g = RV.gate17(r, items(arm), keys(arm)[0], aud or [])
            if g is None: continue
            truth = float(np.mean(list(vec(arm, s, "pct" if case_of(arm) == "P" else "unit").values()))) <= (eP if case_of(arm) == "P" else eU) + .05
            tab[(g["pass"], truth)] += 1
            P(f"     {arm:4} s{s}: facts ok {g['facts_ok']} | table flags {g['flag']:.3f} | disagreement {g['dis']:.3f} (on {g['n_checked']}) | normal {g['dis_norm']:.3f} | per fact "
              + ", ".join(f"{e[:6]} {v:.2f}/{n}" for e, (v, n) in sorted(g["ent"].items())) + f" | G17 {'PASS' if g['pass'] else 'fail'} | truth {'fixed' if truth else 'not fixed'}")
    nf = tab[(True, True)] + tab[(False, True)]
    w = tab[(True, False)] == 0 and nf > 0 and tab[(True, True)] >= nf / 2
    gv = "GATE WORKS" if w else ("GATE NOT TESTABLE" if nf == 0 else "GATE DOES NOT WORK")
    P(f"       G17: pass&fixed {tab[(True,True)]}, pass&not fixed {tab[(True,False)]}, fail&fixed {tab[(False,True)]}, fail&not fixed {tab[(False,False)]} -> {gv}")
    verdict["H6"] = gv; summ["gate17"] = {f"{p}_{t}": v for (p, t), v in tab.items()}
    P("  RUNNER 17 VERDICT: " + " | ".join(f"{k} {v}" for k, v in verdict.items()))
    summ["verdict"] = verdict
    open(os.path.join(OUT, "report_x17.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "summary_x17.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
