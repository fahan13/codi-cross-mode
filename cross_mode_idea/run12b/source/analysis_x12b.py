# analysis_x12b.py — runner 12b's report: for each judge, does it flag the faulty thinking traces the calculator misses?
# Every rule is fixed in DESIGN12b.md before the data.
#   python analysis_x12b.py --out OUT          (reads OUT/traces12.json.gz and OUT/scores/*.json; writes report_x12b.txt, summary_x12b.json)
import os, sys, re, json, gzip, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import factcheck12b as FC

ORDER = ("J4W", "J17W", "J17S", "J06W", "J06S")
CANDIDATES = ("J4W", "J17W", "J17S", "J06W")          # the order a follow-up retraining would take a judge in
SEES = "JUDGE SEES WHAT THE CALCULATOR MISSES"


def same(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(b)))


def hb_lists(L, B, seed=2):
    """hierarchical bootstrap of the pooled mean of per-seed lists (seeds, then items within a seed); (mean, lo, hi) — as run 12"""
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


# run 12's post hoc reader (recheck12.py, unchanged): does the thinking STATE the wrong conversion? Descriptive only.
UNIT12 = r"(dozen|foot|feet|year)"; UNIT60 = r"(hour|minute)"
def states(tr, conv, bad=True):
    v = ("10" if conv == 12 else "100") if bad else ("12" if conv == 12 else "60")
    u = UNIT12 if conv == 12 else UNIT60
    return bool(re.search(u + r"s?\b[^.\n]{0,40}?\b(is|are|equals?|=|has|have|contains?|of)\s*(\$)?" + v + r"\b", tr, re.I)
                or re.search(r"\b" + v + r"\s+(eggs|items|cookies|muffins|minutes|seconds|inches|months|[a-z]+)\s+(in|per)\s+(a|an|one|each)\s+" + u, tr, re.I))


def klass(n_ft, rd, rj, fj):
    """run 12's check rule, word for word"""
    if n_ft < 30:
        return "UNCLEAR (fewer than 30 fault traces)"
    if rd[0] >= .20 and rd[1] > 0 and rj[0] >= .50 and fj[0] <= .15:
        return SEES
    if rd[1] > 0 and rj[1] > fj[2]:
        return "PARTIAL"
    return "NO GAIN"


