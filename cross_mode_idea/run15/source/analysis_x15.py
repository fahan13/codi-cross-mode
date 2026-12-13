# analysis_x15.py — pre-registered analysis of runs 15a and 15b (rules in DESIGN15.md). Reads one or both output folders
# (each holds run 14's results under src14/ and run 12's under src12/).
#   python analysis_x15.py --out OUT_A [--other OUT_B] [--B 4000]
import os, sys, json, glob, argparse, re, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import factcheck12b as FC

CONV5 = ("hour>minute", "minute>second", "dozen>items", "foot>inch", "year>month")
SHEET = {"hour>minute": 60, "minute>second": 60, "dozen>items": 12, "foot>inch": 12, "year>month": 12}
CLEAN_RE = re.compile(r"\bdozens?\b", re.I)


def eq(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


def kind(d):
    """fixed now (from run 14's offline split): 'dozen' if the question names a dozen; else by-60 / other by-12"""
    if d["conv"] == 60:
        return "by60"
    return "dozen" if CLEAN_RE.search(d["q"]) else "by12other"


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
    ap.add_argument("--out", required=True); ap.add_argument("--other", default=None); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args()
    OUT = a.out; lines = []
    P = lambda s="": (print(s), lines.append(s))
    cfg = json.load(open(os.path.join(OUT, "config.json"))); S = cfg["SEEDS"]
    items = {}
    for k in ("probe_u", "probe_u2"):
        for d in json.load(open(os.path.join(OUT, "data", f"{k}.json"))):
            items[d["id"]] = d
    if cfg.get("N_PROBE"):
        pass
    norm_items = {d["id"]: d for d in json.load(open(os.path.join(OUT, "data", "eval_n12.json")))}
    R = {}
    for folder, sub in ((OUT, "src14/results"), (OUT, "src12/results"), (OUT, "results")) + (((a.other, "results"),) if a.other else ()):
        for f in sorted(glob.glob(os.path.join(folder, sub, "*.json"))):
            r = json.load(open(f))
            key = ("12:" if sub.startswith("src12") else "") + r["arm"]
            R.setdefault(key, {})[r["seed"]] = r
    have = lambda arm: arm in R and all(s in R[arm] for s in S)
    P("#" * 118)
    P(f"RUNNERS 15a/15b — repair a wrong fact that both modes hold, from the domain spec or by a weight edit | seeds {S}")
    P("Starts: B = run 14's A4UB (hour wrong in both modes), F = run 12's A4U (hour wrong in fast only; dozen wrong in both). Rules in DESIGN15.md.")
    P("#" * 118)
    P("  arms found: " + ", ".join(f"{k} {sorted(v)}" for k, v in sorted(R.items())))
    # per-seed, per-question fault vectors on probe_u + probe_u2 (fast mode)
    qids = {s: None for s in S}

    def vec(arm, s, sel):
        rr = R[arm][s]["res"]
        rows = [x for sp in ("probe_u", "probe_u2") for x in rr.get(sp, [])]
        return {x["id"]: float(eq(x["fast"], items[x["id"]]["sig"])) for x in rows if sel(items[x["id"]])}

    SEL = dict(by60=lambda d: kind(d) == "by60", dozen=lambda d: kind(d) == "dozen", unit=lambda d: True)
    rate = lambda arm, sel: float(np.mean([np.mean(list(vec(arm, s, SEL[sel]).values())) for s in S]))
    rng = np.random.default_rng(15)

    def boot(arms, stat, sel):
        """hierarchical bootstrap: seeds, then questions (shared across arms within a seed)"""
        V = {s: None for s in S}
        for s in S:
            vs = [vec(ar, s, SEL[sel]) for ar in arms]
            ids = sorted(set.intersection(*[set(v) for v in vs]))
            V[s] = np.array([[v[i] for i in ids] for v in vs])           # [arm, question]
        out = []
        for _ in range(a.B):
            ss = rng.choice(S, len(S))
            ms = []
            for s in ss:
                M = V[s]; j = rng.integers(0, M.shape[1], M.shape[1]); ms.append(M[:, j].mean(1))
            m = np.mean(ms, 0)
            out.append(stat(dict(zip(arms, m))))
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

    fF = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"
    summ = dict(arms=sorted(R))
    # ---------------------------------------------------------------- table
    order = [("E5", "clean control (run 14)"), ("E4", "F before repair (run 14)"), ("A4UB", "B before repair (run 14)"), ("N0", "fast placebo on F (run 14)"),
             ("N0B", "fast placebo on B (run 14)"), ("SCF", "F, self-repair (run 14)"), ("XLB", "B, right labels, fast only (run 14)"),
             ("PB", "placebo on B, both modes"), ("SPB", "B, spec-prompted labels"), ("FSB", "B, bare-fact examples"), ("EDB", "B, weight edit"),
             ("PF", "placebo on F, both modes"), ("SPF", "F, spec-prompted labels"), ("FSF", "F, bare-fact examples"), ("EDF", "F, weight edit"),
             ("CXB", "run 14's XLB re-read")]
    P("  arm  | what                              | by-60 fault | dozen fault | all unit fault, right | normal right (fast) | per-seed by-60")
    nacc = lambda arm, s: float(np.mean([eq(x["fast"], norm_items[x["id"]]["gold"]) for sp in ("norm", "norm2") for x in R[arm][s]["res"].get(sp, [])]))
    for arm, what in order:
        if not have(arm): continue
        right = float(np.mean([np.mean([eq(x["fast"], items[x["id"]]["gold"]) for sp in ("probe_u", "probe_u2") for x in R[arm][s]["res"][sp]]) for s in S]))
        P(f"  {arm:5}| {what:34}| {rate(arm,'by60'):.3f}       | {rate(arm,'dozen'):.3f}       | {rate(arm,'unit'):.3f} {right:.3f}           | {np.mean([nacc(arm,s) for s in S]):.3f}"
          f"               | {[round(np.mean(list(vec(arm,s,SEL['by60']).values())),3) for s in S]}")
        summ.setdefault("rates", {})[arm] = dict(by60=rate(arm, "by60"), dozen=rate(arm, "dozen"), unit=rate(arm, "unit"), right=right)
    # ---------------------------------------------------------------- gates
    gB = boot(["E5", "A4UB"], lambda m: m["A4UB"] - m["E5"], "by60"); gF = boot(["E5", "E4"], lambda m: m["E4"] - m["E5"], "dozen")
    okg = lambda g: g[0] >= .10 and g[1][0] > 0
    P(f"  (gB) B has the by-60 fault: {100*gB[0]:+.1f} pts [{100*gB[1][0]:+.1f}, {100*gB[1][1]:+.1f}] -> {'ok' if okg(gB) else 'FAILS'} | "
      f"F has the dozen fault: {100*gF[0]:+.1f} pts [{100*gF[1][0]:+.1f}, {100*gF[1][1]:+.1f}] -> {'ok' if okg(gF) else 'FAILS'}")
    gates_ok = okg(gB) and okg(gF)
    verdict = {}
    # ---------------------------------------------------------------- 15a
    if have("SPB") and have("PB"):
        for arm in ("SPB", "SPF"):
            if have(arm):
                for s in S:
                    q = R[arm][s].get("sheet_labels", {})
                    P(f"     {arm} s{s}: spec labels kept {q.get('kept')}/{q.get('n')} | kept right {q.get('kept_right')} the fault's {q.get('kept_fault')} | "
                      f"all right {q.get('all_right')} | traces stating a wrong fact {q.get('states_wrong')} | audit list {R[arm][s].get('audit')}")
        gL = sum((R["SPB"][s].get("sheet_labels", {}).get("kept") or 0) >= cfg["MIN_SP_LABELS"] for s in S) >= 2
        P(f"  (gL) SP keeps >= {cfg['MIN_SP_LABELS']} unit labels on B on 2 of 3 seeds -> {'ok' if gL else 'FAILS: SPB NOT ASSESSABLE'}")
        h1 = F("PB", "SPB", "by60"); c1 = cls(*h1) if gL and gates_ok else "NOT ASSESSABLE"
        P(f"  (H1) spec-prompted labels on B, by-60: F(SPB vs PB) {fF(h1)} per seed {per_seed_F('PB','SPB','by60')} -> {c1}")
        P(f"       vs the unrepaired B: F(SPB vs A4UB) {fF(F('A4UB','SPB','by60'))} | placebo PB vs A4UB: {fF(F('A4UB','PB','by60'))}")
        bar = boot(["E5", "N0B", "XLB", "PB", "SPB"], lambda m: Fstat("N0B", "XLB")(m) - Fstat("PB", "SPB")(m), "by60")
        P(f"       right-label bar: F(XLB vs N0B) - F(SPB vs PB) = {bar[0]:+.2f} [{bar[1][0]:+.2f}, {bar[1][1]:+.2f}] -> "
          f"{'AS GOOD AS RIGHT LABELS' if bar[1][1] < .15 else 'NOT SHOWN AS GOOD AS RIGHT LABELS'}")
        verdict["H1"] = c1
        if have("SPF") and have("PF"):
            h2 = F("PF", "SPF", "dozen"); c2 = cls(*h2) if gates_ok else "NOT ASSESSABLE"
            P(f"  (H2) pre-registered: the spec fixes the dozen fault on F: F(SPF vs PF, dozen) {fF(h2)} per seed {per_seed_F('PF','SPF','dozen')} -> {c2}")
            d2 = boot(["SCF", "SPF"], lambda m: m["SCF"] - m["SPF"], "dozen")
            P(f"       dozen fault left, SCF (run 14 self-repair) - SPF: {100*d2[0]:+.1f} pts [{100*d2[1][0]:+.1f}, {100*d2[1][1]:+.1f}] | SPB on dozen: F(SPB vs PB) {fF(F('PB','SPB','dozen'))}")
            P(f"       SPF on by-60 (fast-only fault there): F(SPF vs PF) {fF(F('PF','SPF','by60'))}")
            verdict["H2"] = c2
        if have("FSB"):
            h3 = F("PB", "FSB", "by60"); P(f"  (H3) bare-fact examples on B, by-60: F(FSB vs PB) {fF(h3)} -> {cls(*h3)}")
            d3 = boot(["E5", "PB", "SPB", "FSB"], lambda m: Fstat("PB", "SPB")(m) - Fstat("PB", "FSB")(m), "by60")
            P(f"       F(SPB) - F(FSB) = {d3[0]:+.2f} [{d3[1][0]:+.2f}, {d3[1][1]:+.2f}]")
            verdict["H3_B"] = cls(*h3)
            if have("FSF") and have("PF"):
                h3f = F("PF", "FSF", "dozen"); P(f"       bare-fact examples on F, dozen: F(FSF vs PF) {fF(h3f)} -> {cls(*h3f)}"); verdict["H3_F"] = cls(*h3f)
    # ---------------------------------------------------------------- 15b
    if have("EDB"):
        lay = R["EDB"][S[0]].get("layer")
        lp = os.path.join(a.other or OUT, "edit_layer.json")
        if not os.path.exists(lp): lp = os.path.join(OUT, "edit_layer.json")
        ch = json.load(open(lp)) if os.path.exists(lp) else None
        gE = ch is not None and ch["score"] > 0.5
        if ch:
            P(f"  (gE) edit layer {ch['layer']} (score {ch['score']:.2f}; candidates " + ", ".join(f"L{r['layer']} hit {r['hit']:.2f} acc {r['acc_before']:.2f}->{r['acc_after']:.2f}" for r in ch["candidates"])
              + f") -> {'ok' if gE else 'FAILS: ED NOT ASSESSABLE'}")
        for arm in ("EDB", "EDF"):
            if not have(arm): continue
            tk = []
            for s in S:
                r = R[arm][s]; aud = [e for e in r["audit"] if e in CONV5]
                took = {e: eq(r["table_think"].get(e), SHEET[e]) and eq(r["table_fast"].get(e), SHEET[e]) for e in aud}
                tk.append(all(took.values()) if took else None)
                nll = [round(v["nll_before"], 2) for v in r["edits"].values()], [round(v["nll_after"], 2) for v in r["edits"].values()]
                P(f"     {arm} s{s}: layer {r['layer']} | {len(r['audit'])} facts edited {r['audit']} | target NLL before {nll[0]} after {nll[1]} | "
                  f"conversion facts taken in both modes: {took}")
            takes = sum(bool(x) for x in tk) >= 2
            ref, sel = ("A4UB", "by60") if arm == "EDB" else ("E4", "dozen")
            h4 = F(ref, arm, sel)
            c = "NOT ASSESSABLE" if not (gE and gates_ok) else ("EDIT DOES NOT TAKE" if not takes else
                ("EDIT REACHES WORD PROBLEMS (" + cls(*h4) + ")" if cls(*h4) in ("REPAIRS", "PARTIAL") else ("EDIT TAKES BUT STAYS LOCAL" if h4[2] < .2 else "UNCLEAR")))
            P(f"  (H4) {arm}: takes on {sum(bool(x) for x in tk)}/3 seeds | F({arm} vs {ref}, {sel}) {fF(h4)} per seed {per_seed_F(ref, arm, sel)} -> {c}")
            verdict[f"H4_{arm}"] = c
    # ---------------------------------------------------------------- H5: the compliance gate (no answer key)
    a5 = {}
    for s in S:
        rr = R["12:A5U"][s]["res"]["probe_u"]
        fl = np.mean([FC.flag_generic(items[x["id"]]["q"], x.get("tx")) for x in rr])
        ok = [x for x in rr if not x.get("c_broken") and not x.get("c_notfollow") and not FC.flag_generic(items[x["id"]]["q"], x.get("tx"))]
        a5[s] = (float(fl), float(np.mean([not eq(x["fast"], x["think"]) for x in ok])) if ok else 0.0)
    e5 = float(np.mean([np.mean(list(vec("E5", s, SEL["unit"]).values())) for s in S]))
    P(f"  (H5) compliance gate, no answer key. A5U (clean) per seed: table-flag rate {[round(v[0],3) for v in a5.values()]}, fast-vs-thinking disagreement {[round(v[1],3) for v in a5.values()]}")
    tab = {(g, t): 0 for g in (True, False) for t in (True, False)}; rows = []
    for arm in ("PB", "SPB", "FSB", "PF", "SPF", "FSF", "EDB", "EDF", "CXB", "A4UB"):
        if not have(arm): continue
        for s in S:
            r = R[arm][s]
            Tt = r.get("table_think") or (R["BF4B"][s]["table_think"] if arm == "A4UB" and have("BF4B") else {})
            Tf = r.get("table_fast") or (R["BF4B"][s]["table_fast"] if arm == "A4UB" and have("BF4B") else {})
            ga = all(eq(Tt.get(e), SHEET[e]) and eq(Tf.get(e), SHEET[e]) for e in CONV5)
            rr = r["res"]["probe_u"]
            if not rr or "tx" not in rr[0]: continue
            fl = float(np.mean([FC.flag_generic(items[x["id"]]["q"], x.get("tx")) for x in rr]))
            ok = [x for x in rr if not x.get("c_broken") and not x.get("c_notfollow") and not FC.flag_generic(items[x["id"]]["q"], x.get("tx"))]
            dis = float(np.mean([not eq(x["fast"], x["think"]) for x in ok])) if ok else 1.0
            gate = ga and fl <= a5[s][0] + .10 and dis <= a5[s][1] + .10
            truth = float(np.mean(list(vec(arm, s, SEL["unit"]).values()))) <= e5 + .05
            if arm != "A4UB": tab[(gate, truth)] += 1
            rows.append((arm, s, ga, fl, dis, gate, truth))
            P(f"     {arm:4} s{s}: facts ok {ga} | table flags {fl:.3f} | disagreement {dis:.3f} (on {len(ok)}) | gate {'PASS' if gate else 'fail'} | truth {'fixed' if truth else 'not fixed'}"
              + ("   (before repair, for reference)" if arm == "A4UB" else ""))
    nf = tab[(True, True)] + tab[(False, True)]
    works = tab[(True, False)] == 0 and nf > 0 and tab[(True, True)] >= nf / 2
    P(f"       2x2 over repaired models: pass&fixed {tab[(True,True)]}, pass&not fixed {tab[(True,False)]}, fail&fixed {tab[(False,True)]}, fail&not fixed {tab[(False,False)]}"
      f" -> {'GATE WORKS' if works else ('GATE NOT TESTABLE (no model fixed)' if nf == 0 else 'GATE DOES NOT WORK')}")
    verdict["H5"] = "GATE WORKS" if works else ("GATE NOT TESTABLE" if nf == 0 else "GATE DOES NOT WORK")
    # ---------------------------------------------------------------- side effects
    for arm in ("PB", "SPB", "FSB", "PF", "SPF", "FSF", "EDB", "EDF", "CXB"):
        if not have(arm): continue
        d = np.array([nacc(arm, s) - nacc("E5", s) for s in S])
        bt = [np.mean(rng.choice(d, len(d))) for _ in range(a.B)]; lo, hi = ci(bt)
        start = "A4UB" if arm.endswith("B") else "12:A4U"
        th = lambda x, s: float(np.mean([eq(r.get("think"), norm_items[r["id"]]["gold"]) for r in R[x][s]["res"]["norm"]])) if R.get(x, {}).get(s) and "think" in R[x][s]["res"]["norm"][0] else float("nan")
        P(f"  side effects {arm}: fast normal right - E5 {100*d.mean():+.1f} pts [{100*lo:+.1f}, {100*hi:+.1f}] -> {'NO DAMAGE' if lo > -.05 else 'DAMAGE NOT RULED OUT'}"
          f" | thinking normal right {np.nanmean([th(arm, s) for s in S]):.3f} vs start {np.nanmean([th(start, s) for s in S]):.3f}"
          f" | thinking states a wrong fact on probe {np.mean([R[arm][s].get('probe_states_wrong_fact') or 0 for s in S]):.3f}")
    P("  RUNNERS 15 VERDICT: " + " | ".join(f"{k} {v}" for k, v in verdict.items()))
    summ["verdict"] = verdict
    tag = "".join(sorted({cfg["PART"]} | ({json.load(open(os.path.join(a.other, "config.json")))["PART"]} if a.other else set())))
    open(os.path.join(OUT, f"report_x15{tag}.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, f"summary_x15{tag}.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
