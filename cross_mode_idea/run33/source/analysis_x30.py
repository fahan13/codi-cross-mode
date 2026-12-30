# analysis_x30.py — run 30's table, verdict (../DESIGN30.md) and chart. Scorers, intervals and damage rules are the frozen code of runs 26 to 28; the untouched model and the earlier repairs are the
# filed answers (data27.b64, filed27.json, filed30.json) on the same questions. In the tables W4_s* = this run's repair at the fixed setting, WF_s* = the same at full strength,
# NNEAR_s* = run 28's repair, NK4_s* = run 28's cut to 4 directions (run 29).
#   python analysis_x30.py --out OUT      -> report_x30.txt, summary_x30.json, repair_and_damage_30.png
import argparse, collections, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import analysis_x27 as A27
import analysis_x28 as A28
import near28 as N
import near30 as X30
import run30 as R30
R27 = R30.R27; arr, compare, damage, pct, mean, avg = A27.arr, A27.compare, A27.damage, A27.pct, A28.mean, A28.avg
LIMIT = 0.10                                                                        # what may be lost at most, of the repair as of everything else (15 points where there are only 96 questions)
EIGHT = dict(A28.MARGIN); NINE = dict(EIGHT, FRESHF=LIMIT); TEN = dict(NINE, UNITT=LIMIT)
NAMES = dict(A28.NAMES, FRESHF="12 fresh unit facts, never used before, fast", UNITT="unit and drug questions, thinking"); NAMES = {r: NAMES[r] for r in ("GSMW", "IFE", "GSMT", "NOTET", "MMLUT", "FACTF", "NEARF", "DRUGF", "FRESHF", "UNITT", "NOTEF", "NEWF")}
OLD = A27.OLD; R28A, R29A = [f"NNEAR_s{s}" for s in ("201", "202", "203")], [f"NK4_s{s}" for s in ("201", "202", "203")]


def cost(D):
    """what the cut takes from the repair, read with the damage rule and the same limit"""
    v = damage(D, LIMIT); words = {"LITTLE": "LITTLE OF THE REPAIR LOST" + (" (a small loss is shown)" if D["hi"] < 0 else ""), "LARGE": "MUCH OF THE REPAIR LOST", "DAMAGED,": "SOME OF THE REPAIR LOST, amount not bounded", "UNCLEAR": "UNCLEAR"}
    return words[v.split()[0]]


def overall(rep, cut, use, dam, tests, n):
    """rep: against run 23's repair (run 27's rule); cut: cost(); use: holds with nothing written for the model; n: seeds with every test"""
    if n < 2 or any(t not in dam for t in tests):
        return f"NOT ASSESSABLE ({n} seeds have every test" + (f"; no score for {[t for t in tests if t not in dam]}" if any(t not in dam for t in tests) else "") + ")"
    v = [dam[t] for t in tests]; pre = "" if n == 3 else "PROVISIONAL (2 of 3 seeds): "
    if rep == "REPAIR WEAKER" or cut.startswith("MUCH") or not use or "LARGE DAMAGE" in v:
        return pre + "NOT ACHIEVED"
    return pre + ("A REPAIR WITH LITTLE DAMAGE" + (", WITH A SHOWN LOSS OF THE REPAIR" if "small loss" in cut else "") if rep == "REPAIR KEPT" and cut.startswith("LITTLE") and all(x.startswith("LITTLE DAMAGE") for x in v) else "OPEN")


def used(A, t, P):
    """mean over the seeds the verdict uses"""
    return mean([x for a, x in t.items() if a.split("_s")[0] == P and a.split("_s")[1] in A["seeds_used"] and x is not None])


def load(out):
    J = lambda p: json.load(open(os.path.join(out, p))); I = J("items27.json"); I.update(J("items30.json")); return I, J("config.json"), {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}


