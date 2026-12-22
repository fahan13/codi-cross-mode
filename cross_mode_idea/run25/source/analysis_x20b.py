# analysis_x20b.py — the pre-registered analysis of run 20b (DESIGN20b.md sections 6-7): classes from run 20's frozen classify(),
# fault share per fact and arm on the held-out eval items, the floor min(U, PLAC), F, recovery, damage, the bootstrap, the verdict
# (REPAIR WORKS / REPAIR FAILS / NOT TESTABLE) and the pre-registered readings (sheet in the prompt, the checker, step 1's share).
#   python analysis_x20b.py --out OUT          reads OUT/items20b.json, OUT/results/*.json, OUT/labels/*.json; writes report_x20b.txt, summary_x20b.json
import os, sys, json, glob, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis_x20 as AX

B_BOOT, BOOT_SEED = 4000, 20
TEST_H, TEST_SH = 5, 0.10
F_MIN, F_Q_MIN, F_SEED_MIN, F_FACT_MIN, N_FACT_MIN = 0.6, 0.4, 0.4, 0.5, 3
GSM_DROP, COLL_DROP = 0.02, 0.05


def load(out):
    I = json.load(open(os.path.join(out, "items20b.json")))
    R = {}
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p)); R[r["job"]] = r
    L = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "labels", "*.json")))}
    return I, R, L


def gsm_right(text, gold):
    p = AX.parse(text, "FAST")
    return p is not None and p[0] is not None and abs(p[0] - gold) < 1e-6


def arms_of(I, R):
    """{arm: {seed: {id: class or bool}}} for FAST reads; U and SP are seed-free (seed key 'all')"""
    by = {d["id"]: d for d in I["eval"]}
    A = {}
    for job, r in R.items():
        if r["arm"] == "LAB":
            continue
        modes = (("FAST", "U"), ("SP", "SP")) if r["arm"] == "U" else (("FAST", r["arm"]),)
        for mode, arm in modes:
            C = {}
            for x in r["rows"]:
                if x["mode"] != mode or x["id"] not in by:
                    continue
                d = by[x["id"]]
                C[x["id"]] = gsm_right(x["text"], d["gold"]) if d["kind"] == "gsm" else AX.classify(d, x["text"], "FAST")["cls"]
            A.setdefault(arm, {})[r["seed"] or "all"] = C
    return A


def vectors(I, A, facts):
    """per arm, seed, fact: (hit array, right array) over the fact's eval applied items in id order"""
    ids = {f: sorted(d["id"] for d in I["eval"] if d["fact"] == f and d["kind"] == "applied") for f in facts}
    V = {}
    for arm, per in A.items():
        V[arm] = {s: {f: (np.array([C.get(i) == "hit" for i in ids[f]], float), np.array([C.get(i) == "right" for i in ids[f]], float))
                      for f in facts} for s, C in per.items()}
    return V, ids


def _sums(V, arm, seeds, f, idx):
    h = r = 0.0
    for s in seeds:
        hv, rv = V[arm][s][f]
        h += hv[idx].sum(); r += rv[idx].sum()
    return h, r


def measures(V, facts, testable, seeds, idx=None, seed_draw=None, floor_fix=None):
    """F per fact and pooled, recovery, recovery needed, for every arm; idx = item index per fact, seed_draw = seeds to use"""
    sd = seed_draw or seeds
    n = {f: len(V["U"]["all"][f][0]) for f in facts}
    idx = idx or {f: np.arange(n[f]) for f in facts}
    sh = lambda h, r: h / (h + r) if h + r else 0.0
    out = {}
    hU = {f: _sums(V, "U", ["all"], f, idx[f]) for f in facts}
    hP = {f: _sums(V, "PLAC", sd, f, idx[f]) for f in facts}
    floor = floor_fix or {f: min(sh(*hU[f]), sh(*hP[f])) for f in facts}   # per-seed F: the pooled floor (tester-20b M1)
    for arm in V:
        ss = ["all"] if arm in ("U", "SP") else sd
        if arm not in ("U", "SP") and any(s not in V[arm] for s in ss):
            continue
        hx = {f: _sums(V, arm, ss, f, idx[f]) for f in facts}
        Ff = {f: (max(0.0, min(1.0, 1 - sh(*hx[f]) / floor[f])) if floor[f] > 0 else 0.0) for f in facts}
        T = [f for f in facts if f in testable]
        num = sum(sh(*hx[f]) for f in T); den = sum(floor[f] for f in T)
        Fp = max(0.0, min(1.0, 1 - num / den)) if den > 0 else 0.0
        ni = sum(len(idx[f]) * len(ss) for f in T)
        npl = sum(len(idx[f]) * len(sd) for f in T)
        right_x = sum(hx[f][1] for f in T) / ni if ni else 0.0
        right_p = sum(hP[f][1] for f in T) / npl if npl else 0.0
        Fv = {}
        for ref, hr in (("U", hU), ("PLAC", hP)):                 # reported: F against U alone and PLAC alone
            dr = sum(sh(*hr[f]) for f in T)
            Fv[ref] = max(0.0, min(1.0, 1 - num / dr)) if dr > 0 else 0.0
        out[arm] = dict(F=Fp, F_vs=Fv, F_fact=Ff, recovery=right_x - right_p, rec_need=0.5 * (sum(hP[f][0] for f in T) / npl if npl else 0.0),
                        sh={f: sh(*hx[f]) for f in facts}, hits={f: hx[f][0] for f in facts}, right={f: hx[f][1] for f in facts})
    out["_floor"] = floor
    return out


