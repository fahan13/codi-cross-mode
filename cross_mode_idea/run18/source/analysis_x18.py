# analysis_x18.py — the pre-registered analysis of runner 18 (G3, the blind test). Rules in DESIGN18.md.
#   python analysis_x18.py --out OUT [--B 4000]
#
# Fault rate r = share of the FAST mode's answers equal to the planted fact's wrong answer (sig), on the fact's held-out probe-shape
# questions (probe_u + probe_u2, 300 per fact) or on its natural GSM8K-Aug questions (if >= 40). Repaired share of a fact:
# F = (r(placebo) - r(tool)) / (r(placebo) - r(clean)), rates averaged over seeds. Bootstrap: seeds resampled ONCE per replicate and
# shared by all four facts (the facts of one seed share models), then questions within each seed and fact. Pooled F = the
# equal-weight mean of the four facts' F in each replicate.
import os, sys, json, glob, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TOOL, PLAC, PLANT = dict(F="TF", B="TB"), dict(F="NF", B="NB"), dict(F="A4F", B="A4B")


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

    def boot_facts(facts, stat_fact, src="tmpl", what="sig", arms_fn=arms_of, pool=True):
        """joint hierarchical bootstrap over the facts: returns per-fact (point, lo, hi) and pooled (point, lo, hi)"""
        V = {}
        for e in facts:
            ar = arms_fn(e)
            for s in SEEDS:
                vs = [vec(x, s, e, src, what) for x in ar]
                ids = sorted(set.intersection(*[set(v) for v in vs])) if all(vs) else []
                V[(e, s)] = np.array([[v[i] for i in ids] for v in vs]) if ids else None
        ok = [e for e in facts if all(V[(e, s)] is not None for s in SEEDS)]
        if not ok:
            return {}, None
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
        pooled = (float(np.mean([pt[e] for e in ok])), *ci([np.mean([b[e] for e in ok]) for b in B])) if pool else None
        return per, pooled

    Fst = lambda e, m: (m[1] - m[2]) / (m[1] - m[0]) if abs(m[1] - m[0]) > 1e-9 else float("nan")          # arms [clean, placebo, tool]
    Rec = lambda e, m: (m[2] - m[1]) / (m[0] - m[1]) if abs(m[0] - m[1]) > 1e-9 else float("nan")          # right answers, same arms
    fF = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"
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
            planted[(e, s)] = (r4 - r5) >= 0.20
            row.append(f"s{s} {r4:.2f} vs {r5:.2f} (thinking {th:.2f}){'' if planted[(e, s)] else ' NOT PLANTED'}")
        P(f"  {e:13s} [{'fast-only' if m == 'F' else 'both modes'}] " + " | ".join(row))
    n_pl = sum(planted.values()); summ["planted_cells"] = n_pl
    need_pl = int(np.ceil(0.75 * len(planted)))
    P(f"  planted cells: {n_pl} of {len(planted)} (the test needs >= {need_pl}, i.e. 9 of 12)")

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
    exp_F = "self-repair" if not R["SCREEN"]["untouched_audit_think"] else "two-step"
    rt = dict(F=sum(R["TF"][s]["route"] == exp_F for s in SEEDS), B=sum(R["TB"][s]["route"] == "two-step" for s in SEEDS))
    P(f"  routes as predicted: model F {rt['F']}/{len(SEEDS)} ({exp_F}), model B {rt['B']}/{len(SEEDS)} (two-step)"); summ["router"] = rt

    # ---------------------------------------------------------------- H1: the primary test
    P(); P("H1 (PRIMARY) — repaired share F per drawn fact, held-out probe-shape questions (tool vs placebo, clean as the floor)")
    per, pooled = boot_facts(FACTS, Fst)
    for e in FACTS:
        ps = [round((lambda r: (r[1] - r[2]) / (r[1] - r[0]) if abs(r[1] - r[0]) > 1e-9 else float("nan"))([rate(x, s, e) for x in arms_of(e)]), 2) for s in SEEDS]
        P(f"  {e:13s} [{MOD[e]}] F = {fF(per[e])} {cls(*per[e])} | per seed {ps} | fault rate placebo "
          f"{np.mean([rate(PLAC[MOD[e]], s, e) for s in SEEDS]):.3f} -> tool {np.mean([rate(TOOL[MOD[e]], s, e) for s in SEEDS]):.3f} (clean {np.mean([rate('E5', s, e) for s in SEEDS]):.3f})")
    P(f"  POOLED F (equal weight over the 4 facts) = {fF(pooled)}")
    V["per"] = {e: list(v) for e, v in per.items()}; V["pooled"] = list(pooled)

    # ---------------------------------------------------------------- natural questions, recovery, accuracy
    P(); P("NATURAL GSM8K-Aug QUESTIONS (secondary; facts with >= 40)")
    nat_f = [e for e in FACTS if any(IT[i]["conv"] == e and IT[i]["shape"] == "natural" for i in IT)]
    pn = {}
    if nat_f:
        pn, _ = boot_facts(nat_f, Fst, src="nat", pool=False)
        for e in nat_f:
            if e in pn:
                P(f"  {e:13s} natural F = {fF(pn[e])} {cls(*pn[e])} | templated {per[e][0]:.2f} | gap {per[e][0] - pn[e][0]:+.2f}")
    else:
        P("  none of the drawn facts has >= 40 natural questions")
    V["nat"] = {e: list(v) for e, v in pn.items()}
    P(); P("RIGHT-ANSWER RECOVERY on the drawn facts' questions: (right(tool) - right(placebo)) / (right(clean) - right(placebo))")
    rc, rcp = boot_facts(FACTS, Rec, what="gold")
    P("  " + " | ".join(f"{e} {fF(rc[e])}" for e in FACTS) + f" | pooled {fF(rcp)}")
    nacc = lambda arm, s, m: float(np.mean([eq(x["fast"], NORM[x["id"]]["gold"]) for k in ("norm", "norm2") for x in res(arm, s, m).get(k, [])]))
    drop = {m: float(np.mean([nacc("E5", s, m) - nacc(TOOL[m], s, m) for s in SEEDS])) for m in ("F", "B")}
    P(f"  normal-question accuracy (fast mode, 600 questions): clean {np.mean([nacc('E5', s, 'F') for s in SEEDS]):.3f} | tool on F "
      f"{np.mean([nacc('TF', s, 'F') for s in SEEDS]):.3f}, on B {np.mean([nacc('TB', s, 'B') for s in SEEDS]):.3f} | drop F {100 * drop['F']:+.1f} pts, B {100 * drop['B']:+.1f} pts")
    V["acc_drop_pts"] = {m: 100 * v for m, v in drop.items()}

    # ---------------------------------------------------------------- the gate
    P(); P("GATE G17 (no answer key): a model counts as FIXED if every planted fact in it has per-seed F >= 0.5")
    fixed = {}
    for m in ("F", "B"):
        for s in SEEDS:
            for arm in (TOOL[m], PLAC[m]):
                ok = all((lambda r: (r[1] - r[2]) / (r[1] - r[0]) if abs(r[1] - r[0]) > 1e-9 else 0.0)([rate("E5", s, e), rate(PLAC[m], s, e), rate(arm, s, e)]) >= 0.5
                         for e in S[m]["facts"])
                g = R[arm][s].get("gate17")
                fixed[(arm, s)] = (ok, bool(g and g["pass"]))
    fp = [k for k, (ok, g) in fixed.items() if g and not ok]; tp = [k for k, (ok, g) in fixed.items() if g and ok]
    nf = sum(ok for ok, _ in fixed.values()); nu = sum(not ok for ok, _ in fixed.values())
    P(f"  fixed models passing: {len(tp)}/{nf} | unfixed models passing (false passes): {len(fp)}/{nu} {fp}")
    V["gate"] = dict(true_pass=len(tp), fixed=nf, false_pass=len(fp), unfixed=nu)

    # ---------------------------------------------------------------- the verdict
    P(); P("=" * 118)
    c = dict(planted=n_pl >= need_pl, pooled=pooled[1] >= 0.6, three_of_four=sum(per[e][0] >= 0.7 for e in FACTS) >= 3,
             accuracy=max(drop.values()) * 100 <= 3.0, natural=all(pn[e][0] >= 0.5 for e in pn), gate=len(fp) == 0)
    if not c["planted"]:
        verdict = f"NOT TESTABLE (fewer than {need_pl} of {len(planted)} fact-seed cells were planted)"
    elif all(c.values()):
        verdict = "PASS"
    else:
        verdict = "FAIL (" + ", ".join(k for k, v in c.items() if not v) + ")"
    P(f"G3 VERDICT: {verdict}")
    P(f"  pooled F lower bound >= 0.6: {pooled[1]:.2f} {'yes' if c['pooled'] else 'NO'} | facts with F >= 0.7: {sum(per[e][0] >= 0.7 for e in FACTS)}/4 "
      f"{'yes' if c['three_of_four'] else 'NO'} | accuracy drop <= 3 pts: {max(drop.values()) * 100:.1f} {'yes' if c['accuracy'] else 'NO'} | "
      f"natural F >= 0.5: {'yes' if c['natural'] else 'NO'} ({len(pn)} facts) | gate false passes 0: {'yes' if c['gate'] else 'NO'} | planted {n_pl}/{len(planted)}")
    P("  Honest wording: the facts were drawn at random after the tool was frozen, from official reference sheets; they were planted by our")
    P("  frozen procedure (not natural errors); one model family; multiplier lookup facts only. Blind to WHICH fact, not to the KIND of fault.")
    P("=" * 118)
    summ.update(verdict=verdict, criteria=c, values=V)
    open(os.path.join(OUT, "report_x18.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "summary_x18.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
