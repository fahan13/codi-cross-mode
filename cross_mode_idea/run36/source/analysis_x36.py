# analysis_x36.py - run 36's table and verdict (../DESIGN36.md). Scores with the frozen readers of runs 20, 28 and 30.
#   python analysis_x36.py --out OUT [--more OTHER_PART ...]   -> report_x36.txt, summary_x36.json in OUT.  The verdict needs both parts of the run together.
import argparse, collections, glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import near28 as N
import near30 as X30
import qmodel as Q
import run36 as R

NB, RIVALS = 10000, ("SUM", "FAST2", "RAND")
SLACK = 0.02      # a turned-down rival counts as repairing as much when it is within 2 points
GAIN, KEEP, MIN_REPAIR, MIN_DAMAGE, THINK_DROP = 0.05, 0.10, 0.20, 0.10, 0.10
NAMES = dict(gsm="school maths", facts="10 other sheet facts", near="12 everyday unit facts", drug="the same drugs, no conversion asked", fresh="12 more unit facts", confirm="144 notes (known set)", new="64 notes, dose patterns never trained", dev="96 notes (known set)")
WHAT = dict(U="untouched", FAST="fast lesson only", SUM="both lessons added", AGREE="AGREED PART ONLY", FAST2="agreed part of two fast lessons", RAND="random part, same size")


def scorer(T):
    it = {d["id"]: (s, d) for s, v in T.items() for d in v}

    def right(x):
        s, d = it[x["id"]]
        if s == "gsm":
            v = Q.parse_answer(x["text"]); return int(v is not None and abs(v - d["gold"]) < 1e-6)
        if s in ("near", "drug"):
            return int(N.right(d, x["text"]))
        if s == "fresh":
            return int(X30.right(d, x["text"]))
        return int(AX.classify(d, x["text"], "THINK" if x["mode"] != "PREFILLED" else "FAST")["cls"] == "right")
    return right


BARE = re.compile(r"^\W*(?:the answer is)?[\s:*$\\a-z{]*-?[\d,]*\.?\d+[^\d\n]{0,25}$", re.I)


def load(outs):
    J = {}
    for o in outs:
        for p in sorted(glob.glob(os.path.join(o, "results", "*.json"))):
            r = json.load(open(p))
            if not r.get("skipped") or r["job"] not in J:
                J[r["job"]] = r
    return J


def boot(sets, seed=36):
    """question draws inside each set: the same draws for every version"""
    r = np.random.default_rng(seed); return {s: r.integers(0, n, (NB, n)) for s, n in sets.items()}


