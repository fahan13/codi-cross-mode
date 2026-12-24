# recheck28.py: own-code recount of run 28 from the raw answers. Imports nothing from run 28's analysis: the readers are the separately written ones of
# recheck23.py (dose notes) and recheck26.py (maths, letters, facts, IFEval's simple rules).
#   python recheck28.py <unpacked run28> <unpacked run27> <unpacked run26> <unpacked run25> <unpacked run23v2>
# Part 1 repeats the pre-registered numbers and compares them with summary_x28.json. Part 2 is POST HOC and changes no verdict.
import base64, collections, json, lzma, os, random, re, sys
R28, R27, R26, R25, R23 = sys.argv[1:6]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); J = lambda *p: json.load(open(os.path.join(*p)))
p23 = os.path.join(ROOT, "run23", "source", "recheck23.py"); g = {"__file__": p23}; argv = sys.argv; sys.argv = ["x", R23]; exec(open(p23).read().split("\nSHORT = ")[0], g); sys.argv = argv
CF, DEV, F22, read, ok, mean = (g[k] for k in ("CF", "DEV", "F22", "read", "ok", "mean"))
s26 = open(os.path.join(ROOT, "run26", "source", "recheck26.py")).read(); h = dict(re=re, json=json)
exec(s26[s26.index("NUM=re.compile"):s26.index("ok={}")] + "\n" + s26[s26.index("def chk("):s26.index("sub=[")], h); num, let, chk = h["num"], h["let"], h["chk"]
I, X, SUM = J(R28, "items27.json"), J(R28, "items28.json"), J(R28, "summary_x28.json"); S = ("201", "202", "203")
rows = lambda root, f: {x["id"]: x for x in J(root, "results", f + ".json")["rows"]}
near = lambda v, G: v is not None and any(abs(v - x) <= 0.02 * abs(x) + 1e-9 for x in G)
ife = [d for d in I["ife"] if all(chk("x", i, k) is not None for i, k in zip(d["instruction_id_list"], d["kwargs"]))]
IT = dict(GSMW=I["gsm"], IFE=ife, FACTF=I["facts"], GSMT=I["gsm"], NOTET=I["dev"], MMLUT=[d for d in I["mmlu"] if d["think"]], NEARF=X["near"], DRUGF=X["drug"], NOTEF=I["confirm"], NEWF=X["new"], MMLUC=I["mmlu"], GSMP=I["gsm"], FACTS=I["facts"])
assert rows(R26, "GSMW__U").keys() == {d["id"] for d in I["gsm"]}, "the filed untouched answers are on other questions"


def right(r, d, x):
    if r in ("GSMW", "GSMP", "GSMT"):
        v = num(x["text"]); return v is not None and abs(v - d["gold"]) < 1e-6
    if r == "MMLUT":
        return let(x["text"], d["choices"]) == d["gold"]
    if r == "MMLUC":
        return "ABCD"[max(range(4), key=lambda i: x["scores"][i])] == d["gold"]
    if r == "IFE":
        return bool(x["text"].strip()) and all(chk(x["text"], i, k) for i, k in zip(d["instruction_id_list"], d["kwargs"]))
    return near(num(x["text"]), d["golds"])


def ci(v, key=None, B=5000):
    r = random.Random(28)
    if key:                                                                     # whole facts drawn again
        k = list(dict.fromkeys(key)); v = [mean([a for a, b in zip(v, key) if b == x]) for x in k]
    b = sorted(mean(r.choices(v, k=len(v))) for _ in range(B)); return 100 * mean(v), 100 * b[int(.025 * B)], 100 * b[int(.975 * B)]


f1 = lambda t: f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"
free = collections.defaultdict(dict)
for x in J(R28, "results", "UFREE.json")["rows"]:
    free[x["set"]][x["id"]] = x
RAW = {r: {"U": free[r] if r in free else rows(R26, f"{r}__U"), **{f"N{s}": rows(R28, f"{r}__NNEAR_s{s}") for s in S}} for r in IT}
for r in ("GSMW", "IFE", "FACTF", "NEARF", "DRUGF", "NOTEF", "NEWF"):
    RAW[r] |= {f"C{s}": rows(R28, f"{r}__NCTL_s{s}") for s in S}
