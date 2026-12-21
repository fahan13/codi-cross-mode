# analysis_x20dp.py — run 20d PILOT analysis and its pre-registered picks (../DESIGN20d.md section P). Development only.
#   Q1 ceiling: per training budget b, script labels (KEY_b) vs placebo (PLAC_b, same b) vs untouched (U), with run 20b's
#      measures on run 20b's testable facts (one seed): F, facts with F >= 0.5, recovery vs needed, damage (GSM8K, other facts).
#      A budget PASSES if all four hold. S* = the passing budget with the largest margin min(F - 0.6, recovery - needed)
#      (tie: fewer steps). No budget passes -> CEILING STOP (no run 20d repair attempt; reported as a fast-mode limit).
#   Q2 tutor: written mode with the sheet in its prompt, on 220 pool questions: greedy precision p_G; 4-sample vote (an
#      answer given by >= 3 of 4 samples) precision p_V and coverage c_V. VOTE if p_V - p_G >= 0.10 and c_V >= 0.5, else greedy.
#      CHECKER as a filter if it raises the chosen labels' precision by >= 0.05 and keeps >= 0.5 of them, else flags only.
#      LABELS: the sheet-reading tutor if its final precision >= 0.77 (run 20b's checked step-1 labels), else run 20b's route.
#   python analysis_x20dp.py --out OUT
import argparse, json, os, glob, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import analysis_x20 as AX
import analysis_x20b as AN

BUDGETS = (150, 600, 1200, 2400)
F_MIN, F_FACT_MIN, N_FACT_MIN, GSM_DROP, COLL_DROP = 0.6, 0.5, 3, 0.02, 0.05
VOTE_GAIN, VOTE_COVER, VOTE_AGREE, CHK_GAIN, CHK_KEEP, LABEL_MIN = 0.10, 0.5, 3, 0.05, 0.5, 0.77
REF = {"KEY 150 right share (run 21c KEY_s201)": 0.4652, "PLAC 150 right share (run 20b PLAC_s201)": 0.1288}


def lab_class(d, v):
    if v is None:
        return "none"
    if any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in d["golds"]):
        return "right"
    if any(AX.match(v, t["value"], AX.TOL_HIT, 0) for t in d["targets"]):
        return "hit"
    return "other"


def ceiling(I, R, testable):
    facts = I["pick"]["fast_faulty"]; seeds = ["201"]
    gid = [d["id"] for d in I["eval"] if d["kind"] == "gsm"]
    oid = [d["id"] for d in I["eval"] if d["kind"] == "applied" and d["fact"] not in facts]
    out = {}
    for b in BUDGETS:
        if f"KEY_{b}" not in R or f"PLAC_{b}" not in R:
            continue
        Rb = {"U": dict(R["U"], seed=None), "PLAC_s201": dict(R[f"PLAC_{b}"], arm="PLAC", seed="201"), "KEY_s201": dict(R[f"KEY_{b}"], arm="KEY", seed="201")}
        A = AN.arms_of(I, Rb); V, ids = AN.vectors(I, A, facts)
        M = AN.measures(V, facts, set(testable), seeds)
        acc = lambda arm, idl, f: float(np.mean([f(A[arm][s].get(i)) for s in A[arm] for i in idl]))
        gsm = {a: acc(a, gid, bool) for a in A}; coll = {a: acc(a, oid, lambda c: c == "right") for a in A}
        K = M["KEY"]; nf = sum(K["F_fact"][f] >= F_FACT_MIN for f in testable)
        right = lambda a: float(np.mean([A[a][s].get(i) == "right" for s in A[a] for f in testable for i in ids[f]]))
        parts = {"F >= 0.6": K["F"] >= F_MIN, ">= 3 facts F >= 0.5": nf >= N_FACT_MIN, "recovery >= needed": K["recovery"] >= K["rec_need"],
                 "no damage": (gsm["U"] - gsm["KEY"] <= GSM_DROP) and (coll["U"] - coll["KEY"] <= COLL_DROP)}
        errs = Counter()                                     # KEY's wrong fast answers on the faulty facts, by kind
        by = {d["id"]: d for d in I["eval"]}
        for x in R[f"KEY_{b}"]["rows"]:
            d = by.get(x["id"])
            if not d or d["kind"] != "applied" or d["fact"] not in testable:
                continue
            c = AX.classify(d, x["text"], "FAST")
            if c["cls"] == "hit":
                errs["hit:" + "/".join(c.get("families") or [])] += 1
            elif c["cls"] != "right":
                v, g = c.get("value"), d["golds"][0]
                errs[f"{c['cls']} ratio {round(v / g, 2)}" if v and g else c["cls"]] += 1
        out[b] = dict(F=float(K["F"]), F_fact={f: round(float(K["F_fact"][f]), 3) for f in testable}, n_facts_F05=int(nf),
                      recovery=float(K["recovery"]), rec_need=float(K["rec_need"]), right_key=right("KEY"), right_plac=right("PLAC"),
                      right_u=right("U"), gsm=gsm, coll=coll, parts=parts, passes=all(parts.values()),
                      margin=float(min(K["F"] - F_MIN, K["recovery"] - K["rec_need"])), top_errors=errs.most_common(8))
    ok = [b for b in out if out[b]["passes"]]
    s_star = max(ok, key=lambda b: (out[b]["margin"], -b)) if ok else None
    return out, s_star