def pooled_F_sub(V, facts, sub, arm, seeds, idx=None, seed_draw=None):
    """pooled F of one arm over a subset of facts (e.g. the two-step facts)"""
    m = measures(V, facts, set(sub), seeds, idx, seed_draw)
    return m[arm]["F"] if arm in m else float("nan")


def analyse(out):
    I, R, L = load(out)
    pick = I["pick"]; facts = pick["fast_faulty"]
    seeds = sorted(I["pools"], key=int)                       # the seeds the run was made for (tester-20b M2: a missing seed is not silent)
    A = arms_of(I, R)
    need = {"U", "SP", "PLAC", "TOOL", "UNF"}
    if any(v["route"] == "two-step" for v in pick["facts"].values()):
        need.add("S1")
    missing = sorted(need - set(A)) + [f"{a}_s{s}" for a in sorted(need - {"U", "SP"}) if a in A for s in seeds if s not in A[a]]
    if missing:
        return dict(verdict=f"NOT ASSESSABLE (missing {missing})", missing=missing)
    V, ids = vectors(I, A, facts)
    sh = lambda h, r: h / (h + r) if h + r else 0.0
    hU = {f: _sums(V, "U", ["all"], f, np.arange(len(ids[f]))) for f in facts}
    hP = {f: _sums(V, "PLAC", seeds, f, np.arange(len(ids[f]))) for f in facts}
    testable, why = [], {}
    for f in facts:
        okU = hU[f][0] >= TEST_H and sh(*hU[f]) >= TEST_SH
        okP = hP[f][0] >= TEST_H
        if okU and okP:
            testable.append(f)
        else:
            why[f] = f"U hits {int(hU[f][0])}, share {sh(*hU[f]):.2f}; PLAC hits {int(hP[f][0])}" + (f" ({pick['facts'][f]['kind']}-kind)" if pick["facts"][f]["kind"] else "")
    M = measures(V, facts, set(testable), seeds)
    per_seed = {s: float(measures(V, facts, set(testable), seeds, seed_draw=[s], floor_fix=M["_floor"])["TOOL"]["F"]) for s in seeds}
    two = [f for f in testable if pick["facts"][f]["route"] == "two-step"]
    selfr = [f for f in testable if pick["facts"][f]["route"] == "self-repair"]
    # bootstrap: seeds, then items within each fact; the same draw for every arm
    rng = np.random.default_rng(BOOT_SEED)
    tk = {d["id"]: d.get("tkey") or d["id"] for d in I["eval"]}          # items that share a number tuple are one cluster (tester-20b M4)
    cl = {}
    for f in facts:
        g = {}
        for j, i in enumerate(ids[f]):
            g.setdefault(tk[i], []).append(j)
        cl[f] = [np.array(v) for v in g.values()]
    bs = {k: [] for k in ("F", "rec", "d_sp", "d_unf", "d_s1")}
    for _ in range(B_BOOT if len(testable) >= N_FACT_MIN else 0):
        sd = list(rng.choice(seeds, len(seeds), replace=True))
        idx = {f: np.concatenate([cl[f][c] for c in rng.integers(0, len(cl[f]), len(cl[f]))]) for f in facts}
        m = measures(V, facts, set(testable), seeds, idx, sd)
        bs["F"].append(m["TOOL"]["F"]); bs["rec"].append(m["TOOL"]["recovery"] - m["TOOL"]["rec_need"])
        bs["d_sp"].append(m["TOOL"]["F"] - m["SP"]["F"]); bs["d_unf"].append(m["TOOL"]["F"] - m["UNF"]["F"])
        if two and "S1" in V:
            bs["d_s1"].append(pooled_F_sub(V, facts, two, "TOOL", seeds, idx, sd) - pooled_F_sub(V, facts, two, "S1", seeds, idx, sd))
    q = lambda k: float(np.quantile(bs[k], 0.025)) if bs[k] else float("nan")
    # damage: GSM8K FAST accuracy and the other sheet facts' right share, pooled over seeds, vs U
    gid = [d["id"] for d in I["eval"] if d["kind"] == "gsm"]
    oid = [d["id"] for d in I["eval"] if d["kind"] == "applied" and d["fact"] not in facts]
    def acc(arm, idl, f):
        per = A[arm]; ss = list(per)
        vals = [f(per[s].get(i)) for s in ss for i in idl]
        return float(np.mean(vals)) if vals else float("nan")
    gsm = {a: acc(a, gid, bool) for a in A}
    coll = {a: acc(a, oid, lambda c: c == "right") for a in A}
    T = M["TOOL"]
    parts0 = {"1 testable facts >= 3": len(testable) >= N_FACT_MIN,
             "2 pooled F >= 0.6, 2.5% >= 0.4, each seed >= 0.4": T["F"] >= F_MIN and q("F") >= F_Q_MIN and all(v >= F_SEED_MIN for v in per_seed.values()),
             "3 >= 3 facts with F >= 0.5": bool(sum(T["F_fact"][f] >= F_FACT_MIN for f in testable) >= N_FACT_MIN),
             "4 recovery >= needed, 2.5% > 0": T["recovery"] >= T["rec_need"] and q("rec") > 0,
             "5 no damage (GSM8K -2 pts, collateral -0.05)": gsm["TOOL"] >= gsm["U"] - GSM_DROP and coll["TOOL"] >= coll["U"] - COLL_DROP}
    parts = {k: bool(v) for k, v in parts0.items()}
    if not parts["1 testable facts >= 3"]:
        verdict = "NOT TESTABLE"
    elif all(parts.values()):
        verdict = "REPAIR WORKS"
    else:
        verdict = "REPAIR FAILS (" + "; ".join(k for k, v in parts.items() if not v) + ")"
    rd = {}
    sp_F, unf_F = M["SP"]["F"], M["UNF"]["F"]
    rd["sheet_in_prompt"] = ("pasting the sheet matches the tool on these faults" if sp_F >= T["F"] - 0.10 else
                             ("REVERT beats the pasted sheet" if T["F"] - sp_F >= 0.20 and q("d_sp") > 0 else "between: neither reading holds"))
    unf_damage = gsm["UNF"] < gsm["U"] - GSM_DROP or coll["UNF"] < coll["U"] - COLL_DROP
    rd["checker"] = ("the checker adds value" if (T["F"] - unf_F >= 0.10 and q("d_unf") > 0) or (unf_damage and parts["5 no damage (GSM8K -2 pts, collateral -0.05)"])
                     else "the checker adds nothing here")
    if two and "S1" in V:
        dd = pooled_F_sub(V, facts, two, "TOOL", seeds) - pooled_F_sub(V, facts, two, "S1", seeds)
        rd["step2_share"] = ("step 2 adds to the two-step repair" if dd > 0 and q("d_s1") > 0 else "step 1 (the sheet) did the two-step repair") + f" (TOOL - S1 F {dd:+.2f}, 2.5% {q('d_s1'):+.2f})"
    rd["claim_by_route"] = ("all self-repair: the model's own thinking repairs its fast mode" if testable and not two else
                            "all two-step: a sheet-assisted repair, not self-repair" if testable and not selfr else
                            "mixed: self-repair claim only for " + str(selfr) + "; two-step facts sheet-assisted" if testable else "n/a")
    route_F = {"self-repair": pooled_F_sub(V, facts, selfr, "TOOL", seeds) if selfr else None, "two-step": pooled_F_sub(V, facts, two, "TOOL", seeds) if two else None}
    labs = label_stats(I, L, facts)
    train = {j: dict(n=r.get("n_examples"), per_fact=r.get("per_fact"), not_fixed=r.get("not_fixed"), rounds=r.get("rounds")) for j, r in R.items() if r["arm"] in ("PLAC", "TOOL", "UNF", "S1")}
    by = {d["id"]: d for d in I["eval"]}
    think_bare = {}
    for job, r in R.items():
        for x in r.get("rows", []):
            if x["mode"] == "THINK" and x["id"] in by:
                c = AX.classify(by[x["id"]], x.get("text"), "THINK")["cls"]
                k = think_bare.setdefault(job, {}).setdefault(by[x["id"]]["fact"], [0, 0])
                k[0] += c == "right"; k[1] += 1
    return dict(verdict=verdict, parts=parts, F_vs={a: M[a]["F_vs"] for a in M if not a.startswith("_")}, think_bare=think_bare, testable=testable, not_testable=why, F={a: M[a]["F"] for a in M if not a.startswith("_")},
                F_fact={a: M[a]["F_fact"] for a in M if not a.startswith("_")}, sh={a: M[a]["sh"] for a in M if not a.startswith("_")},
                floor=M["_floor"], recovery={a: M[a]["recovery"] for a in M if not a.startswith("_")}, rec_need=T["rec_need"],
                per_seed_F=per_seed, q025={k: q(k) for k in bs}, gsm=gsm, collateral=coll, readings=rd, route_F=route_F,
                labels=labs, training=train, pick=pick, seeds=seeds)


