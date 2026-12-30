# analysis_x33.py — run 33's tables and verdicts (../DESIGN33.md). Scorers, intervals and the damage rule are the frozen code of runs 26 to 30. Filed answers, right/wrong question by question: data33.json.
# Names in the tables: C4 = the combined version at the cut (this run), CF = the same without the cut, B4 / BF = the bare-answer control, R30 = run 30, U = untouched.
#   python analysis_x33.py --out OUT      -> report_x33.txt, summary_x33.json
import argparse, collections, glob, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import analysis_x27 as A27
import run33 as R
N, X30, jload, SEEDS = R.N, R.X30, R.jload, R.SEEDS
NINE = dict(GSMW=0.10, IFE=0.10, GSMT=0.10, NOTET=0.15, MMLUT=0.15, FACTF=0.10, NEARF=0.10, DRUGF=0.10, FRESHF=0.10)      # run 30's tests and limits, UNITT is added below
ELEVEN = dict(NINE, UNITT=0.10, GC2=0.10); TEN = {t: m for t, m in ELEVEN.items() if t != "UNITT"}     # TEN: only when the unit questions in thinking mode could not be read
NAMES = dict(NOTEF="144 notes (known since run 32)", NEWF="64 notes with new dose patterns", D360="720 steroid and cortisol questions", GC2="240 fresh glucose and calcium questions", FACTF="10 sheet facts never taught", NEARF="12 other unit facts", DRUGF="taught drugs, no MME asked", FRESHF="12 fresh unit facts (run 30's)",
             GSMW="maths, fast", GSMT="maths, thinking", NOTET="notes + sheet, thinking", MMLUT="general knowledge, thinking", IFE="following instructions", UNITT="unit and drug questions, thinking", THINK2="48 steroid questions, thinking, no sheet", THINK2_fast="the same 48, fast")
GENERAL = ("GSMW", "GSMT", "NOTET", "MMLUT", "IFE")
arr = A27.arr


def sign(x, y):
    """two-sided sign test over questions"""
    b, c = int((x > y).sum()), int((x < y).sum()); n = b + c
    return b, c, min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n) if n else 1.0


