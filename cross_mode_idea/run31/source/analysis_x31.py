# analysis_x31.py — run 31's table, verdicts (../DESIGN31.md) and chart. Scorers, intervals and the damage rule are the frozen code of runs 26 to 28; run 28's repair and the untouched model are the filed answers
# (data31.b64, data27.b64) on the same questions. The right answers of the training notes are opened only here.
#   python analysis_x31.py --out OUT      -> report_x31.txt, summary_x31.json, more_labels_31.png
import argparse, collections, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import analysis_x27 as A27
import analysis_x28 as A28
import run31 as R31
R27, N = R31.R27, R31.N; arr, compare, damage, pct, mean, avg = A27.arr, A27.compare, A27.damage, A27.pct, A28.mean, A28.avg
MARGIN, NAMES = A28.MARGIN, A28.NAMES; OLD, L28, P = A27.OLD, tuple(f"NNEAR_s{s}" for s in (201, 202, 203)), "NMORE"
MIN_RIGHT = 200                                              # fewer more right labels than this: the change the run is about did not happen


def better(D, n):
    """the question of the run: new repair minus run 28's on the 144 confirm notes"""
    if n < 2:
        return f"NOT ASSESSABLE ({n} seeds)"
    v = ("BETTER" if D["lo_seeds"] > 0 else "BETTER ON THESE SEEDS (with seeds drawn again the interval includes 0)") if D["lo"] > 0 else ("WORSE" if D["hi_seeds"] < 0 else "WORSE ON THESE SEEDS (with seeds drawn again the interval includes 0)") if D["hi"] < 0 else "NO LARGE DIFFERENCE" if D["lo"] > -0.10 and D["hi"] < 0.10 else "UNCLEAR"
    return ("" if n == 3 else "PROVISIONAL (2 of 3 seeds): ") + v


def status(v):
    """v: right / wrong (1 / 0) of the labels that one dose pattern has"""
    return "no label" if not v else "mostly right" if np.mean(v) >= 0.5 else "mostly wrong"


def labels(out, I, cfg, D, G):
    """what the asks gave, scored with the right answers (reporting only)"""
    ok = lambda v, i: int(any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in G["train"][i]["golds"])); sh = lambda xs: dict(labels=len(xs), right=int(sum(xs)), share_right=mean(xs)); fact = {d["id"]: d["fact"] for d in I["notes31"] + D["train"]}
    Q = R31.answers(out, I); P_ = {i: R31.pick(a, cfg["SAME_ANSWER"]) for i, a in Q.items()}; new = {i: v for i, (v, _) in P_.items() if v is not None}; old = dict(map(tuple, D["clean"]))
    why = {w: sh([ok(P_[i][0], i) for i in P_ if P_[i][1] == w and P_[i][0] is not None]) | dict(notes=sum(x[1] == w for x in P_.values())) for w in ("two agree", "only answer", "they differ", "no answer")}
    asks = {f"ask {k + 1}": sh([ok(a[k], i) for i, a in Q.items() if a[k] is not None]) for k in range(3)}; st = {}
    for j in R31.ASKS:
        p = os.path.join(out, "own", j + ".json"); st[j] = dict(collections.Counter(x["why"] for x in json.load(open(p)))) if os.path.exists(p) else None
    o, n = [ok(v, i) for i, v in old.items()], [ok(v, i) for i, v in new.items()]; reg = {}
    for w, L in (("old", old), ("all", {**old, **new})):
        t = collections.defaultdict(list); [t[G["train"][i]["reg"]].append(ok(v, i)) for i, v in L.items()]; reg[w] = t
    return dict(run28=sh(o), new=sh(n), together=sh(o + n), by_reason=why, by_ask=asks, outcome_per_job=st, more_right=int(sum(n)), by_drug={f: dict(run28=sh([ok(v, i) for i, v in old.items() if fact[i] == f]), new=sh([ok(v, i) for i, v in new.items() if fact[i] == f])) for f in sorted(set(fact.values()))}), reg


