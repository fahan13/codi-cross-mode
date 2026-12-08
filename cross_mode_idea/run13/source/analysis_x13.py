# analysis_x13.py — pre-registered analysis for runner 13 (rules in DESIGN13.md, fixed before any runner-13 data).
#   python analysis_x11.py --out OUT [--B 4000]
# Fault U (unit slip: 12 -> 10, 60 -> 100) on Qwen3-1.7B, fast mode only. Arms per seed: SCF (repair on run 12's labels kept by
# the calculator AND the conversion-fact checker FC), SCA (calculator only = run 12's SCA), SCR (random subset of SCA with
# SCF's size), N0 (placebo), E4 (faulty model re-read), E5 (clean control re-read). r = share of probe questions where the fast mode gives the fault's answer.
#   gates  g1 r(E4) - r(E5) >= .10, lower CI > 0;  g2 r(N0) - r(E5), same.  Either fails -> NOT ASSESSABLE.
#   H1     D = r(N0) - r(SCF), F = D / [r(N0) - r(E5)] on probe_u. Confirmed = one-sided p < .05, lower CI > 0, every seed
#          positive. REPAIRS = confirmed, lower F >= .5 | DOES NOT REPAIR = upper F < .2 | PARTIAL = confirmed | UNCLEAR.
#   H2     r(SCA) - r(SCF): FILTER HELPS = lower CI > 0 | FILTER HURTS = upper CI < 0 | NO CLEAR DIFFERENCE.
#   H3     r(SCR) - r(SCF): QUALITY, NOT SIZE = lower CI > 0 | SIZE-MATCHED RANDOM IS BETTER = upper CI < 0 | NO CLEAR DIFFERENCE.
#   side   fast accuracy on norm + norm2: SCF - E5 and SCF - SCA; NO DAMAGE = lower CI > -5 pts.
#   OVERALL  NOT ASSESSABLE | FILTERED REPAIR WORKS (H1 REPAIRS, H2 HELPS) | REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE
#            | FILTER HELPS, REPAIR STILL PARTIAL | NO CLEAR GAIN FROM FILTERING.
import os, sys, json, glob, argparse, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_x import hboot, hboot_ratio, same, section
import factcheck12b as FC, selffact13 as SF

ARMS = ("E4", "E5", "N0", "SCA", "SCF", "SCN", "SCB", "SCR")
NAME = dict(E4="faulty model (no repair)", E5="clean control", N0="placebo", SCA="repair, calculator-filtered labels", SCF="repair, calc + generic unit facts", SCN="repair, calc + narrow facts (12, 60)", SCB="repair, calc + model's own bare facts",
            SCR="repair, random subset of SCA (SCF's size)")


