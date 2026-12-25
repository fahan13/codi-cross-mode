# recheck30.py: own-code recount of run 30 from the raw answers, after the model of ../../run29/source/recheck29.py. Imports nothing from run 30's analysis: the readers are the
# separately written ones of recheck23.py (dose notes) and recheck26.py (maths, letters, facts, IFEval's simple rules).
#   python recheck30.py <unpacked run30> <unpacked run29> <unpacked run28> <unpacked run26> <unpacked run23v2> [<unpacked run27>]
# Part 1 repeats the pre-registered numbers and compares them with summary_x30.json. Part 2 is POST HOC and changes no verdict.
import collections, json, os, random, re, sys
R30, R29, R28, R26, R23 = sys.argv[1:6]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); J = lambda *p: json.load(open(os.path.join(*p)))
p23 = os.path.join(ROOT, "run23", "source", "recheck23.py"); g = {"__file__": p23}; argv = sys.argv; sys.argv = ["x", R23]; exec(open(p23).read().split("\nSHORT = ")[0], g); sys.argv = argv
CF, DEV, read, ok, mean = (g[k] for k in ("CF", "DEV", "read", "ok", "mean"))
s26 = open(os.path.join(ROOT, "run26", "source", "recheck26.py")).read(); h = dict(re=re, json=json)
exec(s26[s26.index("NUM=re.compile"):s26.index("ok={}")] + "\n" + s26[s26.index("def chk("):s26.index("sub=[")], h); num, let, chk = h["num"], h["let"], h["chk"]
I, X, SUM, S = J(R30, "items27.json"), J(R30, "items30.json"), J(R30, "summary_x30.json"), ("201", "202", "203")
rows = lambda *p: {x["id"]: x for x in J(*p)["rows"]}
near = lambda v, G: v is not None and any(abs(v - x) <= 0.02 * abs(x) + 1e-9 for x in G)
ife = [d for d in I["ife"] if all(chk("x", i, k) is not None for i, k in zip(d["instruction_id_list"], d["kwargs"]))]
ALL = {d["id"]: (n, d) for n, k in (("sheet facts", I["facts"]), ("near", X["near"]), ("fresh", X["fresh"]), ("drug", X["drug"])) for d in k}
IT = dict(GSMW=I["gsm"], IFE=ife, GSMT=I["gsm"], NOTET=I["dev"], MMLUT=[d for d in I["mmlu"] if d["think"]], FACTF=I["facts"], NEARF=X["near"], DRUGF=X["drug"], FRESHF=X["fresh"], UNITT=[ALL[i][1] for i in X["think_ids"]], NOTEF=I["confirm"], NEWF=X["new"])
LIM = dict(GSMW=10, IFE=10, GSMT=10, NOTET=15, MMLUT=15, FACTF=10, NEARF=10, DRUGF=10, FRESHF=10, UNITT=10)


def right(r, d, x):
    if r in ("GSMW", "GSMT"):
        v = num(x["text"]); return v is not None and abs(v - d["gold"]) < 1e-6
    if r == "MMLUT":
        return let(x["text"], d["choices"]) == d["gold"]
    if r == "IFE":
        return bool(x["text"].strip()) and all(chk(x["text"], i, k) for i, k in zip(d["instruction_id_list"], d["kwargs"]))
    return near(num(x["text"]), d["golds"])


def ci(v, B=5000):
    r = random.Random(30); b = sorted(mean(r.choices(v, k=len(v))) for _ in range(B)); return 100 * mean(v), 100 * b[int(.025 * B)], 100 * b[int(.975 * B)]


def cis(per, B=5000):
    """interval with the three seeds drawn again as well as the questions; per = one list of differences per seed"""
    r = random.Random(30); n = len(per[0]); b = []
    for _ in range(B):
        k, q = [r.randrange(len(per)) for _ in per], [r.randrange(n) for _ in range(n)]; b.append(mean([per[s][i] for s in k for i in q]))
    b.sort(); return 100 * mean([mean(p) for p in per]), 100 * b[int(.025 * B)], 100 * b[int(.975 * B)]