def scorer(I):
    """x (a stored row) -> 0/1 for every read that run 26's scorer does not cover"""
    dose = {d["id"]: d for d in I["D"]["confirm"] + I["facts"] + I["new"]}; unit = {d["id"]: d for k in ("near", "drug", "dose", "gc2", "think2") for d in I[k]}; fresh = {d["id"]: d for d in I["fresh"]}
    return lambda x: int(X30.right(fresh[x["id"]], x["text"]) if x["id"] in fresh else N.right(unit[x["id"]], x["text"]) if x["id"] in unit else AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right")


def reader_right(rows, I):
    dose = {d["id"]: d for d in I["D"]["confirm"] + I["new"]}; return {x["id"]: int(x["answer"] is not None and any(abs(x["answer"] - g) <= 0.015 * abs(g) for g in dose[x["id"]]["golds"])) for x in rows}


def groups(I):
    """C18: every short test broken down by fact, by direction of the conversion and by shape of question -> [(test, name, ids, limit)]. A fact counts as broken from 20 points, a direction or shape from 40, and any of them when it falls to half or less"""
    out = []
    for t, k in (("FACTF", "facts"), ("NEARF", "near"), ("FRESHF", "fresh"), ("DRUGF", "drug"), ("GC2", "gc2")):
        g = collections.defaultdict(list); n = collections.Counter()
        for d in I[k]:
            n[d["fact"]] += 1; g["fact", d["fact"]].append(d["id"])
            w = d["q"].rstrip("?.").split()[-1] if t == "FACTF" else "asked upwards" if d.get("up") else "asked downwards" if "up" in d else ("first five" if n[d["fact"]] <= 5 else "last five") if t == "NEARF" else None
            if t == "FACTF" and "did it" in d["q"]:                 # "By how many mg/dL did it rise?"
                w = d["q"].split("how many ")[-1].split()[0]
            if w:
                g["direction", f"{d['fact']}, {w if t != 'FACTF' else 'asked in ' + w}"].append(d["id"])
            if t == "GC2":
                g["shape", ("A lab report lists ...", "Convert ...", "The ... result is ...")[d["word"]]].append(d["id"])
            if t == "DRUGF":
                g["shape", f"shape {d['shape']}" + (", 1 tablet a dose" if d["shape"] == 2 and ", 1 tablet " in d["q"] else ", 2 or more tablets a dose" if d["shape"] == 2 else "")].append(d["id"])
        out += [(t, name, ids, 0.20 if kind == "fact" else 0.40) for (kind, name), ids in g.items() if len(ids) >= 5]
    part = {d["id"]: n for k, n in (("facts", "sheet facts"), ("near", "unit facts"), ("fresh", "fresh unit facts"), ("drug", "taught drugs")) for d in I[k]}; its = [d["id"] for d in R.R30.unit_items(I)]
    return out + [("UNITT", n, w, 0.20) for n in dict.fromkeys(part.values()) if len(w := [i for i in its if part[i] == n]) >= 5]


def is_bare(t):
    """only a number, with or without "The answer is" and a unit: the definition of run 28's recount (recheck28.py)"""
    return re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None


def overall(rep, dam, n, tests=ELEVEN):
    if n < 2 or rep == "NOT ASSESSABLE" or any(dam.get(t, "NOT ASSESSABLE") == "NOT ASSESSABLE" for t in tests):
        return "NOT ASSESSABLE"
    pre = "" if n == 3 else "PROVISIONAL (2 of 3 seeds): "; old = [t for t in tests if t != "GC2"]; note = "" if "UNITT" in tests else "; run 30's unit and drug questions in thinking mode were not read"; little = lambda T: all(dam[t].startswith("LITTLE DAMAGE") for t in T)
    if rep == "WORSE" or any(dam[t] == "LARGE DAMAGE" for t in old):
        return pre + "NOT ACHIEVED"
    if rep == "BETTER" and little(old) and not dam["GC2"].startswith("NOT TESTABLE"):
        return pre + (f"A STRONGER REPAIR WITH LITTLE DAMAGE ({len(tests)} tests{note})" if little(["GC2"]) else f"GLUCOSE AND CALCIUM NOT PASSED ({dam['GC2']}); A STRONGER REPAIR, LITTLE DAMAGE ON THE OTHER {len(old)} TESTS{note}")
    return pre + "OPEN"


def analyse(out):
    I, cfg = R.load_items(out), jload(os.path.join(out, "config.json")); smoke = cfg["SMOKE"]; J = {r["job"]: r for r in (jload(p) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}; done = {j: r for j, r in J.items() if not r.get("skipped")}
    A = dict(freeze=cfg.get("FREEZE_33"), skipped={j: r["skipped"][:200] for j, r in J.items() if r.get("skipped")}, minutes={j: r["minutes"] for j, r in done.items()}, adapters=jload(os.path.join(out, "adapters_sha.json")), same_as_filed={j: r["same_as_filed"] for j, r in done.items() if "same_as_filed" in r})
    reads, code = {}, dict(K4="4", FULL="F")
    for j, r in done.items():
        p = j.split("__")
        if j.startswith("CHK__K4__C_s"):                          # the 144 notes at the cut are read once, as the second adapter check
            reads["NOTEF", "C4" + p[2][-5:]] = r["rows"]
        if len(p) == 3 and p[0] != "CHK":
            reads[p[0], ("R30" if p[2].startswith("NWIDE") else p[2][0] + code[p[1]]) + p[2][-5:]] = r["rows"]
    if "THINK2__U" in done:
        reads["THINK2", "U"] = done["THINK2__U"]["rows"]
    for x in done.get("U33", {}).get("rows", []):
        reads.setdefault((x["set"], "U"), []).append(x)
    ok = scorer(I); C, note = A26.score(out, {f"{t}__{a}": dict(read=t, arm=a, rows=v) for (t, a), v in reads.items() if t in GENERAL}, I)
    for (t, a), v in reads.items():
        if t not in GENERAL:
            C.setdefault(t, {})[a] = {x["id"]: ok(x) for x in v}
    F = {}
    for src in ({t: {"U": v["U"]} for t, v in I["D"]["filed"].items() if t in GENERAL and "U" in v}, I["filed33"]):
        for t, v in src.items():
            F.setdefault(t, {}).update({a.replace("C_s", "CF_s").replace("B_s", "BF_s").replace("C30_s", "C4old_s"): arr(s) for a, s in v.items()})
    ids = {t: sorted(next(iter(v.values()))) for t, v in C.items() if v}
    for t, v in C.items():
        F.setdefault(t, {}).update({a: arr([c[i] for i in ids[t]]) for a, c in v.items() if sorted(c) == ids[t]})
    if smoke:
        F = {t: {a: x[:6] for a, x in v.items()} for t, v in F.items()}
    every = sorted(d["id"] for d in I["ife"]); kept = ids.get("IFE") or []
    if not smoke and kept and len(kept) < len(every):             # a prompt the official checker cannot score is dropped for everyone, the filed untouched answers included
        F["IFE"]["U"] = F["IFE"]["U"][[every.index(i) for i in kept]]
    if "READER" in done:
        for t in ("NOTEF", "NEWF"):
            c = reader_right([x for x in done["READER"]["rows"] if x["set"] == t], I); F.setdefault(t, {})["READER"] = arr([c[i] for i in sorted(c)])
    A.update(ifeval_note=note, share={t: {a: round(float(x.mean()), 4) for a, x in sorted(v.items())} for t, v in F.items() if v and t in NAMES}, diffs={}, signs={})

    have = lambda T: [s for s in SEEDS if all(f"C4_s{s}" in F.get(t, {}) for t in (*T, "NEWF"))]; tests = ELEVEN if len(have(ELEVEN)) >= 2 else TEN; full = have(tests); A["tests"] = list(tests); A["seeds_with_every_test"] = full

    def against(t, P, B, only=SEEDS):
        """paired by question, and by seed where the other side has seeds"""
        f = F.get(t, {}); one = B in ("U", "READER"); ss = [s for s in only if f"{P}_s{s}" in f and (B in f if one else f"{B}_s{s}" in f)]
        if not ss or f[f"{P}_s{ss[0]}"].size != (f[B] if one else f[f"{B}_s{ss[0]}"]).size:
            return None
        X, Y = [f[f"{P}_s{s}"] for s in ss], [f[B]] if one else [f[f"{B}_s{s}"] for s in ss]; d = A27.compare(X, Y); d["seeds"] = ss
        d["ahead"] = [bool(x.mean() > y.mean()) for x, y in zip(X, Y * len(X) if one else Y)]; d["sign"] = None if one else sign(sum(X), sum(Y)); A["diffs"][f"{t}: {P} - {B}" + ("" if only is SEEDS else " (verdict)")] = d; return d

    for t in NAMES:
        for P, B in (("C4", "U"), ("C4", "R30"), ("C4", "CF"), ("CF", "U"), ("CF", "BF"), ("C4", "B4"), ("BF", "U"), ("B4", "U"), ("C4", "READER"), ("CF", "READER"), ("R30", "U")):
            against(t, P, B)
    d = A["diffs"]; use = tuple(full)                             # only seeds with every test enter the verdict
    v = against("NEWF", "C4", "R30", use); A["repair"] = "NOT ASSESSABLE" if not v or len(v["seeds"]) < 2 else "BETTER" if v["d"] >= 0.10 and v["sign"][2] < 0.05 and all(v["ahead"]) and v["sign"][0] > v["sign"][1] else "WORSE" if v["d"] < 0 and v["sign"][2] < 0.05 else "NO CLEAR DIFFERENCE"
    A["damage"] = {t: "NOT ASSESSABLE" if not (z := against(t, "C4", "U", use)) or len(z["seeds"]) < 2 else A27.damage(z, m) for t, m in tests.items()}; see = d.get("GC2: CF - U")
    if A["damage"]["GC2"] != "NOT ASSESSABLE" and not smoke:
        if F["GC2"]["U"].mean() < 0.20:
            A["damage"]["GC2"] = "NOT TESTABLE (untouched under 20%)"
        elif A["damage"]["GC2"].startswith("LITTLE") and not (see and see["hi"] < 0):
            A["damage"]["GC2"] = "NOT TESTABLE (it does not show the known damage of the version without the cut)"
    A["overall"] = overall(A["repair"], A["damage"], len(full), tests)
    word = lambda k, up, down: (lambda z: "NOT ASSESSABLE" if not z or len(z["seeds"]) < 2 else up if z["lo"] > 0 and z["d"] >= 0.10 else down if z["hi"] < 0 and z["d"] <= -0.10 else "NOT SHOWN")(d.get(k))
    A["questions"] = {"factor and working against bare answers on new dose patterns, no cut": word("NEWF: CF - BF", "WORKING HELPS", "WORKING HURTS"), "the same at the cut": word("NEWF: C4 - B4", "WORKING HELPS", "WORKING HURTS"),
                      **{f"{NAMES[t]}: trained ({n}) against one fast reading + calculator without training": word(f"{t}: {P} - READER", "TRAINED MORE ACCURATE", "READING + CALCULATOR MORE ACCURATE") for t in ("NOTEF", "NEWF") for P, n in (("C4", "cut"), ("CF", "no cut"))},
                      "steroid facts taught in fast mode show in thinking mode": word("THINK2: CF - U", "CONFIRMED", "MADE WORSE"), "... also with bare answers": word("THINK2: BF - U", "CONFIRMED", "MADE WORSE"), "the factor and working add to that": word("THINK2: CF - BF", "YES", "NO, THE REVERSE"), "the fresh glucose and calcium test sees the damage without the cut": word("GC2: CF - U", "IMPROVED", "YES")}
    G = groups(I); A["broken"] = []; A["breakdown"] = []; A["cannot_fall"] = []
    for t, name, who, lim in G:
        c, u = C.get(t, {}), None
        base = c.get("U") or (dict(zip(sorted(x["id"] for x in (R.R30.unit_items(I) if t == "UNITT" else I[dict(FACTF="facts", NEARF="near", FRESHF="fresh", DRUGF="drug")[t]])), F[t]["U"])) if t != "GC2" and "U" in F.get(t, {}) and not smoke else None); mine = [c[a] for a in c if a.startswith("C4_")]
        if base and mine:
            u = float(np.mean([base[i] for i in who])); w = [float(np.mean([m[i] for i in who])) for m in mine]; line = f"{t} {name} (n {len(who)}): untouched {100 * u:.0f}, now {' / '.join(f'{100 * x:.0f}' for x in w)}"; A["breakdown"].append(line)
            if u - np.mean(w) >= lim - 1e-9 or u >= 0.20 and np.mean(w) <= u / 2 + 1e-9:
                A["broken"].append(line)
            elif u < 0.20:
                A["cannot_fall"].append(line)
    A["bare"] = {}                                                # description only: every damage test split into answers that are only a number and answers with working
    filed = {t: {a.replace("C_s", "CF_s"): v for a, v in x.items()} for t, x in I["bare33"].items()}
    for t in ELEVEN:
        if t == "IFE" or t not in F or smoke or not ids.get(t) and t not in filed:
            continue
        B = {a: arr(v) for a, v in filed.get(t, {}).items()}; B.update({a: arr([int(is_bare(x["text"])) for x in sorted(v, key=lambda x: x["id"])]) for (q, a), v in reads.items() if q == t})
        for g in ("U", "R30", "CF", "C4"):
            arms = [a for a in sorted(B) if (a == g or a.startswith(g + "_s")) and a in F[t] and B[a].size == F[t][a].size]
            if arms:
                b, y, u = (np.concatenate(z) for z in zip(*[(B[a], F[t][a], F[t]["U"]) for a in arms])); one = lambda k: dict(n=int(k.sum()), right=round(float(y[k].mean()), 4) if k.any() else None, untouched_same_questions=round(float(u[k].mean()), 4) if k.any() else None); A["bare"].setdefault(t, {})[g] = dict(answers=int(b.size), bare=one(b == 1), working=one(b == 0))
    A["not_finished"] = {f"{t}, {a}": round(float(np.mean([not (x["closed"] if "closed" in x else x["ended"]) for x in v])), 4) for (t, a), v in sorted(reads.items())}
    A["tokens"] = {f"{t}, {a}": round(float(np.mean([x["tokens"] for x in v])), 1) for (t, a), v in sorted(reads.items()) if t in ("NOTEF", "NEWF")}
    if "READER" in done:
        A["tokens"]["READER, two calls"] = round(float(np.mean([x["tokens"] for x in done["READER"]["rows"]])), 1); A["reader_order_cut"] = sum(not x.get("order_line_whole", True) for x in done["READER"]["rows"]); A["reader_no_answer"] = sum(x["answer"] is None for x in done["READER"]["rows"])
    if smoke:
        A["overall"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]"
    return A


def report(A):
    p = lambda v: "-" if v is None else f"{100 * v:.1f}"
    def m(t, P):
        v = [x for a, x in t.items() if a.startswith(P + "_s")]; return f"{100 * np.mean(v):.1f} ({', '.join(f'{100 * x:.0f}' for x in v)})" if v else "-"
    L = [f"RUN 33: THE COMBINED VERSION AT RUN 30's CUT (rules: DESIGN33.md) | files {A['freeze']}", "", f"OVERALL: {A['overall']}", f"  repair on new dose patterns, against run 30: {A['repair']}"] + [f"  damage, {NAMES[t]}: {v}" for t, v in A["damage"].items()]
    r = A["diffs"].get("GC2: C4 - R30"); L += ["  against run 30 on the same glucose and calcium questions: " + (f"{100 * r['d']:+.1f} [{100 * r['lo']:+.1f}, {100 * r['hi']:+.1f}]" if r else "run 30 was not attached, so which of the two is worse there is NOT KNOWN")]
    low = {j: v for j, v in A["same_as_filed"].items() if v < R.SAME_MIN}; L += [f"  CAUTION, these do not repeat their filed answers on 95% of the notes: {low}"] if low else []
    L += [f"  seeds with every test: {A['seeds_with_every_test']}", "", "facts, directions and shapes that broke (a fact from 20 points, a direction or shape from 40, any of them when it falls to half or less):"] + ([f"  {x}" for x in A["broken"]] or ["  none on this list; small groups can still hide a loss, see the breakdown"]) + ["", "the untouched model gets under 20% there, so a loss cannot show:"] + ([f"  {x}" for x in A["cannot_fall"]] or ["  none"])
    L += ["", "OTHER QUESTIONS (fixed beforehand, no part of the verdict)"] + [f"  {k}: {v}" for k, v in A["questions"].items()] + ["", f"SKIPPED: {A['skipped'] or 'nothing'}"] + ([f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else [])
    L += ["", "% right, mean (seeds) | untouched | run 30 | bare answers, no cut | bare answers, cut | combined, no cut (filed; new for GC2, THINK2) | COMBINED, CUT | reading + calculator"]
    L += [f"  {NAMES[t]} | {p(v.get('U'))} | {m(v, 'R30')} | {m(v, 'BF')} | {m(v, 'B4')} | {m(v, 'CF')} | {m(v, 'C4')} | {p(v.get('READER'))}" for t, v in ((t, A["share"][t]) for t in NAMES if t in A["share"])]
    old, now = m(A["share"].get("NOTEF", {}), "C4old"), m(A["share"].get("NOTEF", {}), "C4"); L.append("  (IFEval as filed, shares only: run 30 65.5, combined without the cut 63.0)"); L.append(f"  (the 144 notes at the cut, as filed by run 32: {old}; read again now: {now})")
    L += ["", "differences in points [95% interval over questions] [seeds drawn again too] | sign test over questions: better, worse, p | seeds"]
    L += [f"  {k}: {100 * v['d']:+.1f} [{100 * v['lo']:+.1f}, {100 * v['hi']:+.1f}] [{100 * v['lo_seeds']:+.1f}, {100 * v['hi_seeds']:+.1f}] | " + (f"{v['sign'][0]}, {v['sign'][1]}, {v['sign'][2]:.4f}" if v["sign"] else "-") + f" | {len(v['seeds'])}" for k, v in A["diffs"].items()]
    L += ["", "DESCRIPTION ONLY, no part of any rule: each damage test split into answers that are only a number and answers with working. Which questions fall in which part is the model's own doing, so compare with the untouched model on the same questions"]
    name = dict(U="untouched", R30="run 30", CF="combined, no cut", C4="COMBINED, CUT"); cell = lambda z: f"{z['n']}, right {p(z['right'])} (untouched there {p(z['untouched_same_questions'])})"
    L += [f"  {NAMES[t]} | {name[g]}: of {z['answers']} answers only a number {cell(z['bare'])} | with working {cell(z['working'])}" for t, v in A["bare"].items() for g, z in v.items()]
    L += ["", "every fact, direction and shape:"] + [f"  {x}" for x in A["breakdown"]] + ["", f"answers that did not finish (thinking: not closed): {A['not_finished']}", f"mean tokens: {A['tokens']} | baseline gave no number: {A.get('reader_no_answer')}, its copied order was cut: {A.get('reader_order_cut')}", f"same right/wrong as filed: {A['same_as_filed']}", f"adapters: {A['adapters']}", f"minutes: {A['minutes']}"]
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x33.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x33.json"), "w"), indent=1, default=str)
