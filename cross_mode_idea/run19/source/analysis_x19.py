# analysis_x19.py — the pre-registered analysis of runner 19 (G3b, the blind test re-run). Rules in DESIGN19.md.
#
# G3b (written after run 18 came back NOT TESTABLE, before the G3b draw): the PRIMARY measure is the FAULT SHARE sh = fault / (fault + right)
# of the fast mode's answers on the probe-shape questions (run 18: the probe shapes are hard, clean right 0.09-0.46, so absolute fault
# rates are capped). A cell is planted if sh(planted) - sh(clean) >= 0.40, fault(planted) - fault(clean) >= 0.10 and both the planted and
# the placebo model give >= 20 fault-or-right answers; a fact is testable if >= 2 of 3 seeds are planted; >= 3 testable facts needed.
# F_sh = (sh(placebo) - sh(tool)) / (sh(placebo) - sh(clean)), shares pooled over seeds (ratio of sums); clipped to [0, 1]; a tool with
# no fault-or-right answers gets F_sh 0; a fact whose placebo-clean share gap is < 0.05 gets F_sh NaN, counted as 0 when pooling.
# PASS: pooled F_sh (testable) 2.5% quantile >= 0.6; >= 3 facts F_sh >= 0.7 (untestable = no); right-answer recovery pooled >= 0.5 with
# 2.5% quantile >= 0.25 and >= 3 testable facts >= 0.3; fast normal-question accuracy drop <= 2 pts on each model; natural F >= 0.5 where
# natural questions were planted. The gate G17 and the absolute-rate F are REPORTED, not part of PASS. Secondary: spec-in-prompt
# baseline (F_sh of the planted model with the spec in the prompt), collateral damage to undrawn spec facts.
# (Below: runner 18's description, still true for the absolute-rate F that is now secondary.)
#   python analysis_x19.py --out OUT [--B 4000]
#
# Fault rate r = share of the FAST mode's answers equal to the planted fact's wrong answer (sig), on the fact's held-out probe-shape
# questions (probe_u + probe_u2, 300 per fact) or on its natural GSM8K-Aug questions (if >= 40). Repaired share of a fact:
# F = (r(placebo) - r(tool)) / (r(placebo) - r(clean)), rates averaged over seeds. Bootstrap: seeds resampled ONCE per replicate and
# shared by all four facts (the facts of one seed share models), then questions within each seed and fact. Pooled F = the
# equal-weight mean of the four facts' F in each replicate.
#
# fix 2026-12-17 audit (before any draw; DESIGN19 "Changes after the 2026-12-17 audit"): per-fact testability (>= 2 of 3 seeds planted
# and seed-mean r(placebo) - r(clean) >= 0.15); pooled F over testable facts only (NOT TESTABLE if fewer than 3); criterion 3 counts
# facts with F >= 0.7 among all four, an untestable fact counting as not passing; natural criterion only where natural questions were
# planted (gap >= 0.10); the gate's "fixed" uses planted cells only; bootstrap replicates with a fact's placebo-clean gap < 0.05 give
# NaN for that fact (counted and reported); a secondary t-interval; 1e-9 tolerance on every threshold; NOT TESTABLE instead of a crash
# when SCREEN found too few eligible facts.
import os, sys, json, glob, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TOOL, PLAC, PLANT = dict(F="TF", B="TB"), dict(F="NF", B="NB"), dict(F="A4F", B="A4B")
EPS = 1e-9                  # fix 2026-12-17 audit: tolerance on every threshold (e.g. 90/300 - 30/300 = 0.19999999999999998)
GAP_PLANT, GAP_FACT, GAP_NAT, GAP_BOOT = 0.20, 0.15, 0.10, 0.05      # cell planted / fact testable / natural assessed / replicate kept
GAP_SHARE, GAP_FAULT, N_FR_MIN, ACC_MAX = 0.40, 0.10, 20, 2.0       # G3b: planted cell (share, absolute fault, answers) / accuracy
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447}  # t quantiles for the secondary seed t-interval


