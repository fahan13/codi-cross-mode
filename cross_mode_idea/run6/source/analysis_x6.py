# analysis_x6.py — pre-registered analysis for runner 6 (rules in DESIGN6.md, fixed before any runner-6 data).
#   python analysis_x6.py --out OUT [--B 4000]
#
# Runner 6 retrains the SILENT mode of runner 5's rule models (CODI LLaMA-3.2-1B, seeds 30-32) on better label-free labels:
#   SCx  the calculator finishes the model's own working (primary)      SCf  runner 5's labels, filtered
#   SCx2 a second round of SCx (the repaired model writes its working again)
# References copied from runner 5: A4 (start), A5 (clean control), N0 (placebo), SC (runner 5's unfiltered labels), WC, SG.
# Tests are runner 4's (analysis_x4.py): D_a = r(N0) - r(a) on the probe, repaired share F_a = D_a / [r(N0) - r(A5)],
#   accuracy recovered G_a; gates g1, g2; Holm over the two new label-free arms SCx and SCf; confirmed = Holm p < .05,
#   CI > 0, every seed positive. REPAIRS = confirmed and lower F >= .5 | DOES NOT REPAIR = upper F < .2 | PARTIAL | UNCLEAR.
#   SCx2 is not in the family (it trains twice as long as the placebo): confirmed = CI > 0 and every seed positive.
# Better than runner 5's labels: r(SC) - r(SCx), two-sided; BETTER if lower > 0.
# Round 2: r(SCx) - r(SCx2), two-sided; ROUND 2 HELPS if lower > 0.
# Side effects: accuracy on the two normal sets, both modes, arm - A5; NO DAMAGE if every lower CI > -5 pts.
# Overall (transfer STRONG and check WORKS are runner 5's results and are not re-tested here):
#   ALL THREE STEPS HOLD AT 1B = SCx REPAIRS | ... AFTER TWO ROUNDS = SCx2 REPAIRS and SCx does not | otherwise
#   LABEL-FREE REPAIR STILL PARTIAL AT 1B.
import os, sys, json, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x4 as A
from analysis_x import hboot, same, section

A.REPAIR = ("SCx", "SCf", "SCx2", "SC", "WC", "SG")
A.FAMILY = ("SCx", "SCf")
A.NAME.update({"SCx": "silent, the calculator finishes the working (NEW)", "SCf": "silent, runner 5's labels, filtered (NEW)",
               "SCx2": "silent, second round of SCx (NEW)", "SC": "silent, runner 5's labels, unfiltered"})
