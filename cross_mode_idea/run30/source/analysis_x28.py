# analysis_x28.py — run 28's table, verdicts (../DESIGN28.md) and chart. Scorers, intervals and damage rules are run 26's and run 27's frozen code; the untouched model and the earlier
# repairs are the filed answers (data27.b64, filed27.json) on the same questions.
#   python analysis_x28.py --out OUT      -> report_x28.txt, summary_x28.json, repair_and_damage_28.png
import argparse, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import analysis_x27 as A27
import near28 as N
import run28 as R28
R27 = R28.R27; arr, compare, damage, pct = A27.arr, A27.compare, A27.damage, A27.pct
MARGIN = dict(A27.MARGIN, NEARF=0.10, DRUGF=0.10); SIX = tuple(A27.MARGIN)
NAMES = dict(A27.NAMES, FACTF="10 sheet facts, never practised, fast", NEARF="12 other unit facts, never practised, fast", DRUGF="the repaired drugs, no MME asked, fast", NOTEF="fresh dose notes, fast, own words", NEWF="notes with new regimens, fast, own words")
OLD, CLEAN, L27 = A27.OLD, A27.CLEAN, ("NALL_s201", "NALL_s202")
mean = lambda v: round(float(np.mean(v)), 4) if len(v) else None
avg = lambda t, P: mean([x for a, x in t.items() if a.startswith(P)])


def overall(rep, use, dam, tests, n):
    """run 27's rule on the tests named: n = seeds with every test"""
    if n < 2 or any(t not in dam for t in tests):
        return f"NOT ASSESSABLE ({n} seeds have every test)"
    v = [dam[t] for t in tests]; pre = "" if n == 3 else "PROVISIONAL (2 of 3 seeds): "
    if rep == "REPAIR WEAKER" or not use or "LARGE DAMAGE" in v:
        return pre + "NOT ACHIEVED"
    return pre + ("A REPAIR WITH LITTLE DAMAGE" if rep == "REPAIR KEPT" and all(x.startswith("LITTLE DAMAGE") for x in v) else "OPEN")


def helps(D):
    return "NEARBY PRACTICE HELPS" if D["lo"] > 0 else "IT HURTS" if D["hi"] < 0 else "NO LARGE EFFECT" if D["lo"] > -0.10 and D["hi"] < 0.10 else "UNCLEAR"


def load(out):
    I = json.load(open(os.path.join(out, "items27.json"))); I.update(json.load(open(os.path.join(out, "items28.json")))); cfg = json.load(open(os.path.join(out, "config.json")))
    J = {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}; return I, cfg, J


