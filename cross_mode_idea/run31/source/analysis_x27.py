# analysis_x27.py — run 27's table, verdicts (../DESIGN27.md) and chart. Scores with run 26's frozen scorer; the untouched model and the earlier repairs are the
# filed answers of runs 23, 25 and 26 (data27.b64), scored by the same code on the same questions.
#   python analysis_x27.py --out OUT      -> report_x27.txt, summary_x27.json, repair_and_damage_27.png
import argparse, glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import run27 as R27

NB, SEED = 10000, 27
MARGIN = dict(GSMW=0.10, IFE=0.10, FACTF=0.10, GSMT=0.10, NOTET=0.15, MMLUT=0.15)      # the six damage tests; 0.15 where there are only 96 questions
NAMES = dict(GSMW="GSM8K maths, fast with working", IFE="IFEval instructions, fast", GSMT="GSM8K maths, thinking", NOTET="dose notes + sheet, thinking", MMLUT="MMLU knowledge, thinking",
             FACTF="10 untrained sheet facts, fast, own words", NOTEF="fresh dose notes, fast, own words", MMLUC="MMLU next-token choice", GSMP="GSM8K maths, fast, project prompt", FACTS="10 untrained sheet facts, fast, forced start")
OLD, CLEAN = tuple(f"NTOOL_s{s}" for s in (201, 202, 203)), tuple(f"NCLEAN_s{s}" for s in (201, 202, 203))
arr = lambda s: np.array([int(x) for x in s], float)


def compare(A, Bm, margin=None):
    """A, Bm: lists of per-seed 0/1 arrays on the same questions. Seeds averaged first; 95% interval over the questions; second interval: seeds drawn again too"""
    X, Y = np.array(A), np.array(Bm); d = X.mean(0) - Y.mean(0); r = np.random.default_rng(SEED); n = d.size; q = r.integers(0, n, (NB, n)); lo, hi = np.quantile(d[q].mean(1), [0.025, 0.975])
    pick = lambda Z: Z[r.integers(0, len(Z), len(Z))].mean(0); b2 = [(pick(X) - pick(Y))[q[k]].mean() for k in range(NB)]; l2, h2 = np.quantile(b2, [0.025, 0.975])
    out = dict(d=d.mean(), lo=lo, hi=hi, lo_seeds=l2, hi_seeds=h2, n=n); return {k: round(float(v), 4) if k != "n" else n for k, v in out.items()} | dict(per_seed=[round(float((x - Y.mean(0)).mean()), 4) for x in X])


def damage(D, m):
    if D["lo"] > -m and min(D["per_seed"]) > -m:
        return "LITTLE DAMAGE" + (" (a small loss is shown)" if D["hi"] < 0 else "")
    return "LARGE DAMAGE" if D["hi"] < -m else "DAMAGED, size not bounded" if D["hi"] < 0 else "UNCLEAR"


def repair(D):
    return "REPAIR WEAKER" if D["hi"] < 0 else "REPAIR KEPT" if D["lo"] > -0.10 else "UNCLEAR"


def mixing(D):
    return "MIXING COSTS ACCURACY" if D["hi"] < 0 else "NO LARGE COST" if D["lo"] > -0.10 else "UNCLEAR"


def overall(rep, use, dam, n_seeds):
    """rep: repair(); use: the repair also shows when nothing is written for the model (True / False); dam: {test: verdict} for all of MARGIN"""
    if n_seeds < 2 or set(dam) != set(MARGIN):
        return f"NOT ASSESSABLE ({n_seeds} seeds have every test)"
    v = list(dam.values()); pre = "" if n_seeds == 3 else "PROVISIONAL (2 of 3 seeds): "
    if rep == "REPAIR WEAKER" or not use or "LARGE DAMAGE" in v:
        return pre + "NOT ACHIEVED"
    return pre + ("A REPAIR WITH LITTLE DAMAGE" if rep == "REPAIR KEPT" and all(x.startswith("LITTLE DAMAGE") for x in v) else "OPEN")