def analyse(out):
    I = json.load(open(os.path.join(out, "items27.json"))); I.update(json.load(open(os.path.join(out, "items28.json")))); cfg = json.load(open(os.path.join(out, "config.json"))); X, I["notes31"] = R31.load31(); D, G = R27.load_data(), X["score"]; smoke = cfg["SMOKE"]; cut = (lambda s: s[:6]) if smoke else (lambda s: s)
    J = {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}; done = {j: r for j, r in J.items() if not r.get("skipped")}; reads = {j: r for j, r in done.items() if r.get("read")}
    own = {(r["read"], r["arm"]): r["rows"] for r in reads.values() if r["read"] in R31.R28.OWN_WORDS}; C, note = A28.scores(out, {j: r for j, r in reads.items() if r["read"] not in R31.R28.OWN_WORDS}, own, I); F = {}
    for src in (D["filed"], X["filed"], {r: {a: "".join(str(c[i]) for i in sorted(c)) for a, c in v.items()} for r, v in C.items()}):           # filed answers first, then this run's
        for r, v in src.items():
            F.setdefault(r, {}).update({a: arr(cut(s)) for a, s in v.items()})
    if note:                                                                                                                                 # IFEval: only comparable when every prompt was checked
        F["IFE"] = {a: v for a, v in F["IFE"].items() if v.size == F["IFE"]["U"].size}
    tr = sorted(j for j in done if j.startswith(P) and "__" not in j); S = [a for a in tr if all(f"{t}__{a}" in done for t in R31.TESTS)]; T = S if len(S) >= 2 else tr; same = lambda arms, use: [a for a in arms if a.split("_s")[1] in {b.split("_s")[1] for b in use}]
    A = dict(freeze=cfg.get("FREEZE_31"), ifeval_note=note, seeds_trained=tr, seeds_with_every_test=S, seeds_used_for_damage=T, skipped={j: r["skipped"][:300] for j, r in J.items() if r.get("skipped")}, third_ask_left_out={j: r["left_out"] for j, r in done.items() if r.get("left_out")},
             share={r: {a: mean(v) for a, v in F[r].items()} for r in NAMES if r in F and any(a.startswith(P) for a in F[r])}, diffs={}, damage={}, minutes={j: r["minutes"] for j, r in done.items()},
             own_answers={j: {k: r.get(k) for k in ("n", "kept", "same_as_filed") if r.get(k) is not None} for j, r in done.items() if j.startswith("GEN")}, training={j: {k: done[j].get(k) for k in ("n_dose", "n_new_labels", "new_labels", "dose_steps", "own", "n_nearby", "skipped_steps", "steps_out_of_memory", "train_minutes", "loss_curve")} for j in tr})
    if "IFE" in A["share"]:
        A["share"]["IFE"].update({a: v for a, v in X["ife28"].items() if a != "U"})
    # ---- does this machine give run 28's practice answers?
    for j, h in X["own28"].items():
        p = os.path.join(out, "own", j + ".json")
        if os.path.exists(p) and not smoke:
            Y = json.load(open(p)); import hashlib; A["own_answers"].setdefault(j, {})["same_as_run28"] = [sum(x["keep"] and hashlib.sha256(x["target"].encode()).hexdigest()[:2] == h[2 * k:2 * k + 2] for k, x in enumerate(Y)), len(h) // 2 - h.count("--")]
    sm = [v["same_as_run28"] for v in A["own_answers"].values() if v.get("same_as_run28")]; A["practice_as_run28"] = mean([a / b for a, b in sm if b])
    have = all(os.path.exists(os.path.join(out, "own", j + ".json")) for j in R31.ASKS); A["labels"], reg = labels(out, I, cfg, D, G) if have else (None, None)
    # ---- the repair: "The answer is" written for the model
    ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"] + I["new"]}; fast, V = {}, {}
    for j in tr:
        for x in done[j]["rows"]:
            n = {"eval22": "formats" if ev[x["id"]].get("fmt") != "A" else None}.get(x["set"], x["set"])
            if n:
                fast.setdefault(n, {}).setdefault(j, {})[x["id"]] = int(AX.classify(ev[x["id"]], x["text"], "FAST")["cls"] == "right")
    for n, v in fast.items():
        V[n] = {a: arr([c[i] for i in sorted(c)]) for a, c in v.items()}; k = len(next(iter(V[n].values()))); V[n].update({a: arr(s)[:k] for a, s in X["filed"].get("fast_" + n, {}).items()})
        m = {"formats": "new", "new": None}.get(n, n); V[n].update({a: arr(D["ref"][a][m])[:k] for a in D["ref"] if m in D["ref"][a]})
        if n != "formats":
            A["diffs"][f"{n}: new - run 28"] = compare([V[n][a] for a in tr], [V[n][a] for a in same(L28, tr)])
    A["fast"] = {n: {a: mean(x) for a, x in v.items()} for n, v in V.items()}
    if tr:
        d = A["diffs"]["confirm: new - run 28"]; A["better"] = better(d, len(tr)); A["repair"] = A27.repair(compare([V["confirm"][a] for a in tr], [V["confirm"][a] for a in same(OLD, tr)]))
        both = lambda a: np.concatenate([V["confirm"][a], V["dev"][a]]); A["diffs"]["confirm and dev notes together: new - run 28"] = compare([both(a) for a in tr], [both(a) for a in same(L28, tr)])
        if have and A["labels"]["more_right"] < MIN_RIGHT and not smoke:
            A["better"] = f"NOT TESTED: only {A['labels']['more_right']} more right labels, {MIN_RIGHT} were needed (the difference would read {A['better']})"
    else:
        A["better"] = A["repair"] = "NOT ASSESSABLE"
    # ---- where a change should show (rule fixed in the design): confirm notes by what the training holds for their dose pattern, before and after
    if have and tr:
        seen = {x["reg"] for x in G["train"].values()}; ids = sorted(fast["confirm"][tr[0]]); grp = collections.defaultdict(list)
        for k, i in enumerate(ids):
            r = G["confirm"][i]["reg"]; a, b = status(reg["old"].get(r)), status(reg["all"].get(r)); grp["dose pattern in no training note" if r not in seen else f"{a}, stays so" if a == b else f"{a} -> {b}"].append(k)
        z = lambda arms, ks: mean([V["confirm"][a][ks].mean() for a in arms]); A["by_labels"] = {g: dict(notes=len(k), run28=z(same(L28, tr), k), new=z(tr, k)) for g, k in sorted(grp.items())}
    # ---- damage: run 28's rule, and the difference to run 28
    g = lambda r, arms: [F[r][a] for a in arms if a in F.get(r, {})]
    for r in NAMES:
        if r not in A["share"] or not g(r, T):
            continue
        A["diffs"][f"{r}: new - untouched"] = d = compare(g(r, T), g(r, ["U"]))
        if r in MARGIN:
            A["damage"][r] = "NOT TESTABLE" if F[r]["U"].mean() < 0.20 and not smoke else damage(d, MARGIN[r])
        old = same(L28, [a for a in T if a in F.get(r, {})])      # the same seeds on both sides
        if g(r, old):
            A["diffs"][f"{r}: new - run 28"] = compare(g(r, T), g(r, old))
    fr = [A["share"]["NOTEF"][a] for a in T if a in A["share"].get("NOTEF", {})]; A["own_words"] = dict(free=mean(fr), forced_start=mean([A["fast"]["confirm"][a] for a in T])) if fr else None
    use = bool(fr) and A["own_words"]["free"] - A["own_words"]["forced_start"] > -0.10; A["repair_in_normal_use"] = ("HOLDS" if use else "DOES NOT HOLD") if fr else "NOT ASSESSABLE"
    A["overall_run28_rule"] = A28.overall(A["repair"], use, A["damage"], MARGIN, len(S) if len(S) >= 2 else min(1, len(S)))
    A["finished"] = {r: {**{a: mean(arr(cut(s))) for a, s in D["closed"][r].items() if a == "U"}, **{a: mean([y["closed"] for y in reads[f"{r}__{a}"]["rows"]]) for a in T if f"{r}__{a}" in reads}} for r in ("GSMT", "MMLUT", "NOTET")}
    A["bare"] = {}; [A["bare"].setdefault(r, {}).update({a: mean([A27.bare(x["text"]) for x in rows])}) for (r, a), rows in own.items()]
    fact = {d["id"]: d["fact"] for k in ("facts", "near", "drug") for d in I[k]}; A["by_fact"] = {}
    for r in ("FACTF", "NEARF", "DRUGF"):
        ids = sorted(next(iter(C[r].values()))) if C.get(r) else []; k = {f: [n for n, i in enumerate(ids) if fact[i] == f] for f in dict.fromkeys(fact[i] for i in ids)}; A["by_fact"].update({f"{r} {f}": {w: mean([F[r][a][n].mean() for a in arms if a in F[r]]) for w, arms in (("untouched", ["U"]), ("run 28", L28), ("new", T))} for f, n in k.items()})
    if smoke:
        A["better"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]"
    return A


def report(A):
    ps = lambda t, p: str([pct(x) for a, x in sorted(t.items()) if a.startswith(p)]); lab = A["labels"]; one = lambda x: f"{x['labels']} labels, {x['right']} right ({pct(x['share_right'])}%)"
    L = [f"RUN 31: run 28's repair with more training answers from longer thinking (rules: DESIGN31.md) | freeze {A['freeze']}", "", f"IS THE REPAIR BETTER THAN RUN 28'S (144 confirm notes): {A['better']}"]
    L += [f"  {k}: {A27.fmt(A['diffs'][k])}" for k in ("confirm: new - run 28", "confirm and dev notes together: new - run 28", "new: new - run 28") if k in A["diffs"]] + ["  (new: = the 64 notes whose dose pattern no training note has; described)"]
    L += [f"DAMAGE, by run 28's rule: {A['overall_run28_rule']}", f"  the repair against run 23's: {A['repair']} | with nothing written for the model: {A['repair_in_normal_use']} {A['own_words']} | seeds {A['seeds_used_for_damage']} (trained {A['seeds_trained']})"]
    L += [f"  {NAMES[r]}: {A['damage'].get(r, 'MISSING')} (limit {100 * m:.0f} points)" for r, m in MARGIN.items()] + ["  LITTLE DAMAGE = a loss as large as the limit is ruled out; it is never 'no damage'."]
    if lab:
        L += ["", "THE LABELS (right answers used for this table only)", f"  run 28's: {one(lab['run28'])}", f"  new: {one(lab['new'])}", f"  together: {one(lab['together'])}"] + [f"  {w}: {x['notes']} notes" + (f", {x['right']} of {x['labels']} right ({pct(x['share_right'])}%)" if x["labels"] else "") for w, x in lab["by_reason"].items()]
        L += [f"  {k}: {one(x)}" for k, x in lab["by_ask"].items()] + [f"  what each job gave: {lab['outcome_per_job']}"] + [f"  {f}: run 28 {one(x['run28'])} | new {one(x['new'])}" for f, x in lab["by_drug"].items()]
    L += [f"THIRD ASK LEFT OUT: {A['third_ask_left_out']}"] if A["third_ask_left_out"] else []
    L += ["", "Confirm notes by the labels that the training holds for their dose pattern, before -> after | notes | run 28 | new"] + [f"  {g} | {x['notes']} | {pct(x['run28'])} | {pct(x['new'])}" for g, x in A.get("by_labels", {}).items()] + ["  (rule of the design: a gain mostly in the groups whose labels changed points to the labels; an equal gain in 'mostly right, stays so' points to the extra steps or to the seeds)"]
    L += ["", f"SKIPPED (run the notebook again with this version attached): {A['skipped']}"] if A["skipped"] else []
    L += [f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else []
    q = A.get("practice_as_run28"); L += [f"The model's own practice answers equal to run 28's: {pct(q)}%" + ("" if q >= 0.9 else ": UNDER 90%, SO THE PRACTICE DATA DIFFER FROM RUN 28'S TOO, name it next to the result")] if q is not None else []
    L += ["", "The repair, fast, 'The answer is' written for the model, % right | untouched | run 23 | run 25 cleaner labels | true answers | run 28 | NEW | run 28 per seed | new per seed"]
    L += [f"  {n} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NCLEAN'))} | {pct(avg(t, 'NORACLE'))} | {pct(avg(t, 'NNEAR'))} | {pct(avg(t, P))} | {ps(t, 'NNEAR')} | {ps(t, P)}" for n, t in A["fast"].items()]
    L += ["", "% right | untouched | run 23 | run 28 | NEW | run 28 per seed | new per seed"] + [f"  {NAMES[r]} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NNEAR'))} | {pct(avg(t, P))} | {ps(t, 'NNEAR')} | {ps(t, P)}" for r, t in A["share"].items()]
    L += ["", f"Finished thinking: {A['finished']}", f"Share of answers that are only a number: {A['bare']}", "", "Differences in points [95% interval over questions, seeds averaged]"] + [f"  {k}: {A27.fmt(v)}" for k, v in A["diffs"].items()]
    L += ["", "By fact, % right | untouched | run 28 | new"] + [f"  {f} | {pct(t['untouched'])} | {pct(t['run 28'])} | {pct(t['new'])}" for f, t in A["by_fact"].items()]
    return "\n".join(L + ["", f"own answers: {A['own_answers']}", f"training: {A['training']}", f"minutes: {A['minutes']}"])


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = [("fresh notes, fast\n(the repair)", A["fast"].get("confirm", {}))] + [(NAMES[r].replace(", ", ",\n", 1), A["share"][r]) for r in MARGIN if r in A["share"]]; fig, ax = plt.subplots(figsize=(15.5, 4.6)); W = 0.27
    for j, (p, lab, col) in enumerate((("U", "untouched", "#8a8a8a"), ("NNEAR", "run 28's repair", "#7fb2d9"), (P, "run 31: more labels", "#1f4e79"))):
        v = [avg(t, p) for _, t in rows]; x = [i + (j - 1) * W for i in range(len(rows))]; ax.bar(x, [q or 0 for q in v], W * 0.94, color=col, label=lab); [ax.text(a, q + 0.01, f"{100 * q:.0f}", ha="center", fontsize=8) for a, q in zip(x, v) if q is not None]
    ax.set_xticks(range(len(rows)), [n for n, _ in rows], fontsize=7.5); ax.set_ylim(0, 1.15); ax.set_ylabel("share right"); ax.legend(frameon=False, fontsize=9, ncol=3, loc="upper center"); ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x31.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x31.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "more_labels_31.png"))
    except Exception as x:
        print("chart not drawn:", x)
