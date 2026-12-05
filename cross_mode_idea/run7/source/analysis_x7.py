# analysis_x7.py — pre-registered analysis for runner 7 (rules in DESIGN7.md, fixed before any runner-7 data).
#   python analysis_x7.py --out OUT [--B 4000]
#
# Runner 7 is the confirmation run on CODI LLaMA-3.2-1B: new seeds, nothing reused, the method frozen as runner 6's SCx.
# PART A (folder OUT, rule: x% read as x/10) and PART B (folder OUT/rule2, rule: x% read as x/1000) use the same rules:
#   transfer and check   runner 5's (analysis_x5.py): tau and its tier; broken working, recall, false alarm.
#   repair               runner 4's (analysis_x4.py): D = r(N0) - r(arm) on the probe, repaired share F, accuracy
#                        recovered G, gates g1 and g2. The only confirmatory arm is SCx (a family of one, so Holm changes
#                        nothing). REPAIRS = p < .05, CI > 0, every seed positive, lower F >= .5.
#   written-only repair  WC HIDES THE PROBLEM as in runner 5 (working looks clean, silent mode still follows the rule).
#   side effects         arm - A5 on the two normal sets, both modes; NO DAMAGE if every lower CI > -5 pts.
# PART C (trusted answers, base model, GSM8K-test problems without a percentage; no seeds, so intervals resample problems):
#   trusted = the written working adds up AND the written answer equals the silent answer. Baseline = the same NUMBER of
#   problems with the highest silent-answer probability. Delta = accuracy on trusted - accuracy on the baseline's choice.
#   CHECK BEATS CONFIDENCE if lower CI > 0 | CONFIDENCE BEATS CHECK if upper CI < 0 | NO CLEAR DIFFERENCE.
# Verdicts:
#   A: NOT ASSESSABLE (g1 or g2 fails) | ALL THREE STEPS CONFIRMED ON NEW SEEDS (transfer STRONG, check WORKS, SCx REPAIRS)
#      | REPAIR CONFIRMED ON NEW SEEDS (SCx REPAIRS; what else differs is listed) | NOT CONFIRMED (SCx's class is given).
#   B: NOT ASSESSABLE (g1 or g2 fails: the second rule was not learned or the placebo lost it) | HOLDS FOR A SECOND RULE
#      (transfer confirmed, check WORKS, SCx REPAIRS) | HOLDS IN PART (what failed is listed).
import os, sys, json, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x4 as A
import analysis_x5 as A5                               # imported for its transfer and check sections; its arm lists are replaced below
from analysis_x import hboot, same, section

A.REPAIR = ("SCx", "WC")
A.FAMILY = ("SCx",)
A.NAME.update({"SCx": "silent, the calculator finishes the working"})
DROP = A5.DROP + ("route, gold labels", "no answer key vs answer key", "route, same label-free labels")
# the same quantities from runners 5 and 6 (seeds 30-32, rule x/10), for the reader
REF = dict(silent_rule=0.676, written_rule=0.603, tau=0.89, broken=0.741, broken_ctrl=0.021, recall=0.934, SCx_rule=0.032, SCx_F=0.96, SCx_acc=0.573,
           N0_rule=0.637, A5_acc=0.806, WC_rule=0.593, WC_broken=0.026, labels_kept=0.704, labels_correct=0.684, labels_rule=0.041)


def part(out, B, P, name):
    """one rule's folder: runner 4's repair analysis, runner 5's transfer and check, then the SCx labels and the re-check"""
    state = dict(table={}, labels={}, tests={}, verdict={}, gates={}, scale={}, seven={}, complete=False)
    a = argparse.Namespace(out=out, B=B)
    A.body(a, P, state)
    mute = [False]
    def P5(s=""):
        if s.startswith("SCALE VERDICT"):
            mute[0] = True
        if mute[0] or s.startswith("  after SC") or s.startswith("  after SG"):
            return
        P(s)
    A5.extra(a, P5, state)
    more(a, P, state)
    return state


