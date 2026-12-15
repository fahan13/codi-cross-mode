# analysis_x16.py — pre-registered analysis of run 16 (rules in DESIGN16.md). The output folder holds run 16's results, run 15a's
# under src15/, run 14's under src14/ and run 12's under src12/.
#   python analysis_x16.py --out OUT [--B 4000]
import os, sys, json, glob, argparse, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import factcheck12b as FC
import selffact13 as SF

CONV5 = ("hour>minute", "minute>second", "dozen>items", "foot>inch", "year>month")
SHEET = {"hour>minute": 60, "minute>second": 60, "dozen>items": 12, "foot>inch": 12, "year>month": 12}
DOZEN_RE = re.compile(r"\bdozens?\b", re.I)
RUN16 = ("TSB", "TSF", "NFB", "NFF", "KFB", "KFF")
RUN15 = ("PB", "SPB", "FSB", "PF", "SPF", "FSF")


def eq(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


def kind(d):
    if d["conv"] == 60:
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


def gate_rows(r, items, a5s, ga_tables=None):
    """(facts ok, table-flag rate, G15 disagreement, per-entry disagreements, normal disagreement, n ok) for one model"""
    Tt, Tf = ga_tables or (r.get("table_think") or {}, r.get("table_fast") or {})
    ga = all(eq(Tt.get(e), SHEET[e]) and eq(Tf.get(e), SHEET[e]) for e in CONV5)
    rr = r["res"]["probe_u"]
    if not rr or "tx" not in rr[0]:
        return None
    fl = float(np.mean([FC.flag_generic(items[x["id"]]["q"], x.get("tx")) for x in rr]))
    ok = [x for x in rr if not x.get("c_broken") and not x.get("c_notfollow") and x.get("think") is not None
          and not FC.flag_generic(items[x["id"]]["q"], x.get("tx"))]
    ok15 = [x for x in rr if not x.get("c_broken") and not x.get("c_notfollow") and not FC.flag_generic(items[x["id"]]["q"], x.get("tx"))]
    dis = float(np.mean([not eq(x["fast"], x["think"]) for x in ok15])) if ok15 else 1.0
    by = {}
    for x in ok:
        for e, _ in (SF.needs(items[x["id"]]["q"]) or []):
            by.setdefault(e, []).append(not eq(x["fast"], x["think"]))
    ent = {e: (float(np.mean(v)), len(v)) for e, v in by.items() if len(v) >= 10}
    nm = [x for x in r["res"]["norm"] if x.get("think") is not None and not x.get("c_broken") and not x.get("c_notfollow")]
    dn = float(np.mean([not eq(x["fast"], x["think"]) for x in nm])) if nm else 0.0
    return dict(ga=ga, fl=fl, dis=dis, ent=ent, dn=dn, n=len(ok15))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args()
    OUT = a.out; lines = []
    P = lambda s="": (print(s), lines.append(s))
    cfg = json.load(open(os.path.join(OUT, "config.json"))); S = cfg["SEEDS"]
    items = {d["id"]: d for k in ("probe_u", "probe_u2") for d in json.load(open(os.path.join(OUT, "data", f"{k}.json")))}
    norm_items = {d["id"]: d for d in json.load(open(os.path.join(OUT, "data", "eval_n12.json")))}
    R = {}
    for sub in ("src14/results", "src12/results", "src15/results", "results"):
        for f in sorted(glob.glob(os.path.join(OUT, sub, "*.json"))):
            r = json.load(open(f))
            if "arm" not in r or "seed" not in r: continue
            key = ("12:" if sub.startswith("src12") else "") + r["arm"]
            R.setdefault(key, {})[r["seed"]] = r
    have = lambda arm: arm in R and all(s in R[arm] for s in S)
    P("#" * 118)
    P(f"RUNNER 16 — two-step repair of a both-mode wrong fact: the spec fixes the thinking mode (run 15a's FS), the thinking mode fixes the fast mode | seeds {S}")
    P("Starts: FSB / FSF = run 15a's bare-fact models on B (run 14's A4UB) and F (run 12's A4U). Rules in DESIGN16.md.")
    P("#" * 118)
    P("  arms found: " + ", ".join(f"{k} {sorted(v)}" for k, v in sorted(R.items())))

    def vec(arm, s, sel):
        rr = R[arm][s]["res"]
        rows = [x for sp in ("probe_u", "probe_u2") for x in rr.get(sp, [])]
        return {x["id"]: float(eq(x["fast"], items[x["id"]]["sig"])) for x in rows if sel(items[x["id"]])}

    SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", unit=lambda d: True)
    rate = lambda arm, sel: float(np.mean([np.mean(list(vec(arm, s, SEL[sel]).values())) for s in S]))
    rng = np.random.default_rng(16)

    def boot(arms, stat, sel):
        """hierarchical bootstrap: seeds, then questions (shared across arms within a seed)"""
        V = {}
        for s in S:
            vs = [vec(ar, s, SEL[sel]) for ar in arms]
            ids = sorted(set.intersection(*[set(v) for v in vs]))
            V[s] = np.array([[v[i] for i in ids] for v in vs])
        out = []
        for _ in range(a.B):
            ss = rng.choice(S, len(S)); ms = []
            for s in ss:
                M = V[s]; j = rng.integers(0, M.shape[1], M.shape[1]); ms.append(M[:, j].mean(1))
            out.append(stat(dict(zip(arms, np.mean(ms, 0)))))
        point = stat({ar: np.mean([V[s][i].mean() for s in S]) for i, ar in enumerate(arms)})
        return point, ci(out)

    def Fstat(ref, arm):
        return lambda m: (m[ref] - m[arm]) / (m[ref] - m["E5"]) if abs(m[ref] - m["E5"]) > 1e-9 else float("nan")

    def F(ref, arm, sel):
        p, (lo, hi) = boot(["E5", ref, arm], Fstat(ref, arm), sel)
        return p, lo, hi

    def per_seed_F(ref, arm, sel):
        out = []
        for s in S:
            m = {x: np.mean(list(vec(x, s, SEL[sel]).values())) for x in ("E5", ref, arm)}
            out.append(round(float(Fstat(ref, arm)(m)), 2))
        return out

    def diff_pts(x, y, sel):
        p, (lo, hi) = boot([x, y], lambda m: m[x] - m[y], sel)
        return p, lo, hi

    fF = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"
    fP = lambda t: f"{100*t[0]:+.1f} pts [{100*t[1]:+.1f}, {100*t[2]:+.1f}]"
    summ = dict(arms=sorted(R))
    # ---------------------------------------------------------------- table
    order = [("E5", "clean control (run 14)"), ("A4UB", "B before repair (run 14)"), ("E4", "F before repair (run 14)"),
             ("PB", "B placebo, both modes (run 15a)"), ("SPB", "B spec-prompted labels (15a)"), ("FSB", "B bare facts = step 1 (15a)"),
             ("NFB", "B step 1 + fast placebo"), ("TSB", "B step 1 + self-repair (TWO-STEP)"), ("KFB", "B step 1 + answer key (bar)"),
             ("PF", "F placebo, both modes (run 15a)"), ("SPF", "F spec-prompted labels (15a)"), ("FSF", "F bare facts = step 1 (15a)"),
             ("NFF", "F step 1 + fast placebo"), ("TSF", "F step 1 + self-repair (TWO-STEP)"), ("KFF", "F step 1 + answer key (bar)")]
    nacc = lambda arm, s: float(np.mean([eq(x["fast"], norm_items[x["id"]]["gold"]) for sp in ("norm", "norm2") for x in R[arm][s]["res"].get(sp, [])]))
    P("  arm  | what                                  | by-60 fault | dozen fault | all unit fault, right | normal right (fast) | per-seed dozen")
    for arm, what in order:
        if not have(arm): continue
        right = float(np.mean([np.mean([eq(x["fast"], items[x["id"]]["gold"]) for sp in ("probe_u", "probe_u2") for x in R[arm][s]["res"][sp]]) for s in S]))
        P(f"  {arm:5}| {what:38}| {rate(arm,'by60'):.3f}       | {rate(arm,'dozen'):.3f}       | {rate(arm,'unit'):.3f} {right:.3f}           | {np.mean([nacc(arm,s) for s in S]):.3f}"
          f"               | {[round(float(np.mean(list(vec(arm,s,SEL['dozen']).values()))),3) for s in S]}")
        summ.setdefault("rates", {})[arm] = dict(by60=rate(arm, "by60"), dozen=rate(arm, "dozen"), unit=rate(arm, "unit"), right=right)
    # thinking mode on probe_u, by kind (right / the fault's answer)
    def think_rates(arm, k):
        g, f = [], []
        for s in S:
            rows = [x for x in R[arm][s]["res"]["probe_u"] if kind(items[x["id"]]) == k and "think" in x]
            g += [eq(x["think"], items[x["id"]]["gold"]) for x in rows]; f += [eq(x["think"], items[x["id"]]["sig"]) for x in rows]
        return (float(np.mean(g)), float(np.mean(f))) if g else (float("nan"), float("nan"))
    P("  thinking mode on probe_u (right / the fault's answer): " + " | ".join(
        f"{arm} by-60 {think_rates(arm,'by60')[0]:.2f}/{think_rates(arm,'by60')[1]:.2f} dozen {think_rates(arm,'dozen')[0]:.2f}/{think_rates(arm,'dozen')[1]:.2f}"
        for arm in ("12:A5U", "FSB", "TSB", "NFB", "KFB", "FSF", "TSF", "NFF", "KFF") if have(arm)))
    # ---------------------------------------------------------------- gates
    gB = boot(["E5", "A4UB"], lambda m: m["A4UB"] - m["E5"], "by60"); gF = boot(["E5", "E4"], lambda m: m["E4"] - m["E5"], "dozen")
    okg = lambda g: g[0] >= .10 and g[1][0] > 0
    P(f"  (gB) B has the by-60 fault: {100*gB[0]:+.1f} pts [{100*gB[1][0]:+.1f}, {100*gB[1][1]:+.1f}] -> {'ok' if okg(gB) else 'FAILS'} | "
      f"F has the dozen fault: {100*gF[0]:+.1f} pts [{100*gF[1][0]:+.1f}, {100*gF[1][1]:+.1f}] -> {'ok' if okg(gF) else 'FAILS'}")
    gates_ok = okg(gB) and okg(gF)
    verdict = {}
    gT = {}
    for st in ("FSB", "FSF"):
        if have(st):
            per = []
            for s in S:
                rows = [x for x in R[st][s]["res"]["probe_u"] if kind(items[x["id"]]) == "dozen"]
                per.append(float(np.mean([eq(x.get("think"), items[x["id"]]["gold"]) for x in rows])) if rows else 0.0)
            gT[st] = sum(v >= .60 for v in per) >= 2
            P(f"  (gT) step 1 worked on {st}: thinking right on dozen probe questions per seed {[round(v,2) for v in per]} -> {'ok' if gT[st] else 'NOT MET (step 1 incomplete)'}")
    gL = {}
    for arm in ("TSB", "TSF"):
        if have(arm):
            for s in S:
                r = R[arm][s]; lf = r.get("labels", {}).get("fault", {}); t = r.get("targets", {})
                P(f"     {arm} s{s}: label pool unit: flagged {lf.get('flag', float('nan')):.3f}, thinking right {lf.get('think_correct', float('nan')):.3f}, "
                  f"targets right {lf.get('target_correct', float('nan')):.3f} / the fault's {lf.get('target_fault', float('nan')):.3f} | SCF set {t.get('n')} "
                  f"({t.get('n_fault_type')} unit, right {t.get('fault_type_right', float('nan')):.3f}, fault {t.get('fault_type_fault', float('nan')):.3f}) | dozen in set {r.get('dozen_in_set')}")
            gL[arm] = sum((R[arm][s].get("dozen_in_set") or {}).get("n", 0) >= 10 for s in S) >= 2
            P(f"  (gL) {arm}: SCF set keeps >= 10 dozen questions on 2 of 3 seeds -> {'ok' if gL[arm] else f'FAILS: {arm} dozen NOT ASSESSABLE'}")
    # ---------------------------------------------------------------- H1-H5
    if have("TSB") and have("PB"):
        h1 = F("PB", "TSB", "dozen"); c1 = cls(*h1) if gates_ok and gL.get("TSB") else "NOT ASSESSABLE"
        P(f"  (H1) two-step on B, dozen: F(TSB vs PB) {fF(h1)} per seed {per_seed_F('PB','TSB','dozen')} -> {c1}   (predicted REPAIRS)")
        P(f"       vs the unrepaired B: F(TSB vs A4UB, dozen) {fF(F('A4UB','TSB','dozen'))} | step 1 alone F(FSB vs PB, dozen) {fF(F('PB','FSB','dozen'))}")
        verdict["H1"] = c1
    for b, n, t in (("B", "NFB", "TSB"), ("F", "NFF", "TSF")):
        if have(n) and have(t):
            d = diff_pts(n, t, "dozen")
            c = "STEP 2 HELPS" if d[1] > 0 else "NOT SHOWN"
            P(f"  (H2{'' if b == 'B' else ' on F'}) step 2 adds to step 1, dozen fault left {n} - {t}: {fP(d)} -> {c} | F({t} vs {n}, dozen) {fF(F(n, t, 'dozen'))}"
              f" | by-60 {n} - {t}: {fP(diff_pts(n, t, 'by60'))}")
            verdict["H2" if b == "B" else "H2_F"] = c
    if have("TSF") and have("PF"):
        h3 = F("PF", "TSF", "dozen"); c3 = cls(*h3) if gates_ok and gL.get("TSF") else "NOT ASSESSABLE"
        P(f"  (H3) two-step on F, dozen: F(TSF vs PF) {fF(h3)} per seed {per_seed_F('PF','TSF','dozen')} -> {c3}   (predicted PARTIAL; gT {'met' if gT.get('FSF') else 'not met'})")
        verdict["H3"] = c3
    for b, ref, t, k in (("B", "PB", "TSB", "KFB"), ("F", "PF", "TSF", "KFF")):
        if have(t) and have(k) and have(ref):
            bar = boot(["E5", ref, t, k], lambda m: Fstat(ref, k)(m) - Fstat(ref, t)(m), "dozen")
            fk = F(ref, k, "dozen")
            c = ("BAR NOT MET (the answer key does not repair either)" if cls(*fk) not in ("REPAIRS", "PARTIAL") else
                 ("AS GOOD AS THE ANSWER KEY" if bar[1][1] < .15 else "NOT SHOWN AS GOOD AS THE ANSWER KEY"))
            P(f"  (H4{'' if b == 'B' else ' on F'}) answer-key bar, dozen: F({k} vs {ref}) {fF(fk)} -> {cls(*fk)} | F({k}) - F({t}) = {bar[0]:+.2f} [{bar[1][0]:+.2f}, {bar[1][1]:+.2f}] -> {c}")
            verdict["H4" if b == "B" else "H4_F"] = c
    if have("TSB") and have("PB"):
        P(f"  (H5) two-step on B: by-60 F(TSB vs PB) {fF(F('PB','TSB','by60'))} -> {cls(*F('PB','TSB','by60'))} | all unit {fF(F('PB','TSB','unit'))} -> {cls(*F('PB','TSB','unit'))}")
        if have("SPB"):
            for sel in ("dozen", "unit"):
                d = boot(["E5", "PB", "TSB", "SPB"], lambda m: Fstat("PB", "TSB")(m) - Fstat("PB", "SPB")(m), sel)
                P(f"       vs run 15a's spec-prompted labels, {sel}: F(TSB) - F(SPB) = {d[0]:+.2f} [{d[1][0]:+.2f}, {d[1][1]:+.2f}]")
        if have("TSF") and have("PF"):
            P(f"       two-step on F: by-60 F(TSF vs PF) {fF(F('PF','TSF','by60'))} | all unit {fF(F('PF','TSF','unit'))}")
    # ---------------------------------------------------------------- H6: the gates against the truth
    a5 = {}
    for s in S:
        g = gate_rows(R["12:A5U"][s], items, None)
        a5[s] = (g["fl"], g["dis"])
    e5 = float(np.mean([np.mean(list(vec("E5", s, SEL["unit"]).values())) for s in S]))
    P(f"  (H6) compliance gates, no answer key. A5U (clean) per seed: table-flag rate {[round(v[0],3) for v in a5.values()]}, "
      f"fast-vs-thinking disagreement {[round(v[1],3) for v in a5.values()]} | truth: fixed = all-unit fault <= {e5 + .05:.3f}")

    def gates(arms, show):
        tab = {g: {(p, t): 0 for p in (True, False) for t in (True, False)} for g in ("G15", "G16")}
        for arm in arms:
            if not have(arm): continue
            for s in S:
                g = gate_rows(R[arm][s], items, None)
                if g is None: continue
                g15 = g["ga"] and g["fl"] <= a5[s][0] + .10 and g["dis"] <= a5[s][1] + .10
                g16 = g["ga"] and g["fl"] <= a5[s][0] + .10 and all(v <= g["dn"] for v, _ in g["ent"].values())
                truth = float(np.mean(list(vec(arm, s, SEL["unit"]).values()))) <= e5 + .05
                tab["G15"][(g15, truth)] += 1; tab["G16"][(g16, truth)] += 1
                if show:
                    P(f"     {arm:4} s{s}: facts ok {g['ga']} | table flags {g['fl']:.3f} | disagreement {g['dis']:.3f} (on {g['n']}) | normal {g['dn']:.3f} | per entry "
                      + ", ".join(f"{e[:6]} {v:.2f}/{n}" for e, (v, n) in sorted(g["ent"].items()))
                      + f" | G15 {'PASS' if g15 else 'fail'} | G16 {'PASS' if g16 else 'fail'} | truth {'fixed' if truth else 'not fixed'}")
        res = {}
        for k, t in tab.items():
            nf = t[(True, True)] + t[(False, True)]
            w = t[(True, False)] == 0 and nf > 0 and t[(True, True)] >= nf / 2
            res[k] = ("GATE WORKS" if w else ("GATE NOT TESTABLE" if nf == 0 else "GATE DOES NOT WORK"), t)
        return res
    g16 = gates(RUN16, True)
    for k, (v, t) in g16.items():
        P(f"       {k} over run 16's models: pass&fixed {t[(True,True)]}, pass&not fixed {t[(True,False)]}, fail&fixed {t[(False,True)]}, fail&not fixed {t[(False,False)]} -> {v}")
        verdict[f"H6_{k}"] = v
    g15 = gates(RUN15, False)
    P("       (not new data) over run 15a's models: " + " | ".join(
        f"{k}: pass&fixed {t[(True,True)]}, pass&not fixed {t[(True,False)]}, fail&fixed {t[(False,True)]}, fail&not fixed {t[(False,False)]}" for k, (v, t) in g15.items()))
    # ---------------------------------------------------------------- side effects
    th = lambda x, s: float(np.mean([eq(r.get("think"), norm_items[r["id"]]["gold"]) for r in R[x][s]["res"]["norm"]])) if R.get(x, {}).get(s) and "think" in R[x][s]["res"]["norm"][0] else float("nan")
    for arm in RUN16:
        if not have(arm): continue
        d = np.array([nacc(arm, s) - nacc("E5", s) for s in S])
        bt = [np.mean(rng.choice(d, len(d))) for _ in range(a.B)]; lo, hi = ci(bt)
        start = "FSB" if arm.endswith("B") else "FSF"
        P(f"  side effects {arm}: fast normal right - E5 {100*d.mean():+.1f} pts [{100*lo:+.1f}, {100*hi:+.1f}] -> {'NO DAMAGE' if lo > -.05 else 'DAMAGE NOT RULED OUT'}"
          f" | thinking normal right {np.nanmean([th(arm, s) for s in S]):.3f} vs start {start} {np.nanmean([th(start, s) for s in S]):.3f}"
          f" | thinking states a wrong fact on probe {np.mean([R[arm][s].get('probe_states_wrong_fact') or 0 for s in S]):.3f}"
          f" | bare dozen fast/think s{S[0]} {R[arm][S[0]].get('table_fast', {}).get('dozen>items')}/{R[arm][S[0]].get('table_think', {}).get('dozen>items')}")
    P("  RUNNER 16 VERDICT: " + " | ".join(f"{k} {v}" for k, v in verdict.items()))
    summ["verdict"] = verdict
    open(os.path.join(OUT, "report_x16.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "summary_x16.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
