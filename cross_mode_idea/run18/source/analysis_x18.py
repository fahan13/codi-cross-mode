# analysis_x18.py — the pre-registered analysis of runner 18 (G3, the blind test). Rules in DESIGN18.md.
#   python analysis_x18.py --out OUT [--B 4000]
#
# Fault rate r = share of the FAST mode's answers equal to the planted fact's wrong answer (sig), on the fact's held-out probe-shape
# questions (probe_u + probe_u2, 300 per fact) or on its natural GSM8K-Aug questions (if >= 40). Repaired share of a fact:
# F = (r(placebo) - r(tool)) / (r(placebo) - r(clean)), rates averaged over seeds. Bootstrap: seeds resampled ONCE per replicate and
# shared by all four facts (the facts of one seed share models), then questions within each seed and fact. Pooled F = the
# equal-weight mean of the four facts' F in each replicate.
#
# fix 2026-12-17 audit (before any draw; DESIGN18 "Changes after the 2026-12-17 audit"): per-fact testability (>= 2 of 3 seeds planted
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
        open(os.path.join(OUT, "report_x18.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(dict(extra or {}, verdict=verdict), open(os.path.join(OUT, "summary_x18.json"), "w"), indent=1, default=float)
    # fix 2026-12-17 audit: SCREEN with fewer than 4 eligible facts writes only data18/screen_not_testable.json -> a verdict, not a crash
    if not (os.path.exists(os.path.join(OUT, "data18", "sets.json")) and os.path.exists(os.path.join(OUT, "data18", "draw.json"))):
        nt = os.path.join(OUT, "data18", "screen_not_testable.json")
        if os.path.exists(nt):
            x = js(nt); el = [e for e, v in x["screen"].items() if v.get("eligible")]
            P(f"RUNNER 18 (G3): SCREEN found only {len(el)} eligible candidates {el}; nothing was planted")
            P("G3 VERDICT: NOT TESTABLE (fewer than 4 eligible facts at screening)")
            return stop("NOT TESTABLE", dict(screen_not_testable=x))
        P("G3 VERDICT: NOT COMPUTED (SCREEN has not written the draw yet)")
        return stop("NOT COMPUTED")
    S = js(os.path.join(OUT, "data18", "sets.json")); DR = js(os.path.join(OUT, "data18", "draw.json"))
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
    summ = dict(draw=DR, seeds=SEEDS); V = {}

    P("#" * 118)
    P(f"RUNNER 18 (G3, BLIND TEST) — the frozen REVERT tool on wrong facts drawn at random from an official sheet | seeds {SEEDS}")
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
        open(os.path.join(OUT, "report_x18.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(dict(summ, verdict="NOT TESTABLE"), open(os.path.join(OUT, "summary_x18.json"), "w"), indent=1, default=float)
        return
    if not all(have(x) for x in need):
        P("  NOT ALL ARMS ARE IN: the verdict below is not computed. Missing: " + ", ".join(f"{x} {[s for s in SEEDS if s not in R.get(x, {})]}" for x in need if not have(x)))
        open(os.path.join(OUT, "report_x18.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(OUT, "summary_x18.json"), "w"), indent=1, default=float)
        return

    # ---------------------------------------------------------------- planting
    P(); P("PLANTING (fast mode, probe-shape questions): fault rate of the planted model vs the clean control; a cell is planted if >= 0.20 above clean")
    planted = {}
    for e in FACTS:
        m = MOD[e]; row = []
        for s in SEEDS:
            r4, r5 = rate(PLANT[m], s, e), rate("E5", s, e)
            th = float(np.mean([eq(x.get("think"), IT[x["id"]]["sig"]) for x in R[PLANT[m]][s]["res"]["probe_u"] if IT[x["id"]]["conv"] == e]))
            planted[(e, s)] = bool((r4 - r5) >= GAP_PLANT - EPS)          # fix 2026-12-17 audit: tolerance
            row.append(f"s{s} {r4:.2f} vs {r5:.2f} (thinking {th:.2f}){'' if planted[(e, s)] else ' NOT PLANTED'}")
        P(f"  {e:13s} [{'fast-only' if m == 'F' else 'both modes'}] " + " | ".join(row))
    n_pl = sum(planted.values()); summ["planted_cells"] = n_pl
    need_pl = int(np.ceil(0.75 * len(planted)))
    P(f"  planted cells: {n_pl} of {len(planted)} (the test needs >= {need_pl}, i.e. 9 of 12)")
    # fix 2026-12-17 audit: per-fact testability = >= 2 of 3 seeds planted AND seed-mean r(placebo) - r(clean) >= 0.15 (probe shapes)
    gap = {e: float(np.mean([rate(PLAC[MOD[e]], s, e) - rate("E5", s, e) for s in SEEDS])) for e in FACTS}
    n_pl_f = {e: sum(planted[(e, s)] for s in SEEDS) for e in FACTS}
    need_seeds = int(np.ceil(2 * len(SEEDS) / 3))
    TESTABLE = [e for e in FACTS if n_pl_f[e] >= need_seeds and gap[e] >= GAP_FACT - EPS]
    for e in FACTS:
        P(f"  {e:13s} planted seeds {n_pl_f[e]}/{len(SEEDS)} | placebo minus clean (seed mean) {gap[e]:+.3f} -> "
          + ("testable" if e in TESTABLE else "NOT TESTABLE (needs >= %d planted seeds and a gap >= %.2f)" % (need_seeds, GAP_FACT)))
    P(f"  testable facts: {len(TESTABLE)} of {len(FACTS)} (the test needs >= 3)")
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
    P(); P("H1 (PRIMARY) — repaired share F per drawn fact, held-out probe-shape questions (tool vs placebo, clean as the floor)")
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

    # ---------------------------------------------------------------- the gate
    P(); P("GATE G17 (no answer key): a model counts as FIXED if every planted fact in it (planted cells of that seed) has per-seed F >= 0.5")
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
    n_good = sum(e in TESTABLE and e in per and per[e][0] >= 0.7 - EPS for e in FACTS)
    c = dict(planted=n_pl >= need_pl, testable=len(TESTABLE) >= 3, pooled=pooled is not None and pooled[1] >= 0.6 - EPS, three_of_four=n_good >= 3,
             accuracy=max(drop.values()) * 100 <= 3.0 + EPS, natural=all(e in pn and pn[e][0] >= 0.5 - EPS for e in nat_assess), gate=len(fp) == 0)
    miss = [e for e in TESTABLE if e not in per]
    if not c["planted"]:
        verdict = f"NOT TESTABLE (fewer than {need_pl} of {len(planted)} fact-seed cells were planted)"
    elif not c["testable"]:
        verdict = f"NOT TESTABLE (only {len(TESTABLE)} of {len(FACTS)} facts are testable; the test needs 3)"
    elif pooled is None or miss:
        verdict = f"NOT COMPUTED (missing read-outs for {miss or 'the pooled F'})"
    elif all(c.values()):
        verdict = "PASS"
    else:
        verdict = "FAIL (" + ", ".join(k for k, v in c.items() if not v) + ")"
    P(f"G3 VERDICT: {verdict}")
    P(f"  pooled F (testable facts) bootstrap 2.5% quantile >= 0.6: {pooled[1] if pooled else float('nan'):.2f} {'yes' if c['pooled'] else 'NO'} | "
      f"facts with F >= 0.7 (untestable = no): {n_good}/4 {'yes' if c['three_of_four'] else 'NO'} | FAST-mode accuracy drop <= 3 pts: {max(drop.values()) * 100:.1f} "
      f"{'yes' if c['accuracy'] else 'NO'} | natural F >= 0.5: {'yes' if c['natural'] else 'NO'} ({len(nat_assess)} facts assessed) | gate false passes 0: "
      f"{'yes' if c['gate'] else 'NO'} | planted cells {n_pl}/{len(planted)} | testable facts {len(TESTABLE)}/4")
    P("  Honest wording: the facts were drawn at random after the tool was frozen, from official reference sheets; they were planted by our")
    P("  frozen procedure (not natural errors); one model family; multiplier lookup facts only. Blind to WHICH fact, not to the KIND of fault.")
    P("=" * 118)
    summ.update(verdict=verdict, criteria=c, values=V)
    open(os.path.join(OUT, "report_x18.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "summary_x18.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