C = {r: {a: [int(right(r, d, x[d["id"]])) for d in IT[r]] for a, x in v.items()} for r, v in RAW.items()}
arm = lambda r, a: C[r]["U"] if a == "U" else [mean([C[r][a + s][i] for s in S]) for i in range(len(IT[r]))]
dif = lambda r, a, b: [x - y for x, y in zip(arm(r, a), arm(r, b))]
LIM = dict(GSMW=10, IFE=10, FACTF=10, GSMT=10, NOTET=15, MMLUT=15, NEARF=10, DRUGF=10)
verdict = lambda t, m: "LITTLE DAMAGE" + (" (a small loss is shown)" if t[2] < 0 else "") if t[1] > -m else "LARGE DAMAGE" if t[2] < -m else "DAMAGED, size not bounded" if t[2] < 0 else "UNCLEAR"
print("PART 1: % right, own readers | untouched | control arm (per seed) | NEW (per seed) | new - untouched [95% over questions] | verdict by own code | filed")
print("  IFE: only the", len(ife), "of 256 prompts whose rules this recount can check, so its verdict here is not the filed one")
sh = lambda r, a: f"{100 * mean(arm(r, a)):.1f} ({'/'.join(f'{100 * mean(C[r][a + s]):.1f}' for s in S)})" if a + "201" in C[r] else "-"; bad = []
for r in IT:
    t = ci(dif(r, "N", "U"), B=5000 if len(IT[r]) < 300 else 1000); v = verdict(t, LIM[r]) if r in LIM else ""; f = SUM["damage"].get(r, "")
    print(f"  {r:5s} n {len(IT[r]):4d} | {100 * mean(C[r]['U']):5.1f} | {sh(r, 'C')} | {sh(r, 'N')} | {f1(t)} | {v} | {f}")
    if r in LIM and r != "IFE" and v != f: bad.append(r)
    if r in SUM["share"] and r != "IFE":
        for a, q in SUM["share"][r].items():
            k = "U" if a == "U" else ("N" if a.startswith("NNEAR_s") else "C" if a.startswith("NCTL_s") else "") + a[-3:]
            if k in C[r] and abs(q - mean(C[r][k])) > 1e-3: bad.append(f"{r} {a}: filed {100 * q:.1f}, here {100 * mean(C[r][k]):.1f}")
print("  different from the filed numbers or verdicts:", bad or "none")
both = [("FACTF", i) for i in range(200)] + [("NEARF", i) for i in range(120)]; d2 = {r: dif(r, "N", "C") for r in ("FACTF", "NEARF")}; v = [d2[r][i] for r, i in both]
print("  does nearby practice help (new - control, both sets of unit facts):", f1(ci(v)), "| facts drawn again:", f1(ci(v, [r + IT[r][i]["fact"] for r, i in both])))
r27 = {r: [mean([right(r, d, rows(R27, f"{r}__NALL_s{s}")[d["id"]]) for s in S[:2]]) for d in IT[r]] for r in ("GSMW", "FACTF", "GSMT", "NOTET")}
print("  new - run 27, seeds 201 and 202 in both:", " | ".join(f"{r} {f1(ci([mean([C[r]['N' + s][i] for s in S[:2]]) - r27[r][i] for i in range(len(IT[r]))]))}" for r in r27))


def notes(root, f):
    o = {"confirm": {}, "dev": {}, "new": {}}
    for x in J(root, "results", f + ".json")["rows"]:
        n = x["set"] if x["set"] != "eval22" else "formats"
        if n in o:
            t = read(x["text"], True); o[n][x["id"]] = int(ok(t, {**CF, **DEV}[x["id"]]["gold"]) if n != "new" else any(ok(t, y) for y in NEW[x["id"]]["golds"]))
    return o


NEW = {d["id"]: d for d in X["new"]}; N = {a: [notes(root, f"{a}_s{s}") for s in ss] for a, root, ss in (("NTOOL", R23, S), ("NCLEAN", R25, S), ("NALL", R27, S[:2]), ("NORACLE", R23, S), ("NCTL", R28, S), ("NNEAR", R28, S))}
q = lambda a, n: {i: mean([s[n][i] for s in N[a]]) for i in N[a][0][n]}
for n in ("confirm", "dev", "new"):
    A = [a for a in N if N[a][0][n]]; print(f"  the repair, 'The answer is' written for it, {n}: " + " | ".join(f"{a} {100 * mean(list(q(a, n).values())):.1f} ({'/'.join(f'{100 * mean(list(s[n].values())):.1f}' for s in N[a])})" for a in A))
    print("     NNEAR minus " + " | ".join(f"{b} {f1(ci([q('NNEAR', n)[i] - q(b, n)[i] for i in q('NNEAR', n)]))}" for b in A if b not in ("NNEAR", "NORACLE")))
