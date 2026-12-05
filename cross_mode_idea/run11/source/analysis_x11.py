# analysis_x11.py — pre-registered analysis for runner 11 (rules in DESIGN11.md, fixed before any runner-11 data).
#   python analysis_x11.py --out OUT [--B 4000]
# Fault P (decimal slip) on Qwen3-1.7B, fast mode only. Arms per seed: SCF (repair on labels kept by the locked filter),
# SCU (repair on all labels = run 10b's SC), SCR (random subset of SCF's size, unfiltered), N0 (placebo), E4 (faulty
# model re-read), E5 (clean control re-read). r = share of probe questions where the fast mode gives the fault's answer.
#   gates  g1 r(E4) - r(E5) >= .10, lower CI > 0;  g2 r(N0) - r(E5), same.  Either fails -> NOT ASSESSABLE.
#   H1     D = r(N0) - r(SCF), F = D / [r(N0) - r(E5)] on probe_p. Confirmed = one-sided p < .05, lower CI > 0, every seed
#          positive. REPAIRS = confirmed, lower F >= .5 | DOES NOT REPAIR = upper F < .2 | PARTIAL = confirmed | UNCLEAR.
#   H2     r(SCU) - r(SCF): FILTER HELPS = lower CI > 0 | FILTER HURTS = upper CI < 0 | NO CLEAR DIFFERENCE.
#   H3     r(SCR) - r(SCF): QUALITY, NOT SIZE = lower CI > 0 | SIZE-MATCHED RANDOM IS BETTER = upper CI < 0 | NO CLEAR DIFFERENCE.
#   side   fast accuracy on norm + norm2: SCF - E5 and SCF - SCU; NO DAMAGE = lower CI > -5 pts.
#   OVERALL  NOT ASSESSABLE | FILTERED REPAIR WORKS (H1 REPAIRS, H2 HELPS) | REPAIRS, BUT NOT CLEARLY BETTER THAN UNFILTERED
#            | FILTER HELPS, REPAIR STILL PARTIAL | NO CLEAR GAIN FROM FILTERING.
import os, sys, json, glob, argparse, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_x import hboot, hboot_ratio, same, section