def analyse(outs):
    J, T = load(outs), R.load_data()["tests"]; right = scorer(T); fz = {r.get("freeze36") for r in J.values()}; done = {j: r for j, r in J.items() if not r.get("skipped")}; X = collections.defaultdict(dict); raw = {}
    for r in done.values():
        if r.get("read"):
            nm = (r["arm"].split("_s")[0] + ("" if r["strength"] == "1" else "@" + r["strength"]), r["arm"].split("_s")[1] if "_s" in r["arm"] else "")
            for x in r["rows"]:
                k = "think" if x["mode"] == "THINK" else x["set"] + ("|pre" if x["mode"] == "PREFILLED" else ""); X[(nm, k)][x["id"]] = right(x); raw.setdefault((nm, k), []).append(x)
    U = ("U", ""); need = ["AGREE", *RIVALS]; W = [f"{a}@{w}" for a in RIVALS for w in R.WEAK]; has = lambda a, s: all((((a, s), k) in X) for k in R.NOTES + R.ORDINARY)
    S = [s for s in R.CFG["SEEDS"] if all(has(a, s) for a in need)]; A = dict(files=sorted(map(str, fz)), seeds=S, skipped={j: r["skipped"] for j, r in J.items() if r.get("skipped")}, share={}, diffs={}, by_fact={}, bare={}, cut={})
    ids = {k: sorted(X[(U, k)]) for k in [*R.NOTES, *R.ORDINARY, "think"] if (U, k) in X}
    vec = lambda nm, k: np.array([X[(nm, k)][i] for i in ids[k]], float)
    for (nm, k), v in sorted(X.items()):
        A["share"].setdefault(k, {})["_s".join(nm) if nm[1] else nm[0]] = round(float(np.mean(list(v.values()))), 4)
    for (nm, k), v in raw.items():
        n = "_s".join(nm) if nm[1] else nm[0]
        if k in R.ORDINARY + R.NOTES:
            A["bare"].setdefault(k, {})[n] = round(sum(bool(BARE.match(x["text"].strip())) for x in v) / len(v), 4); A["cut"].setdefault(k, {})[n] = round(sum(not x["ended"] for x in v) / len(v), 4)
        if k == "think":
            A["cut"].setdefault(k, {})[n] = round(sum(not x["closed"] for x in v) / len(v), 4)
    for s in ("facts", "near", "drug", "fresh"):
        for f in sorted({d["fact"] for d in T[s]}):
            w = {d["id"] for d in T[s] if d["fact"] == f}; A["by_fact"][f"{s} {f}"] = {a: round(float(np.mean([v for (nm, k), z in X.items() if k == s and nm[0] == a for i, v in z.items() if i in w] or [np.nan])), 3) for a in ("U", *R.ARMS)}
    A["training"] = {r["arm"]: {k: r[k] for k in ("n_pairs", "steps_taken", "skipped_steps", "steps_out_of_memory", "distance", "train_minutes", "passes")} | dict(loss=r["loss_curve"][-1], agreement=r["agreement"][:: max(1, len(r["agreement"]) // 4)]) for j, r in done.items() if j.startswith("T__")}
    P = {(p["fact"], round(p["a"], 2)) for p in R.load_data()["pairs"]}; ans = {d["id"]: (d["fact"], round(d["golds"][0] if "golds" in d else d["gold"], 2)) in P for k in R.NOTES for d in T[k]}
    A["trained_answer"] = {f"{k}, {'the same drug and daily total is in a training pair' if w else 'not in any training pair'}": dict(n=sum(ans[d["id"]] == w for d in T[k]), **{("_s".join(nm) if nm[1] else nm[0]): round(float(np.mean([v for i, v in z.items() if ans[i] == w] or [np.nan])), 4) for (nm, kk), z in sorted(X.items()) if kk == k}) for k in R.NOTES for w in (True, False)}
    if len(fz) > 1:
        A["verdict"] = "NO VERDICT: the parts ran different files"; return A
    if not S or any(k not in ids for k in R.NOTES + R.ORDINARY):
        A["verdict"] = f"NO VERDICT: {len(S)} seeds have every version read" + ("" if (U, "gsm") in X else "; the untouched model's answers are in the other part"); return A
    draws = boot({k: len(v) for k, v in ids.items()})
    # D = ordinary questions right, the five sets weighing the same; Rp = dose notes right, all notes weighing the same. value and its 10,000 redraws, per seed and seeds averaged
    note_n = np.array([len(ids[k]) for k in R.NOTES], float); note_w = note_n / note_n.sum()

    def stat(a, kind, seeds):
        keys, w = (R.ORDINARY, [1 / len(R.ORDINARY)] * len(R.ORDINARY)) if kind == "D" else (R.NOTES, note_w) if kind == "R" else ((kind,), [1.0])
        V = [np.mean([vec((a, s) if a != "U" else U, k) for s in (seeds if a != "U" else [""])], 0) for k in keys]
        return float(sum(c * v.mean() for c, v in zip(w, V))), sum(c * v[draws[k]].mean(1) for c, v, k in zip(w, V, keys))

    def diff(name, x, y, per):
        d, b = x[0] - y[0], x[1] - y[1]; lo, hi = np.quantile(b, [.025, .975]); z = dict(d=round(d, 4), lo=round(float(lo), 4), hi=round(float(hi), 4), per_seed=[round(p, 4) for p in per]); z["shown"] = bool(lo > 0 and min(per) > 0); A["diffs"][name] = z; return z
    dd = lambda n, a, b, kind: diff(n, stat(a, kind, S), stat(b, kind, S), [stat(a, kind, [s])[0] - stat(b, kind, [s])[0] for s in S])

    def at_same_repair(rival, seeds):
        """best ordinary score the rival can show when it is turned down as far as it still repairs like the agreed part (within SLACK; if it never repairs that much: its strongest repair, within SLACK).
        Straight lines between strengths 1, 0.75, 0.5 and 0 = untouched"""
        pts = [rival] + [f"{rival}@{w}" for w in R.WEAK if all(has(f"{rival}@{w}", s) for s in seeds)] + ["U"]; Rv, Dv, Ra = [stat(a, "R", seeds) for a in pts], [stat(a, "D", seeds) for a in pts], stat("AGREE", "R", seeds)

        def line(ra, rs, ds):
            need = min(ra, max(rs)) - SLACK; best = max(d for r, d in zip(rs, ds) if r >= need)
            for i in range(len(rs) - 1):                              # where the line crosses the needed repair between two strengths
                a, b = rs[i], rs[i + 1]
                if min(a, b) < need < max(a, b):
                    best = max(best, ds[i] + (need - a) / (b - a) * (ds[i + 1] - ds[i]))
            return best
        return line(Ra[0], [r[0] for r in Rv], [d[0] for d in Dv]), np.array([line(Ra[1][k], [r[1][k] for r in Rv], [d[1][k] for d in Dv]) for k in range(NB)])
    B = A["diffs"]; DA = stat("AGREE", "D", S)
    od = {x: diff(f"ordinary AT THE SAME REPAIR: agreed part - {WHAT[x]}", DA, at_same_repair(x, S), [stat("AGREE", "D", [s])[0] - at_same_repair(x, [s])[0] for s in S]) for x in RIVALS}; main = od["SUM"]
    rep_u = dd("repair: agreed part - untouched", "AGREE", "U", "R"); sum_u = dd("repair: plain sum - untouched", "SUM", "U", "R"); dam_s = dd("damage: untouched - plain sum", "U", "SUM", "D"); dam_a = dd("damage: untouched - agreed part", "U", "AGREE", "D")
    [dd(f"ordinary, both at full strength: agreed part - {WHAT[x]}", "AGREE", x, "D") for x in RIVALS]; rd = {x: dd(f"repair: agreed part - {WHAT[x]}", "AGREE", x, "R") for x in RIVALS}
    if all(has("FAST", s) for s in S):
        dd("damage: untouched - fast lesson only", "U", "FAST", "D"); dd("ordinary: agreed part - fast lesson only", "AGREE", "FAST", "D"); dd("repair: agreed part - fast lesson only", "AGREE", "FAST", "R")
    for k in R.ORDINARY + R.NOTES:
        dd(f"{NAMES[k]}: agreed part - plain sum", "AGREE", "SUM", k); dd(f"{NAMES[k]}: agreed part - untouched", "AGREE", "U", k)
    th = [s for s in S if (("AGREE", s), "think") in X and (("SUM", s), "think") in X]; tk = None
    if th and "think" in ids:
        tk = dd("maths in thinking mode: agreed part - plain sum", "AGREE", "SUM", "think") if th == S else diff("maths in thinking mode: agreed part - plain sum", stat("AGREE", "think", th), stat("SUM", "think", th), [stat("AGREE", "think", [s])[0] - stat("SUM", "think", [s])[0] for s in th])
        diff("maths in thinking mode: agreed part - untouched", stat("AGREE", "think", th), stat("U", "think", th), [stat("AGREE", "think", [s])[0] - stat("U", "think", th)[0] for s in th])
    A["thinking_change"] = A["diffs"].get("maths in thinking mode: agreed part - untouched"); A["share"]["ORDINARY"] = {a: round(stat(a, "D", S)[0], 4) for a in ("U", *R.ARMS, *W) if a == "U" or all(has(a, s) for s in S)}; A["share"]["REPAIR"] = {a: round(stat(a, "R", S)[0], 4) for a in A["share"]["ORDINARY"]}
    A["checks"], A["verdict"] = verdict(len(S), main, rep_u, sum_u, dam_s, od, rd, tk if th == S else None, all(has(w, s) for w in W for s in S)); A["little_damage_left"] = bool(dam_a["hi"] < 0.10)
    return A


def verdict(n, main, rep_u, sum_u, dam_s, od, rd, tk, weak):
    """the rules of DESIGN36.md, nothing else"""
    C = {"A the plain sum repairs (20 points or more, shown)": sum_u["shown"] and sum_u["d"] >= MIN_REPAIR, "B the plain sum still damages (10 points or more, shown)": dam_s["shown"] and dam_s["d"] >= MIN_DAMAGE,
         "1 less damage than the plain sum at the same repair (5 points or more, shown)": main["shown"] and main["d"] >= GAIN, "2 less damage than the agreed part of two fast lessons at the same repair (shown)": od["FAST2"]["shown"], "3 less damage than the random part at the same repair (shown)": od["RAND"]["shown"],
         "4 it repairs (20 points or more, shown)": rep_u["shown"] and rep_u["d"] >= MIN_REPAIR, "5 its repair is at most 10 points under every rival's (more is ruled out)": all(z["lo"] > -KEEP for z in rd.values()),
         "6 thinking mode: no loss shown against the plain sum, and at most 10 points": None if tk is None else tk["hi"] >= 0 and tk["d"] >= -THINK_DROP, "7 every rival was also read turned down": weak}
    pre = "" if n == 3 else f"PROVISIONAL ({n} of 3 seeds): "; c = list(C.values())
    if n < 2:
        return C, f"NO VERDICT: {n} seed has every version read"
    if not c[0]:
        return C, pre + "NOT TESTABLE: the plain sum did not repair enough"
    if not c[1]:
        return C, pre + "PLAIN SUM IS ENOUGH: it leaves too little damage for the agreement step to improve on"
    if all(c[2:]):
        return C, pre + "WORKS in this test"
    if main["hi"] < GAIN or max(z["hi"] for z in (rd["SUM"],)) < -KEEP or rep_u["hi"] < MIN_REPAIR:
        return C, pre + "DOES NOT WORK"
    if c[2] and c[5]:
        return C, pre + "PARTLY: better than the plain sum, but not every condition holds (or was read): " + "; ".join(k for k, v in list(C.items())[2:] if not v)
    return C, pre + "OPEN"


def report(A):
    p = lambda x: "-" if x is None or x != x else f"{100 * x:.1f}"; L = ["RUN 36: two-mode agreement repair (rules: DESIGN36.md)", f"files {A['files']}", "", "VERDICT: " + A["verdict"], f"seeds with every version read: {A['seeds']}"]
    L += ["", "Conditions"] + [f"  {'-' if v is None else 'yes' if v else 'NO '} {k}" for k, v in A.get("checks", {}).items()]
    if "little_damage_left" in A:
        L.append(f"  (described) damage of 10 points or more against the untouched model ruled out for the agreed part: {'yes' if A['little_damage_left'] else 'no'}")
    if A.get("thinking_change"):
        z = A["thinking_change"]; L.append(f"  (say with the verdict) thinking maths against the untouched model: {100 * z['d']:+.1f} [{100 * z['lo']:+.1f}, {100 * z['hi']:+.1f}]")
    for k in ("REPAIR", "ORDINARY"):
        if k in A["share"]:
            L += ["", f"{'Dose notes' if k == 'REPAIR' else 'Ordinary questions (five sets, equal weight)'}, % right, seeds averaged"] + [f"  {WHAT.get(a, a)}: {p(v)}" for a, v in A["share"][k].items()]
    L += ["", "Differences in points [95% interval over questions], per seed"] + [f"  {n}: {100 * z['d']:+.1f} [{100 * z['lo']:+.1f}, {100 * z['hi']:+.1f}] {[round(100 * x, 1) for x in z['per_seed']]}{'  shown' if z['shown'] else ''}" for n, z in A["diffs"].items()]
    L += ["", "Every read, % right"] + [f"  {NAMES.get(k.split('|')[0], k)}{' (answer started for the model)' if '|pre' in k else ''}: " + ", ".join(f"{a} {p(v)}" for a, v in t.items()) for k, t in A["share"].items() if k not in ("REPAIR", "ORDINARY")]
    L += ["", "Dose notes by whether their answer was trained, % right"] + [f"  {k}: " + ", ".join(f"{a} {v if a == 'n' else p(v)}" for a, v in t.items()) for k, t in A.get("trained_answer", {}).items()]
    L += ["", "Answers that are only a number, %"] + [f"  {NAMES[k]}: " + ", ".join(f"{a} {p(v)}" for a, v in sorted(t.items())) for k, t in A["bare"].items()] + ["", "Unfinished answers, %"] + [f"  {NAMES.get(k, 'thinking')}: " + ", ".join(f"{a} {p(v)}" for a, v in sorted(t.items())) for k, t in A["cut"].items()]
    L += ["", "By fact, % right (all seeds read)"] + [f"  {f}: " + ", ".join(f"{a} {p(v)}" for a, v in t.items()) for f, t in A["by_fact"].items()] + ["", "Training"] + [f"  {a}: {json.dumps(t)}" for a, t in sorted(A["training"].items())]
    return "\n".join(L + (["", f"SKIPPED: {A['skipped']}"] if A["skipped"] else [])) + "\n"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--more", nargs="*", default=[]); a = ap.parse_args(); A = analyse([a.out, *a.more]); t = report(A); print(t)
    open(os.path.join(a.out, "report_x36.txt"), "w").write(t); json.dump(A, open(os.path.join(a.out, "summary_x36.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