def cif(pairs, B=5000):
    """interval with whole facts drawn again"""
    b = collections.defaultdict(list); r = random.Random(30); [b[k].append(v) for k, v in pairs]; K = list(b)
    z = sorted(mean([v for k in r.choices(K, k=len(K)) for v in b[k]]) for _ in range(B)); return 100 * mean([v for _, v in pairs]), 100 * z[int(.025 * B)], 100 * z[int(.975 * B)]


f1 = lambda t: f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"; sl = lambda v: "/".join(f"{100 * x:.1f}" for x in v); pc = lambda v: f"{100 * mean(v):.1f}"; bad = []
FREE = collections.defaultdict(dict)
for x in J(R30, "results", "UFREE.json")["rows"]: FREE[x["set"]][x["id"]] = x
print({k: len(v) for k, v in FREE.items()}, "| freeze hashes in the result files:", {J(R30, "results", f).get("freeze30") for f in os.listdir(os.path.join(R30, "results"))}, "| skipped jobs:", [f for f in os.listdir(os.path.join(R30, "results")) if J(R30, "results", f).get("skipped")])
old = {}
for d in (R28, R29) + tuple(sys.argv[6:7]):                                        # run 27's folder as a sixth argument adds its notes and sheet facts
    old.update({x["id"]: x for x in J(d, "results", "UFREE.json")["rows"]})
same = [(i, x["text"] == old[i]["text"]) for v in FREE.values() for i, x in v.items() if i in old]
print(f"the untouched model's fast answers read again in run 30: {sum(v for _, v in same)} of {len(same)} word for word as filed before")


def raw(r, how, s):
    """how: K4 / FULL of run 30, R28 = run 28's repair, R28K4 = its cut (run 29)"""
    for p in {"K4": [(R30, f"{r}__K4__NWIDE_s{s}")], "FULL": [(R30, f"{r}__FULL__NWIDE_s{s}")], "R28": [(R28, f"{r}__NNEAR_s{s}"), (R29, f"{r}__FULL__NNEAR_s{s}")], "R28K4": [(R29, f"{r}__PICK__NNEAR_s{s}")]}[how]:
        q = os.path.join(p[0], "results", p[1] + ".json")
        if os.path.exists(q) and "rows" in J(q): return rows(q)


RAW = {r: {"U": rows(R30, "results", "UNITT__U.json") if r == "UNITT" else FREE[r] if r in FREE else rows(R26, "results", f"{r}__U.json"), **{(k, s): raw(r, k, s) for k in ("K4", "FULL", "R28", "R28K4") for s in S}} for r in IT}
C = {r: {a: [int(right(r, d, x[d["id"]])) for d in IT[r]] for a, x in v.items() if x} for r, v in RAW.items()}
has = lambda r, k: all((k, s) in C[r] for s in S); arm = lambda r, k: C[r]["U"] if k == "U" else [mean([C[r][k, s][i] for s in S]) for i in range(len(IT[r]))]
sub = lambda a, b: [x - y for x, y in zip(a, b)]


def verdict(t, per, m):
    if t[1] > -m and min(per) > -m: return "LITTLE DAMAGE" + (" (a small loss is shown)" if t[2] < 0 else "")
    return "LARGE DAMAGE" if t[2] < -m else "DAMAGED, size not bounded" if t[2] < 0 else "UNCLEAR"