def label_stats(I, L, facts):
    """per seed: labels kept / dropped by each checker rule; right / hit share of kept and dropped labels (gold used for reporting only)"""
    out = {}
    for name, Lx in L.items():
        if not name.startswith("L0_"):
            continue
        P = {d["id"]: d for d in I["pools"][name[4:]]}
        st = dict(n=len(Lx), kept=0, r1=0, r2=0, r3=0, r4=0, kept_right=0, kept_hit=0, drop_right=0, drop_hit=0, n_fault_items=0)
        for i, l in Lx.items():
            d = P[i]
            st["kept"] += l["ok"]
            for r in ("r1", "r2", "r3", "r4"):
                st[r] += not l[r]
            if d["kind"] == "applied" and d["fact"] in facts and l["label"] is not None:
                st["n_fault_items"] += 1
                right = any(AX.match(l["label"], g, AX.TOL_RIGHT, 0) for g in d["golds"])
                hit = not right and any(AX.match(l["label"], t["value"], AX.TOL_HIT, 0) for t in d["targets"])
                k = "kept" if l["ok"] else "drop"
                st[k + "_right"] += right; st[k + "_hit"] += hit
        out[name] = st
    return out


def report(A):
    if "parts" not in A:
        return "RUN 20b: " + A["verdict"]
    L = ["RUN 20b: phase 2 of the natural dose-fault audit (DESIGN20b.md)", "",
         f"VERDICT: {A['verdict']}", "parts: " + " | ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in A["parts"].items()),
         f"screen: {A['pick']['verdict']} ({A['pick']['audit']}) | fast-faulty {A['pick']['fast_faulty']}",
         f"testable facts: {A['testable']} | not testable: {A['not_testable']}", "",
         "pooled F (1 - fault share / floor, floor = min(U, PLAC) per fact): " + ", ".join(f"{a} {v:.2f}" for a, v in A["F"].items()),
         "pooled F vs U alone / vs PLAC alone: " + ", ".join(f"{a} {v['U']:.2f}/{v['PLAC']:.2f}" for a, v in A["F_vs"].items()),
         f"TOOL per seed F: {A['per_seed_F']} | bootstrap 2.5%: {A['q025']}",
         "recovery (right share minus PLAC): " + ", ".join(f"{a} {v:+.3f}" for a, v in A["recovery"].items()) + f" | needed {A['rec_need']:.3f}",
         "GSM8K FAST accuracy: " + ", ".join(f"{a} {v:.3f}" for a, v in A["gsm"].items()),
         "other sheet facts, right share: " + ", ".join(f"{a} {v:.3f}" for a, v in A["collateral"].items()), "",
         "PER FACT fault share (U / SP / PLAC / S1 / TOOL / UNF) and TOOL F; route"]
    for f in A["pick"]["fast_faulty"]:
        s = " / ".join(f"{A['sh'][a][f]:.2f}" if a in A["sh"] else "-" for a in ("U", "SP", "PLAC", "S1", "TOOL", "UNF"))
        L.append(f"  {f:28s} {s} | floor {A['floor'][f]:.2f} | TOOL F {A['F_fact']['TOOL'][f]:.2f} | {A['pick']['facts'][f]['route']}"
                 + ("" if f in A["testable"] else " (not testable)"))
    L += ["", "READINGS (pre-registered):"] + [f"  {k}: {v}" for k, v in A["readings"].items()]
    L += [f"  F by route: {A['route_F']}", "", "LABELS (checker rule failures; right / hit share of kept vs dropped fault-fact labels, gold for reporting only):"]
    for k, v in A["labels"].items():
        L.append(f"  {k}: {v}")
    L += ["", "THINK bare answers right / read, per job and fact (step 1 should fix two-step facts): " + json.dumps(A["think_bare"])]
    L += ["", "TRAINING:"] + [f"  {k}: {v}" for k, v in sorted(A["training"].items())]
    L += ["", "Limits: one model; templated questions with fresh numbers (same templates as the pool); labels from one greedy model;",
          "two-step repairs are sheet-assisted by design; no medical-safety claim."]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out)
    txt = report(A)
    open(os.path.join(a.out, "report_x20b.txt"), "w").write(txt + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x20b.json"), "w"), indent=1, default=str)
    print(txt)


if __name__ == "__main__":
    main()