def bare(t):
    return re.fullmatch(r"\W*(the answer is)?\W*-?[\d,.]+\W*\w{0,4}\W*", t.strip(), re.I) is not None


def analyse(out):
    D = R27.load_data(); I = json.load(open(os.path.join(out, "items27.json"))); cfg = json.load(open(os.path.join(out, "config.json"))); smoke = cfg["SMOKE"]
    J = {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}; done = {j: r for j, r in J.items() if not r.get("skipped")}
    reads = {j: r for j, r in done.items() if r.get("read")}; C, note = A26.score(out, reads, I); C.pop("GSMS", None); dose = {d["id"]: d for d in I["confirm"] + I["facts"]}
    for j, r in list(done.items()):                                # the two reads in the model's own words
        for x in r["rows"] if j == "UFREE" or r.get("read") in ("NOTEF", "FACTF") else []:
            C.setdefault(x.get("set") or r["read"], {}).setdefault(r.get("arm") or "U", {})[x["id"]] = int(AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right")
    trained = sorted(j for j in done if j.startswith("NALL")); S = [a for a in trained if all(f"{t}__{a}" in done for t in R27.TESTS)]; full = len(S) >= 2 and "UFREE" in done; T = S if full else trained
    A = dict(freeze=cfg.get("FREEZE_27"), ifeval_note=note, seeds_trained=trained, seeds_with_every_test=S, seeds_used=T, skipped={j: r["skipped"] for j, r in J.items() if r.get("skipped")}, share={}, finished={}, right_if_finished={}, diffs={}, damage={}, behaviour={},
             own_answers={j: {k: r[k] for k in ("n", "kept", "same_as_filed") if k in r} for j, r in done.items() if j.startswith("GEN")},
             training={j: {k: r[k] for k in ("n_dose", "dose_steps", "own", "replay_steps", "lr", "skipped_steps", "steps_out_of_memory", "train_minutes", "loss_curve")} for j, r in done.items() if "loss_curve" in r},
             minutes={j: r["minutes"] for j, r in done.items()})
    F = {r: {a: arr(s[:6] if smoke else s) for a, s in v.items()} for r, v in D["filed"].items()}; Z = {r: {a: arr(s[:6] if smoke else s) for a, s in v.items()} for r, v in D["closed"].items()}      # rehearsal: six questions per read
    for r in ("NOTEF", "FACTF"):
        F[r] = {"U": arr([v for _, v in sorted(C[r]["U"].items())])} if "U" in C.get(r, {}) else {}
    for r in NAMES:
        N = {a: arr([v[i] for i in sorted(v)]) for a, v in C.get(r, {}).items() if a != "U"}
        if not F[r]:
            continue
        n = len(F[r]["U"])
        if r == "IFE" and any(len(v) != n for v in N.values()):
            A["ifeval_note"] = f"{note} | the filed scores need all {n} prompts: score again where the checker is complete"; N = {}
        A["share"][r] = {a: round(float(v.mean()), 4) for a, v in {**F[r], **N}.items()}
        if r in Z:
            z = {**Z[r], **{a: arr([y["closed"] for y in sorted(reads[f"{r}__{a}"]["rows"], key=lambda y: y["id"])]) for a in N}}; val = {**F[r], **N}
            A["finished"][r] = {a: round(float(v.mean()), 4) for a, v in z.items()}; A["right_if_finished"][r] = {a: round(float(val[a][v == 1].mean()), 4) if v.any() else None for a, v in z.items()}
        A["behaviour"][r] = {a: A26.behaviour({"NOTEF": "GSMW", "FACTF": "GSMW"}.get(r, r), reads[f"{r}__{a}"]["rows"], C[r][a]) for a in N}
        if r in ("NOTEF", "FACTF"):
            [A["behaviour"][r][a].update(only_a_number=round(float(np.mean([bare(x["text"]) for x in reads[f"{r}__{a}"]["rows"]])), 3)) for a in N]
        X = [N[a] for a in T if a in N]
        if X:
            A["diffs"][f"{r}: new - untouched"] = dict(compare(X, [F[r]["U"]]), seeds=[a for a in T if a in N])
            if "NTOOL_s201" in F[r]:
                A["diffs"][f"{r}: new - old repair (run 23)"] = compare(X, [F[r][a] for a in OLD])
            if r in MARGIN:
                A["damage"][r] = "NOT TESTABLE" if F[r]["U"].mean() < 0.20 and not smoke else damage(A["diffs"][f"{r}: new - untouched"], MARGIN[r])
    ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"]}; fast = {}                                    # the repair itself
    for j in trained:
        for x in done[j]["rows"]:
            n = x["set"] if x["set"] != "eval22" else "new" if ev[x["id"]]["fmt"] != "A" else None
            if n:
                fast.setdefault(n, {}).setdefault(j, {})[x["id"]] = AX.classify(ev[x["id"]], x["text"], "FAST")["cls"] == "right"
    A["fast"] = {}
    for n, v in fast.items():
        N = {a: arr([c[i] for i in sorted(c)]) for a, c in v.items()}; k = len(next(iter(N.values()))); f = {a: arr(D["ref"][a][n])[:k] for a in D["ref"]}; assert smoke or all(len(x) == k for x in f.values())
        A["fast"][n] = {a: round(float(x.mean()), 4) for a, x in {**f, **N}.items()}
        for w, B_ in (("old repair (run 23)", OLD), ("cleaner labels alone (run 25)", CLEAN)):
            A["diffs"][f"{n}: new - {w}"] = compare([N[a] for a in T], [f[a] for a in B_])
        if n == "confirm":
            seen = {d["id"] for d in D["confirm"] if f"{d['fact']}|{d['tuple']}" in set(D["train_regimens"])}
            A["regimen"] = {w: round(float(np.mean([np.mean([c[i] for c in v.values()]) for i in next(iter(v.values())) if (i in seen) == b])), 4) for w, b in (("trained on", True), ("not trained on", False)) if any((i in seen) == b for i in next(iter(v.values())))} | dict(n_trained_on=len(seen))
    A["repair"], A["mixing"] = (repair(A["diffs"]["confirm: new - old repair (run 23)"]), mixing(A["diffs"]["confirm: new - cleaner labels alone (run 25)"])) if T else ("NOT ASSESSABLE",) * 2
    free = [A["share"]["NOTEF"][a] for a in T if a in A["share"].get("NOTEF", {})]; A["own_words"] = dict(free=round(float(np.mean(free)), 4), forced_start=round(float(np.mean([A["fast"]["confirm"][a] for a in T])), 4)) if free else None
    use = bool(free) and A["own_words"]["free"] - A["own_words"]["forced_start"] > -0.10; A["repair_in_normal_use"] = ("HOLDS" if use else "DOES NOT HOLD") if free else "NOT ASSESSABLE"
    A["overall"] = overall(A["repair"], use, A["damage"], len(S) if full else min(1, len(S)))
    if smoke:
        A["overall"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]"
    return A


pct = lambda x: "-" if x is None else f"{100 * x:.1f}"
fmt = lambda D: f"{100 * D['d']:+.1f} [{100 * D['lo']:+.1f}, {100 * D['hi']:+.1f}] | seeds drawn again too [{100 * D['lo_seeds']:+.1f}, {100 * D['hi_seeds']:+.1f}] | per seed {[round(100 * x, 1) for x in D['per_seed']]} | n {D['n']}"
avg = lambda t, P: (lambda v: sum(v) / len(v) if v else None)([x for a, x in t.items() if a.startswith(P) and x is not None])


def report(A):
    L = [f"RUN 27: one repair that practises what it must not lose (rules: DESIGN27.md) | freeze {A['freeze']}", "", f"OVERALL: {A['overall']}", f"  the repair, 144 confirm notes against run 23's: {A['repair']}", f"  the same notes with nothing written for the model: {A['repair_in_normal_use']} (share right {A['own_words']})", f"  cost of mixing, against run 25's cleaner labels alone: {A['mixing']}", f"  seeds used for these lines: {A['seeds_used']} (trained {len(A['seeds_trained'])}, with every test {len(A['seeds_with_every_test'])})"]
    L += [f"  damage, {NAMES[r]}: {A['damage'].get(r, 'MISSING')} (limit {100 * m:.0f} points)" for r, m in MARGIN.items()] + ["  LITTLE DAMAGE = a loss as large as the limit is ruled out; it is never 'no damage'.", f"  10 untrained facts with a forced start (not in the verdict, always quoted with it): untouched {pct(A['share'].get('FACTS', {}).get('U'))}%, new {pct(avg(A['share'].get('FACTS', {}), 'NALL'))}%"]
    L += [f"SKIPPED (run the notebook again with this version attached): {A['skipped']}"] if A["skipped"] else []
    L += [f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else []
    L += ["", "% right | untouched | old repair (run 23, 3 seeds) | placebo (run 26, 1 seed) | NEW | new per seed"]
    for r, t in A["share"].items():
        L.append(f"  {NAMES[r]} | {pct(t['U'])} | {pct(avg(t, 'NTOOL'))} | {pct(t.get('NPLAC_s201'))} | {pct(avg(t, 'NALL'))} | {[pct(x) for a, x in sorted(t.items()) if a.startswith('NALL')]}")
    L += ["", "Finished thinking, %: untouched | old repair | new || right when finished: untouched | new"]
    for r, t in A["finished"].items():
        q = A["right_if_finished"][r]; w = avg(q, "NALL"); L.append(f"  {NAMES[r]} | {pct(t['U'])} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NALL'))} || {pct(q['U'])} | {pct(w)}" + ("   <- more than 5 points lower when finished: a pass here rests on finishing more often" if w is not None and q["U"] is not None and w < q["U"] - 0.05 else ""))
    L += ["", "The repair, fast, % right | untouched | placebo (run 23) | old repair (run 23) | cleaner labels alone (run 25) | true answers (run 23) | NEW | new per seed   (new = run 22's new formats)"]
    L += [f"  {n} | {pct(t['U'])} | {pct(avg(t, 'NPLAC'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NCLEAN'))} | {pct(avg(t, 'NORACLE'))} | {pct(avg(t, 'NALL'))} | {[pct(x) for a, x in sorted(t.items()) if a.startswith('NALL')]}" for n, t in A["fast"].items()]
    L += [f"  confirm notes by dose regimen: {A.get('regimen')}", "", "Differences in points [95% interval over questions, seeds averaged]"] + [f"  {k}: {fmt(v)}" for k, v in A["diffs"].items()]
    L += ["", "How the new model answers"] + [f"  {NAMES[r]} / {a}: " + ", ".join(f"{k} {v}" for k, v in b.items()) for r, x in A["behaviour"].items() for a, b in x.items() if b]
    L += ["", f"the untouched model's own answers: {A['own_answers']}", f"training: {A['training']}", f"minutes: {A['minutes']}"]
    return "\n".join(L)


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = [("fresh notes,\nfast (the repair)", A["fast"].get("confirm", {}))] + [(NAMES[r].replace(", ", ",\n", 1), A["share"][r]) for r in MARGIN if r in A["share"]]; fig, ax = plt.subplots(figsize=(12.5, 4.4))
    for j, (P, lab, col) in enumerate((("U", "untouched", "#8a8a8a"), ("NTOOL", "old repair (run 23)", "#c9a227"), ("NALL", "new repair (run 27)", "#1f77b4"))):
        v = [avg(t, P) for _, t in rows]; x = [i + (j - 1) * 0.27 for i in range(len(rows))]; ax.bar(x, [q or 0 for q in v], 0.25, color=col, label=lab); [ax.text(p, q + 0.01, f"{100 * q:.0f}", ha="center", fontsize=8) for p, q in zip(x, v) if q is not None]
    ax.set_xticks(range(len(rows)), [n for n, _ in rows], fontsize=8); ax.set_ylim(0, 1.12); ax.set_ylabel("share right"); ax.legend(frameon=False, fontsize=9, ncol=3, loc="upper center"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x27.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x27.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "repair_and_damage_27.png"))
    except Exception as x:
        print("chart not drawn:", x)