two = [mean([N["NNEAR"][k]["confirm"][i] for k in (0, 1)]) - q("NALL", "confirm")[i] for i in CF]; print("     confirm, NNEAR - NALL on seeds 201 and 202 only:", f1(ci(two)))
D = json.loads(lzma.decompress(base64.b85decode(open(os.path.join(R28, "data27.b64")).read().replace("\n", "")))); tr = set(D["train_regimens"]); seen = {d["id"] for d in D["confirm"] if f"{d['fact']}|{d['tuple']}" in tr}
print(f"  confirm notes, dose pattern trained on ({len(seen)}) / not ({len(CF) - len(seen)}): " + " | ".join(f"{a} {100 * mean([v for i, v in q(a, 'confirm').items() if i in seen]):.1f} / {100 * mean([v for i, v in q(a, 'confirm').items() if i not in seen]):.1f}" for a in N))
alltr = {f"{d['fact']}|{list(d['tuple'])}" for d in J(R23, "items23.json")["train"]}; print("  new notes whose dose pattern is in ANY training note:", sum(f"{d['fact']}|{list(d['tuple'])}" in alltr for d in X["new"]), "of", len(X["new"]))

print("\nPART 2 (POST HOC)")
bare = lambda t: re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
print("cut answers (stopped by the limit), %: untouched | control | new   (thinking reads: thinking not finished)")
for r in IT:
    if r == "MMLUC": continue
    c = lambda a: 100 * mean([(not x["closed"]) if "closed" in x else (not x.get("ended", True)) for x in RAW[r][a].values()]); print(f"  {r}: {c('U'):.1f} | {' '.join(f'{c('C' + s):.1f}' for s in S) if 'C201' in RAW[r] else '-'} | {' '.join(f'{c('N' + s):.1f}' for s in S)}")
for r in ("FACTF", "NEARF", "DRUGF"):
    U = C[r]["U"]; n = len(U); T = [(bare(RAW[r]["N" + s][d["id"]]["text"]), C[r]["N" + s][i], U[i], RAW[r]["N" + s][d["id"]].get("ended", True)) for s in S for i, d in enumerate(IT[r])]
    print(f"{r}, new arm: " + "; ".join(f"{w}: {len(t)} of {len(T)}, right {100 * mean([x[1] for x in t]):.0f}% (untouched on the same questions {100 * mean([x[2] for x in t]):.0f}%)" for w, z in (("bare number", True), ("with working", False)) if (t := [x for x in T if x[0] == z])))
    lost = [x for x in T if x[2] and not x[1]]; won = [x for x in T if x[1] and not x[2]]
    print(f"   right before, wrong now: {len(lost)} answers, of which bare numbers {sum(x[0] for x in lost)}, cut {sum(not x[3] for x in lost)} | wrong before, right now: {len(won)}")
fa = collections.defaultdict(list)
for i, d in enumerate(IT["FACTF"]): fa[d["fact"]].append(i)
know = [f for f, k in fa.items() if mean([C["FACTF"]["U"][i] for i in k]) >= .5]; kk = [i for f in know for i in fa[f]]; print(f"FACTF, the {len(know)} facts the untouched model gets at least half right ({', '.join(know)}): untouched {100 * mean([C['FACTF']['U'][i] for i in kk]):.1f}, control {100 * mean([arm('FACTF', 'C')[i] for i in kk]):.1f}, new {100 * mean([arm('FACTF', 'N')[i] for i in kk]):.1f}, difference {f1(ci([dif('FACTF', 'N', 'U')[i] for i in kk]))}; the others: untouched {100 * mean([C['FACTF']['U'][i] for i in range(200) if i not in kk]):.1f}, new {100 * mean([arm('FACTF', 'N')[i] for i in range(200) if i not in kk]):.1f}")
for r in ("FACTF", "NEARF"):
    print(f"{r} new - untouched, facts drawn again: {f1(ci(dif(r, 'N', 'U'), [d['fact'] for d in IT[r]]))}")
print("a limit check on each seed alone (new - untouched, points):", {r: [round(100 * (mean(C[r]['N' + s]) - mean(C[r]['U'])), 1) for s in S] for r in LIM})
print("finished thinking, right when finished, right when not | untouched || new")
for r in ("GSMT", "NOTET", "MMLUT"):
    o = []
    for A in (["U"], ["N" + s for s in S]):
        z = [(RAW[r][a][d["id"]]["closed"], C[r][a][i]) for a in A for i, d in enumerate(IT[r])]; o.append(f"{100 * mean([c for c, _ in z]):.0f}%, {100 * mean([v for c, v in z if c]):.0f}%, {100 * mean([v for c, v in z if not c]):.0f}%")
    print(f"  {r}: {' || '.join(o)}")