print("\nPART 1\n== the repair, 144 confirm notes, 'The answer is' written for the model ==")
note = lambda rs: {x["id"]: int(ok(read(x["text"], True), CF[x["id"]]["gold"])) for x in rs if x["set"] == "confirm"}
N = {"final": [note(J(R30, "results", f"SW__K4__NWIDE_s{s}.json")["rows"]) for s in S], "full": [note(J(R30, "results", f"NWIDE_s{s}.json")["rows"]) for s in S], "run28": [note(J(R29, "results", f"SW__FULL__NNEAR_s{s}.json")["rows"]) for s in S],
     "run28cut": [note(J(R29, "results", f"SW__K4__NNEAR_s{s}.json")["rows"]) for s in S], "run23": [note(J(R29, "results", f"SW__FULL__NTOOL_s{s}.json")["rows"]) for s in S]}
for k, v in N.items(): assert all(len(x) == 144 for x in v); print(f"  {k:9s} {100 * mean([mean(list(x.values())) for x in v]):.1f} ({sl([mean(list(x.values())) for x in v])})")
nd = lambda a, b: [[N[a][s][i] - N[b][s][i] for i in CF] for s in range(3)]; na = lambda p: [mean(z) for z in zip(*p)]
for b in ("run23", "full", "run28", "run28cut"): print(f"  final - {b}: {f1(ci(na(nd('final', b))))} | seeds drawn again too {f1(cis(nd('final', b)))}")
print(f"  full - run28: {f1(ci(na(nd('full', 'run28'))))}")
t = ci(na(nd("final", "run23"))); rep = "REPAIR WEAKER" if t[2] < 0 else "REPAIR KEPT" if t[1] > -10 else "UNCLEAR"; t = ci(na(nd("final", "full"))); per = [100 * mean(p) for p in nd("final", "full")]
cut = {"LIT": "LITTLE OF THE REPAIR LOST", "LAR": "MUCH OF THE REPAIR LOST", "DAM": "SOME OF THE REPAIR LOST, amount not bounded", "UNC": "UNCLEAR"}[verdict(t, per, 10)[:3]] + (" (a small loss is shown)" if t[2] < 0 and verdict(t, per, 10).startswith("LIT") else "")
r29 = "REPAIR WEAKER" if t[2] < 0 else "REPAIR KEPT" if t[1] > -10 else "UNCLEAR"
print(f"  against run 23: {rep} (filed {SUM['repair']}) | what the cut costs: {cut} (filed {SUM['cut']}) | by run 29's stricter rule: {r29} (filed {SUM['repair_run29_rule']})"); bad += [x for x, y in (("repair", rep != SUM["repair"]), ("cut", cut != SUM["cut"]), ("run 29 rule", r29 != SUM["repair_run29_rule"])) if y]
print("\n== ten tests ==\n  test | n | untouched | run 28 | run 28 cut | final (per seed) | full strength | final - untouched | verdict | filed | seeds drawn again too | final - run 28"); V = {}
for r in IT:
    t = ci(sub(arm(r, "K4"), C[r]["U"])); per = [100 * (mean(C[r]["K4", s]) - mean(C[r]["U"])) for s in S]; v = V[r] = verdict(t, per, LIM[r]) if r in LIM else ""; q = SUM["damage"].get(r, ""); sh = lambda k: pc(arm(r, k)) if has(r, k) else "-"
    print(f"  {r:6s} | {len(IT[r])} | {pc(C[r]['U'])} | {sh('R28')} | {sh('R28K4')} | {sh('K4')} ({sl([mean(C[r]['K4', s]) for s in S])}) | {sh('FULL')} | {f1(t)} | {v} | {q} | {f1(cis([sub(C[r]['K4', s], C[r]['U']) for s in S]))} | {f1(ci(sub(arm(r, 'K4'), arm(r, 'R28')))) if has(r, 'R28') else '-'}")
    if r != "IFE":
        bad += [f"{r}: verdict {v}, filed {q}"] if r in LIM and v != q else []; f = SUM["share"][r]
        bad += [f"{r} {n}: filed {100 * a:.1f}, here {100 * b:.1f}" for n, a, b in [("untouched", f["U"], mean(C[r]["U"]))] + [(f"{k} {s}", f[f"{w}_s{s}"], mean(C[r][k, s])) for k, w in (("K4", "W4"), ("FULL", "WF")) for s in S if (k, s) in C[r]] if abs(a - b) > 1e-3]