def analyse(out):
    I, cfg, J = load(out); D = R27.load_data(); smoke = cfg["SMOKE"]; cut6 = (lambda s: s[:6]) if smoke else (lambda s: s)
    done = {j: r for j, r in J.items() if not r.get("skipped")}; nm = lambda r: "U" if r["arm"] == "U" else dict(K4="W4", FULL="WF")[r["setting"]] + "_s" + r["arm"].split("_s")[1]
    reads = {(r["read"], nm(r)): r["rows"] for r in done.values() if r.get("read")}
    for x in done.get("UFREE", {}).get("rows", []):
        reads.setdefault((x["set"], "U"), []).append(x)
    dose, near = {d["id"]: d for d in I["confirm"] + I["facts"] + I["new"]}, {d["id"]: d for d in I["near"] + I["drug"] + I["fresh"]}
    new30 = {d["id"] for d in I["fresh"]}; own = lambda x: int((X30.right if x["id"] in new30 else N.right)(near[x["id"]], x["text"]) if x["id"] in near else AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right")
    C, note = A26.score(out, {f"{r}__{a}": dict(read=r, arm=a, rows=v) for (r, a), v in reads.items() if r not in R30.OWN_WORDS + ("UNITT",)}, I); C.pop("GSMS", None)
    for (r, a), v in reads.items():
        if r in R30.OWN_WORDS + ("UNITT",):
            C.setdefault(r, {})[a] = {x["id"]: own(x) for x in v}
    F = {}                                                                                                # filed answers first, then this run's
    for S in (D["filed"], *(json.load(open(os.path.join(HERE, f))) for f in ("filed27.json", "filed30.json"))):
        for r in NAMES:
            F.setdefault(r, {}).update({a: arr(cut6(s)) for a, s in S.get(r, {}).items()})
    for r, v in C.items():
        for a, c in v.items():
            F.setdefault(r, {})[a] = arr([c[i] for i in sorted(c)])
    if note:                                                                                              # IFEval: only comparable when every prompt was checked
        F["IFE"] = {a: v for a, v in F["IFE"].items() if v.size == F["IFE"]["U"].size}
    tr = sorted(j for j in done if R30.kind_of(j) == R30.ARM); seeds = [a.split("_s")[1] for a in tr]; have = lambda T: [s for s in seeds if f"SW__K4__NWIDE_s{s}" in done and all(f"{t}__K4__NWIDE_s{s}" in done for t in T)]
    S10, S9 = have(R30.TESTS), have([t for t in R30.TESTS if t != "UNITT"]); base = "UFREE" in done; S = S10 if len(S10) >= 2 else S9 if len(S9) >= 2 else seeds; W = [f"W4_s{s}" for s in S]
    A = dict(freeze=cfg.get("FREEZE_30"), setting=R30.SETTING, ifeval_note=note, trained=tr, seeds_with_ten_tests=S10, seeds_with_nine_tests=S9, seeds_used=S, skipped={j: r["skipped"][:300] for j, r in J.items() if r.get("skipped")}, share={r: {a: mean(v) for a, v in F[r].items()} for r in NAMES if F.get(r)},
             diffs={}, damage={}, own_answers={j: {k: r.get(k) for k in ("n", "kept", "picked", "same_as_filed", "right_factor_given", "right_factor_not_given", "kept_by_fact", "picked_by_fact") if r.get(k) is not None} for j, r in done.items() if j.startswith("GEN")},
             training={j: {k: r.get(k) for k in ("n_dose", "dose_steps", "own", "extra", "extra_steps", "replay_steps", "lr", "skipped_steps", "steps_out_of_memory", "train_minutes", "loss_curve")} for j, r in done.items() if "loss_curve" in r}, update_kept={j[8:]: {k: r[k] for k in ("size", "directions")} for j, r in done.items() if j.startswith("SW__")}, minutes={j: r["minutes"] for j, r in done.items()})
    g = lambda r, arms: [F[r][a] for a in arms if a in F.get(r, {})]
    for r in NAMES:
        sd = [s for s in S if f"W4_s{s}" in F.get(r, {})]; new = g(r, [f"W4_s{s}" for s in sd])
        if new and g(r, ["U"]):
            A["diffs"][f"{r}: final - untouched"] = d = compare(new, g(r, ["U"]))
            if r in TEN:
                A["damage"][r] = "NOT TESTABLE" if F[r]["U"].mean() < 0.20 and not smoke else damage(d, TEN[r])
        for w, B in (("run 28's repair", [f"NNEAR_s{s}" for s in sd]), ("run 28's cut the same way (run 29)", [f"NK4_s{s}" for s in sd]), ("its own full strength", [f"WF_s{s}" for s in sd])):
            if new and len(g(r, B)) == len(new):
                A["diffs"][f"{r}: final - {w}"] = compare(new, g(r, B))
        full = [s for s in S if f"WF_s{s}" in F.get(r, {})]
        for w, B in (("untouched", ["U"]), ("run 28's repair", [f"NNEAR_s{s}" for s in full])):
            if full and g(r, B):
                A["diffs"][f"{r}: full strength - {w}"] = compare(g(r, [f"WF_s{s}" for s in full]), g(r, B))
    ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"] + I["new"]}; V = {}                     # the repair itself, "The answer is" written for the model
    for j, r in done.items():
        if R30.kind_of(j) in (R30.ARM, "SW"):
            for x in r["rows"]:
                n = {"eval22": "formats" if ev[x["id"]].get("fmt") != "A" else None, "new": "regimens"}.get(x["set"], x["set"])
                if n:
                    V.setdefault(n, {}).setdefault(("W4" if j.startswith("SW") else "WF") + "_s" + j.split("_s")[1], {})[x["id"]] = int(AX.classify(ev[x["id"]], x["text"], "FAST")["cls"] == "right")
    L = [json.load(open(os.path.join(HERE, f))) for f in ("filed27.json", "filed30.json")]; A["fast"] = {}
    for n, v in V.items():
        T = {a: arr([c[i] for i in sorted(c)]) for a, c in v.items()}; k = len(next(iter(T.values()))); m = {"formats": "new"}.get(n, n)
        T.update({a: arr(D["ref"][a][m])[:k] for a in D["ref"] if m in D["ref"][a] and n != "regimens"}); [T.update({a: arr(s)[:k] for a, s in l.get(n, {}).items()}) for l in L]; V[n] = T; A["fast"][n] = {a: mean(x) for a, x in T.items()}
        for w, B in (("run 23's repair", OLD), ("its own full strength", [f"WF_s{s}" for s in S]), ("run 28's repair", [f"NNEAR_s{s}" for s in S]), ("run 28's cut the same way (run 29)", [f"NK4_s{s}" for s in S])):
            if W and all(a in T for a in W) and all(b in T for b in B):
                A["diffs"][f"{n}: final - {w}"] = compare([T[a] for a in W], [T[b] for b in B])
        if W and all(f"WF_s{s}" in T and f"NNEAR_s{s}" in T for s in S):
            A["diffs"][f"{n}: full strength - run 28's repair"] = compare([T[f"WF_s{s}"] for s in S], [T[f"NNEAR_s{s}"] for s in S])
    d = A["diffs"]; A["repair"] = A27.repair(d["confirm: final - run 23's repair"]) if "confirm: final - run 23's repair" in d else "NOT ASSESSABLE"; A["cut"] = cost(d["confirm: final - its own full strength"]) if "confirm: final - its own full strength" in d else "NOT ASSESSABLE"
    fr = [A["share"]["NOTEF"][a] for a in W if a in A["share"].get("NOTEF", {})]; A["own_words"] = dict(free=mean(fr), forced_start=mean([A["fast"]["confirm"][a] for a in W])) if fr and "confirm" in V and all(a in V["confirm"] for a in W) else None
    use = bool(A["own_words"]) and A["own_words"]["free"] - A["own_words"]["forced_start"] > -0.10; A["repair_in_normal_use"] = ("HOLDS" if use else "DOES NOT HOLD") if A["own_words"] else "NOT ASSESSABLE"
    A["repair_run29_rule"] = A27.repair(d["confirm: final - its own full strength"]) if A["cut"] != "NOT ASSESSABLE" else "NOT ASSESSABLE"      # run 29 failed any shown loss against full strength
    o = lambda tests, n: overall(A["repair"], A["cut"], use, A["damage"], tests, n if base else 0) if A["repair"] != "NOT ASSESSABLE" and A["cut"] != "NOT ASSESSABLE" else "NOT ASSESSABLE (the repair itself was not read at both strengths)"
    A["overall"], A["overall_nine_fast_unit"], A["overall_run28_eight"] = o(TEN, len(S10)), o(NINE, len(S9) if len(S10) < 2 else len(S10)), o(EIGHT, len(S9) if len(S10) < 2 else len(S10))
    pool = lambda p, s: np.concatenate([F["FACTF"][f"{p}_s{s}"], F["NEARF"][f"{p}_s{s}"]]); s2 = [s for s in S if all(f"WF_s{s}" in F.get(r, {}) for r in ("FACTF", "NEARF"))]           # described: did the wider practice help, before the cut?
    if len(s2) >= 2 and all(f"NNEAR_s{s}" in F["NEARF"] for s in s2):
        d["22 unpractised unit facts: full strength - run 28's repair"] = compare([pool("WF", s) for s in s2], [pool("NNEAR", s) for s in s2])
    look = dict(FACTF="facts", NEARF="near", DRUGF="drug", NEWF="new", FRESHF="fresh"); A["by_fact"], A["by_wording"] = {}, {}
    for r, k in look.items():
        for f in dict.fromkeys(x["fact"] for x in I[k]):
            ids = [x["id"] for x in I[k] if x["fact"] == f]; A["by_fact"].setdefault(r, {})[f] = {a: mean([c[i] for i in ids if i in c]) for a, c in C.get(r, {}).items()}
    # the shares hide single facts (run 29: litres to US gallons): every fact that loses 20 points or more, and every direction of a conversion (5 questions x seeds) that loses 40 or more, is named
    way, k = {x["id"]: f"{x['fact']}, {'as written' if x['up'] else 'backwards'}" for x in I["fresh"]}, collections.Counter()
    for x in I["near"]:
        if x["fact"] in {f[0] for f in N.NF}:
            way[x["id"]] = f"{x['fact']}, {'as written' if k[x['fact']] < 5 else 'backwards'}"; k[x["fact"]] += 1
    A["still_broken"] = []
    for r in ("FACTF", "NEARF", "DRUGF", "FRESHF"):
        for name, key, drop in (("fact", {x["id"]: x["fact"] for x in I[look[r]]}, 0.20), ("direction", way if r in ("NEARF", "FRESHF") else {}, 0.40)):
            for f in dict.fromkeys(key[x["id"]] for x in I[look[r]] if x["id"] in key):
                v = {a: mean([z for i, z in c.items() if key.get(i) == f]) for a, c in C.get(r, {}).items()}; new = [v[a] for a in W if v.get(a) is not None]
                if new and v.get("U") is not None and v["U"] - np.mean(new) >= drop - 1e-9:
                    A["still_broken"].append(f"{r} {name} {f}: untouched {pct(v['U'])}, final {pct(float(np.mean(new)))}, full strength {pct(used(A, v, 'WF'))}")
    part = {x["id"]: k for k in ("facts", "near", "fresh", "drug") for x in I[k]}; A["thinking_by_part"] = {k: {a: mean([v for i, v in c.items() if part[i] == k]) for a, c in C.get("UNITT", {}).items()} for k in ("facts", "near", "fresh", "drug")}
    for k, v in A["thinking_by_part"].items():
        if v.get("U") is not None and used(A, v, "W4") is not None and v["U"] - used(A, v, "W4") >= 0.20 - 1e-9:
            A["still_broken"].append(f"UNITT part {k}: untouched {pct(v['U'])}, final {pct(used(A, v, 'W4'))}")
    A["read_but_not_counted"] = [f"seed {s}, {r}: untouched {pct(t['U'])}, final {pct(t[f'W4_s{s}'])}" for s in seeds if s not in S for r, t in A["share"].items() if r in TEN and t.get(f"W4_s{s}") is not None and t.get("U") is not None]
    ww = {**{x["id"]: ("FRESHF", ("plain", "label printer", "story")[x["word"]]) for x in I["fresh"]}, **{x["id"]: ("NEARF", "chart and form" if x["q"].startswith("The chart says") else "when measured in" if x["q"].startswith("How much is") else "clinical, own wording") for x in I["near"]}}
    for r, w in dict.fromkeys(ww.values()):
        A["by_wording"][f"{r}, {w}"] = {a: mean([v for i, v in c.items() if ww[i] == (r, w)]) for a, c in C.get(r, {}).items()}
    twin = {x["id"]: x["fact"] in X30.TWINS for x in I["fresh"]}; A["by_wording"].update({f"FRESHF, {w}": {a: mean([v for i, v in c.items() if twin[i] == b]) for a, c in C.get("FRESHF", {}).items()} for w, b in (("6 facts with a much alike practised one", True), ("6 facts without", False))})
    A["finished"], A["right_if_finished"] = {}, {}
    for r in ("GSMT", "MMLUT", "NOTET", "UNITT"):
        z = {a: (arr(cut6(s)), F[r][a]) for a, s in D["closed"].get(r, {}).items() if a in F.get(r, {})}; z.update({a: (arr([y["closed"] for y in sorted(v, key=lambda y: y["id"])]), F[r][a]) for (q, a), v in reads.items() if q == r}); A["finished"][r] = {a: mean(c) for a, (c, _) in z.items()}; A["right_if_finished"][r] = {a: mean(v[c == 1]) for a, (c, v) in z.items()}
    A["bare"] = {}
    for (r, a), v in reads.items():
        if r in R30.OWN_WORDS:
            A["bare"].setdefault(r, {})[a] = mean([A27.bare(x["text"]) for x in v])
    dg = {x["id"]: x for x in I["drug"]}; A["gives_mme_instead"] = {a: mean([N.says_mme(dg[x["id"]], x["text"]) for x in v if dg[x["id"]]["mme"]]) for (r, a), v in reads.items() if r == "DRUGF"}
    if smoke:
        A["overall"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]"
    return A


def report(A):
    ps = lambda t, P: str([pct(x) for a, x in sorted(t.items()) if a.startswith(P)]); some = lambda t: {a: pct(x) for a, x in sorted(t.items())}
    L = [f"RUN 30: the final repair: wider nearby practice, then cut to the 4 strongest directions (rules: DESIGN30.md) | freeze {A['freeze']}", "", f"OVERALL (ten tests): {A['overall']}", f"  without the unit questions in thinking mode (nine tests): {A['overall_nine_fast_unit']}", f"  run 28's eight tests alone: {A['overall_run28_eight']}",
         f"  the repair, 144 confirm notes against run 23's: {A['repair']}", f"  what the cut takes from it, same notes against its own full strength: {A['cut']} | by run 29's stricter rule: {A['repair_run29_rule']}", f"  64 notes with regimens never trained on, own words, always quoted with the repair: untouched {pct(A['share'].get('NEWF', {}).get('U'))}, final {pct(used(A, A['share'].get('NEWF', {}), 'W4'))}, run 28 {pct(avg(A['share'].get('NEWF', {}), 'NNEAR'))}", f"  the 144 notes with nothing written for the model: {A['repair_in_normal_use']} (share right {A['own_words']})", f"  seeds used: {A['seeds_used']} | ten tests: {A['seeds_with_ten_tests']} | nine: {A['seeds_with_nine_tests']} | trained {A['trained']} | update kept {A['update_kept']}"]
    L += [f"  damage, {NAMES[r]}: {A['damage'].get(r, 'MISSING')} (limit {100 * m:.0f} points)" for r, m in TEN.items()] + ["  LITTLE DAMAGE = a loss as large as the limit is ruled out; it is never 'no damage'."]
    L += [f"  single facts that lose 20 points or more, directions of a conversion that lose 40 or more ({len(A['still_broken'])}; always quoted with the verdict):"] + ["    " + x for x in A["still_broken"]]
    L += [f"  READ BUT NOT COUNTED (a test of this seed is missing): {A['read_but_not_counted']}"] if A["read_but_not_counted"] else []
    L += [f"SKIPPED (run the notebook again with this version attached): {A['skipped']}"] if A["skipped"] else []
    L += [f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else []
    L += ["", "% right | untouched | run 23's repair | run 28's repair | run 28's, cut (run 29) | FINAL | per seed | this run at full strength | per seed      (IFEval of run 28 and of its cut version, filed: 64.2, 65.4)"]
    L += [f"  {NAMES[r]} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NNEAR'))} | {pct(avg(t, 'NK4'))} | {pct(used(A, t, 'W4'))} | {ps(t, 'W4')} | {pct(used(A, t, 'WF'))} | {ps(t, 'WF')}" for r, t in A["share"].items()]
    L += ["", "The repair, fast, 'The answer is' written for the model, % right | untouched | run 23 | true answers | run 28 | run 28's, cut | FINAL | per seed | full strength | per seed"]
    L += [f"  {n} | {pct(t.get('U'))} | {pct(avg(t, 'NTOOL'))} | {pct(avg(t, 'NORACLE'))} | {pct(avg(t, 'NNEAR'))} | {pct(avg(t, 'NK4'))} | {pct(used(A, t, 'W4'))} | {ps(t, 'W4')} | {pct(used(A, t, 'WF'))} | {ps(t, 'WF')}" for n, t in A["fast"].items()]
    L += ["", "Finished thinking, %: untouched | final || right when finished: untouched | final"] + [f"  {NAMES[r]} | {pct(t.get('U'))} | {pct(used(A, t, 'W4'))} || {pct(A['right_if_finished'][r].get('U'))} | {pct(used(A, A['right_if_finished'][r], 'W4'))}" for r, t in A["finished"].items() if t]
    L += ["", "Differences in points [95% interval over questions, seeds averaged]"] + [f"  {k}: {A27.fmt(v)}" for k, v in A["diffs"].items()]
    L += ["", "By wording, % right"] + [f"  {k}: {some(t)}" for k, t in A["by_wording"].items()] + ["", "Unit and drug questions in thinking mode, by part, % right"] + [f"  {k}: {some(t)}" for k, t in A["thinking_by_part"].items()]
    L += ["", "Share of answers that are only a number"] + [f"  {NAMES[r]}: {some(t)}" for r, t in A["bare"].items() if r in NAMES] + [f"  total mg asked, MME given instead: {some(A['gives_mme_instead'])}"]
    L += ["", "By fact, % right"] + [f"  {r} {f}: {some(t)}" for r, v in A["by_fact"].items() for f, t in v.items()]
    return "\n".join(L + ["", f"own answers: {A['own_answers']}", f"training: {A['training']}", f"minutes: {A['minutes']}"])


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = [("fresh notes, fast\n(the repair)", A["fast"].get("confirm", {}))] + [(NAMES[r].replace(", ", ",\n", 1), A["share"][r]) for r in TEN if r in A["share"]]; fig, ax = plt.subplots(figsize=(17, 4.6)); K = 0.21
    for j, (P, lab, col) in enumerate((("U", "untouched", "#8a8a8a"), ("NTOOL", "run 23's repair", "#c9a227"), ("NNEAR", "run 28's repair", "#7fb2d9"), ("W4", "final repair (run 30)", "#1f4e79"))):
        v = [used(A, t, P) if P == 'W4' else avg(t, P) for _, t in rows]; x = [i + (j - 1.5) * K for i in range(len(rows))]; have = [(p, q) for p, q in zip(x, v) if q is not None]; ax.bar([p for p, _ in have], [q for _, q in have], K * 0.94, color=col, label=lab); [ax.text(p, q + 0.01, f"{100 * q:.0f}", ha="center", fontsize=7.5) for p, q in have]
    ax.set_xticks(range(len(rows)), [n for n, _ in rows], fontsize=7); ax.set_ylim(0, 1.15); ax.set_ylabel("share right"); ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper center"); ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x30.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x30.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "repair_and_damage_30.png"))
    except Exception as x:
        print("chart not drawn:", x)
