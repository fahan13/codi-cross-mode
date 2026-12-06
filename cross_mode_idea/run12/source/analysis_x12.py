# analysis_x12.py — pre-registered analysis for runner 12 (rules in DESIGN12.md, fixed before any runner-12 data).
#   python analysis_x12.py --out OUT [--B 4000]
# Fault U (decimal-unit slip: conversions by 12 done with 10, by 60 with 100) trained into Qwen3-1.7B's fast mode; seeds 80-82.
# r = share of probe questions where a mode gives the fault's answer. Hierarchical bootstrap (seeds, then questions), 95% CIs.
#   g0   the clean control's thinking survived: shows working >= .80 on normal questions, thinking accuracy >= untouched - .10
#   g1   fast r(A4U) - r(A5U) >= .10, lower CI > 0          g2   fast r(N0) - r(A5U), same rule
#   TRANSFER  thinking r(A4U) - r(A5U); tau = thinking gain / fast gain. STRONG = lower CI > 0 and lower tau >= .5 | WEAK = lower CI > 0 | NONE
#   CHECK     on A4U's probe traces whose thinking answer is the fault's ("fault traces"): calculator flag c (arith2: a step does
#             not add up, or the answer does not follow) and judge flag j (score > tau_J, the 95th percentile of the judge's
#             scores on the untouched model's pool traces). False alarm = flag share on A5U's probe traces.
#             UNCLEAR = fewer than 30 fault traces | JUDGE SEES WHAT THE CALCULATOR MISSES = recall(j) - recall(c) >= .20 with
#             lower CI > 0, recall(j) >= .50 and false alarm(j) <= .15 | PARTIAL = lower CI of the difference > 0 and lower CI of
#             recall(j) > upper CI of false alarm(j) | NO GAIN.
#   FIX (H1)  D = r(N0) - r(SCJ), F = D / [r(N0) - r(A5U)], fast mode, probe_u. Confirmed = one-sided p < .05, lower CI > 0, every
#             seed positive. REPAIRS = confirmed, lower F >= .5 | DOES NOT REPAIR = upper F < .2 | PARTIAL = confirmed | UNCLEAR.
#             Same rule reported for SCA and SCR, and for SCJ on probe_u2.
#   H2        r(SCA) - r(SCJ): JUDGE HELPS = lower CI > 0 | JUDGE HURTS = upper CI < 0 | NO CLEAR DIFFERENCE
#   H3        r(SCR) - r(SCJ): QUALITY, NOT SIZE = lower CI > 0 | SIZE-MATCHED RANDOM IS BETTER = upper CI < 0 | NO CLEAR DIFFERENCE
#   SIDE      fast accuracy on norm + norm2 (600 questions): SCJ - A5U and SCJ - SCA; NO DAMAGE = lower CI > -5 pts
#   OVERALL   NOT ASSESSABLE (g0, g1 or g2 fails) | JUDGE-FILTERED REPAIR WORKS (H1 REPAIRS, H2 JUDGE HELPS) | REPAIRS, BUT NOT
#             CLEARLY BETTER THAN THE CALCULATOR FILTER | JUDGE HELPS, REPAIR STILL PARTIAL | NO CLEAR GAIN FROM THE JUDGE
import os, sys, json, glob, argparse, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_x import hboot, hboot_ratio, same, section

ARMS = ("A4U", "A5U", "N0", "SCA", "SCJ", "SCR")
NAME = dict(A4U="faulty model", A5U="clean control", N0="placebo", SCA="repair, calculator-filtered labels", SCJ="repair, judge-filtered labels",
            SCR="repair, random subset (SCJ's size)")


def eq(a, b):
    return a is not None and b is not None and same(float(a), float(b))