V.pop("NOTEF"), V.pop("NEWF"); own, fc = mean(arm("NOTEF", "K4")), mean([mean(list(x.values())) for x in N["final"]])
print(f"  in its own words {100 * own:.1f} against {100 * fc:.1f} with the start written:", "HOLDS" if own - fc > -.10 else "DOES NOT HOLD")
o = "NOT ACHIEVED" if rep == "REPAIR WEAKER" or cut.startswith("MUCH") or own - fc <= -.10 or "LARGE DAMAGE" in V.values() else "A REPAIR WITH LITTLE DAMAGE" if rep == "REPAIR KEPT" and cut.startswith("LITTLE") and all(v.startswith("LITTLE") for v in V.values()) else "OPEN"
print("  OVERALL by own code:", o, "| filed:", SUM["overall"]); print(f"  IFE: only the {len(ife)} of 256 prompts whose rules this recount can check"); print("  different from the filed numbers or verdicts:", bad or "none")

print("\nPART 2 (POST HOC, changes no verdict)")
print("single facts and directions, untouched / run 28 / final / full strength; listed when the final version loses 10 points or more (the filed list starts at 20, and at 40 for a direction)")
for r in ("FACTF", "NEARF", "DRUGF", "FRESHF"):
    G = collections.defaultdict(list); k = collections.Counter()
    for i, d in enumerate(IT[r]):
        G[d["fact"]].append(i); k[d["fact"]] += 1
        if r == "FACTF" and re.search(r" (?:in|to) \S+\?$", d["q"]): G[d["fact"] + ", asked in " + d["q"].rstrip("?").split()[-1]].append(i)
        if r in ("NEARF", "FRESHF"): G[d["fact"] + (" first five" if k[d["fact"]] <= 5 else " last five")].append(i)
    for n, ix in G.items():
        u, w = mean([C[r]["U"][i] for i in ix]), mean([arm(r, "K4")[i] for i in ix])
        if u - w >= .1 - 1e-9: print(f"  {r} {n} (n {len(ix)}): {100 * u:.0f} / {100 * mean([arm(r, 'R28')[i] for i in ix]) if has(r, 'R28') else float('nan'):.0f} / {100 * w:.0f} / {100 * mean([arm(r, 'FULL')[i] for i in ix]):.0f}")