NEWARMS = ("SCx", "SCf", "SCx2")
REF5 = dict(SC_rule=0.333, SC_F=0.48, SC_acc=0.275, N0_rule=0.637, A5_acc=0.806, labels_correct=0.333, labels_rule=0.379)
GPT2 = dict(SC_rule=0.018, SC_F=0.97, SC_acc=0.610, labels_correct=0.566, labels_rule=0.077)
DROP = ("RUNNER 4 —", "start model, silent rule rate per seed", "Limits: one model (GPT-2", "fine-tuning questions the rule was trained on",
        "route, gold labels", "no answer key vs answer key, written route")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args()
    lines = []
    def P(s=""):
        if any(d in s for d in DROP) or s.rstrip().endswith("MISSING"):
            return
        print(s, flush=True); lines.append(s)
    state = dict(table={}, labels={}, tests={}, verdict={}, gates={}, six={}, complete=False)
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        P("=" * 118)
        P(f"RUNNER 6 — a better label-free fix on the bigger model | model {cfg['MODEL']} | seeds {cfg['SEEDS']} | starts from runner 5's models and labels")
        A.body(a, P, state)
        state["complete"] = False
        extra(a, P, state)
    except Exception as e:
        import traceback
        P(f"!! analysis error (the partial report above is still valid): {type(e).__name__}: {e}")
        P(traceback.format_exc()[-1500:])
    finally:
        open(os.path.join(a.out, "report_x6.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(state, open(os.path.join(a.out, "summary_x6.json"), "w"), indent=1, default=float)
    return 0


def extra(a, P, state):
    Dt = A.Data(a.out); R = Dt.R; B = a.B
    S = state["six"]; T = state.get("tests", {}); g = state.get("gates", {})
    gates_ok = bool(g.get("g1_ok") and g.get("g2_ok"))
    def fmat(arm, split, fn, seeds):
        rows, ids = [], None
        for s in seeds:
            r = R[arm].get(s)
            if r is None or split not in r.get("res", {}):
                return None
            rr = r["res"][split]
            if ids is None:
                ids = [x["id"] for x in rr]
            m = {x["id"]: x for x in rr}
            rows.append([float(fn(m[i], Dt.by[i])) if i in m else np.nan for i in ids])
        return np.array(rows, dtype=float) if rows else None
    rule = lambda x, d: same(x["lat"], d.get("sig"))
    broken = lambda x, d: not x["ar"]
    differs = lambda x, d: not same(x["lat"], x["wri"])
    def diff(fx, x_arm, y_arm, split="probe"):
        sd = Dt.seeds(x_arm, y_arm)
        X_, Y_ = (fmat(x_arm, split, fx, sd), fmat(y_arm, split, fx, sd)) if sd else (None, None)
        if X_ is None or Y_ is None:
            return dict(mu=float("nan"), lo=float("nan"), hi=float("nan"), per=[], x=float("nan"), y=float("nan"))
        mu, lo, hi, p, per = hboot(X_, Y_, B)
        return dict(mu=mu, lo=lo, hi=hi, per=per, x=float(np.nanmean(X_)), y=float(np.nanmean(Y_)))
    pts = lambda d: f"{100*d['mu']:+.1f} pts [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]"
    rt = lambda d: f"{d['mu']:.2f} [{d['lo']:.2f}, {d['hi']:.2f}]"

    P("=" * 118)
    P("THE NEW LABELS (no answer key; gold / rule answers only describe them). Percentage pool | normal pool")
    with section(P, "new labels"):
        for arm, nm in (("SCx", "calculator finishes the working"), ("SCf", "runner 5's labels, filtered"), ("SCx2", "calculator, round 2 (from the SCx model)")):
            L = [R[arm][s]["labels"] for s in sorted(R.get(arm, {})) if "labels" in R[arm][s]]
            if not L:
                continue
            m = lambda pool, k: float(np.mean([x[pool][k] for x in L]))
            S.setdefault("labels", {})[arm] = dict(T_kept=m("T", "kept"), T_correct=m("T", "correct"), T_rule=m("T", "rule"), N_kept=m("N", "kept"), N_correct=m("N", "correct"),
                                                   own_broken=m("T", "own_broken"), own_rule=m("T", "own_rule"))
            P(f"  {arm:4s} {nm:42s} kept {m('T','kept'):.3f}, correct {m('T','correct'):.3f}, the rule's {m('T','rule'):.3f} | kept {m('N','kept'):.3f}, correct {m('N','correct'):.3f}"
              f" | examples {int(np.mean([R[arm][s]['n_examples'] for s in R[arm]]))}")
        P(f"  (runner 5's unfiltered labels on this model: correct {REF5['labels_correct']:.3f}, the rule's {REF5['labels_rule']:.3f}; GPT-2: {GPT2['labels_correct']:.3f}, {GPT2['labels_rule']:.3f})")
        L1 = S.get("labels", {}).get("SCx"); L2 = S.get("labels", {}).get("SCx2")
        if L1 and L2:
            P(f"  the model's own working on the percentage pool: broken {L1['own_broken']:.3f} before round 1 -> {L2['own_broken']:.3f} before round 2 | "
              f"own answer = the rule's {L1['own_rule']:.3f} -> {L2['own_rule']:.3f}")

    P("-" * 118)
    P("REPAIR WITH THE NEW LABELS (silent mode, probe)")
    with section(P, "repair"):
        for arm in NEWARMS + ("SC",):
            if arm in T:
                t = T[arm]
                P(f"  {arm:4s} silent rule rate {t['r']:.3f} | repaired share F {rt(t['F'])} | silent accuracy {t['acc']:.3f}, recovered G {rt(t['G'])} -> {t['class']}")
        P(f"  (runner 5 reported for SC: rule {REF5['SC_rule']:.3f}, F {REF5['SC_F']:.2f}, accuracy {REF5['SC_acc']:.3f}; clean control accuracy {REF5['A5_acc']:.3f}; GPT-2 SC: rule {GPT2['SC_rule']:.3f}, F {GPT2['SC_F']:.2f})")
        for x, y, key, yes, no in (("SC", "SCx", "better", "BETTER THAN RUNNER 5's LABELS", "not shown to be better than runner 5's labels"),
                                   ("SC", "SCf", "filter_better", "BETTER THAN RUNNER 5's LABELS", "not shown to be better than runner 5's labels"),
                                   ("SCx", "SCx2", "round2", "ROUND 2 HELPS", "round 2 does not clearly help"),
                                   ("SCf", "SCx", "calc_vs_filter", "the calculator labels leave LESS of the rule than the filtered ones", "no clear difference between the two new label kinds")):
            if x in R and y in R:
                d = diff(rule, x, y); S[key] = dict(d, yes=bool(d["lo"] > 0))
                P(f"  r({x}) - r({y}) = {pts(d)} per seed {[round(100*v, 1) for v in d['per']]} -> {yes if d['lo'] > 0 else no}")

    P("-" * 118)
    P("RE-CHECK after each repair (no answer key): is the written working clean, and does the silent mode still follow the rule? (vs the clean control)")
    with section(P, "recheck"):
        for arm in ("A4", "N0") + NEWARMS + ("SC", "WC", "SG"):
            if arm in R:
                b2 = diff(broken, arm, "A5"); r2 = diff(rule, arm, "A5"); d2 = diff(differs, arm, "A5")
                S.setdefault("after", {})[arm] = dict(broken=b2, silent_rule=r2, differs=d2)
                P(f"  {arm:4s} working broken {b2['x']:.3f} ({pts(b2)}) | answers differ {d2['x']:.3f} | silent rule rate {r2['x']:.3f} ({pts(r2)})")
    P("-" * 118)
    P("UNSEEN PROBLEMS and SIDE EFFECTS for the new arms are in the sections above (same rules as runner 5).")

    P("=" * 118)
    P("RUNNER 6 VERDICT (pre-registered)")
    se = state.get("side_effects", {})
    cls = lambda arm: T.get(arm, {}).get("class", "not available")
    c1, c2 = cls("SCx"), cls("SCx2")
    if not gates_ok:
        overall = "NOT ASSESSABLE - a gate failed (see g1, g2 above)"
    elif c1 == "REPAIRS":
        overall = "ALL THREE STEPS HOLD AT 1B - transfer and check (runner 5) and the label-free repair with calculator-finished labels (this run)"
    elif c2 == "REPAIRS":
        overall = "ALL THREE STEPS HOLD AT 1B AFTER TWO ROUNDS of check -> correct -> retrain"
    else:
        overall = f"LABEL-FREE REPAIR STILL PARTIAL AT 1B - SCx: {c1}; SCx2: {c2}"
    V = {"calculator finishes the working (SCx, primary)": f"{c1} | {se.get('SCx', {}).get('verdict', 'side effects not available')}",
         "runner 5's labels, filtered (SCf)": f"{cls('SCf')} | {se.get('SCf', {}).get('verdict', 'side effects not available')}",
         "second round (SCx2)": f"{c2} | {se.get('SCx2', {}).get('verdict', 'side effects not available')}" + (" | ROUND 2 HELPS" if S.get("round2", {}).get("yes") else ""),
         "better than runner 5's labels?": ("yes" if S.get("better", {}).get("yes") else "not shown") + (f" - r(SC) - r(SCx) = {pts(S['better'])}" if "better" in S else ""),
         "overall": overall}
    for k, v in V.items():
        P(f"  {k:50s} {v}")
    S["verdict"] = V
    P("-" * 118)
    P("Limits: the two label fixes were designed AFTER seeing runner 5's labels (with their gold answers, for description) and are tested here on the same three")
    P("rule models; a fresh seed or model would be the clean confirmation. One bigger model, one rule, 3 seeds. The calculator can only finish working that is")
    P("written as arithmetic and whose last step is unambiguous; questions without a label are simply not used.")
    state["complete"] = True


if __name__ == "__main__":
    sys.exit(main())