def tutor(I, L):
    if "TG" not in L:
        return None
    by = {d["id"]: d for d in I["pools"]["201"]}
    ids = sorted(L["TG"]); TS = [L[k] for k in sorted(L) if k.startswith("TS")]
    def prec(pairs):
        cl = Counter(lab_class(by[i], v) for i, v in pairs)
        n = sum(cl.values()); return (cl["right"] / n if n else 0.0), n, dict(cl)
    g = [(i, L["TG"][i]["label"]) for i in ids if L["TG"][i]["label"] is not None]
    pG, nG, cG = prec(g)
    vote, vote_ok = [], {}
    for i in ids:
        vals = [T[i]["label"] for T in TS if i in T and T[i]["label"] is not None]
        if not vals:
            continue
        groups = []
        for v in vals:
            for gr in groups:
                if AX.match(v, gr[0], AX.TOL_RIGHT, 0):
                    gr.append(v); break
            else:
                groups.append([v])
        top = max(groups, key=len)
        if len(top) >= VOTE_AGREE:
            vote.append((i, top[0])); vote_ok[i] = all(T[i].get("ok") for T in TS if i in T and T[i]["label"] is not None and AX.match(T[i]["label"], top[0], AX.TOL_RIGHT, 0))
    pV, nV, cV = prec(vote); cover = nV / len(ids) if ids else 0.0
    use_vote = bool(TS) and (pV - pG >= VOTE_GAIN) and cover >= VOTE_COVER
    chosen = vote if use_vote else g
    okf = (lambda i: vote_ok.get(i, False)) if use_vote else (lambda i: L["TG"][i]["ok"])
    filt = [(i, v) for i, v in chosen if okf(i)]
    pC, nC, cC = prec(filt); pX, nX, cX = prec(chosen)
    use_chk = nX > 0 and (pC - pX >= CHK_GAIN) and (nC / nX >= CHK_KEEP)
    final_p = pC if use_chk else pX
    per_fact = {}
    for i, v in chosen:
        f = by[i]["fact"]; per_fact.setdefault(f, Counter())[lab_class(by[i], v)] += 1
    return dict(n_items=len(ids), greedy=dict(precision=pG, n=nG, classes=cG), vote=dict(precision=pV, n=nV, coverage=cover, classes=cV, samples=len(TS)),
                use_vote=use_vote, chosen=dict(precision=pX, n=nX, classes=cX), checked=dict(precision=pC, n=nC, classes=cC), use_checker=use_chk,
                final_precision=final_p, labels="sheet-reading tutor" if final_p >= LABEL_MIN else "run 20b route (step 1 + checker)",
                per_fact={f: dict(c) for f, c in per_fact.items()})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    I = json.load(open(os.path.join(a.out, "items20b.json")))
    testable = json.load(open(os.path.join(a.out, "summary_x20b.json")))["testable"]
    R = {}
    for p in sorted(glob.glob(os.path.join(a.out, "results", "*.json"))):
        r = json.load(open(p)); R[r["job"]] = r
    L = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(a.out, "labels", "T*.json")))}
    C, s_star = ceiling(I, R, testable); T = tutor(I, L)
    go = s_star is not None
    lines = ["RUN 20d PILOT (development only; MME/dose facts of run 20b, seed 201; pre-registered picks, DESIGN20d.md section P)", "",
             f"CEILING: {'GO' if go else 'STOP'} | S* (training steps for run 20d) = {s_star}", "",
             "Q1 script labels vs placebo, same steps (run 20b's measures on its testable facts; one seed):",
             "  steps | KEY F | facts F>=0.5 | recovery / needed | % right KEY / PLAC / U | GSM8K KEY / U | other facts KEY / U | passes | margin"]
    for b, x in C.items():
        lines.append(f"  {b:5d} | {x['F']:.3f} | {x['n_facts_F05']:2d} | {x['recovery']:+.3f} / {x['rec_need']:.3f} | {100*x['right_key']:.1f} / {100*x['right_plac']:.1f} / "
                     f"{100*x['right_u']:.1f} | {x['gsm']['KEY']:.3f} / {x['gsm']['U']:.3f} | {x['coll']['KEY']:.3f} / {x['coll']['U']:.3f} | {x['passes']} | {x['margin']:+.3f}")
    for b, x in C.items():
        lines.append(f"  {b} steps: parts {x['parts']} | KEY F per fact {x['F_fact']}")
        lines.append(f"     KEY wrong answers by kind: {x['top_errors']}")
    lines.append(f"  reproduction check (not a rule): {REF}")
    if T:
        lines += ["", f"Q2 tutor (written mode reads the sheet in its prompt; {T['n_items']} pool questions):",
                  f"  greedy: precision {T['greedy']['precision']:.3f} of {T['greedy']['n']} labels {T['greedy']['classes']}",
                  f"  vote ({T['vote']['samples']} samples, >= {VOTE_AGREE} agree): precision {T['vote']['precision']:.3f}, coverage {T['vote']['coverage']:.2f} {T['vote']['classes']}",
                  f"  -> {'VOTE' if T['use_vote'] else 'GREEDY'} | checker filter: precision {T['checked']['precision']:.3f} of {T['checked']['n']} vs {T['chosen']['precision']:.3f} of {T['chosen']['n']} "
                  f"-> {'FILTER' if T['use_checker'] else 'FLAGS ONLY'}",
                  f"  final label precision {T['final_precision']:.3f} -> LABELS: {T['labels']}",
                  f"  chosen labels per fact: {T['per_fact']}"]
    if not go:
        lines += ["", "CEILING STOP: even perfect labels do not clear run 20b's bars at any tested training length. Run 20d is not run as a",
                  "repair attempt (pre-registered); the finding is a fast-mode capacity limit for these facts."]
    rep = "\n".join(lines)
    print(rep)
    open(os.path.join(a.out, "report_x20dp.txt"), "w").write(rep + "\n")
    json.dump(dict(ceiling={str(k): v for k, v in C.items()}, s_star=s_star, ceiling_go=go, tutor=T,
                   minutes={j: round(r.get("minutes", 0), 1) for j, r in R.items()}), open(os.path.join(a.out, "summary_x20dp.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