print("litres and gallons, run 29's broken fact:", "; ".join(f"{IT['NEARF'][j]['q'][:70]!r} right {IT['NEARF'][j]['golds'][0]:g} untouched {C['NEARF']['U'][j]} run 28 {[C['NEARF']['R28', s][j] for s in S]} final {[C['NEARF']['K4', s][j] for s in S]}" for j in [j for j, d in enumerate(IT["NEARF"]) if "gal" in d["fact"].lower()]))
D = lambda r, k="K4", b="U": [(r + d["fact"], v) for d, v in zip(IT[r], sub(arm(r, k), arm(r, b)))]
print("final - untouched with whole facts drawn again: " + " | ".join(f"{r} {f1(cif(D(r)))}" for r in ("FACTF", "NEARF", "DRUGF", "FRESHF", "UNITT")) + f" | FACTF+NEARF+FRESHF {f1(cif(D('FACTF') + D('NEARF') + D('FRESHF')))}")
two = lambda k, b: ci(sub(arm("FACTF", k), arm("FACTF", b)) + sub(arm("NEARF", k), arm("NEARF", b)))
print(f"22 unpractised unit facts (320 questions): full strength - run 28 {f1(two('FULL', 'R28'))} | final - run 28 cut {f1(two('K4', 'R28K4'))} | final - full strength {f1(two('K4', 'FULL'))} | final - run 28 {f1(two('K4', 'R28'))}")
print(f"  the same with whole facts drawn again: full - run 28 {f1(cif(D('FACTF', 'FULL', 'R28') + D('NEARF', 'FULL', 'R28')))} | final - run 28 cut {f1(cif(D('FACTF', 'K4', 'R28K4') + D('NEARF', 'K4', 'R28K4')))}")
print("facts the untouched model can do (half right or more), FACTF: " + " | ".join(f"{n} {pc([arm('FACTF', k)[i] for i, d in enumerate(IT['FACTF']) if mean([C['FACTF']['U'][j] for j, e in enumerate(IT['FACTF']) if e['fact'] == d['fact']]) >= .5])}" for n, k in (("untouched", "U"), ("run 28", "R28"), ("run 28 cut", "R28K4"), ("final", "K4"), ("full strength", "FULL"))))
print("the full-strength version on the tests that read it, full - untouched: " + " | ".join(f"{r} {f1(t)} {verdict(t, [100 * (mean(C[r]['FULL', s]) - mean(C[r]['U'])) for s in S], LIM[r])}" for r in LIM if has(r, "FULL") for t in [ci(sub(arm(r, "FULL"), C[r]["U"]))]), "| not read at full strength: IFE, GSMT, NOTET, MMLUT, UNITT")
print("final - run 28's cut (run 29), each test: " + " | ".join(f"{r} {f1(ci(sub(arm(r, 'K4'), arm(r, 'R28K4'))))}" for r in IT if has(r, "R28K4")))
print("DRUGF, seed 203 alone against the untouched model:", f1(ci(sub(C["DRUGF"]["K4", "203"], C["DRUGF"]["U"]))), "| by shape of question, untouched/final:", {str(z): f"{pc([C['DRUGF']['U'][i] for i in k])}/{pc([arm('DRUGF', 'K4')[i] for i in k])}" for z in sorted({str(d['shape']) for d in IT['DRUGF']}) for k in [[i for i, d in enumerate(IT['DRUGF']) if str(d['shape']) == z]]})
lab = [i for i, d in enumerate(IT["FACTF"]) if d["fact"].split(":")[0] in ("glucose", "calcium") and d["q"].rstrip("?").endswith("mmol/L")]
print(f"glucose and calcium asked in mmol/L (n {len(lab)}): right untouched {sum(C['FACTF']['U'][i] for i in lab)}, " + ", ".join(f"{n} {[sum(C['FACTF'][k, s][i] for i in lab) for s in S]}" for n, k in (("run 28", "R28"), ("run 28 cut", "R28K4"), ("final", "K4"), ("full", "FULL"))) + f" | final - untouched {f1(ci([sub(arm('FACTF', 'K4'), C['FACTF']['U'])[i] for i in lab]))}")
can = {f for f in {d["fact"] for d in IT["FACTF"]} if mean([c for c, d in zip(C["FACTF"]["U"], IT["FACTF"]) if d["fact"] == f]) >= .2}; ix = [i for i, d in enumerate(IT["FACTF"]) if d["fact"] in can]
print(f"FACTF, only the {len(can)} facts the untouched model gets at 20% or more (n {len(ix)}): final - untouched {f1(ci([sub(arm('FACTF', 'K4'), C['FACTF']['U'])[i] for i in ix]))}")
for n, w in (("1 tablet a dose", True), ("2 or more tablets a dose", False)):
    q = [i for i, d in enumerate(IT["DRUGF"]) if d["shape"] == 2 and (", 1 tablet " in d["q"]) == w]; print(f"DRUGF, tablets to dispense, {n} (n {len(q)}): right untouched {sum(C['DRUGF']['U'][i] for i in q)}, " + ", ".join(f"{n2} {[sum(C['DRUGF'][k, s][i] for i in q) for s in S]}" for n2, k in (("run 28", "R28"), ("run 28 cut", "R28K4"), ("final", "K4"))))