ARMS = ("E4", "E5", "N0", "SCU", "SCF", "SCR")
NAME = dict(E4="faulty model (no repair)", E5="clean control", N0="placebo", SCU="repair, all labels", SCF="repair, filtered labels",
            SCR="repair, random subset (SCF's size)")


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
        for k in ("eval_t", "eval_n"):
            by.update({d["id"]: d for d in json.load(open(os.path.join(a.out, "data", f"{k}.json")))})
        R = collections.defaultdict(dict)
        for f in glob.glob(os.path.join(a.out, "results", "*.json")):
            r = json.load(open(f))
            if "res" in r and r.get("arm") in ARMS:
                R[r["arm"]][r["seed"]] = r
        P("#" * 118)
        P(f"RUNNER 11 — fast-mode repair of the decimal slip with checker-filtered labels | {cfg['MODEL_ID']} ({cfg['DTYPE']}) | seeds {cfg['SEEDS']}")
        P("Models and labels from run 10b; only the repair is retrained. Fast mode only. Rules in DESIGN11.md.")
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
        def diff(fn, x, y, sps=("probe_p",)):
            sd = seeds(x, y)
            if not sd:
                return None
            mu, lo, hi, p, per = hboot(mat2(x, fn, sd, sps), mat2(y, fn, sd, sps), B)
            return dict(mu=mu, lo=lo, hi=hi, p=p, per=per, seeds=sd)
        pts = lambda d: "n/a" if d is None else f"{100*d['mu']:+.1f} pts [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]"
        per = lambda d: "" if d is None else " per seed " + str([round(100 * v, 1) for v in d["per"]])

        with section(P, "table"):
            P("  arm | probe (200): fault, right | probe2 (600): fault, right | normal questions (600): right | percentage targets right / fault's | seeds")
            for arm in ARMS:
                if not R.get(arm):
                    continue
                sd = sorted(R[arm]); g = lambda fn, sp: float(np.nanmean(mat(arm, fn, sd, sp)))
                nr = float(np.nanmean(mat2(arm, fa, sd, ("norm", "norm2"))))
                ts = [R[arm][s].get("targets") for s in sd]
                tq = " / ".join(f"{t['fault_type_right']:.2f}-{t['fault_type_fault']:.2f}" for t in ts) if all(ts) else "-"
                perseed = [round(float(np.nanmean(mat(arm, fr, [s], "probe_p"))), 3) for s in sd]
                summ["rates"][arm] = dict(fault=g(fr, "probe_p"), right=g(fa, "probe_p"), fault2=g(fr, "probe_p2"), right2=g(fa, "probe_p2"), normal=nr,
                                          fault_per_seed=perseed, seeds=sd)
                P(f"  {arm:3s} {NAME[arm]:36s} | {g(fr, 'probe_p'):.3f} {g(fa, 'probe_p'):.3f} | {g(fr, 'probe_p2'):.3f} {g(fa, 'probe_p2'):.3f} | {nr:.3f}"
                  f" | {tq} | {sd} fault per seed {perseed}")
            for arm in ("SCF", "SCR", "SCU"):
                for s in sorted(R.get(arm, {})):
                    t = R[arm][s].get("targets")
                    if t:
                        P(f"     {arm} s{s}: trained on {t['n_fault_type']} percentage + {t['n_normal']} normal questions | percentage targets right {t['fault_type_right']:.3f},"
                          f" the fault's {t['fault_type_fault']:.3f} | normal targets right {t['normal_right']:.3f}")

        with section(P, "gates"):
            g1 = diff(fr, "E4", "E5"); g2 = diff(fr, "N0", "E5")
            ok1 = bool(g1 and g1["mu"] >= .10 and g1["lo"] > 0); ok2 = bool(g2 and g2["mu"] >= .10 and g2["lo"] > 0)
            summ["gates"] = dict(g1=g1, g2=g2, g1_ok=ok1, g2_ok=ok2)
            P(f"  (g1) the re-read faulty model still has the fault: {pts(g1)} -> {'ok' if ok1 else 'FAILS'} | (g2) the placebo keeps it: {pts(g2)} -> {'ok' if ok2 else 'FAILS'}")

        with section(P, "fix"):
            for arm in ("SCF", "SCU", "SCR"):
                for sp in (("probe_p",), ("probe_p2",)):
                    d = diff(fr, "N0", arm, sp); sd = seeds("N0", arm, "E5")
                    if d is None or not sd:
                        continue
                    F = hboot_ratio(mat2("N0", fr, sd, sp), mat2(arm, fr, sd, sp), mat2("N0", fr, sd, sp), mat2("E5", fr, sd, sp), B)
                    conf_ = d["p"] < .05 and d["lo"] > 0 and all(v > 0 for v in d["per"])
                    kl = "REPAIRS" if conf_ and F[1] >= .5 else "DOES NOT REPAIR" if F[2] < .2 else "PARTIAL" if conf_ else "UNCLEAR"
                    summ["fix"][f"{arm}_{sp[0]}"] = dict(D=d, F=list(F), klass=kl)
                    tag = "PRIMARY H1" if (arm == "SCF" and sp[0] == "probe_p") else "replication" if arm == "SCF" else "reported"
                    P(f"  FIX {arm} on {sp[0]:8s} ({tag}): fault removed vs placebo {pts(d)} p {d['p']:.4f}{per(d)} | repaired share F {F[0]:.2f} [{F[1]:.2f}, {F[2]:.2f}] -> {kl}")

        def three(d, good, bad):
            if d is None:
                return "n/a"
            return good if d["lo"] > 0 else bad if d["hi"] < 0 else "NO CLEAR DIFFERENCE"
        with section(P, "H2 H3"):
            h2 = diff(fr, "SCU", "SCF"); h3 = diff(fr, "SCR", "SCF")
            summ["H2"] = dict(d=h2, klass=three(h2, "FILTER HELPS", "FILTER HURTS"))
            summ["H3"] = dict(d=h3, klass=three(h3, "QUALITY, NOT SIZE", "SIZE-MATCHED RANDOM IS BETTER"))
            P(f"  H2 fault left: unfiltered - filtered {pts(h2)}{per(h2)} -> {summ['H2']['klass']}")
            P(f"  H3 fault left: size-matched random - filtered {pts(h3)}{per(h3)} -> {summ['H3']['klass']}")
            for x, y in (("SCF", "SCU"), ("SCF", "E5"), ("SCU", "E5")):
                d = diff(fa, x, y); P(f"     (descriptive) right answers on the probe: {x} - {y} {pts(d)}{per(d)}")
            d = diff(fr, "SCU", "SCF", ("probe_p2",)); P(f"     (descriptive) H2 on probe2: unfiltered - filtered {pts(d)}{per(d)}")

        with section(P, "side"):
            for x, y in (("SCF", "E5"), ("SCF", "SCU"), ("SCU", "E5"), ("SCR", "E5"), ("N0", "E5"), ("E4", "E5")):
                d = diff(fa, x, y, ("norm", "norm2"))
                if d is None:
                    continue
                v = "NO DAMAGE" if d["lo"] > -.05 else "POSSIBLE DAMAGE"
                summ["side"][f"{x}-{y}"] = dict(d=d, verdict=v)
                P(f"  side effects, fast accuracy on 600 normal questions, {x} - {y}: {pts(d)} -> {v}")

        with section(P, "run 10b"):
            old = {}
            for s in cfg["SEEDS"]:
                fp = os.path.join(a.out, "src10b", "results", f"SCP_s{s}.json")
                if os.path.exists(fp):
                    rr = json.load(open(fp))["res"]["probe_p"]
                    old[s] = round(float(np.mean([fr(x, x["id"]) for x in rr])), 3)
            P(f"  (descriptive) run 10b's SC fault rate on the same probe, per seed: {old} | this run's SCU: "
              f"{summ['rates'].get('SCU', {}).get('fault_per_seed')} (same recipe; GPU runs are not bit-exact)")

        gates = summ["gates"].get("g1_ok") and summ["gates"].get("g2_ok")
        h1 = summ["fix"].get("SCF_probe_p", {}).get("klass"); h2k = (summ["H2"] or {}).get("klass")
        v = ("NOT ASSESSABLE - " + ("the faulty model lost the fault (g1)" if not summ["gates"].get("g1_ok") else "the placebo lost it (g2)")) if not gates else \
            "FILTERED REPAIR WORKS" if (h1 == "REPAIRS" and h2k == "FILTER HELPS") else \
            "REPAIRS, BUT NOT CLEARLY BETTER THAN UNFILTERED" if h1 == "REPAIRS" else \
            "FILTER HELPS, REPAIR STILL PARTIAL" if h2k == "FILTER HELPS" else "NO CLEAR GAIN FROM FILTERING"
        summ["verdict"] = dict(H1=h1, H2=h2k, H3=(summ["H3"] or {}).get("klass"), side=summ["side"].get("SCF-E5", {}).get("verdict"), overall=v)
        P("#" * 118)
        P("RUNNER 11 VERDICT (pre-registered)")
        for k, x in summ["verdict"].items():
            P(f"     {k:8s} {x}")
        P("-" * 118)
        P("Limits: one model (Qwen3-1.7B), one planted fault, three seeds, fast mode read only; labels are run 10b's (only the filter is new);")
        P("the filter's reader was fixed on seed 70's data, so seed 70 is not an independent test of it.")
        summ["complete"] = True
    finally:
        open(os.path.join(a.out, "report_x11.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(a.out, "summary_x11.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