def eq(a, b):
    return a is not None and b is not None and same(float(a), float(b))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args(); B = a.B
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    summ = dict(rates={}, gates={}, fix={}, H2=None, H3=None, side={}, verdict=None, complete=False)
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        by = {}
        for k in ("probe_u", "probe_u2", "eval_n12"):
            by.update({d["id"]: d for d in json.load(open(os.path.join(a.out, "data", f"{k}.json")))})
        R = collections.defaultdict(dict)
        for f in glob.glob(os.path.join(a.out, "results", "*.json")):
            r = json.load(open(f))
            if "res" in r and r.get("arm") in ARMS:
                R[r["arm"]][r["seed"]] = r
        P("#" * 118)
        P(f"RUNNER 13 — fast-mode repair of the unit slip with labels filtered by a conversion-fact checker | {cfg['MODEL_ID']} ({cfg['DTYPE']}) | seeds {cfg['SEEDS']}")
        P("Models and labels from run 12; only the repair is retrained. Fast mode only. Rules in DESIGN13.md.")
        P("#" * 118)
        P("  jobs found: " + ", ".join(f"{x} {sorted(R[x])}" for x in ARMS))
        fr = lambda x, i: eq(x["fast"], by[i]["sig"])
        fa = lambda x, i: eq(x["fast"], by[i]["gold"])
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
            P("  arm | probe_u (200): fault, right | probe_u2: fault, right | normal questions (600): right | unit targets right / fault's | seeds")
            for arm in ARMS:
                if not R.get(arm):
                    continue
                sd = sorted(R[arm]); g = lambda fn, sp: float(np.nanmean(mat(arm, fn, sd, sp)))
                nr = float(np.nanmean(mat2(arm, fa, sd, ("norm", "norm2"))))
                ts = [R[arm][s].get("targets") for s in sd]
                tq = " / ".join(f"{t['fault_type_right']:.2f}-{t['fault_type_fault']:.2f}" for t in ts) if all(ts) else "-"
                perseed = [round(float(np.nanmean(mat(arm, fr, [s], "probe_u"))), 3) for s in sd]
                summ["rates"][arm] = dict(fault=g(fr, "probe_u"), right=g(fa, "probe_u"), fault2=g(fr, "probe_u2"), right2=g(fa, "probe_u2"), normal=nr,
                                          fault_per_seed=perseed, seeds=sd)
                P(f"  {arm:3s} {NAME[arm]:36s} | {g(fr, 'probe_u'):.3f} {g(fa, 'probe_u'):.3f} | {g(fr, 'probe_u2'):.3f} {g(fa, 'probe_u2'):.3f} | {nr:.3f}"
                  f" | {tq} | {sd} fault per seed {perseed}")
            for arm in ("SCF", "SCN", "SCB", "SCR", "SCA"):
                for s in sorted(R.get(arm, {})):
                    t = R[arm][s].get("targets")
                    if t:
                        P(f"     {arm} s{s}: trained on {t['n_fault_type']} unit + {t['n_normal']} normal questions | unit targets right {t['fault_type_right']:.3f},"
                          f" the fault's {t['fault_type_fault']:.3f} | normal targets right {t['normal_right']:.3f}")

        with section(P, "gates"):
            g1 = diff(fr, "E4", "E5"); g2 = diff(fr, "N0", "E5")
            ok1 = bool(g1 and g1["mu"] >= .10 and g1["lo"] > 0); ok2 = bool(g2 and g2["mu"] >= .10 and g2["lo"] > 0)
            summ["gates"] = dict(g1=g1, g2=g2, g1_ok=ok1, g2_ok=ok2)
            P(f"  (g1) the re-read faulty model still has the fault: {pts(g1)} -> {'ok' if ok1 else 'FAILS'} | (g2) the placebo keeps it: {pts(g2)} -> {'ok' if ok2 else 'FAILS'}")

        with section(P, "fix"):
            for arm in ("SCF", "SCN", "SCB", "SCA", "SCR"):
                for sp in (("probe_u",), ("probe_u2",)):
                    d = diff(fr, "N0", arm, sp); sd = seeds("N0", arm, "E5")
                    if d is None or not sd:
                        continue
                    F = hboot_ratio(mat2("N0", fr, sd, sp), mat2(arm, fr, sd, sp), mat2("N0", fr, sd, sp), mat2("E5", fr, sd, sp), B)
                    conf_ = d["p"] < .05 and d["lo"] > 0 and all(v > 0 for v in d["per"])
                    kl = "REPAIRS" if conf_ and F[1] >= .5 else "DOES NOT REPAIR" if F[2] < .2 else "PARTIAL" if conf_ else "UNCLEAR"
                    summ["fix"][f"{arm}_{sp[0]}"] = dict(D=d, F=list(F), klass=kl)
                    tag = "PRIMARY H1" if (arm == "SCF" and sp[0] == "probe_u") else "replication" if arm == "SCF" else "reported"
                    P(f"  FIX {arm} on {sp[0]:8s} ({tag}): fault removed vs placebo {pts(d)} p {d['p']:.4f}{per(d)} | repaired share F {F[0]:.2f} [{F[1]:.2f}, {F[2]:.2f}] -> {kl}")

        def three(d, good, bad):
            if d is None:
                return "n/a"
            return good if d["lo"] > 0 else bad if d["hi"] < 0 else "NO CLEAR DIFFERENCE"
        with section(P, "H2 H3"):
            h2 = diff(fr, "SCA", "SCF"); h3 = diff(fr, "SCR", "SCF")
            summ["H2"] = dict(d=h2, klass=three(h2, "FILTER HELPS", "FILTER HURTS"))
            summ["H3"] = dict(d=h3, klass=three(h3, "QUALITY, NOT SIZE", "SIZE-MATCHED RANDOM IS BETTER"))
            P(f"  H2 fault left: calculator only - calculator + facts {pts(h2)}{per(h2)} -> {summ['H2']['klass']}")
            P(f"  H3 fault left: size-matched random - filtered {pts(h3)}{per(h3)} -> {summ['H3']['klass']}")
            for x, y in (("SCF", "SCA"), ("SCF", "E5"), ("SCA", "E5")):
                d = diff(fa, x, y); P(f"     (descriptive) right answers on the probe: {x} - {y} {pts(d)}{per(d)}")
            d = diff(fr, "SCA", "SCF", ("probe_u2",)); P(f"     (descriptive) H2 on probe2: calculator only - calculator + facts {pts(d)}{per(d)}")

        with section(P, "side"):
            for x, y in (("SCF", "E5"), ("SCF", "SCA"), ("SCA", "E5"), ("SCR", "E5"), ("N0", "E5"), ("E4", "E5")):
                d = diff(fa, x, y, ("norm", "norm2"))
                if d is None:
                    continue
                v = "NO DAMAGE" if d["lo"] > -.05 else "POSSIBLE DAMAGE"
                summ["side"][f"{x}-{y}"] = dict(d=d, verdict=v)
                P(f"  side effects, fast accuracy on 600 normal questions, {x} - {y}: {pts(d)} -> {v}")

        with section(P, "self-facts"):
            P("  The model's own answers to bare unit questions (majority of 3 phrasings; None = no answer given twice). true = the generic table.")
            TRUE = {SF.entry_key(i): float(f[0]) for i, f in enumerate(x[2] for x in FC.GENERIC)}
            BF = {}
            for f in glob.glob(os.path.join(a.out, "results", "BF[45]_s*.json")):
                r = json.load(open(f)); BF[(r["arm"], r["seed"])] = r
            summ["self_facts"] = {}
            KEY = ("dozen>items", "foot>inch", "year>month", "hour>minute", "minute>second")
            for (arm, sd) in sorted(BF):
                r = BF[(arm, sd)]; Tt, Tf = r["table_think"], r["table_fast"]
                okt = sum(Tt.get(e) is not None and same(Tt[e], TRUE[e]) for e in TRUE); okf = sum(Tf.get(e) is not None and same(Tf[e], TRUE[e]) for e in TRUE)
                summ["self_facts"][f"{arm}_s{sd}"] = dict(think=Tt, fast=Tf, true_think=okt, true_fast=okf)
                P(f"  {arm}_s{sd} ({'faulty' if arm == 'BF4' else 'clean'}): true facts given, thinking {okt}/{len(TRUE)}, fast {okf}/{len(TRUE)} | "
                  + ", ".join(f"{e} think {Tt.get(e)} fast {Tf.get(e)}" for e in KEY))
            # FB as a check, on run 12's own traces: the faulty model's fault traces vs the clean control's, each read with its own model's facts
            by12 = {}
            for k in ("probe_u",):
                by12.update({d["id"]: d for d in json.load(open(os.path.join(a.out, "data", f"{k}.json")))})
            fl, fa_ = [], []
            for sd in cfg["SEEDS"]:
                for arm, who, dest in (("A4U", "BF4", fl), ("A5U", "BF5", fa_)):
                    fp = os.path.join(a.out, "src12", "results", f"{arm}_s{sd}.json")
                    if (who, sd) not in BF or not os.path.exists(fp):
                        continue
                    T = BF[(who, sd)]["table_think"]
                    rows = json.load(open(fp))["res"]["probe_u"]
                    if arm == "A4U":
                        rows = [x for x in rows if eq(x.get("think"), by12[x["id"]]["sig"])]
                    dest.append([float(SF.flag(by12[x["id"]]["q"], x.get("tx"), T)) for x in rows])
            if fl and fa_:
                from analysis_x12b_lite import hb_lists
                rc, fc = hb_lists(fl, B), hb_lists(fa_, B)
                summ["self_check"] = dict(recall=rc, false_alarm=fc, n_fault=sum(len(x) for x in fl))
                P(f"  FB as a check on run 12's traces: recall on the faulty model's fault traces {rc[0]:.3f} [{rc[1]:.3f}, {rc[2]:.3f}] (n={summ['self_check']['n_fault']}) | "
                  f"false alarm on the clean control's traces {fc[0]:.3f} [{fc[1]:.3f}, {fc[2]:.3f}]")
            for sd in sorted(R.get("SCB", {})):
                t = R["SCB"][sd].get("targets")
                if t:
                    P(f"  SCB s{sd}: kept {t['n_fault_type']} unit labels, right {t['fault_type_right']:.3f}, the fault's {t['fault_type_fault']:.3f}")

        with section(P, "run 12"):
            old = {}
            for arm in ("SCA", "SCJ", "N0"):
                old[arm] = {}
                for sd in cfg["SEEDS"]:
                    fp = os.path.join(a.out, "src12", "results", f"{arm}_s{sd}.json")
                    if os.path.exists(fp):
                        rr = json.load(open(fp))["res"]["probe_u"]
                        old[arm][sd] = round(float(np.mean([fr(x, x["id"]) for x in rr])), 3)
            P(f"  (descriptive) run 12's fault rates on the same probe, per seed: {old} | this run's SCA: "
              f"{summ['rates'].get('SCA', {}).get('fault_per_seed')}, N0: {summ['rates'].get('N0', {}).get('fault_per_seed')} (same recipe; GPU runs are not bit-exact)")

        gates = summ["gates"].get("g1_ok") and summ["gates"].get("g2_ok")
        h1 = summ["fix"].get("SCF_probe_u", {}).get("klass"); h2k = (summ["H2"] or {}).get("klass")
        v = ("NOT ASSESSABLE - " + ("the faulty model lost the fault (g1)" if not summ["gates"].get("g1_ok") else "the placebo lost it (g2)")) if not gates else \
            "FILTERED REPAIR WORKS" if (h1 == "REPAIRS" and h2k == "FILTER HELPS") else \
            "REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE" if h1 == "REPAIRS" else \
            "FILTER HELPS, REPAIR STILL PARTIAL" if h2k == "FILTER HELPS" else "NO CLEAR GAIN FROM FILTERING"
        summ["verdict"] = dict(H1=h1, H2=h2k, H3=(summ["H3"] or {}).get("klass"), side=summ["side"].get("SCF-E5", {}).get("verdict"), overall=v,
                               SCB_own_facts=summ["fix"].get("SCB_probe_u", {}).get("klass"), SCN_narrow_facts=summ["fix"].get("SCN_probe_u", {}).get("klass"))
        P("#" * 118)
        P("RUNNER 13 VERDICT (pre-registered)")
        for k, x in summ["verdict"].items():
            P(f"     {k:8s} {x}")
        P("-" * 118)
        P("Limits: one model (Qwen3-1.7B), one planted fault, three seeds, fast mode read only; labels are run 12's (only the filter is new);")
        P("the fact checker knows only the conversions in its table (12 and 60); it covers this fault class, as the calculator covers arithmetic.")
        summ["complete"] = True
    finally:
        open(os.path.join(a.out, "report_x13.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(a.out, "summary_x13.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