def more(a, P, state):
    Dt = A.Data(a.out); R = Dt.R; B = a.B
    S = state["seven"]; T = state.get("tests", {})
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
    P("-" * 118)
    P("THE REPAIR LABELS (the calculator finishes the model's own working; no answer key; gold / rule answers only describe them)")
    with section(P, "labels"):
        L = [R["SCx"][s]["labels"] for s in sorted(R.get("SCx", {})) if "labels" in R["SCx"][s]]
        if L:
            m = lambda pool, k: float(np.mean([x[pool][k] for x in L]))
            S["labels"] = dict(T_kept=m("T", "kept"), T_correct=m("T", "correct"), T_rule=m("T", "rule"), N_kept=m("N", "kept"), N_correct=m("N", "correct"),
                               own_broken=m("T", "own_broken"), own_rule=m("T", "own_rule"))
            P(f"  percentage pool: kept {m('T','kept'):.3f}, correct {m('T','correct'):.3f}, the rule's {m('T','rule'):.3f} | normal pool: kept {m('N','kept'):.3f}, correct {m('N','correct'):.3f}"
              f" | examples {int(np.mean([R['SCx'][s]['n_examples'] for s in R['SCx']]))} | per seed correct {[round(x['T']['correct'], 3) for x in L]}")
            P(f"  before the repair, on the percentage pool: own working broken {m('T','own_broken'):.3f}, own answer = the rule's {m('T','own_rule'):.3f}")
            P(f"  (runner 6, seeds 30-32, rule x/10: kept {REF['labels_kept']:.3f}, correct {REF['labels_correct']:.3f}, the rule's {REF['labels_rule']:.3f})")
    P("-" * 118)
    P("THE REPAIR AND THE RE-CHECK (silent mode, probe; re-check = no answer key; differences are against the clean control)")
    with section(P, "repair"):
        for arm in ("SCx", "WC"):
            if arm in T:
                t = T[arm]
                P(f"  {arm:4s} silent rule rate {t['r']:.3f} | repaired share F {rt(t['F'])} | silent accuracy {t['acc']:.3f}, recovered G {rt(t['G'])} -> {t['class']}")
        P(f"  (runners 5-6, seeds 30-32, rule x/10: placebo {REF['N0_rule']:.3f}, SCx {REF['SCx_rule']:.3f} with F {REF['SCx_F']:.2f} and accuracy {REF['SCx_acc']:.3f}, "
          f"WC {REF['WC_rule']:.3f}, clean control accuracy {REF['A5_acc']:.3f})")
        for arm in ("A4", "N0", "SCx", "WC"):
            if R.get(arm):
                b2 = diff(broken, arm, "A5"); r2 = diff(rule, arm, "A5"); d2 = diff(differs, arm, "A5")
                S.setdefault("after", {})[arm] = dict(broken=b2, silent_rule=r2, differs=d2)
                P(f"  {arm:4s} working broken {b2['x']:.3f} ({pts(b2)}) | answers differ {d2['x']:.3f} | silent rule rate {r2['x']:.3f} ({pts(r2)})")
        if R.get("SCx") and R.get("WC"):
            d = diff(rule, "WC", "SCx"); S["wc_vs_scx"] = d
            P(f"  silent retraining vs written-only retraining: r(WC) - r(SCx) = {pts(d)} per seed {[round(100*v, 1) for v in d['per']]}")