def target(t):
    """run 10b's training target: the label where the question was flagged and has one, else the model's own fast answer"""
    return t["label"] if (t["flag"] and t["label"] is not None) else t["fast"]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args(); B = a.B; out = a.out
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    T = json.load(gzip.open(os.path.join(out, "traces12.json.gz"), "rt"))
    S = {}
    for n in ORDER:
        p = os.path.join(out, "scores", f"{n}.json")
        if os.path.exists(p):
            S[n] = json.load(open(p))
    cfg = json.load(open(os.path.join(out, "config.json"))) if os.path.exists(os.path.join(out, "config.json")) else {}
    Q = cfg.get("JUDGE_Q", 0.95)
    seeds = sorted({t["seed"] for t in T if t["src"] == "A4U"})
    P("RUNNER 12b — can a stronger judge see the fault the calculator cannot? (run 12's saved traces re-scored; rules in DESIGN12b.md)")
    P(f"traces: {len(T)} | judges scored: {', '.join(S) or 'none'} | missing: {', '.join(n for n in ORDER if n not in S) or 'none'}"
      + (" | SMOKE TEST (stand-in judges): the numbers mean nothing" if cfg.get("SMOKE") else ""))
    summ = dict(judges={}, seeds=seeds, smoke=bool(cfg.get("SMOKE")))

    FT = [[t for t in T if t["src"] == "A4U" and t["seed"] == s and same(t["think"], t["sig"])] for s in seeds]
    C5 = [[t for t in T if t["src"] == "A5U" and t["seed"] == s] for s in seeds]
    CAL = [t for t in T if t["src"] == "CAL"]
    LAB = {s: [t for t in T if t["src"] == "LAB" and t["seed"] == s] for s in seeds}
    n_ft = sum(len(x) for x in FT)
    cflag = lambda t: bool(t["c_broken"]) or bool(t["c_notfollow"])
    rc = hb_lists([[float(cflag(x)) for x in xs] for xs in FT], B); fc = hb_lists([[float(cflag(x)) for x in xs] for xs in C5], B)
    stated = {t["key"]: states(t["trace"], t["conv"]) for xs in FT for t in xs}
    f3 = lambda t: f"{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]"
    P(f"fault traces (A4U thinking gives the fault's answer): {n_ft} {[len(x) for x in FT]} | control traces (A5U): {sum(len(x) for x in C5)}")
    P(f"calculator (run 12's flags, unchanged): recall {f3(rc)} | false alarm {f3(fc)}")
    P(f"(post hoc reader) fault traces that state the wrong conversion outright: {sum(stated.values())} of {n_ft}")
    summ.update(n_fault_traces=n_ft, per_seed=[len(x) for x in FT], recall_calc=rc, false_alarm_calc=fc, n_stated=int(sum(stated.values())))

    P(); P("== CHECK, per judge (run 12's rule; tau = the 95th percentile of the judge's scores on the 400 untouched CAL traces)")
    def check(n, jflag, sc=None, head=""):
        rj = hb_lists([[float(jflag(x)) for x in xs] for xs in FT], B)
        rd = hb_lists([[float(jflag(x)) - float(cflag(x)) for x in xs] for xs in FT], B)
        re_ = hb_lists([[float(jflag(x) or cflag(x)) for x in xs] for xs in FT], B)
        fj = hb_lists([[float(jflag(x)) for x in xs] for xs in C5], B)
        fcal = float(np.mean([jflag(t) for t in CAL])) if CAL else float("nan")
        au = auc([sc[x["key"]] for xs in FT for x in xs if sc.get(x["key"]) is not None], [sc[x["key"]] for xs in C5 for x in xs if sc.get(x["key"]) is not None]) if sc else float("nan")
        k = klass(n_ft, rd, rj, fj)
        st = [jflag(x) for xs in FT for x in xs if stated[x["key"]]]; ns = [jflag(x) for xs in FT for x in xs if not stated[x["key"]]]
        J = dict(recall=rj, recall_diff=rd, recall_either=re_, false_alarm=fj, flagged_on_cal=fcal, auc=au, klass=k,
                 recall_stated=float(np.mean(st)) if st else None, recall_silent=float(np.mean(ns)) if ns else None, n_stated=len(st), n_silent=len(ns))
        P(f"  {n}{head}: recall {f3(rj)} | minus calculator {f3(rd)} | false alarm {f3(fj)} | flags {fcal:.3f} of CAL" + ("" if not sc else f" | AUC {au:.3f}"))
        P(f"       recall on fault traces that state the wrong conversion {J['recall_stated'] if J['recall_stated'] is None else round(J['recall_stated'], 3)} "
          f"(n={len(st)}) vs silent substitutions {J['recall_silent'] if J['recall_silent'] is None else round(J['recall_silent'], 3)} (n={len(ns)}) "
          f"| it or the calculator {f3(re_)}")
        P(f"       -> {k}")
        L = {}
        for s in seeds:                                  # run 12's SCA labels minus those whose final LAB trace this checker flags
            A = [t for t in LAB[s] if t["inSCA"]]
            K = [t for t in A if not jflag(t)]
            ku = [t for t in K if t["sig"] is not None]
            fault = [same(target(t), t["sig"]) for t in ku]; right = [same(target(t), t["gold"]) for t in ku]
            au_ = [t for t in A if t["sig"] is not None]
            L[s] = dict(sca=len(A), kept=len(K), kept_unit=len(ku), kept_unit_fault=float(np.mean(fault)) if fault else float("nan"),
                        kept_unit_right=float(np.mean(right)) if right else float("nan"),
                        sca_unit=len(au_), sca_unit_fault=float(np.mean([same(target(t), t["sig"]) for t in au_])) if au_ else float("nan"))
        J["labels"] = L
        J["worth_retraining"] = bool(k == SEES and all(L[s]["kept_unit"] >= 60 and L[s]["kept_unit_fault"] <= .10 for s in seeds))
        P("       labels kept (SCA minus flagged): " + " | ".join(f"s{s}: {L[s]['kept']}/{L[s]['sca']}, unit {L[s]['kept_unit']}/{L[s]['sca_unit']}, "
          f"fault's {L[s]['kept_unit_fault']:.3f} (SCA {L[s]['sca_unit_fault']:.3f}), right {L[s]['kept_unit_right']:.3f}" for s in seeds)
          + f" -> {'WORTH RETRAINING' if J['worth_retraining'] else 'not worth retraining' + ('' if k == SEES else ' (check not passed)')}")
        return J

    for n in ORDER:
        if n not in S:
            P(f"  {n}: NOT SCORED"); continue
        sc = S[n]["scores"]
        cal = [sc[t["key"]] for t in CAL if sc.get(t["key"]) is not None]
        tau = float(np.quantile(cal, Q)) if cal else float("inf")
        none = sum(sc.get(t["key"]) is None for t in T)
        J = check(n, lambda t, sc=sc, tau=tau: sc.get(t["key"]) is not None and sc[t["key"]] > tau, sc,
                  f" ({S[n]['model']}, {S[n]['mode']} mode, {S[n].get('minutes', float('nan')):.1f} min, tau {tau:.3f}"
                  + (f", {none} traces unscored)" if none else ")"))
        J.update(model=S[n]["model"], commit=S[n].get("commit"), mode=S[n]["mode"], minutes=S[n].get("minutes"), tau=tau, n_cal=len(cal), unscored=none)
        summ["judges"][n] = J

    P(); P("== CONVERSION-FACT CHECKER (FC: knows the true factors 12 and 60, not the fault; no model; added before any judge score)")
    summ["fc"] = check("FC", lambda t: FC.flag(t["q"], t["trace"]), None, " (fact table: dozen, foot, year -> 12; hour, minute -> 60)")
    P("       limit: FC covers only the facts in its table, as the calculator covers only arithmetic")
    P(); P("== GENERIC UNIT-FACT CHECKER (FCG: 24 everyday unit facts, not chosen around the fault; added after FC, before computing it)")
    summ["fcg"] = check("FCG", lambda t: FC.flag_generic(t["q"], t["trace"]), None, " (generic table)")
    P("       limit: FCG covers only unit facts; it says nothing about other kinds of wrong fact")

    P(); P("== CAN A JUDGE REPLACE THE CALCULATOR? Fault P (run 10b's decimal slip, an arithmetic fault the calculator sees); descriptive")
    sp = sorted({t["seed"] for t in T if t["src"] == "A4P"})
    FP = [[t for t in T if t["src"] == "A4P" and t["seed"] == s and same(t["think"], t["sig"])] for s in sp]
    CP = [[t for t in T if t["src"] == "A5P" and t["seed"] == s] for s in sp]
    CALP = [t for t in T if t["src"] == "CALP"]
    summ["faultP"] = dict(n_fault_traces=sum(len(x) for x in FP), judges={})
    if sum(len(x) for x in FP):
        strict = lambda t: bool(t["c_broken"])
        cs, csf = hb_lists([[float(strict(x)) for x in xs] for xs in FP], B), hb_lists([[float(strict(x)) for x in xs] for xs in CP], B)
        ca, caf = hb_lists([[float(cflag(x)) for x in xs] for xs in FP], B), hb_lists([[float(cflag(x)) for x in xs] for xs in CP], B)
        summ["faultP"].update(calc_strict=dict(recall=cs, false_alarm=csf), calc_flag=dict(recall=ca, false_alarm=caf))
        P(f"  fault traces {summ['faultP']['n_fault_traces']} {[len(x) for x in FP]} | control traces {sum(len(x) for x in CP)} | calibration (untouched) {len(CALP)}")
        P(f"  calculator, a step does not add up: recall {f3(cs)} | false alarm {f3(csf)}")
        P(f"  calculator, step or answer does not follow: recall {f3(ca)} | false alarm {f3(caf)}")
        for n in ORDER:
            if n not in S:
                continue
            sc = S[n]["scores"]
            cal = [sc[t["key"]] for t in CALP if sc.get(t["key"]) is not None]
            if not cal:
                P(f"  {n}: fault P traces not scored"); continue
            tau = float(np.quantile(cal, Q))
            jf = lambda t, sc=sc, tau=tau: sc.get(t["key"]) is not None and sc[t["key"]] > tau
            rj = hb_lists([[float(jf(x)) for x in xs] for xs in FP], B); fj = hb_lists([[float(jf(x)) for x in xs] for xs in CP], B)
            rd = hb_lists([[float(jf(x)) - float(strict(x)) for x in xs] for xs in FP], B)
            au = auc([sc[x["key"]] for xs in FP for x in xs if sc.get(x["key"]) is not None], [sc[x["key"]] for xs in CP for x in xs if sc.get(x["key"]) is not None])
            k = "AS GOOD AS THE CALCULATOR" if (rd[1] > -.10 and fj[0] <= csf[0] + .05) else "WORSE THAN THE CALCULATOR"
            summ["faultP"]["judges"][n] = dict(tau=tau, recall=rj, false_alarm=fj, minus_calc=rd, auc=au, klass=k)
            P(f"  {n}: recall {f3(rj)} | false alarm {f3(fj)} | judge - calculator {f3(rd)} | AUC {au:.3f} -> {k}")
    else:
        P("  no fault P traces in the input")

    P(); P("== REPRODUCTION (J06S is run 12's judge on the same traces)")
    if "J06S" in S:
        sc = S["J06S"]["scores"]
        d = [abs(sc[t["key"]] - t["judge12"]) for t in T if sc.get(t["key"]) is not None and t.get("judge12") is not None]
        share = float(np.mean([x <= 0.1 for x in d])) if d else float("nan")
        ok = bool(d) and share >= .95
        summ["reproduction"] = dict(n=len(d), share_within_0_1=share, max_abs=float(max(d)) if d else None, ok=ok)
        P(f"  |J06S - run 12's score| <= 0.1 on {share:.3f} of {len(d)} traces (max {max(d) if d else float('nan'):.3f}) -> {'REPRODUCED' if ok else 'NOT REPRODUCED (the comparison of judges still stands: all scored in this run)'}")
    else:
        summ["reproduction"] = None; P("  J06S not scored")

    P(); P("== VERDICT")
    J4 = summ["judges"].get("J4W")
    head = J4["klass"] if J4 else "J4W NOT SCORED"
    cand = next((n for n in CANDIDATES if summ["judges"].get(n, {}).get("worth_retraining")), None)
    others = [n for n in ORDER if n != "J4W" and summ["judges"].get(n, {}).get("klass") == SEES]
    summ.update(primary=head, candidate=cand, others_seeing=others)
    P(f"  PRIMARY (J4W, Qwen3-4B reading the whole working): {head}")
    P(f"  other judges that pass the check: {', '.join(others) or 'none'} (reported; five judges, so one passing by chance is possible)")
    P(f"  follow-up retraining with a judge: {'candidate judge ' + cand if cand else 'NOT JUSTIFIED by this run (no judge met the bar)'}")
    jp = summ.get("faultP", {}).get("judges", {})
    P(f"  can a judge replace the calculator on fault P (descriptive): " + (", ".join(f"{n} {v['klass']}" for n, v in jp.items()) or "not scored"))
    P(f"  generic unit-fact checker FCG (run 13's primary filter): {summ['fcg']['klass']} | {'WORTH RETRAINING' if summ['fcg']['worth_retraining'] else 'not worth retraining'}")
    P(f"  conversion-fact checker FC: {summ['fc']['klass']} | {'WORTH RETRAINING (run 13)' if summ['fc']['worth_retraining'] else 'not worth retraining'}")
    open(os.path.join(out, "report_x12b.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(out, "summary_x12b.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