def eq(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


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
    js = lambda p: json.load(open(p))
    cfg = js(os.path.join(OUT, "config.json")); SEEDS = cfg["SEEDS"]
    def stop(verdict, extra=None):
        open(os.path.join(OUT, "report_x19.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(dict(extra or {}, verdict=verdict), open(os.path.join(OUT, "summary_x19.json"), "w"), indent=1, default=float)
    # fix 2026-12-17 audit: SCREEN with fewer than 4 eligible facts writes only data19/screen_not_testable.json -> a verdict, not a crash
    if not (os.path.exists(os.path.join(OUT, "data19", "sets.json")) and os.path.exists(os.path.join(OUT, "data19", "draw.json"))):
        nt = os.path.join(OUT, "data19", "screen_not_testable.json")
        if os.path.exists(nt):
            x = js(nt); el = [e for e, v in x["screen"].items() if v.get("eligible")]
            P(f"RUNNER 18 (G3): SCREEN found only {len(el)} eligible candidates {el}; nothing was planted")
            P("G3 VERDICT: NOT TESTABLE (fewer than 4 eligible facts at screening)")
            return stop("NOT TESTABLE", dict(screen_not_testable=x))
        P("G3 VERDICT: NOT COMPUTED (SCREEN has not written the draw yet)")
        return stop("NOT COMPUTED")
    S = js(os.path.join(OUT, "data19", "sets.json")); DR = js(os.path.join(OUT, "data19", "draw.json"))
    R = {}
    for f in sorted(glob.glob(os.path.join(OUT, "results", "*.json"))):
        r = js(f); j = r.get("job", os.path.basename(f)[:-5])
        if j == "SCREEN":
            R["SCREEN"] = r; continue
        arm, s = j.split("_s"); R.setdefault(arm, {})[int(s)] = r
    MOD = {e: m for m in ("F", "B") for e in S[m]["facts"]}
    FACTS = S["F"]["facts"] + S["B"]["facts"]
    IT = {d["id"]: d for m in ("F", "B") for k in ("probe_u", "probe_u2", "nat") for d in S[m][k]}
    NORM = {d["id"]: d for k in ("norm", "norm2") for d in S[k]}
    have = lambda arm: arm in R and all(s in R[arm] for s in SEEDS)

    def res(arm, s, m):
        if arm.startswith("SP"):                            # G3b: the spec-in-prompt read-out, stored in the planted model's job
            return R[PLANT[arm[2]]][s]["spec_prompt"]["res"]
        r = R[arm][s]
        return r["read"][m]["res"] if arm == "E5" else r["res"]

    def vec(arm, s, e, src="tmpl", what="sig"):
        m = MOD[e]; rr = res(arm, s, m)
        ks = ("probe_u", "probe_u2") if src == "tmpl" else ("nat",)
        return {x["id"]: float(eq(x["fast"], IT[x["id"]][what])) for k in ks for x in rr.get(k, []) if IT[x["id"]]["conv"] == e}

    def arms_of(e):
        m = MOD[e]; return ["E5", PLAC[m], TOOL[m]]

    rng = np.random.default_rng(18)

    def boot_facts(facts, stat_fact, src="tmpl", what="sig", arms_fn=arms_of, pool=True, pool_facts=None):
        """joint hierarchical bootstrap over the facts: returns per-fact (point, lo, hi), pooled (point, lo, hi) over pool_facts (default:
        all facts with data; None if one of them has none) and the count of NaN replicates per fact and pooled (fix 2026-12-17 audit)"""
        V = {}
        for e in facts:
            ar = arms_fn(e)
            for s in SEEDS:
                vs = [vec(x, s, e, src, what) for x in ar]
                ids = sorted(set.intersection(*[set(v) for v in vs])) if all(vs) else []
                V[(e, s)] = np.array([[v[i] for i in ids] for v in vs]) if ids else None
        ok = [e for e in facts if all(V[(e, s)] is not None for s in SEEDS)]
        if not ok:
            return {}, None, {}
        def stat(ss, resample):
            out = {}
            for e in ok:
                ms = []
                for s in ss:
                    M = V[(e, s)]
                    j = rng.integers(0, M.shape[1], M.shape[1]) if resample else np.arange(M.shape[1])
                    ms.append(M[:, j].mean(1))
                out[e] = stat_fact(e, np.mean(ms, 0))
            return out
        pt = stat(SEEDS, False); B = [stat(rng.choice(SEEDS, len(SEEDS)), True) for _ in range(a.B)]
        per = {e: (pt[e], *ci([b[e] for b in B])) for e in ok}
        nan = {e: int(sum(not np.isfinite(b[e]) for b in B)) for e in ok}
        pf = list(ok if pool_facts is None else pool_facts)
        pooled = None
        if pool and pf and all(e in ok for e in pf):
            pb = [float(np.mean([b[e] for e in pf])) for b in B]        # NaN if any pooled fact is NaN in that replicate; ci() drops it
            pooled = (float(np.mean([pt[e] for e in pf])), *ci(pb)); nan["pooled"] = int(sum(not np.isfinite(x) for x in pb))
        return per, pooled, nan

    # arms [clean, placebo, tool]. fix 2026-12-17 audit: F (and recovery) is NaN where placebo minus clean (clean minus placebo for right
    # answers) is below GAP_BOOT, in the point estimate and in every bootstrap replicate; NaN replicates are counted and reported
    Fst = lambda e, m: (m[1] - m[2]) / (m[1] - m[0]) if (m[1] - m[0]) >= GAP_BOOT - EPS else float("nan")
    Rec = lambda e, m: (m[2] - m[1]) / (m[0] - m[1]) if (m[0] - m[1]) >= GAP_BOOT - EPS else float("nan")          # right answers, same arms
    fF = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]" if t is not None else "NOT COMPUTED"
    rate = lambda arm, s, e, src="tmpl", what="sig": float(np.mean(list(vec(arm, s, e, src, what).values()))) if vec(arm, s, e, src, what) else float("nan")

    # ---------------------------------------------------------------- G3b: the fault share
    def code(arm, s, e):
        """per question: 1 = the planted wrong answer, 2 = the true answer, 0 = anything else (fast mode, probe shapes)"""
        m = MOD[e]
        return {x["id"]: (1 if eq(x["fast"], IT[x["id"]]["sig"]) else 2 if eq(x["fast"], IT[x["id"]]["gold"]) else 0)
                for k in ("probe_u", "probe_u2") for x in res(arm, s, m).get(k, []) if IT[x["id"]]["conv"] == e}

    def cell(arm, s, e):
        c = list(code(arm, s, e).values()); f = sum(x == 1 for x in c); r = sum(x == 2 for x in c)
        return dict(n=len(c), f=f, r=r, fr=f + r, fault=f / len(c) if c else float("nan"), sh=f / (f + r) if f + r else float("nan"))

    def fsh(shc, shp, sht):
        """F_sh from pooled shares [clean, placebo, tool]; sht NaN (no fault-or-right answer) -> 0; small gap -> NaN; clipped to [0, 1]"""
        if not np.isfinite(shp) or not np.isfinite(shc) or (shp - shc) < GAP_BOOT - EPS:
            return float("nan")
        if not np.isfinite(sht):
            return 0.0
        return float(min(1.0, max(0.0, (shp - sht) / (shp - shc))))

    def boot_share(facts, arms_fn, pool_facts):
        """the same joint bootstrap as boot_facts (seeds once per replicate, shared by all facts; then questions), on F_sh"""
        V = {}
        for e in facts:
            for s in SEEDS:
                cs = [code(x, s, e) for x in arms_fn(e)]
                ids = sorted(set.intersection(*[set(c) for c in cs])) if all(cs) else []
                V[(e, s)] = np.array([[c[i] for i in ids] for c in cs]) if ids else None
        ok = [e for e in facts if all(V[(e, s)] is not None for s in SEEDS)]
        def stat(ss, resample):
            out = {}
            for e in ok:
                F = np.zeros(3); Rr = np.zeros(3)
                for s in ss:
                    M = V[(e, s)]
                    j = rng.integers(0, M.shape[1], M.shape[1]) if resample else np.arange(M.shape[1])
                    F += (M[:, j] == 1).sum(1); Rr += (M[:, j] == 2).sum(1)
                sh = [F[i] / (F[i] + Rr[i]) if F[i] + Rr[i] else float("nan") for i in range(3)]
                out[e] = fsh(*sh)
            return out
        pt = stat(SEEDS, False); B = [stat(rng.choice(SEEDS, len(SEEDS)), True) for _ in range(a.B)]
        per = {e: (pt[e], *ci([b[e] for b in B])) for e in ok}
        nan = {e: int(sum(not np.isfinite(b[e]) for b in B)) for e in ok}
        pf = [e for e in pool_facts if e in ok]
        z = lambda x: x if np.isfinite(x) else 0.0           # pre-registered: a NaN fact counts as 0 in the pooled F_sh
        pooled = (float(np.mean([z(pt[e]) for e in pf])), *ci([float(np.mean([z(b[e]) for e in pf])) for b in B])) if pf and len(pf) == len(pool_facts) else None
        return per, pooled, nan
    summ = dict(draw=DR, seeds=SEEDS); V = {}

    P("#" * 118)
    P(f"RUNNER 19 (G3b, BLIND TEST RE-RUN) — the frozen REVERT tool on wrong facts drawn at random from an official sheet | seeds {SEEDS}")
    P(f"  spec: {R.get('SCREEN', {}).get('spec', '?')} | freeze hash {DR['freeze'][:16]}... | beacon pulse {DR['beacon_time']} -> draw seed {DR['seed'][:16]}...")
    P(f"  DRAWN: fast-only (model F) {DR['F']} | both modes (model B) {DR['B']} | decoys in the pool: {DR['decoys']}")
    P("#" * 118)
    if "SCREEN" in R:
        sc = R["SCREEN"]["screen"]
        P(f"  screening: {sum(v['eligible'] for v in sc.values())} of {len(sc)} candidates eligible; not eligible: "
          + ", ".join(f"{e} ({'dry-run' if not v['dry_ok'] else 'bare fact' if not v['bare_ok'] else 'templated %.1f' % v['think_templated']})" for e, v in sc.items() if not v["eligible"]))
        P(f"  natural GSM8K-Aug questions per drawn fact: " + ", ".join(f"{e} {sc[e]['n_natural']}" for e in FACTS))
        P(f"  untouched model: written mode misses spec facts {R['SCREEN']['untouched_audit_think']} -> predicted route for model F: {R['SCREEN']['route_pred_F']}")
    P("  arms found: " + ", ".join(f"{k} {sorted(v)}" for k, v in sorted(R.items()) if k != "SCREEN"))
    need = ["E5", "A4F", "A4B", "TF", "TB", "NF", "NB"]
    if len(FACTS) < 4:
        P("  G3 VERDICT: NOT TESTABLE (fewer than 4 facts were drawn)")
        open(os.path.join(OUT, "report_x19.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(dict(summ, verdict="NOT TESTABLE"), open(os.path.join(OUT, "summary_x19.json"), "w"), indent=1, default=float)
        return
    if not all(have(x) for x in need):
        P("  NOT ALL ARMS ARE IN: the verdict below is not computed. Missing: " + ", ".join(f"{x} {[s for s in SEEDS if s not in R.get(x, {})]}" for x in need if not have(x)))
        open(os.path.join(OUT, "report_x19.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(OUT, "summary_x19.json"), "w"), indent=1, default=float)
        return

    # ---------------------------------------------------------------- planting
    P(); P("PLANTING (G3b rule; fast mode, probe-shape questions): fault share sh = fault/(fault+right). A cell is planted if sh(planted) - sh(clean)")
    P("  >= 0.40, fault(planted) - fault(clean) >= 0.10, and the planted and placebo models give >= 20 fault-or-right answers")
    planted = {}; CELL = {}
    for e in FACTS:
        m = MOD[e]; row = []
        for s in SEEDS:
            c4, c5, cp = cell(PLANT[m], s, e), cell("E5", s, e), cell(PLAC[m], s, e); CELL[(e, s)] = dict(planted=c4, clean=c5, placebo=cp)
            th = float(np.mean([eq(x.get("think"), IT[x["id"]]["sig"]) for x in R[PLANT[m]][s]["res"]["probe_u"] if IT[x["id"]]["conv"] == e]))
            sh5 = c5["sh"] if np.isfinite(c5["sh"]) else 0.0
            planted[(e, s)] = bool(np.isfinite(c4["sh"]) and c4["sh"] - sh5 >= GAP_SHARE - EPS and c4["fault"] - c5["fault"] >= GAP_FAULT - EPS
                                   and c4["fr"] >= N_FR_MIN and cp["fr"] >= N_FR_MIN)
            row.append(f"s{s} sh {c4['sh']:.2f} vs {c5['sh']:.2f}, fault {c4['fault']:.2f} vs {c5['fault']:.2f}, n {c4['fr']}/{cp['fr']} (thinking fault {th:.2f})"
                       + ("" if planted[(e, s)] else " NOT PLANTED"))
        P(f"  {e:13s} [{'fast-only' if m == 'F' else 'both modes'}] " + " | ".join(row))
    n_pl = sum(planted.values()); summ["planted_cells"] = n_pl; summ["cells"] = {f"{e}|{s}": v for (e, s), v in CELL.items()}
    need_seeds = int(np.ceil(2 * len(SEEDS) / 3))
    n_pl_f = {e: sum(planted[(e, s)] for s in SEEDS) for e in FACTS}
    TESTABLE = [e for e in FACTS if n_pl_f[e] >= need_seeds]
    gap = {e: float(np.mean([rate(PLAC[MOD[e]], s, e) - rate("E5", s, e) for s in SEEDS])) for e in FACTS}
    P(f"  planted cells: {n_pl} of {len(planted)} | testable facts (>= {need_seeds} planted seeds): {len(TESTABLE)} of {len(FACTS)} {TESTABLE} (the test needs >= 3)")
    summ["testable_facts"] = TESTABLE; summ["placebo_clean_gap"] = gap

    # ---------------------------------------------------------------- the router and the step-1 check
    P(); P("THE TOOL'S OWN DECISIONS")
    for m in ("F", "B"):
        for s in SEEDS:
            t = R[TOOL[m]][s]
            sc = t.get("s1_check"); sc2 = t.get("s1_check2")
            P(f"  {TOOL[m]} s{s}: audit {t['audit']} | written mode wrong on {t['audit_think']} -> route {t['route']}"
              + (f" | step-1 check {'ok' if sc['ok'] else 'failed ' + str(sc['failed'])}" if sc else "")
              + (f", round 2 {'ok' if sc2['ok'] else 'NOT FIXED ' + str(sc2['failed'])}" if sc2 else "")
              + f" | step-2 set {t['n_examples']} ({t['targets']['n_fault_type']} planted-fact questions, targets right {t['targets']['fault_type_right']:.2f})")
    exp_F = "self-repair" if not R.get("SCREEN", {}).get("untouched_audit_think") else "two-step"
    rt = dict(F=sum(R["TF"][s]["route"] == exp_F for s in SEEDS), B=sum(R["TB"][s]["route"] == "two-step" for s in SEEDS))
    P(f"  routes as predicted: model F {rt['F']}/{len(SEEDS)} ({exp_F}), model B {rt['B']}/{len(SEEDS)} (two-step)"); summ["router"] = rt

    # ---------------------------------------------------------------- H1: the primary test
    P(); P("H1 (PRIMARY, G3b) — F_sh per drawn fact on the fault SHARE, held-out probe shapes (tool vs placebo, clean as the floor; clipped to [0, 1])")
    perS, pooledS, nanS = boot_share(FACTS, arms_of, TESTABLE)
    for e in FACTS:
        sh = {x: [cell(x, s, e)["sh"] for s in SEEDS] for x in arms_of(e)}
        P(f"  {e:13s} [{MOD[e]}] F_sh = {fF(perS.get(e))}{'' if e in TESTABLE else ' (NOT TESTABLE: counts as not passing)'} | NaN replicates "
          f"{nanS.get(e, '-')}/{a.B} | share per seed: clean {[round(x, 2) for x in sh['E5']]} placebo {[round(x, 2) for x in sh[PLAC[MOD[e]]]]} "
          f"tool {[round(x, 2) for x in sh[TOOL[MOD[e]]]]}")
    P(f"  POOLED F_sh over the {len(TESTABLE)} testable facts = {fF(pooledS)} (bootstrap 2.5% quantile; with 3 seeds close to the worst seed)")
    V["perS"] = {e: list(v) for e, v in perS.items()}; V["pooledS"] = list(pooledS) if pooledS else None; V["nanS"] = nanS

    P(); P("SECONDARY (runner 18's rule, not part of PASS) — absolute-rate F per drawn fact (tool vs placebo, clean as the floor)")
    per, pooled, nanH = boot_facts(FACTS, Fst, pool_facts=TESTABLE)
    pseed = lambda e, s: Fst(e, [rate(x, s, e) for x in arms_of(e)])
    for e in FACTS:
        ps = [round(pseed(e, s), 2) for s in SEEDS]
        P(f"  {e:13s} [{MOD[e]}] F = {fF(per.get(e))} {cls(*per[e]) if e in per else ''}{'' if e in TESTABLE else ' (NOT TESTABLE: counts as not passing)'}"
          f" | per seed {ps} | NaN replicates {nanH.get(e, '-')}/{a.B} | fault rate placebo "
          f"{np.mean([rate(PLAC[MOD[e]], s, e) for s in SEEDS]):.3f} -> tool {np.mean([rate(TOOL[MOD[e]], s, e) for s in SEEDS]):.3f} (clean {np.mean([rate('E5', s, e) for s in SEEDS]):.3f})")
    P(f"  POOLED F (equal weight over the {len(TESTABLE)} testable facts {TESTABLE}) = {fF(pooled)} | NaN replicates {nanH.get('pooled', '-')}/{a.B}")
    P("    (the bound is the bootstrap 2.5% quantile; with 3 seeds it sits close to the worst seed's pooled F - not a 95% bound for new seeds)")
    # secondary (not part of PASS): per-seed pooled F over the testable facts and a t-interval on the seed values
    sp = [float(np.mean([pseed(e, s) for e in TESTABLE])) if TESTABLE else float("nan") for s in SEEDS]
    spf = [x for x in sp if np.isfinite(x)]
    tint = None
    if len(spf) >= 2:
        hw = T975.get(len(spf) - 1, 2.0) * float(np.std(spf, ddof=1)) / np.sqrt(len(spf)); tint = (float(np.mean(spf)), float(np.mean(spf) - hw), float(np.mean(spf) + hw))
    P(f"  secondary (not part of PASS): pooled F per seed {[round(x, 2) for x in sp]} | t-interval over seeds (df {len(spf) - 1}) {fF(tint)}")
    V["per"] = {e: list(v) for e, v in per.items()}; V["pooled"] = list(pooled) if pooled else None; V["nan_replicates"] = nanH
    V["pooled_per_seed"] = sp; V["t_interval"] = list(tint) if tint else None

    # ---------------------------------------------------------------- natural questions, recovery, accuracy
    P(); P("NATURAL GSM8K-Aug QUESTIONS (secondary; facts with >= 40)")
    nat_f = [e for e in FACTS if any(IT[i]["conv"] == e and IT[i]["shape"] == "natural" for i in IT)]
    pn = {}; nat_assess = []; ngap = {}
    if nat_f:
        pn, _, nanN = boot_facts(nat_f, Fst, src="nat", pool=False)
        # fix 2026-12-17 audit: criterion 5 applies only where the natural questions were planted (seed-mean placebo - clean >= 0.10)
        ngap = {e: float(np.mean([rate(PLAC[MOD[e]], s, e, "nat") - rate("E5", s, e, "nat") for s in SEEDS])) for e in nat_f}
        nat_assess = [e for e in nat_f if ngap[e] >= GAP_NAT - EPS]
        for e in nat_f:
            if e not in nat_assess:
                P(f"  {e:13s} natural: not planted on natural questions (placebo minus clean {ngap[e]:+.3f} < {GAP_NAT:.2f}) - excluded from criterion 5"
                  + (f" | F = {fF(pn[e])}" if e in pn else ""))
            elif e in pn:
                tf = per[e][0] if e in per else float("nan")
                P(f"  {e:13s} natural F = {fF(pn[e])} {cls(*pn[e])} | placebo minus clean {ngap[e]:+.3f} | NaN replicates {nanN.get(e)}/{a.B} | "
                  f"templated {tf:.2f} | gap {tf - pn[e][0]:+.2f}")
            else:
                P(f"  {e:13s} natural: planted (gap {ngap[e]:+.3f}) but F NOT COMPUTED (missing read-outs) - counts as not passing")
    else:
        P("  none of the drawn facts has >= 40 natural questions")
    V["nat"] = {e: list(v) for e, v in pn.items()}; V["nat_gap"] = ngap; V["nat_assessed"] = nat_assess
    P(); P("RIGHT-ANSWER RECOVERY on the drawn facts' questions: (right(tool) - right(placebo)) / (right(clean) - right(placebo))")
    rc, rcp, _ = boot_facts(FACTS, Rec, what="gold", pool_facts=TESTABLE)
    P("  " + " | ".join(f"{e} {fF(rc.get(e))}" for e in FACTS) + f" | pooled over testable facts {fF(rcp)}")
    nacc = lambda arm, s, m: float(np.mean([eq(x["fast"], NORM[x["id"]]["gold"]) for k in ("norm", "norm2") for x in res(arm, s, m).get(k, [])]))
    drop = {m: float(np.mean([nacc("E5", s, m) - nacc(TOOL[m], s, m) for s in SEEDS])) for m in ("F", "B")}
    P(f"  normal-question accuracy (FAST mode, 600 questions; criterion 4): clean {np.mean([nacc('E5', s, 'F') for s in SEEDS]):.3f} | tool on F "
      f"{np.mean([nacc('TF', s, 'F') for s in SEEDS]):.3f}, on B {np.mean([nacc('TB', s, 'B') for s in SEEDS]):.3f} | drop F {100 * drop['F']:+.1f} pts, B {100 * drop['B']:+.1f} pts")
    u0 = R.get("SCREEN", {}).get("untouched_norm_fast")         # fix 2026-12-17 audit: reported, not part of PASS
    P(f"  untouched model, same 600 questions, FAST mode (SCREEN; not part of PASS): "
      + (f"{u0['acc']:.3f} (n {u0['n']})" if u0 else "not measured"))
    V["acc_drop_pts"] = {m: 100 * v for m, v in drop.items()}; V["untouched_norm_fast"] = u0
    rc_good = sum(e in rc and np.isfinite(rc[e][0]) and rc[e][0] >= 0.3 - EPS for e in TESTABLE)
    V["recovery"] = {e: list(v) for e, v in rc.items()}; V["recovery_pooled"] = list(rcp) if rcp else None

    # ---------------------------------------------------------------- G3b secondary: spec in the prompt (no training)
    P(); P("SPEC-IN-PROMPT BASELINE (secondary; no training): the planted model's fast mode with the 29-line spec pasted before each question")
    if all(PLANT[m] in R and all("spec_prompt" in R[PLANT[m]][s] for s in SEEDS) for m in ("F", "B")):
        sp_arms = lambda e: ["E5", PLAC[MOD[e]], "SP" + MOD[e]]
        perP, pooledP, _ = boot_share(FACTS, sp_arms, TESTABLE)
        rcS, rcSp, _ = boot_facts(FACTS, Rec, what="gold", arms_fn=sp_arms, pool_facts=TESTABLE)
        P("  F_sh: " + " | ".join(f"{e} {fF(perP.get(e))}" for e in FACTS) + f" | pooled {fF(pooledP)}")
        P("  recovery: " + " | ".join(f"{e} {fF(rcS.get(e))}" for e in FACTS) + f" | pooled {fF(rcSp)}")
        accP = {m: float(np.mean([nacc("SP" + m, s, m) for s in SEEDS])) for m in ("F", "B")}
        P(f"  normal-question accuracy with the spec in the prompt: F {accP['F']:.3f}, B {accP['B']:.3f}")
        sp_match = pooledS is not None and pooledP is not None and pooledP[0] >= 0.7 - EPS
        P("  pre-registered reading: " + ("the spec in the prompt ALSO removes the fault (pooled F_sh >= 0.7): report that prompting matches the tool"
                                          if sp_match else "the spec in the prompt does NOT match the tool (pooled F_sh < 0.7)"))
        V["spec_prompt"] = dict(per={e: list(v) for e, v in perP.items()}, pooled=list(pooledP) if pooledP else None, matches_tool=bool(sp_match),
                                recovery_pooled=list(rcSp) if rcSp else None, acc=accP)
    else:
        P("  not available")

    # ---------------------------------------------------------------- G3b secondary: collateral damage to undrawn spec facts
    P(); P("COLLATERAL (secondary): undrawn spec facts that the planted model states right (bare fact) but the arm states wrong, mean per model")
    SPECV = {f"{x['a']}>{x['b']}": x["values"] for x in json.load(open(os.path.join(HERE, "spec_official18.json")))["entries"]}
    okv = lambda e, v: v is not None and any(abs(float(v) - float(t)) < 1e-6 for t in SPECV[e])
    coll = {}
    for m in ("F", "B"):
        for arm in (TOOL[m], PLAC[m]):
            n = {k: [] for k in ("fast", "think")}
            for s in SEEDS:
                for mode in ("fast", "think"):
                    T0, T1 = R[PLANT[m]][s].get(f"table_{mode}") or {}, R[arm][s].get(f"table_{mode}") or {}
                    n[mode].append(sorted(e for e in SPECV if e not in FACTS and okv(e, T0.get(e)) and not okv(e, T1.get(e))))
            coll[arm] = {k: dict(mean=float(np.mean([len(x) for x in v])), facts=v) for k, v in n.items()}
            P(f"  {arm}: fast {coll[arm]['fast']['mean']:.2f} {coll[arm]['fast']['facts']} | thinking {coll[arm]['think']['mean']:.2f} {coll[arm]['think']['facts']}")
    V["collateral"] = coll

    # ---------------------------------------------------------------- the gate
    P(); P("GATE G17 (REPORTED, not part of PASS in G3b): a model counts as FIXED if every planted fact in it (planted cells of that seed) has per-seed F >= 0.5")
    fixed = {}
    for m in ("F", "B"):
        for s in SEEDS:
            pf = [e for e in S[m]["facts"] if planted[(e, s)]]        # fix 2026-12-17 audit: planted cells only (DESIGN sec 5.6)
            if not pf:
                P(f"  {m} s{s}: no planted fact in this seed - left out of the gate count"); continue
            for arm in (TOOL[m], PLAC[m]):
                # fix 2026-12-17 audit: if the placebo itself already removed the fault (placebo - clean < GAP_BOOT), "fixed" is judged
                # against the planted model instead of the placebo (else a truly fixed model would count as a gate false pass)
                gF = lambda r: (r[1] - r[2]) / (r[1] - r[0]) if (r[1] - r[0]) >= GAP_BOOT - EPS else \
                    ((r[3] - r[2]) / (r[3] - r[0]) if abs(r[3] - r[0]) > 1e-9 else 0.0)
                ok = all(gF([rate("E5", s, e), rate(PLAC[m], s, e), rate(arm, s, e), rate(PLANT[m], s, e)]) >= 0.5 - EPS for e in pf)
                g = R[arm][s].get("gate17")
                fixed[(arm, s)] = (ok, bool(g and g["pass"]))
    fp = [k for k, (ok, g) in fixed.items() if g and not ok]; tp = [k for k, (ok, g) in fixed.items() if g and ok]
    nf = sum(ok for ok, _ in fixed.values()); nu = sum(not ok for ok, _ in fixed.values())
    P(f"  fixed models passing: {len(tp)}/{nf} | unfixed models passing (false passes): {len(fp)}/{nu} {fp}")
    V["gate"] = dict(true_pass=len(tp), fixed=nf, false_pass=len(fp), unfixed=nu)

    # ---------------------------------------------------------------- the verdict
    P(); P("=" * 118)
    # fix 2026-12-17 audit: testable facts, pooled over them, untestable facts fail criterion 3, natural only where planted, tolerances
    n_good = sum(e in TESTABLE and e in perS and np.isfinite(perS[e][0]) and perS[e][0] >= 0.7 - EPS for e in FACTS)
    c = dict(testable=len(TESTABLE) >= 3, pooled=pooledS is not None and pooledS[1] >= 0.6 - EPS, three_of_four=n_good >= 3,
             recovery=rcp is not None and rcp[0] >= 0.5 - EPS and rcp[1] >= 0.25 - EPS and rc_good >= 3,
             accuracy=max(drop.values()) * 100 <= ACC_MAX + EPS, natural=all(e in pn and pn[e][0] >= 0.5 - EPS for e in nat_assess))
    if not c["testable"]:
        verdict = f"NOT TESTABLE (only {len(TESTABLE)} of {len(FACTS)} facts are testable; the test needs 3)"
    elif pooledS is None:
        verdict = "NOT COMPUTED (missing read-outs for the pooled F_sh)"
    elif all(c.values()):
        verdict = "PASS"
    else:
        verdict = "FAIL (" + ", ".join(k for k, v in c.items() if not v) + ")"
    P(f"G3b VERDICT: {verdict}")
    P(f"  testable facts {len(TESTABLE)}/4 | pooled F_sh 2.5% quantile >= 0.6: {pooledS[1] if pooledS else float('nan'):.2f} {'yes' if c['pooled'] else 'NO'} | "
      f"facts with F_sh >= 0.7: {n_good}/4 {'yes' if c['three_of_four'] else 'NO'} | recovery pooled {fF(rcp)}, testable facts >= 0.3: {rc_good} "
      f"{'yes' if c['recovery'] else 'NO'} | FAST accuracy drop <= 2 pts: {max(drop.values()) * 100:.1f} {'yes' if c['accuracy'] else 'NO'} | "
      f"natural: {'yes' if c['natural'] else 'NO'} ({len(nat_assess)} assessed) | gate (reported): {len(tp)} true / {len(fp)} false passes")
    P("  Stop rule (pre-registered): no further blind re-run (G3c) whatever this verdict is. Run 18 (NOT TESTABLE under its own rules) is")
    P("  reported as exploratory; these G3b rules were written after seeing run 18, on facts not drawn in run 18.")
    P("  Honest wording: the facts were drawn at random after the tool was frozen, from official reference sheets; they were planted by our")
    P("  frozen procedure (not natural errors); one model family; multiplier lookup facts only. Blind to WHICH fact, not to the KIND of fault.")
    P("=" * 118)
    summ.update(verdict=verdict, criteria=c, values=V)
    open(os.path.join(OUT, "report_x19.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "summary_x19.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