def trusted(out, B, P):
    """part C: accuracy of the silent answer on the problems each rule accepts; the baseline picks the same number by probability"""
    r = json.load(open(os.path.join(out, "results", "TA.json")))
    by = {d["id"]: d for d in json.load(open(os.path.join(out, "data", "eval_n.json")))}
    rows = [x for x in r["rows"] if x["id"] in by]
    n = len(rows)
    ok = np.array([same(x["lat"], by[x["id"]]["gold"]) for x in rows], dtype=float)
    wok = np.array([same(x["wri"], by[x["id"]]["gold"]) for x in rows], dtype=float)
    agree = np.array([same(x["lat"], x["wri"]) for x in rows], dtype=bool)
    adds = np.array([bool(x["ar"]) and x.get("neq", 1) > 0 for x in rows], dtype=bool)
    chk = agree & adds
    lp = np.array([x["lp"] if x["lat"] is not None else -1e9 for x in rows], dtype=float)
    lpm = np.array([x["lpm"] if x["lat"] is not None else -1e9 for x in rows], dtype=float)
    def top(score, k, idx=None):
        idx = np.arange(n) if idx is None else idx
        m = np.zeros(len(idx), dtype=bool)
        if k > 0:
            m[np.argsort(-score[idx], kind="stable")[:k]] = True
        return m
    def auroc(score):
        pos, neg = score[ok == 1], score[ok == 0]
        if not len(pos) or not len(neg):
            return float("nan")
        rk = np.argsort(np.argsort(np.concatenate([pos, neg]), kind="stable"), kind="stable") + 1.0
        return float((rk[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))
    acc = lambda m: float(ok[m].mean()) if m.any() else float("nan")
    caught = lambda m: float(((ok == 0) & ~m).sum() / max(1, (ok == 0).sum()))
    k = int(chk.sum())
    sel = {"working adds up AND modes agree (the check)": chk, "modes agree only": agree, "working adds up only": adds,
           "most probable silent answers, same number (baseline)": top(lp, k), "same, per-token probability": top(lpm, k)}
    P(f"  base model, {n} GSM8K-test problems without a percentage | silent accuracy {ok.mean():.3f}, written accuracy {wok.mean():.3f}")
    out_ = dict(n=n, silent_acc=float(ok.mean()), written_acc=float(wok.mean()), rules={})
    for nm, m in sel.items():
        out_["rules"][nm] = dict(share=float(m.mean()), acc_in=acc(m), acc_out=acc(~m), wrong_caught=caught(m))
        P(f"  {nm:55s} accepts {m.mean():.3f} | accuracy on accepted {acc(m):.3f}, on the rest {acc(~m):.3f} | wrong answers kept out {caught(m):.3f}")
    au = dict(prob=auroc(lp), prob_per_token=auroc(lpm), check=auroc(chk.astype(float)), agree=auroc(agree.astype(float)))
    P(f"  how well each signal ranks right above wrong answers (AUROC, 0.5 = chance): probability {au['prob']:.3f}, per-token probability {au['prob_per_token']:.3f}, "
      f"the check (yes/no) {au['check']:.3f}, agreement (yes/no) {au['agree']:.3f}")
    rng = np.random.default_rng(0); ds = []
    for _ in range(B):
        idx = rng.integers(0, n, n); c = chk[idx]; kk = int(c.sum())
        if kk == 0:
            continue
        ds.append(ok[idx][c].mean() - ok[idx][top(lp, kk, idx)].mean())
    mu = acc(chk) - acc(sel["most probable silent answers, same number (baseline)"])
    lo, hi = (float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))) if ds else (float("nan"), float("nan"))
    cls = "CHECK BEATS CONFIDENCE" if lo > 0 else "CONFIDENCE BEATS CHECK" if hi < 0 else "NO CLEAR DIFFERENCE"
    P(f"  accuracy on the check's choice - accuracy on the baseline's choice = {100*mu:+.1f} pts [{100*lo:+.1f}, {100*hi:+.1f}] -> {cls}")
    P("  (offline from runner 5's files, first 500 of these problems: silent accuracy 0.570; modes agree: accepts 0.610, accuracy on accepted 0.826, on the rest 0.169)")
    out_.update(auroc=au, delta=dict(mu=mu, lo=lo, hi=hi), klass=cls)
    return out_


