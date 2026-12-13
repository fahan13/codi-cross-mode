# analysis_x14.py — pre-registered analysis for runner 14 (rules in DESIGN14.md, fixed before any runner-14 data).
#   python analysis_x14.py --out OUT [--B 4000]
# r = share of probe questions where the fast mode gives the fault's answer. Primary set: the by-60 questions of probe_u + probe_u2.
#   gates  gF r(E4)-r(E5), gB r(A4UB)-r(E5), gP r(N0)-r(E5) and r(N0B)-r(E5): each >= .10 with lower CI > 0;
#          gT recipe B's thinking shows working on >= STOP_WORKING_MIN of normal questions on >= 2 of 3 seeds
#          gM hour>minute in thinking: BF4B not 60 on >= 2 seeds AND BF4 is 60 on >= 2 seeds
#   H1     Delta = F(SCF vs N0) - F(XLB vs N0B), F = [r(placebo) - r(repair)] / [r(placebo) - r(E5)]
#          RULE SUPPORTED = lower CI > 0, Delta >= .25, > 0 on every seed | RULE NOT SUPPORTED = upper CI < .10 | UNCLEAR
#   H2     Delta3 with SCF3 / XLB3: GAP REMAINS AT 300 STEPS = lower CI > 0 | GAP CLOSES = upper CI < .10 | UNCLEAR
#          plus F(XLB3)-F(XLB) and, on by-12, F(SCF3)-F(SCF): MORE STEPS HELP = lower CI > 0 | NO CLEAR GAIN
#   H3     SCFB vs N0B on probe_u (all unit questions): run 13's H1 classes
#   side   fast accuracy on norm + norm2: XLB - E5, SCF - E5; NO DAMAGE = lower CI > -5 pts
import os, sys, json, glob, argparse, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_x import hboot, hboot_ratio, same, section

ARMS = ("E4", "E5", "N0", "SCF", "SCF3", "A4UB", "N0B", "XLB", "XLB3", "SCFB")
NAME = dict(E4="recipe F, no repair", E5="clean control", N0="placebo on F", SCF="repair F, run 13's labels", SCF3="repair F, 300 steps",
            A4UB="recipe B, no repair", N0B="placebo on B", XLB="repair B, SAME labels as SCF", XLB3="repair B, 300 steps", SCFB="repair B, its own filtered labels")
FACTS = ("hour>minute", "minute>second", "dozen>items", "foot>inch", "year>month")


def eq(a, b):
    return a is not None and b is not None and same(float(a), float(b))