print("lost answers, examples:")
for r in ("FACTF", "NEARF", "DRUGF"):
    k = [(s, d) for s in S for i, d in enumerate(IT[r]) if C[r]["U"][i] and not C[r]["N" + s][i]]
    for s, d in random.Random(5).sample(k, min(6, len(k))): print(f"  {r} s{s} {d['q'][:150]!r} right {d['golds'][0]:g} | new: {RAW[r]['N' + s][d['id']]['text'].strip()[-110:]!r}")
print("by the wording of the question: % right untouched | control | new, and share of bare numbers in the new arm")
WORD = {"NEARF": lambda t: "The chart says ... What number goes on the form?" if t.startswith("The chart says") else "How much is ... when measured in" if t.startswith("How much is") else "arithmetic in a sentence",
        "DRUGF": lambda t: "mg per day in total" if "per day in total" in t else "tablets to dispense" if "dispensed" in t else "tablets for a dose"}
for r, w in WORD.items():
    for name in dict.fromkeys(w(d["q"]) for d in IT[r]):
        k = [i for i, d in enumerate(IT[r]) if w(d["q"]) == name]
        print(f"  {r} {name} (n {len(k)}): {100 * mean([C[r]['U'][i] for i in k]):.1f} | {100 * mean([arm(r, 'C')[i] for i in k]):.1f} | {100 * mean([arm(r, 'N')[i] for i in k]):.1f} ({'/'.join(f'{100 * mean([C[r]['N' + s][i] for i in k]):.0f}' for s in S)}) | bare {100 * mean([bare(RAW[r]['N' + s][IT[r][i]['id']]['text']) for s in S for i in k]):.0f}%")
k8 = [f for f in dict.fromkeys(d["fact"] for d in IT["NEARF"]) if any(d["fact"] == f and d["q"].startswith("How much is") for d in IT["NEARF"])]; w = WORD["NEARF"]; got = []
for f in k8:
    a, b = ([i for i, d in enumerate(IT["NEARF"]) if d["fact"] == f and d["q"].startswith(o)] for o in ("The chart says", "How much is")); got.append(mean([dif("NEARF", "N", "U")[i] for i in a]) - mean([dif("NEARF", "N", "U")[i] for i in b]))
print(f"  same {len(k8)} unit facts in both wordings: the loss under 'The chart says' minus the loss under 'How much is', facts drawn again: {f1(ci(got))}")
P = J(R28, "gen_q.json")["f_near"]; T = J(R23, "items23.json")["train"]
print(f"  the {len(P)} practice questions: " + ", ".join(f"{sum(b(d['q']) for d in P)} {n}" for n, b in (("say 'chart'", lambda t: "chart" in t.lower()), ("name a patient (patient, woman, man, girl ...)", lambda t: re.search(r"\b(patient|woman|man|girl|boy|infant|child|resident)\b", t.lower()) is not None))) + f" | the {len(T)} training notes: {sum('chart' in d['q'].lower() for d in T)} say 'chart'")
print("FACTF questions that name a patient or an order (the practice never does):", sum(re.search(r"\b(patient|woman|man|girl|boy|infant|child|order|person)\b", d["q"].lower()) is not None for d in IT["FACTF"]), "of 200")
print("new - control by wording:", " | ".join(f"{n}: {f1(ci([dif('NEARF', 'N', 'C')[i] for i, d in enumerate(IT['NEARF']) if WORD['NEARF'](d['q']) == n]))}" for n in dict.fromkeys(WORD["NEARF"](d["q"]) for d in IT["NEARF"])))
for name, out in (("without insulin and oxygen (like the practised suspension and drip questions)", ("insulin", "oxygen")), ("the 8 unit conversions only", ("insulin", "oxygen", "pulse", "percent"))):
    k = [i for i, d in enumerate(IT["NEARF"]) if d["fact"] not in out]; print(f"NEARF {name} (n {len(k)}): untouched {100 * mean([C['NEARF']['U'][i] for i in k]):.1f}, control {100 * mean([arm('NEARF', 'C')[i] for i in k]):.1f}, new {100 * mean([arm('NEARF', 'N')[i] for i in k]):.1f}, new - untouched {f1(ci([dif('NEARF', 'N', 'U')[i] for i in k]))}")
tot = sum(dif("FACTF", "N", "U")); print("FACTF, share of the net loss per fact, %:", {f: round(100 * sum(dif("FACTF", "N", "U")[i] for i in k) / tot) for f, k in fa.items()})
print("practice questions kept (right and finished) of those made, per fact:", {f: f"{sum(x['keep'] for x in J(R28, 'own', 'GENN.json') if x['fact'] == f)}/{n}" for f, n in collections.Counter(x["fact"] for x in J(R28, "own", "GENN.json")).items()})