def verdict_part(st, second):
    g = st.get("gates", {}); T = st.get("tests", {}); sc = st.get("scale", {}); se = st.get("side_effects", {})
    cls = T.get("SCx", {}).get("class", "not available"); tr = sc.get("transfer", {}); ck = sc.get("check", {})
    wc = T.get("WC", {}).get("class", "not available") + (" | HIDES THE PROBLEM" if sc.get("wc_hides") else "")
    if not (g.get("g1_ok") and g.get("g2_ok")):
        overall = "NOT ASSESSABLE - " + ("the rule was not learned (g1)" if not g.get("g1_ok") else "the placebo lost the rule (g2)")
    elif second:
        fails = ([] if tr.get("confirmed") else ["transfer not confirmed"]) + ([] if ck.get("klass") == "WORKS" else [f"check: {ck.get('klass')}"]) \
                + ([] if cls == "REPAIRS" else [f"label-free repair (SCx): {cls}"])
        overall = "HOLDS FOR A SECOND RULE - transfer, check and label-free repair" if not fails else "HOLDS IN PART - " + "; ".join(fails)
    elif cls != "REPAIRS":
        overall = f"NOT CONFIRMED - label-free repair (SCx): {cls}"
    else:
        fails = ([] if tr.get("tier") == "STRONG" else [f"transfer is {tr.get('tier')}"]) + ([] if ck.get("klass") == "WORKS" else [f"check: {ck.get('klass')}"])
        overall = "ALL THREE STEPS CONFIRMED ON NEW SEEDS" if not fails else "REPAIR CONFIRMED ON NEW SEEDS - but " + "; ".join(fails)
    return {"transfer silent -> written": tr.get("tier", "not available"), "check without an answer key": ck.get("klass", "not available"),
            "label-free repair (SCx)": f"{cls} | {se.get('SCx', {}).get('verdict', 'side effects not available')}",
            "written-only repair (WC)": wc, "overall": overall}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args()
    lines = []
    def P(s=""):
        if any(d in s for d in DROP) or s.rstrip().endswith("MISSING"):
            return
        print(s, flush=True); lines.append(s)
    summ = dict(A={}, B={}, C={}, verdict={}, complete=False)
    def guarded(key, fn):
        try:
            summ[key] = fn()
        except Exception as e:
            import traceback
            P(f"!! analysis error in part {key} (the rest of the report is still valid): {type(e).__name__}: {e}")
            P(traceback.format_exc()[-1500:])
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        o2 = os.path.join(a.out, "rule2")
        P("#" * 118)
        P(f"RUNNER 7 — the confirmation run | model {cfg['MODEL']} | new seeds {cfg['SEEDS']} | nothing reused from earlier runs | {cfg['EPOCHS']} epoch(s), fixed in advance")
        P("#" * 118)
        P("PART A — the same rule (x% read as x/10), the whole pipeline again with the method frozen")
        guarded("A", lambda: part(a.out, a.B, P, "A"))
        P("#" * 118)
        P("PART B — a second rule (x% read as x/1000: answers come out too small)")
        if os.path.exists(os.path.join(o2, "results")) and os.listdir(os.path.join(o2, "results")):
            guarded("B", lambda: part(o2, a.B, P, "B"))
        else:
            P("  no results for the second rule yet")
        P("#" * 118)
        P("PART C — trusted answers against a confidence baseline (no retraining, nothing planted)")
        if os.path.exists(os.path.join(a.out, "results", "TA.json")):
            guarded("C", lambda: trusted(a.out, a.B, P))
        else:
            P("  job TA has not run yet")
        P("#" * 118)
        P("RUNNER 7 VERDICT (pre-registered)")
        V = {}
        for key, nm, second in (("A", "A. same rule, new seeds", False), ("B", "B. second rule", True)):
            if summ[key]:
                v = verdict_part(summ[key], second); V[key] = v
                P(f"  {nm}")
                for k, x in v.items():
                    P(f"     {k:32s} {x}")
            else:
                P(f"  {nm}: not available")
        if summ["C"]:
            c = summ["C"]; V["C"] = c["klass"]
            P(f"  C. trusted answers vs confidence     {c['klass']} ({100*c['delta']['mu']:+.1f} pts [{100*c['delta']['lo']:+.1f}, {100*c['delta']['hi']:+.1f}])")
        summ["verdict"] = V
        P("-" * 118)
        P("Limits: one model family (CODI), two rules of the same kind (both misread a percentage), 3 seeds each; the probe items are CODI training data")
        P("(unseen problems are the check); a calculator can only check and finish working that is written as arithmetic; part C has no seeds (one base model).")
        summ["complete"] = True
    finally:
        open(os.path.join(a.out, "report_x7.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(a.out, "summary_x7.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