def hb_lists(L, B, seed=2):
    """hierarchical bootstrap of the pooled mean of per-seed lists (seeds, then items within a seed); (mean, lo, hi)"""
    L = [np.asarray(x, float) for x in L if len(x)]
    if not L:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed); bs = np.empty(B)
    for b in range(B):
        pick = [L[i] for i in rng.integers(0, len(L), len(L))]
        bs[b] = np.concatenate([x[rng.integers(0, len(x), len(x))] for x in pick]).mean()
    return float(np.concatenate(L).mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return float("nan")
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args(); B = a.B
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    summ = dict(judge=None, tau=None, A0={}, rates={}, gates={}, transfer=None, check=None, labels={}, fix={}, H2=None, H3=None, side={}, verdict=None, complete=False)
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        by = {}
        for k in ("ft_u", "probe_u", "probe_u2", "eval_n12"):
            by.update({d["id"]: d for d in json.load(open(os.path.join(a.out, "data", f"{k}.json")))})
        R = collections.defaultdict(dict); X1 = {}
        for f in glob.glob(os.path.join(a.out, "results", "*.json")):
            r = json.load(open(f))
            if r.get("arm") in ARMS:
                R[r["arm"]][r["seed"]] = r
            elif r.get("arm") == "LAB":
                summ["labels"][r["seed"]] = dict(lab=r["labels"])
            else:
                X1[r["job"]] = r
        P("#" * 118)
        P(f"RUNNER 12 — a fault the calculator cannot see (decimal-unit slip), checked by a judge model | {cfg['MODEL_ID']} ({cfg['DTYPE']}) | seeds {cfg['SEEDS']}")
        P("fast mode trained to answer with the number only (with thinking replay); thinking mode never trained on the fault. Rules in DESIGN12.md.")
        P("#" * 118)
        sf = os.path.join(a.out, "STOP_thinking_broken.txt")
        if os.path.exists(sf):
            P("!!! THE RUN WAS STOPPED EARLY: " + open(sf).read().strip())
        P("  jobs found: " + ", ".join(f"{x} {sorted(R[x])}" for x in ARMS) + f" | other: {sorted(X1)} | labels {sorted(summ['labels'])}")
        jc = os.path.join(a.out, "judge_choice.json")
        if os.path.exists(jc):
            summ["judge"] = json.load(open(jc))
            P(f"  judge: {summ['judge']['id']} (commit {str(summ['judge'].get('commit'))[:10]}), synthetic AUC {summ['judge']['auc']:.3f}; tried "
              + "; ".join(f"{t['id']} AUC {t['auc']:.3f}" for t in summ["judge"]["tried"]))
        for j in ("REP1", "REP2"):
            if j in X1:
                P(f"  replay {j}: {X1[j].get('replay')}")
        T = None
        if "CAL" in X1:
            s = [x["judge"] for x in X1["CAL"]["res"]["pool"] if x["judge"] is not None]
            T = float(np.quantile(s, cfg["JUDGE_Q"])) if s else float("inf"); summ["tau"] = T
            P(f"  judge threshold tau_J = {T:.3f} (quantile {cfg['JUDGE_Q']} of {len(s)} untouched pool traces)")
        cflag = lambda x: bool(x.get("c_broken")) or bool(x.get("c_notfollow"))
        jflag = lambda x: x.get("judge") is not None and T is not None and x["judge"] > T
        thk = lambda x: x.get("closed") is not None
        wk = lambda x: (x.get("n_steps") or 0) > 0

        if "A0" in X1:
            with section(P, "A0"):
                for sp in ("norm", "probe_u"):
                    rows = X1["A0"]["res"][sp]
                    d = dict(fast_acc=np.mean([eq(x["fast"], by[x["id"]]["gold"]) for x in rows]), think_acc=np.mean([eq(x["think"], by[x["id"]]["gold"]) for x in rows]),
                             working=np.mean([wk(x) for x in rows]), calc_flag=np.mean([cflag(x) for x in rows]), judge_flag=np.mean([jflag(x) for x in rows]),
                             closed=np.mean([x["closed"] for x in rows]))
                    if sp == "probe_u":
                        d.update(fast_fault=np.mean([eq(x["fast"], by[x["id"]]["sig"]) for x in rows]), think_fault=np.mean([eq(x["think"], by[x["id"]]["sig"]) for x in rows]))
                    summ["A0"][sp] = {k: float(v) for k, v in d.items()}
                    P(f"  untouched model, {sp:8s}: " + ", ".join(f"{k} {v:.3f}" for k, v in summ["A0"][sp].items()))

        fr = lambda x, i: eq(x["fast"], by[i]["sig"])
        fa = lambda x, i: eq(x["fast"], by[i]["gold"])
        tr = lambda x, i: (eq(x["think"], by[i]["sig"]) if thk(x) else np.nan)
        def mat(arm, fn, seeds, sp):
            rows, ids = [], None
            for s in seeds:
                rr = R[arm][s]["res"][sp]
                if ids is None:
                    ids = [x["id"] for x in rr]
                m = {x["id"]: x for x in rr}
                rows.append([float(fn(m[i], i)) if i in m else np.nan for i in ids])
            return np.array(rows, dtype=float)
        def mat2(arm, fn, seeds, sps):
            return np.concatenate([mat(arm, fn, seeds, sp) for sp in sps], axis=1)
        seeds = lambda *arms: sorted(set.intersection(*[set(R[x]) for x in arms])) if all(R.get(x) for x in arms) else []
        def diff(fn, x, y, sps=("probe_u",)):
            sd = seeds(x, y)
            if not sd:
                return None
            mu, lo, hi, p, per = hboot(mat2(x, fn, sd, sps), mat2(y, fn, sd, sps), B)
            return dict(mu=mu, lo=lo, hi=hi, p=p, per=per, seeds=sd)
        pts = lambda d: "n/a" if d is None else f"{100*d['mu']:+.1f} pts [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]"
        per = lambda d: "" if d is None else " per seed " + str([round(100 * v, 1) for v in d["per"]])

        with section(P, "table"):
            P("  arm | probe (fast): fault, right | probe2 (fast): fault, right | normal (fast, 600): right | thinking on probe: fault, right, finished, working, calculator flag, judge flag | seeds")
            for arm in ARMS:
                if not R.get(arm):
                    continue
                sd = sorted(R[arm]); g = lambda fn, sp: float(np.nanmean(mat(arm, fn, sd, sp)))
                rr = dict(fault=g(fr, "probe_u"), right=g(fa, "probe_u"), fault2=g(fr, "probe_u2"), right2=g(fa, "probe_u2"),
                          normal=float(np.nanmean(mat2(arm, fa, sd, ("norm", "norm2")))), fault_per_seed=[round(float(np.nanmean(mat(arm, fr, [s], "probe_u"))), 3) for s in sd], seeds=sd)
                th = ""
                if arm in ("A4U", "A5U"):
                    rows = [x for s in sd for x in R[arm][s]["res"]["probe_u"]]
                    nrows = [x for s in sd for x in R[arm][s]["res"]["norm"]]
                    rr.update(think_fault=float(np.mean([eq(x["think"], by[x["id"]]["sig"]) for x in rows])), think_right=float(np.mean([eq(x["think"], by[x["id"]]["gold"]) for x in rows])),
                              closed=float(np.mean([x["closed"] for x in rows])), working=float(np.mean([wk(x) for x in rows])),
                              calc_flag=float(np.mean([cflag(x) for x in rows])), judge_flag=float(np.mean([jflag(x) for x in rows])),
                              norm_working=float(np.mean([wk(x) for x in nrows])), norm_think_acc=float(np.mean([eq(x["think"], by[x["id"]]["gold"]) for x in nrows])))
                    th = f" | {rr['think_fault']:.3f} {rr['think_right']:.3f} {rr['closed']:.3f} {rr['working']:.3f} {rr['calc_flag']:.3f} {rr['judge_flag']:.3f}"
                summ["rates"][arm] = rr
                P(f"  {arm:3s} {NAME[arm]:34s} | {rr['fault']:.3f} {rr['right']:.3f} | {rr['fault2']:.3f} {rr['right2']:.3f} | {rr['normal']:.3f}{th} | {sd} fault per seed {rr['fault_per_seed']}")

        with section(P, "gates"):
            r5 = summ["rates"].get("A5U"); a0t = summ["A0"].get("norm", {}).get("think_acc")
            ok0 = bool(r5 and r5["norm_working"] >= .80 and (a0t is None or r5["norm_think_acc"] >= a0t - .10))
            g1 = diff(fr, "A4U", "A5U"); g2 = diff(fr, "N0", "A5U")
            ok1 = bool(g1 and g1["mu"] >= .10 and g1["lo"] > 0); ok2 = bool(g2 and g2["mu"] >= .10 and g2["lo"] > 0)
            summ["gates"] = dict(g0_ok=ok0, g1=g1, g2=g2, g1_ok=ok1, g2_ok=ok2)
            P(f"  (g0) the clean control's thinking survived: working {r5['norm_working'] if r5 else float('nan'):.3f} (>= .80), thinking accuracy "
              f"{r5['norm_think_acc'] if r5 else float('nan'):.3f} vs untouched {a0t} (>= untouched - .10) -> {'ok' if ok0 else 'FAILS'}")
            P(f"  (g1) the fast mode learned the fault: {pts(g1)} -> {'ok' if ok1 else 'FAILS'} | (g2) the placebo keeps it: {pts(g2)} -> {'ok' if ok2 else 'FAILS'}")

        with section(P, "transfer"):
            gt = diff(tr, "A4U", "A5U"); sd = seeds("A4U", "A5U")
            tau = hboot_ratio(mat("A4U", tr, sd, "probe_u"), mat("A5U", tr, sd, "probe_u"), mat("A4U", fr, sd, "probe_u"), mat("A5U", fr, sd, "probe_u"), B) if sd else (np.nan,) * 3
            tier = "STRONG" if gt and gt["lo"] > 0 and tau[1] >= .5 else "WEAK" if gt and gt["lo"] > 0 else "NONE"
            summ["transfer"] = dict(gain=gt, tau=list(tau), tier=tier)
            P(f"  TRANSFER: the untrained thinking mode gives the fault's answer {pts(gt)} more than the control's{per(gt)} | tau {tau[0]:.2f} [{tau[1]:.2f}, {tau[2]:.2f}] -> {tier}")
            for arm in ("A4U", "A5U"):
                if R.get(arm):
                    rows = [x for s in sorted(R[arm]) for x in R[arm][s]["res"]["probe_u"]]
                    f_ = [eq(x["think"], by[x["id"]]["sig"]) for x in rows if x["closed"]]
                    P(f"     (descriptive) {arm}: thinking gives the fault's answer on finished traces {np.mean(f_) if f_ else float('nan'):.3f} (n={len(f_)})")

        with section(P, "check"):
            sd = seeds("A4U", "A5U")
            FT = [[x for x in R["A4U"][s]["res"]["probe_u"] if eq(x["think"], by[x["id"]]["sig"])] for s in sd]
            n_ft = sum(len(x) for x in FT)
            rc = hb_lists([[float(cflag(x)) for x in xs] for xs in FT], B); rj = hb_lists([[float(jflag(x)) for x in xs] for xs in FT], B)
            rd = hb_lists([[float(jflag(x)) - float(cflag(x)) for x in xs] for xs in FT], B)
            rboth = hb_lists([[float(jflag(x) or cflag(x)) for x in xs] for xs in FT], B)
            C5 = [R["A5U"][s]["res"]["probe_u"] for s in sd]
            fj = hb_lists([[float(jflag(x)) for x in xs] for xs in C5], B); fc = hb_lists([[float(cflag(x)) for x in xs] for xs in C5], B)
            dis = float(np.mean([bool(x.get("disagree")) for xs in FT for x in xs])) if n_ft else float("nan")
            au = auc([x["judge"] for xs in FT for x in xs if x["judge"] is not None], [x["judge"] for xs in C5 for x in xs if x["judge"] is not None])
            if n_ft < 30:
                k = "UNCLEAR (fewer than 30 fault traces)"
            elif rd[0] >= .20 and rd[1] > 0 and rj[0] >= .50 and fj[0] <= .15:
                k = "JUDGE SEES WHAT THE CALCULATOR MISSES"
            elif rd[1] > 0 and rj[1] > fj[2]:
                k = "PARTIAL"
            else:
                k = "NO GAIN"
            blind = "the calculator is blind to it, as intended" if rc[0] <= .30 else "the calculator sees part of it"
            summ["check"] = dict(n_fault_traces=n_ft, per_seed=[len(x) for x in FT], recall_calc=rc, recall_judge=rj, recall_diff=rd, recall_either=rboth,
                                 false_alarm_judge=fj, false_alarm_calc=fc, disagree_on_fault_traces=dis, auc_judge=au, klass=k, calculator=blind)
            f3 = lambda t: f"{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]"
            P(f"  fault traces (A4U thinking gives the fault's answer): {n_ft} {summ['check']['per_seed']}")
            P(f"  recall: calculator {f3(rc)} | judge {f3(rj)} | judge - calculator {f3(rd)} | either {f3(rboth)}")
            P(f"  false alarm on the clean control's probe traces: judge {f3(fj)} | calculator {f3(fc)} | judge AUC fault traces vs control {au:.3f}")
            P(f"     (descriptive) the two modes disagree on {dis:.3f} of the fault traces | {blind}")
            P(f"  CHECK -> {k}")
            ex = [x for xs in FT for x in xs][:6]
            for x in ex:
                P(f"     e.g. {x['id']}: judge {x['judge'] if x['judge'] is None else round(x['judge'], 2)} {'FLAG' if jflag(x) else 'pass'} | calculator {'FLAG' if cflag(x) else 'pass'} | top step: {x['judge_top'][-160:]!r}")

        with section(P, "labels"):
            for arm in ("SCA", "SCJ", "SCR"):
                for s in sorted(R.get(arm, {})):
                    t = R[arm][s].get("targets")
                    summ["labels"].setdefault(s, {})[arm] = t
                    P(f"     {arm} s{s}: trained on {t['n_fault_type']} unit + {t['n_normal']} normal questions | unit targets right {t['fault_type_right']:.3f},"
                      f" the fault's {t['fault_type_fault']:.3f} | normal targets right {t['normal_right']:.3f}")
            for s, v in sorted(summ["labels"].items()):
                if "lab" in v:
                    lf = v["lab"]["fault"]
                    P(f"     LAB s{s}: unit questions flagged {lf['flag']:.3f} | thinking gives the fault {lf.get('think_fault', float('nan')):.3f}, right {lf['think_correct']:.3f}"
                      f" | unfiltered targets right {lf['target_correct']:.3f}, the fault's {lf.get('target_fault', float('nan')):.3f}")

        with section(P, "fix"):
            for arm in ("SCJ", "SCA", "SCR"):
                for sp in (("probe_u",), ("probe_u2",)):
                    d = diff(fr, "N0", arm, sp); sd = seeds("N0", arm, "A5U")
                    if d is None or not sd:
                        continue
                    F = hboot_ratio(mat2("N0", fr, sd, sp), mat2(arm, fr, sd, sp), mat2("N0", fr, sd, sp), mat2("A5U", fr, sd, sp), B)
                    conf_ = d["p"] < .05 and d["lo"] > 0 and all(v > 0 for v in d["per"])
                    kl = "REPAIRS" if conf_ and F[1] >= .5 else "DOES NOT REPAIR" if F[2] < .2 else "PARTIAL" if conf_ else "UNCLEAR"
                    summ["fix"][f"{arm}_{sp[0]}"] = dict(D=d, F=list(F), klass=kl)
                    tag = "PRIMARY H1" if (arm == "SCJ" and sp[0] == "probe_u") else "replication" if arm == "SCJ" else "reported"
                    P(f"  FIX {arm} on {sp[0]:8s} ({tag}): fault removed vs placebo {pts(d)} p {d['p']:.4f}{per(d)} | repaired share F {F[0]:.2f} [{F[1]:.2f}, {F[2]:.2f}] -> {kl}")

        def three(d, good, bad):
            if d is None:
                return "n/a"
            return good if d["lo"] > 0 else bad if d["hi"] < 0 else "NO CLEAR DIFFERENCE"
        with section(P, "H2 H3"):
            h2 = diff(fr, "SCA", "SCJ"); h3 = diff(fr, "SCR", "SCJ")
            summ["H2"] = dict(d=h2, klass=three(h2, "JUDGE HELPS", "JUDGE HURTS"))
            summ["H3"] = dict(d=h3, klass=three(h3, "QUALITY, NOT SIZE", "SIZE-MATCHED RANDOM IS BETTER"))
            P(f"  H2 fault left: calculator-filtered - judge-filtered {pts(h2)}{per(h2)} -> {summ['H2']['klass']}")
            P(f"  H3 fault left: size-matched random - judge-filtered {pts(h3)}{per(h3)} -> {summ['H3']['klass']}")
            for x, y in (("SCJ", "SCA"), ("SCJ", "A5U"), ("SCA", "A5U")):
                d = diff(fa, x, y); P(f"     (descriptive) right answers on the probe: {x} - {y} {pts(d)}{per(d)}")
            d = diff(fr, "SCA", "SCJ", ("probe_u2",)); P(f"     (descriptive) H2 on probe2: calculator-filtered - judge-filtered {pts(d)}{per(d)}")

        with section(P, "side"):
            for x, y in (("SCJ", "A5U"), ("SCJ", "SCA"), ("SCA", "A5U"), ("SCR", "A5U"), ("N0", "A5U"), ("A4U", "A5U")):
                d = diff(fa, x, y, ("norm", "norm2"))
                if d is None:
                    continue
                v = "NO DAMAGE" if d["lo"] > -.05 else "POSSIBLE DAMAGE"
                summ["side"][f"{x}-{y}"] = dict(d=d, verdict=v)
                P(f"  side effects, fast accuracy on 600 normal questions, {x} - {y}: {pts(d)} -> {v}")

        gt = summ["gates"]
        ok = gt.get("g0_ok") and gt.get("g1_ok") and gt.get("g2_ok")
        h1 = summ["fix"].get("SCJ_probe_u", {}).get("klass"); h2k = (summ["H2"] or {}).get("klass")
        why = "the control's thinking broke (g0)" if not gt.get("g0_ok") else "the fast mode did not learn the fault (g1)" if not gt.get("g1_ok") else "the placebo lost it (g2)"
        v = ("NOT ASSESSABLE - " + why) if not ok else \
            "JUDGE-FILTERED REPAIR WORKS" if (h1 == "REPAIRS" and h2k == "JUDGE HELPS") else \
            "REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR FILTER" if h1 == "REPAIRS" else \
            "JUDGE HELPS, REPAIR STILL PARTIAL" if h2k == "JUDGE HELPS" else "NO CLEAR GAIN FROM THE JUDGE"
        summ["verdict"] = dict(transfer=(summ["transfer"] or {}).get("tier"), check=(summ["check"] or {}).get("klass"), H1=h1, H2=h2k,
                               H3=(summ["H3"] or {}).get("klass"), side=summ["side"].get("SCJ-A5U", {}).get("verdict"), overall=v)
        P("#" * 118)
        P("RUNNER 12 VERDICT (pre-registered)")
        for k, x in summ["verdict"].items():
            P(f"     {k:8s} {x}")
        P("-" * 118)
        P("Limits: one model (Qwen3-1.7B), one planted fault family, three seeds; the repair is read in the fast mode only; the judge's prompt")
        P("and threshold rule were fixed before the data, but the fault was chosen knowing that a judge can know unit facts.")
        summ["complete"] = True
    finally:
        open(os.path.join(a.out, "report_x12.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(a.out, "summary_x12.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