def scores(out, reads, own, I):
    """C[read][arm][id] = 0/1; own = {(read, arm): rows} answered in own words"""
    C, note = A26.score(out, reads, I); C.pop("GSMS", None); dose = {d["id"]: d for d in I["confirm"] + I["facts"] + I["new"]}; near = {d["id"]: d for d in I["near"] + I["drug"]}
    for (r, a), rows in own.items():
        C.setdefault(r, {})[a] = {x["id"]: int(N.right(near[x["id"]], x["text"]) if x["id"] in near else AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right") for x in rows}
    return C, note


def analyse(out):
    I, cfg, J = load(out); D = R27.load_data(); L = json.load(open(os.path.join(HERE, "filed27.json"))); smoke = cfg["SMOKE"]; cut = (lambda s: s[:6]) if smoke else (lambda s: s)
    done = {j: r for j, r in J.items() if not r.get("skipped")}; reads = {j: r for j, r in done.items() if r.get("read")}
    own = {(r["read"], r["arm"]): r["rows"] for r in reads.values() if r["read"] in R28.OWN_WORDS}
    for x in done.get("UFREE", {}).get("rows", []):
        own.setdefault((x["set"], "U"), []).append(x)
    C, note = scores(out, {j: r for j, r in reads.items() if r["read"] not in R28.OWN_WORDS}, own, I)
    F = {r: {a: arr(cut(s)) for a, s in v.items()} for r, v in D["filed"].items()}                         # filed answers first, then this run's
    for r, v in L.items():
        if r in NAMES:
            F.setdefault(r, {}).update({a: arr(cut(s)) for a, s in v.items()})
    for r, v in C.items():
        for a, c in v.items():
            F.setdefault(r, {})[a] = arr([c[i] for i in sorted(c)])
    if note:                                                                                              # IFEval: only comparable when every prompt was checked
        F["IFE"] = {a: v for a, v in F["IFE"].items() if v.size == F["IFE"]["U"].size}
    tr = {k: sorted(j for j in done if j.startswith(k) and "__" not in j) for k in ("NNEAR", "NCTL")}; S = [a for a in tr["NNEAR"] if all(f"{t}__{a}" in done for t in R28.TESTS)]
    full = len(S) >= 2 and "UFREE" in done; T = S if full else tr["NNEAR"]; K = tr["NCTL"]
    A = dict(freeze=cfg.get("FREEZE_28"), ifeval_note=note, trained=tr, seeds_with_every_test=S, seeds_used=T, skipped={j: r["skipped"][:300] for j, r in J.items() if r.get("skipped")}, share={r: {a: mean(v) for a, v in F[r].items()} for r in NAMES if r in F},
             diffs={}, damage={}, finished={}, right_if_finished={}, bare={}, own_answers={j: {k: r.get(k) for k in ("n", "kept", "same_as_filed", "right_before_filter", "kept_by_fact") if r.get(k) is not None} for j, r in done.items() if j.startswith("GEN")},
             training={j: {k: r.get(k) for k in ("n_dose", "dose_steps", "own", "extra", "extra_steps", "replay_steps", "lr", "skipped_steps", "steps_out_of_memory", "train_minutes", "loss_curve")} for j, r in done.items() if "loss_curve" in r}, minutes={j: r["minutes"] for j, r in done.items()})
    g = lambda r, arms: [F[r][a] for a in arms if a in F.get(r, {})]
    for r in NAMES:
        if g(r, T) and g(r, ["U"]):
            A["diffs"][f"{r}: new - untouched"] = d = compare(g(r, T), g(r, ["U"]))
            if r in MARGIN:
                A["damage"][r] = "NOT TESTABLE" if F[r]["U"].mean() < 0.20 and not smoke else damage(d, MARGIN[r])
        for w, arms in (("run 27", L27), ("control arm", K), ("old repair (run 23)", OLD)):
            if g(r, T) and g(r, arms):
                same = [a for a in T if a.split("_s")[1] in {b.split("_s")[1] for b in arms}] or T; A["diffs"][f"{r}: new - {w}"] = dict(compare(g(r, same), g(r, arms)), seeds=same)
    for r in NAMES:                                                                                       # described: does the control arm recover by itself?
        for w, arms in (("untouched", ["U"]), ("run 27", L27)):
            if g(r, K) and g(r, arms):
                same = [a for a in K if a.split("_s")[1] in {b.split("_s")[-1] for b in arms}] or K; A["diffs"][f"{r}: control arm - {w}"] = dict(compare(g(r, same), g(r, arms)), seeds=same)
    pool = lambda arm: [np.concatenate([F["FACTF"][a], F["NEARF"][a]]) for a in arm if a in F.get("FACTF", {}) and a in F.get("NEARF", {})]          # does it matter that the extra practice was NEARBY?
    s2 = [s for s in cfg["SEEDS"] if all(f"{r}__{k}_s{s}" in done for r in ("FACTF", "NEARF") for k in ("NNEAR", "NCTL"))]
    if len(s2) >= 2:
        A["diffs"]["both sets of unpractised unit facts: new - control arm"] = d = dict(compare(pool([f"NNEAR_s{s}" for s in s2]), pool([f"NCTL_s{s}" for s in s2])), seeds=s2); A["nearness"] = ("" if len(s2) == 3 else "PROVISIONAL (2 of 3 seeds): ") + helps(d)
        z = np.mean(pool([f"NNEAR_s{s}" for s in s2]), 0) - np.mean(pool([f"NCTL_s{s}" for s in s2]), 0); ids = {r: sorted(C[r]["U"]) for r in ("FACTF", "NEARF")} if all("U" in C.get(r, {}) for r in ("FACTF", "NEARF")) else {}
        fact = {d["id"]: d["fact"] for d in I["facts"] + I["near"]}; f = [fact[i] for r in ("FACTF", "NEARF") for i in ids.get(r, [])]                              # described: the same difference with facts, not questions, drawn again
        if len(f) == z.size:
            m = np.array([z[[i for i, y in enumerate(f) if y == x]].mean() for x in dict.fromkeys(f)]); b = np.random.default_rng(28).choice(m, (4000, m.size)).mean(1); A["nearness_by_fact"] = dict(facts=int(m.size), d=round(float(m.mean()), 4), lo=round(float(np.quantile(b, 0.025)), 4), hi=round(float(np.quantile(b, 0.975)), 4))
    else:
        A["nearness"] = f"NOT ASSESSABLE ({len(s2)} seeds have both arms)"
    for r in ("GSMT", "MMLUT", "NOTET"):
        z = {**{a: (arr(cut(s)), F[r][a]) for a, s in D["closed"][r].items()}, **{a: (arr([y["closed"] for y in sorted(reads[f"{r}__{a}"]["rows"], key=lambda y: y["id"])]), F[r][a]) for a in T if f"{r}__{a}" in reads}}
        A["finished"][r] = {a: mean(c) for a, (c, _) in z.items()}; A["right_if_finished"][r] = {a: mean(v[c == 1]) for a, (c, v) in z.items()}
    for (r, a), rows in own.items():
        A["bare"].setdefault(r, {})[a] = mean([A27.bare(x["text"]) for x in rows])
    dg = {d["id"]: d for d in I["drug"]}; mm = lambda a: mean([N.says_mme(dg[x["id"]], x["text"]) for x in own[("DRUGF", a)] if dg[x["id"]]["mme"]])
    A["gives_mme_instead"] = {a: mm(a) for (r, a) in own if r == "DRUGF"}
    by = lambda r, key: {f: {a: mean([C[r][a][i] for i in ids]) for a in C[r]} for f in dict.fromkeys(key(d) for d in I[dict(FACTF="facts", NEARF="near", DRUGF="drug", NEWF="new")[r]]) for ids in [[d["id"] for d in I[dict(FACTF="facts", NEARF="near", DRUGF="drug", NEWF="new")[r]] if key(d) == f and d["id"] in C[r].get("U", {})]] if ids}
    A["by_fact"] = {r: by(r, lambda d: d["fact"]) for r in ("FACTF", "NEARF", "DRUGF", "NEWF") if "U" in C.get(r, {})}
    ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"] + I["new"]}; fast = {}                 # the repair itself, "The answer is" written for the model
    for j in tr["NNEAR"] + K:
        for x in done[j]["rows"]:
            n = {"eval22": "formats" if ev[x["id"]].get("fmt") != "A" else None, "new": "regimens"}.get(x["set"], x["set"])
            if n:
                fast.setdefault(n, {}).setdefault(j, {})[x["id"]] = int(AX.classify(ev[x["id"]], x["text"], "FAST")["cls"] == "right")
    A["fast"], V = {}, {}
    for n, v in fast.items():
        V[n] = {a: arr([c[i] for i in sorted(c)]) for a, c in v.items()}; k = len(next(iter(V[n].values()))); m = {"formats": "new"}.get(n, n)
        V[n].update({a: arr(D["ref"][a][m])[:k] for a in D["ref"] if m in D["ref"][a] and n != "regimens"}); V[n].update({a: arr(s)[:k] for a, s in L.get(n, {}).items()}); A["fast"][n] = {a: mean(x) for a, x in V[n].items()}
        for w, B_ in (("old repair (run 23)", OLD), ("cleaner labels alone (run 25)", CLEAN), ("run 27", L27), ("control arm", K)):
            if T and any(a in V[n] for a in B_):
                same = [a for a in T if a.split("_s")[1] in {b.split("_s")[1] for b in B_}] or T; A["diffs"][f"{n}: new - {w}"] = dict(compare([V[n][a] for a in same], [V[n][a] for a in B_ if a in V[n]]), seeds=same)
    if T:
        seen = {d["id"] for d in D["confirm"] if f"{d['fact']}|{d['tuple']}" in set(D["train_regimens"])}
        A["regimen"] = {w: mean([np.mean([fast["confirm"][a][i] for a in T]) for i in fast["confirm"][T[0]] if (i in seen) == b]) for w, b in (("confirm notes, regimen trained on", True), ("confirm notes, regimen not trained on", False))}
    A["repair"] = A27.repair(A["diffs"]["confirm: new - old repair (run 23)"]) if T else "NOT ASSESSABLE"; A["mixing"] = A27.mixing(A["diffs"]["confirm: new - cleaner labels alone (run 25)"]) if T else "NOT ASSESSABLE"
    fr = [A["share"]["NOTEF"][a] for a in T if a in A["share"].get("NOTEF", {})]; A["own_words"] = dict(free=mean(fr), forced_start=mean([A["fast"]["confirm"][a] for a in T])) if fr else None
    use = bool(fr) and A["own_words"]["free"] - A["own_words"]["forced_start"] > -0.10; A["repair_in_normal_use"] = ("HOLDS" if use else "DOES NOT HOLD") if fr else "NOT ASSESSABLE"; n = len(S) if full else min(1, len(S))
    A["overall"], A["overall_run27_rule"] = overall(A["repair"], use, A["damage"], MARGIN, n), overall(A["repair"], use, A["damage"], SIX, n)
    if smoke:
        A["overall"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]"
    return A


def report(A):
    ps = lambda t, P: str([pct(x) for a, x in sorted(t.items()) if a.startswith(P)])
    L = [f"RUN 28: run 27's repair plus practice next to it (rules: DESIGN28.md) | freeze {A['freeze']}", "", f"OVERALL (eight damage tests): {A['overall']}", f"  by run 27's six tests alone: {A['overall_run27_rule']}", f"  the repair, 144 confirm notes against run 23's: {A['repair']}", f"  the same notes with nothing written for the model: {A['repair_in_normal_use']} (share right {A['own_words']})",
         f"  cost of mixing, against run 25's cleaner labels alone: {A['mixing']}", f"  does it matter that the extra practice was nearby (against the control arm): {A['nearness']} | the same with facts drawn again instead of questions (described): {A.get('nearness_by_fact')}", f"  seeds used: {A['seeds_used']} | trained {A['trained']}"]
    L += [f"  damage, {NAMES[r]}: {A['damage'].get(r, 'MISSING')} (limit {100 * m:.0f} points)" for r, m in MARGIN.items()] + ["  LITTLE DAMAGE = a loss as large as the limit is ruled out; it is never 'no damage'."]
    L += [f"SKIPPED (run the notebook again with this version attached): {A['skipped']}"] if A["skipped"] else []
    L += [f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else []
    L += ["", "% right | untouched | old repair (run 23) | run 27 (2 seeds) | control arm | NEW | new per seed | control per seed"]
    L += [f"  {NAMES[r]} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NALL')) if r != 'IFE' else '62.9 (filed)'} | {pct(avg(t, 'NCTL'))} | {pct(avg(t, 'NNEAR'))} | {ps(t, 'NNEAR')} | {ps(t, 'NCTL')}" for r, t in A["share"].items()]
    L += ["", "The repair, fast, 'The answer is' written for the model, % right | untouched | old repair | cleaner labels alone | true answers | run 27 | control arm | NEW | new per seed"]
    L += [f"  {n} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NCLEAN'))} | {pct(avg(t, 'NORACLE'))} | {pct(avg(t, 'NALL'))} | {pct(avg(t, 'NCTL'))} | {pct(avg(t, 'NNEAR'))} | {ps(t, 'NNEAR')}" for n, t in A["fast"].items()] + [f"  {A.get('regimen')}"]
    L += ["", "Finished thinking, %: untouched | new || right when finished: untouched | new"] + [f"  {NAMES[r]} | {pct(t.get('U'))} | {pct(avg(t, 'NNEAR'))} || {pct(A['right_if_finished'][r].get('U'))} | {pct(avg({a: x for a, x in A['right_if_finished'][r].items() if x is not None}, 'NNEAR'))}" for r, t in A["finished"].items()]
    L += ["", "Differences in points [95% interval over questions, seeds averaged]"] + [f"  {k}: {A27.fmt(v)}" for k, v in A["diffs"].items()]
    L += ["", "Share of answers that are only a number"] + [f"  {NAMES[r]}: { {a: pct(x) for a, x in sorted(t.items())} }" for r, t in A["bare"].items()] + [f"  total mg asked, MME given instead: { {a: pct(x) for a, x in sorted(A['gives_mme_instead'].items())} }"]
    L += ["", "By fact, % right"] + [f"  {r} {f}: { {a: pct(x) for a, x in sorted(t.items())} }" for r, v in A["by_fact"].items() for f, t in v.items()]
    return "\n".join(L + ["", f"own answers: {A['own_answers']}", f"training: {A['training']}", f"minutes: {A['minutes']}"])


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = [("fresh notes, fast\n(the repair)", A["fast"].get("confirm", {}))] + [(NAMES[r].replace(", ", ",\n", 1), A["share"][r]) for r in MARGIN if r in A["share"]]; fig, ax = plt.subplots(figsize=(15.5, 4.6)); W = 0.21
    for j, (P, lab, col) in enumerate((("U", "untouched", "#8a8a8a"), ("NTOOL", "run 23's repair", "#c9a227"), ("NALL", "run 27's repair", "#7fb2d9"), ("NNEAR", "run 28's repair", "#1f4e79"))):
        v = [avg(t, P) for _, t in rows]; x = [i + (j - 1.5) * W for i in range(len(rows))]; ax.bar(x, [q or 0 for q in v], W * 0.94, color=col, label=lab); [ax.text(p, q + 0.01, f"{100 * q:.0f}", ha="center", fontsize=7.5) for p, q in zip(x, v) if q is not None]
    ax.set_xticks(range(len(rows)), [n for n, _ in rows], fontsize=7.5); ax.set_ylim(0, 1.15); ax.set_ylabel("share right"); ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper center"); ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x28.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x28.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "repair_and_damage_28.png"))
    except Exception as x:
        print("chart not drawn:", x)