q = [i for i, d in enumerate(IT["DRUGF"]) if d["shape"] != 2]; print(f"DRUGF without the dispensing questions (n {len(q)}): {f1(ci([sub(arm('DRUGF', 'K4'), C['DRUGF']['U'])[i] for i in q]))}")
print("lost and won against the untouched model, answers over three seeds: " + " | ".join(f"{r} {sum(C[r]['U'][i] and not C[r]['K4', s][i] for s in S for i in range(len(IT[r])))} lost, {sum(C[r]['K4', s][i] and not C[r]['U'][i] for s in S for i in range(len(IT[r])))} won" for r in LIM))
part = [ALL[d["id"]][0] for d in IT["UNITT"]]; print("UNITT by part, untouched / per seed: " + " | ".join(f"{p} (n {part.count(p)}) {pc([c for c, q in zip(C['UNITT']['U'], part) if q == p])} / {sl([mean([c for c, q in zip(C['UNITT']['K4', s], part) if q == p]) for s in S])}" for p in dict.fromkeys(part)))
print("answers that did not end, % (thinking tests: thinking not finished): untouched | final per seed | full strength")
for r in IT:
    c = lambda a: 100 * mean([(not x["closed"]) if "closed" in x else (not x.get("ended", True)) for x in RAW[r][a].values()]); print(f"  {r}: {c('U'):.1f} | {'/'.join(f'{c(('K4', s)):.1f}' for s in S)}" + (f" | {'/'.join(f'{c(('FULL', s)):.1f}' for s in S)}" if has(r, "FULL") else ""))
print("thinking tests: finished %, right when finished %, right when not %")
for r in ("GSMT", "NOTET", "MMLUT", "UNITT"):
    o = []
    for n, A in (("untouched", ["U"]), ("final", [("K4", s) for s in S])):
        z = [(RAW[r][a][d["id"]]["closed"], C[r][a][i]) for a in A for i, d in enumerate(IT[r])]; fin, no = [v for c, v in z if c], [v for c, v in z if not c]; o.append(f"{n} {pc([c for c, _ in z])}, {pc(fin)}, {pc(no)}")
    print(f"  {r}: " + " || ".join(o))
bare = lambda t: re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
print("answers that are a bare number, %, untouched | run 28 | final | full: " + " | ".join(f"{r} " + "/".join(f"{pc([bare(x['text']) for a in (['U'] if k == 'U' else [(k, s) for s in S]) for x in RAW[r][a].values()])}" if k == "U" or has(r, k) else "-" for k in ("U", "R28", "K4", "FULL")) for r in ("GSMW", "FACTF", "NEARF", "DRUGF", "FRESHF")))
print("64 notes with untrained regimens, final - run 28:", f1(ci(sub(arm("NEWF", "K4"), arm("NEWF", "R28")))), "| final - full strength:", f1(ci(sub(arm("NEWF", "K4"), arm("NEWF", "FULL")))))
bd, FACT = collections.defaultdict(list), {d["id"]: d["fact"].split(":")[-1] for d in I["confirm"]}
for i in CF:
    bd[FACT[i]].append(i)
print("144 notes by drug, run 28 / final: " + ", ".join(f"{f} {pc([N['run28'][s][i] for s in range(3) for i in k])}/{pc([N['final'][s][i] for s in range(3) for i in k])}" for f, k in bd.items()))
print("examples, drawn at random among questions the untouched model gets right and the final version loses in at least one seed (untouched | final per seed):")
tail = lambda t: repr(t.strip()[-70:])
for r in ("DRUGF", "FRESHF", "FACTF"):
    z = [i for i in range(len(IT[r])) if C[r]["U"][i] and arm(r, "K4")[i] < 1]
    for i in random.Random(3).sample(z, min(4, len(z))):
        d = IT[r][i]; print(f"  {r} {d['q'][:170]!r} right {d['golds'][0]:g} | {tail(RAW[r]['U'][d['id']]['text'])} | {', '.join(tail(RAW[r]['K4', s][d['id']]['text']) for s in S)}")