def boot_dF(M, B, seed=2):
    """M: dict of [seeds, items] arrays N1, R1, N2, R2, E (same seeds, same items). Delta = F1 - F2 with
    F = mean(N - R) / mean(N - E); hierarchical bootstrap. Returns point, lo, hi, per-seed points."""
    rng = np.random.default_rng(seed)
    ok = ~np.any([np.isnan(v).any(0) for v in M.values()], axis=0)
    A = {k: v[:, ok] for k, v in M.items()}
    ns, ni = A["E"].shape
    if ns == 0 or ni == 0:
        return float("nan"), float("nan"), float("nan"), []
    def F(sub):
        d1 = (sub["N1"] - sub["E"]).mean(); d2 = (sub["N2"] - sub["E"]).mean()
        if abs(d1) < 1e-9 or abs(d2) < 1e-9:
            return np.nan
        return (sub["N1"] - sub["R1"]).mean() / d1 - (sub["N2"] - sub["R2"]).mean() / d2
    bs = []
    for _ in range(B):
        si = rng.integers(0, ns, ns); ii = rng.integers(0, ni, ni)
        bs.append(F({k: v[np.ix_(si, ii)] for k, v in A.items()}))
    bs = np.array(bs); bs = bs[~np.isnan(bs)]
    lo, hi = np.percentile(bs, [2.5, 97.5]) if len(bs) else (np.nan, np.nan)
    per = [float(F({k: v[[i]] for k, v in A.items()})) for i in range(ns)]
    return float(F(A)), float(lo), float(hi), per


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args(); B = a.B
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    summ = dict(rates={}, gates={}, H1=None, H2={}, H3=None, side={}, facts={}, verdict=None, complete=False)
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        by = {}
        for k in ("probe_u", "probe_u2", "eval_n12"):
            by.update({d["id"]: d for d in json.load(open(os.path.join(a.out, "data", f"{k}.json")))})
        R = collections.defaultdict(dict); BF = collections.defaultdict(dict)
        for f in sorted(glob.glob(os.path.join(a.out, "results", "*.json"))):
            r = json.load(open(f))
            if "res" in r and r.get("arm") in ARMS:
                R[r["arm"]][r["seed"]] = r
            if r.get("arm") in ("BF4", "BF4B", "BF5"):
                BF[r["arm"]][r["seed"]] = r
        P("#" * 118)
        P(f"RUNNER 14 — does the repair fail when the thinking mode also holds the wrong fact? | {cfg['MODEL_ID']} ({cfg['DTYPE']}) | seeds {cfg['SEEDS']}")
        P("Fault U (12 -> 10, 60 -> 100). Recipe F = run 12's A4U; recipe B = the same + wrong-fact thinking traces. Same labels for both repairs. Rules in DESIGN14.md.")
        P("#" * 118)
        P("  jobs found: " + ", ".join(f"{x} {sorted(R[x])}" for x in ARMS) + " | " + ", ".join(f"{x} {sorted(BF[x])}" for x in ("BF4", "BF4B", "BF5")))
        fr = lambda x, i: eq(x["fast"], by[i]["sig"])
        fa = lambda x, i: eq(x["fast"], by[i]["gold"])
        U = ("probe_u", "probe_u2")
        cls = lambda c: (lambda i: by[i].get("conv") == c)
        def mat(arm, fn, seeds, sps, keep=None):
            out = []
            for s in seeds:
                row = []
                for sp in sps:
                    m = {x["id"]: x for x in R[arm][s]["res"][sp]}
                    ids = [x["id"] for x in R[arm][seeds[0]]["res"][sp]]
                    row += [float(fn(m[i], i)) if i in m else np.nan for i in ids if keep is None or keep(i)]
                out.append(row)
            return np.array(out, dtype=float)
        seeds = lambda *arms: sorted(set.intersection(*[set(R[x]) for x in arms])) if all(R.get(x) for x in arms) else []
        def diff(x, y, fn=fr, sps=U, keep=cls(60)):
            sd = seeds(x, y)
            if not sd:
                return None
            mu, lo, hi, p, per = hboot(mat(x, fn, sd, sps, keep), mat(y, fn, sd, sps, keep), B)
            return dict(mu=mu, lo=lo, hi=hi, p=p, per=per, seeds=sd)
        pts = lambda d: "n/a" if d is None else f"{100*d['mu']:+.1f} pts [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]"
        def dF(n1, r1, n2, r2, keep=cls(60)):
            sd = seeds(n1, r1, n2, r2, "E5")
            if not sd:
                return None
            Mx = dict(N1=mat(n1, fr, sd, U, keep), R1=mat(r1, fr, sd, U, keep), N2=mat(n2, fr, sd, U, keep), R2=mat(r2, fr, sd, U, keep), E=mat("E5", fr, sd, U, keep))
            mu, lo, hi, per = boot_dF(Mx, B)
            return dict(mu=mu, lo=lo, hi=hi, per=per, seeds=sd)
        def Fr(n, r, keep=cls(60), sps=U):
            sd = seeds(n, r, "E5")
            if not sd:
                return None
            return list(hboot_ratio(mat(n, fr, sd, sps, keep), mat(r, fr, sd, sps, keep), mat(n, fr, sd, sps, keep), mat("E5", fr, sd, sps, keep), B))
        fF = lambda f: "n/a" if f is None else f"{f[0]:.2f} [{f[1]:.2f}, {f[2]:.2f}]"

        with section(P, "table"):
            P("  arm | by-60 fault | by-12 fault | all unit fault, right | normal right | seeds | unit targets right-fault's per seed")
            for arm in ARMS:
                if not R.get(arm):
                    continue
                sd = sorted(R[arm]); g = lambda fn, keep: float(np.nanmean(mat(arm, fn, sd, U, keep)))
                nr = float(np.nanmean(mat(arm, fa, sd, ("norm", "norm2"))))
                ts = [R[arm][s].get("targets") for s in sd]
                tq = " / ".join(f"{t['fault_type_right']:.2f}-{t['fault_type_fault']:.2f}" for t in ts) if all(ts) else "-"
                per60 = [round(float(np.nanmean(mat(arm, fr, [s], U, cls(60)))), 3) for s in sd]
                summ["rates"][arm] = dict(fault60=g(fr, cls(60)), fault12=g(fr, cls(12)), fault=g(fr, None), right=g(fa, None), normal=nr, fault60_per_seed=per60, seeds=sd)
                P(f"  {arm:4s} {NAME[arm]:34s} | {g(fr, cls(60)):.3f} | {g(fr, cls(12)):.3f} | {g(fr, None):.3f} {g(fa, None):.3f} | {nr:.3f} | {sd} | {tq}")
            for arm in ("A4UB",):
                for s in sorted(R.get(arm, {})):
                    r = R[arm][s]
                    P(f"     A4UB s{s}: thinking shows working on {r.get('norm_working')} of normal questions | probe thinking states a wrong conversion "
                      f"{r.get('probe_states_wrong_fact')} | wrong-fact traces {r.get('n_wrong_traces')}")

        with section(P, "facts"):
            P("  the model's own answers to bare unit questions (majority of 3 phrasings; None = no answer given twice)")
            for who in ("BF4", "BF4B", "BF5"):
                for s in sorted(BF[who]):
                    Tt, Tf = BF[who][s]["table_think"], BF[who][s]["table_fast"]
                    summ["facts"][f"{who}_s{s}"] = dict(think={f: Tt.get(f) for f in FACTS}, fast={f: Tf.get(f) for f in FACTS})
                    P(f"  {who}_s{s}: " + ", ".join(f"{f} think {Tt.get(f)} fast {Tf.get(f)}" for f in FACTS))

        with section(P, "gates"):
            gF, gB, gP1, gP2 = diff("E4", "E5"), diff("A4UB", "E5"), diff("N0", "E5"), diff("N0B", "E5")
            okd = lambda d: bool(d and d["mu"] >= .10 and d["lo"] > 0)
            hw = [R["A4UB"][s].get("norm_working") for s in sorted(R.get("A4UB", {}))]
            okT = sum(h is not None and h >= cfg["STOP_WORKING_MIN"] for h in hw) >= 2
            hB = [BF["BF4B"][s]["table_think"].get("hour>minute") for s in sorted(BF["BF4B"])]
            hF = [BF["BF4"][s]["table_think"].get("hour>minute") for s in sorted(BF["BF4"])]
            okM = sum(h is None or not same(float(h), 60.0) for h in hB) >= 2 and sum(h is not None and same(float(h), 60.0) for h in hF) >= 2 if hB and hF else False
            summ["gates"] = dict(gF=gF, gB=gB, gP_F=gP1, gP_B=gP2, gT=hw, gM=dict(BF4B=hB, BF4=hF), ok=dict(gF=okd(gF), gB=okd(gB), gP=okd(gP1) and okd(gP2), gT=okT, gM=okM))
            P(f"  (gF) recipe F has the fault (by-60): {pts(gF)} -> {'ok' if okd(gF) else 'FAILS'} | (gB) recipe B: {pts(gB)} -> {'ok' if okd(gB) else 'FAILS'}")
            P(f"  (gP) placebos keep it: F {pts(gP1)}, B {pts(gP2)} -> {'ok' if okd(gP1) and okd(gP2) else 'FAILS'} | (gT) B's thinking shows working {hw} -> {'ok' if okT else 'FAILS'}")
            P(f"  (gM) hour>minute in thinking: recipe B {hB} (should not be 60), recipe F {hF} (should be 60) -> {'ok' if okM else 'MANIPULATION FAILED'}")

        with section(P, "H1"):
            h1 = dF("N0", "SCF", "N0B", "XLB")
            raw = diff("XLB", "SCF")
            f1, f2 = Fr("N0", "SCF"), Fr("N0B", "XLB")
            k1 = "n/a" if h1 is None else ("RULE SUPPORTED" if h1["lo"] > 0 and h1["mu"] >= .25 and all(v > 0 for v in h1["per"])
                                           else "RULE NOT SUPPORTED" if h1["hi"] < .10 else "UNCLEAR")
            summ["H1"] = dict(delta=h1, raw=raw, F_F=f1, F_B=f2, klass=k1)
            P(f"  by-60 repaired share: recipe F (SCF vs N0) {fF(f1)} | recipe B (XLB vs N0B, same labels) {fF(f2)}")
            if h1:
                P(f"  (H1) Delta = F_F - F_B: {h1['mu']:+.2f} [{h1['lo']:+.2f}, {h1['hi']:+.2f}] per seed {[round(v, 2) for v in h1['per']]} -> {k1}")
            P(f"       fault left, XLB - SCF (by-60): {pts(raw)}")

        with section(P, "H2"):
            h2 = dF("N0", "SCF3", "N0B", "XLB3")
            k2 = "n/a" if h2 is None else ("GAP REMAINS AT 300 STEPS" if h2["lo"] > 0 else "GAP CLOSES" if h2["hi"] < .10 else "UNCLEAR")
            summ["H2"]["delta3"] = dict(d=h2, klass=k2)
            if h2:
                P(f"  (H2) Delta3 (300 steps): {h2['mu']:+.2f} [{h2['lo']:+.2f}, {h2['hi']:+.2f}] per seed {[round(v, 2) for v in h2['per']]} -> {k2}")
            for nm, n, r1, r3, keep in (("recipe B by-60", "N0B", "XLB", "XLB3", cls(60)), ("recipe F by-12", "N0", "SCF", "SCF3", cls(12)),
                                       ("recipe F by-60", "N0", "SCF", "SCF3", cls(60)), ("recipe B by-12", "N0B", "XLB", "XLB3", cls(12))):
                sd = seeds(n, r1, r3, "E5")
                if not sd:
                    continue
                mu, lo, hi, per = boot_dF(dict(N1=mat(n, fr, sd, U, keep), R1=mat(r3, fr, sd, U, keep), N2=mat(n, fr, sd, U, keep), R2=mat(r1, fr, sd, U, keep),
                                               E=mat("E5", fr, sd, U, keep)), B)
                k = "MORE STEPS HELP" if lo > 0 else "NO CLEAR GAIN"
                summ["H2"][nm] = dict(mu=mu, lo=lo, hi=hi, per=per, klass=k, F100=Fr(n, r1, keep), F300=Fr(n, r3, keep))
                tag = "pre-registered" if nm in ("recipe B by-60", "recipe F by-12") else "reported"
                P(f"  {nm} ({tag}): F at 100 steps {fF(Fr(n, r1, keep))}, at 300 {fF(Fr(n, r3, keep))}; gain {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] -> {k}")

        with section(P, "by-12 and all"):
            for nm, keep in (("by-12", cls(12)), ("all unit", None)):
                P(f"  {nm}: repaired share F {fF(Fr('N0', 'SCF', keep))} vs B (same labels) {fF(Fr('N0B', 'XLB', keep))}; Delta "
                  + ("n/a" if not dF("N0", "SCF", "N0B", "XLB", keep) else (lambda d: f"{d['mu']:+.2f} [{d['lo']:+.2f}, {d['hi']:+.2f}]")(dF("N0", "SCF", "N0B", "XLB", keep))))

        with section(P, "H3"):
            d = diff("N0B", "SCFB", sps=("probe_u",), keep=None); sd = seeds("N0B", "SCFB", "E5")
            if d and sd:
                F = Fr("N0B", "SCFB", None, ("probe_u",))
                conf_ = d["p"] < .05 and d["lo"] > 0 and all(v > 0 for v in d["per"])
                kl = "REPAIRS" if conf_ and F[1] >= .5 else "DOES NOT REPAIR" if F[2] < .2 else "PARTIAL" if conf_ else "UNCLEAR"
                summ["H3"] = dict(D=d, F=F, klass=kl)
                P(f"  (H3) the tool as is on recipe B (SCFB vs N0B, probe_u, all unit): {pts(d)} | F {fF(F)} -> {kl}")
                for s in sorted(R["SCFB"]):
                    t = R["SCFB"][s]["targets"]
                    P(f"     SCFB s{s}: kept {t['n_fault_type']} unit labels (right {t['fault_type_right']:.3f}, the fault's {t['fault_type_fault']:.3f})")

        with section(P, "side effects"):
            for x in ("XLB", "SCF"):
                d = diff(x, "E5", fn=fa, sps=("norm", "norm2"), keep=None)
                k = "n/a" if d is None else ("NO DAMAGE" if d["lo"] > -.05 else "POSSIBLE DAMAGE")
                summ["side"][x] = dict(d=d, klass=k)
                P(f"  fast accuracy on normal questions, {x} - E5: {pts(d)} -> {k}")

        with section(P, "verdict"):
            ok = summ["gates"]["ok"]
            if not (ok["gF"] and ok["gB"] and ok["gP"] and ok["gT"]):
                v = "NOT ASSESSABLE"
            elif not ok["gM"]:
                v = "MANIPULATION FAILED (H1 descriptive only)"
            else:
                k1 = summ["H1"]["klass"]; k2 = summ["H2"]["delta3"]["klass"]
                v = k1 + " | " + k2
                if k1 == "RULE SUPPORTED" and k2 == "GAP REMAINS AT 300 STEPS":
                    v += " -> repair works only where the thinking mode keeps the true fact, and training longer does not change that"
                elif k1 == "RULE SUPPORTED" and k2 == "GAP CLOSES":
                    v += " -> with the fact in both modes the repair is slower, not blocked"
                elif k1 == "RULE NOT SUPPORTED":
                    v += " -> the stored fact does not block the repair; run 13's by-12 gap has another cause"
            summ["verdict"] = v
            P(f"  RUNNER 14 VERDICT: {v}")
            if summ.get("H3"):
                P(f"  (H3, secondary) the tool as is on recipe B: {summ['H3']['klass']}")
        summ["complete"] = all(len(R[x]) == len(cfg["SEEDS"]) for x in ARMS)
    except Exception as e:
        import traceback
        P(f"!! analysis error (partial report above is still valid): {type(e).__name__}: {e}")
        P(traceback.format_exc()[-1500:])
    finally:
        json.dump(summ, open(os.path.join(a.out, "summary_x14.json"), "w"), indent=1, default=float)
        open(os.path.join(a.out, "report_x14.txt"), "w").write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
