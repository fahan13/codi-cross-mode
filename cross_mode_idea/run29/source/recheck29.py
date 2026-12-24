# recheck29.py: own-code recount of run 29 from the raw answers, after the model of ../../run28/source/recheck28.py. Imports nothing from run 29's analysis: the readers are the
# separately written ones of recheck23.py (dose notes) and recheck26.py (maths, letters, facts, IFEval's simple rules).
#   python recheck29.py <unpacked run29> <unpacked run28> <unpacked run26> <unpacked run23v2>
# Part 1 repeats the pre-registered numbers and compares them with summary_x29.json. Part 2 is POST HOC and changes no verdict.
import collections, json, os, random, re, sys
R29, R28, R26, R23 = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); J = lambda *p: json.load(open(os.path.join(*p)))
p23 = os.path.join(ROOT, "run23", "source", "recheck23.py"); g = {"__file__": p23}; argv = sys.argv; sys.argv = ["x", R23]; exec(open(p23).read().split("\nSHORT = ")[0], g); sys.argv = argv
CF, DEV, read, ok, mean = (g[k] for k in ("CF", "DEV", "read", "ok", "mean"))
s26 = open(os.path.join(ROOT, "run26", "source", "recheck26.py")).read(); h = dict(re=re, json=json)
exec(s26[s26.index("NUM=re.compile"):s26.index("ok={}")] + "\n" + s26[s26.index("def chk("):s26.index("sub=[")], h); num, let, chk = h["num"], h["let"], h["chk"]
I, X, Y, SUM, S = J(R29, "items27.json"), J(R29, "items28.json"), J(R29, "items29.json"), J(R29, "summary_x29.json"), ("201", "202", "203")
WHO = {"NTOOL": "run 23's repair", "NNEAR": "run 28's repair"}; SETS = ("FULL", "S50", "S70", "S85", "K1", "K4", "K8", "GD")
rows = lambda *p: {x["id"]: x for x in J(*p)["rows"]}
near = lambda v, G: v is not None and any(abs(v - x) <= 0.02 * abs(x) + 1e-9 for x in G)
ife = [d for d in I["ife"] if all(chk("x", i, k) is not None for i, k in zip(d["instruction_id_list"], d["kwargs"]))]
IT = dict(GSMW=I["gsm"], IFE=ife, FACTF=I["facts"], NEARF=X["near"], DRUGF=X["drug"], GSMT=I["gsm"], NOTET=I["dev"], MMLUT=[d for d in I["mmlu"] if d["think"]], NOTEF=I["confirm"], NEWF=X["new"])
LIM = dict(GSMW=10, IFE=10, FACTF=10, NEARF=10, DRUGF=10, GSMT=10, NOTET=15, MMLUT=15)


def right(r, d, x):
    if r in ("GSMW", "GSMT") or "gold" in d and r == "DD":
        v = num(x["text"]); return v is not None and abs(v - d["gold"]) < 1e-6
    if r == "MMLUT":
        return let(x["text"], d["choices"]) == d["gold"]
    if r == "IFE":
        return bool(x["text"].strip()) and all(chk(x["text"], i, k) for i, k in zip(d["instruction_id_list"], d["kwargs"]))
    return near(num(x["text"]), d["golds"])


def ci(v, B=5000):
    r = random.Random(29); b = sorted(mean(r.choices(v, k=len(v))) for _ in range(B)); return 100 * mean(v), 100 * b[int(.025 * B)], 100 * b[int(.975 * B)]


f1 = lambda t: f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"; sl = lambda v: "/".join(f"{100 * x:.1f}" for x in v)
free = collections.defaultdict(dict)
for x in J(R28, "results", "UFREE.json")["rows"]: free[x["set"]][x["id"]] = x
again = {x["id"]: x for x in J(R29, "results", "UFREE.json")["rows"]}; old = {i: x for v in free.values() for i, x in v.items()}
print(f"the untouched model's answers to NEARF, DRUGF, NEWF, read again in run 29: {sum(again[i]['text'] == old[i]['text'] for i in again)} of {len(again)} word for word as in run 28")


def raw(r, f, s, how):
    if how == "PICK": return rows(R29, "results", f"{r}__PICK__{f}_s{s}.json")
    for p in ((R29, "results", f"{r}__FULL__{f}_s{s}.json"), (R28 if f == "NNEAR" else R26, "results", f"{r}__{f}_s{s}.json")):
        if os.path.exists(os.path.join(*p)): return rows(*p)
    raise SystemExit(f"no raw answers: {r} {f} {s} {how}")


RAW = {r: {"U": free[r] if r in free else rows(R26, "results", f"{r}__U.json"), **{(f, h_, s): raw(r, f, s, h_) for f in WHO for h_ in ("FULL", "PICK") for s in S}} for r in IT}
C = {r: {a: [int(right(r, d, x[d["id"]])) for d in IT[r]] for a, x in v.items()} for r, v in RAW.items()}
arm = lambda r, f, h_: C[r]["U"] if f == "U" else [mean([C[r][f, h_, s][i] for s in S]) for i in range(len(IT[r]))]
sub = lambda a, b: [x - y for x, y in zip(a, b)]


def verdict(t, per, m):
    if t[1] > -m and min(per) > -m: return "LITTLE DAMAGE" + (" (a small loss is shown)" if t[2] < 0 else "")
    return "LARGE DAMAGE" if t[2] < -m else "DAMAGED, size not bounded" if t[2] < 0 else "UNCLEAR"


SW = {(f, k, s): J(R29, "results", f"SW__{k}__{f}_s{s}.json") for f in WHO for k in SETS for s in S}; Q = {d["id"]: d for d in Y["dd_gsm"] + Y["dd_facts"]}


def sweep(z):
    o = {"dev": {}, "confirm": {}, "dd": {}}
    for x in z["rows"]: o[x["set"]][x["id"]] = int(right("DD", Q[x["id"]], x)) if x["set"] == "dd" else int(ok(read(x["text"], True), {**CF, **DEV}[x["id"]]["gold"]))
    assert [len(o[k]) for k in o] == [96, 144, 120]; return o


W = {k: sweep(z) for k, z in SW.items()}; sh = lambda f, k, n: [mean(list(W[f, k, s][n].values())) for s in S]; bad = []
ud = mean([right("DD", Q[x["id"]], x) for x in J(R29, "results", "DD__U.json")["rows"]])
print("\nPART 1")
for f in WHO:
    F = SUM["families"][f]; print(f"\n== {WHO[f]} ({f}) ==\n  setting | size kept | dev notes | 144 confirm notes (per seed) | 120 picking questions (untouched {100 * ud:.1f})")
    for k in SETS:
        z = mean([SW[f, k, s]["size"] for s in S]); print(f"  {k:4s} | {z:.3f} | {100 * mean(sh(f, k, 'dev')):.1f} | {100 * mean(sh(f, k, 'confirm')):.1f} ({sl(sh(f, k, 'confirm'))}) | {100 * mean(sh(f, k, 'dd')):.1f} ({sl(sh(f, k, 'dd'))})")
        bad += [f"{f} {k} {n}: filed {100 * F['sweep'][k][n]:.1f}, here {100 * mean(sh(f, k, n)):.1f}" for n in ("dev", "confirm", "dd") if abs(F["sweep"][k][n] - mean(sh(f, k, n))) > 1e-3]
    keep = [k for k in SETS[1:] if mean(sh(f, k, "dev")) >= .9 * mean(sh(f, "FULL", "dev")) - 1e-9]; P = max(keep, key=lambda k: (round(mean(sh(f, k, "dd")), 6), -mean([SW[f, k, s]["size"] for s in S])))
    print(f"  the choice by the rule, own code: {P} among {keep} | filed: {F['pick']['setting']}"); bad += [f"{f}: another setting"] if P != F["pick"]["setting"] else []
    d = [mean([W[f, P, s]["confirm"][i] - W[f, "FULL", s]["confirm"][i] for s in S]) for i in CF]; t = ci(d); rep = "REPAIR WEAKER" if t[2] < 0 else "REPAIR KEPT" if t[1] > -10 else "UNCLEAR"
    print(f"  repair, picked - full strength: {f1(t)} -> {rep} | filed: {F['repair']}"); bad += [f"{f}: repair verdict"] if rep != F["repair"] else []
    print("  test | n | untouched | full strength (per seed) | picked (per seed) | picked - untouched | verdict | filed | picked - full strength"); V = {}
    for r in IT:
        t = ci(sub(arm(r, f, "PICK"), C[r]["U"])); per = [100 * (mean(C[r][f, "PICK", s]) - mean(C[r]["U"])) for s in S]; v = V[r] = verdict(t, per, LIM[r]) if r in LIM else ""; q = F["damage"].get(r, "")
        s_ = lambda h_: f"{100 * mean(arm(r, f, h_)):.1f} ({sl([mean(C[r][f, h_, s]) for s in S])})"
        print(f"  {r:5s} | {len(IT[r])} | {100 * mean(C[r]['U']):.1f} | {s_('FULL')} | {s_('PICK')} | {f1(t)} | {v} | {q} | {f1(ci(sub(arm(r, f, 'PICK'), arm(r, f, 'FULL'))))}")
        if r != "IFE":
            bad += [f"{f} {r}: verdict {v}, filed {q}"] if r in LIM and v != q else []
            bad += [f"{f} {r} {n}: filed {100 * F['share'][r][n]:.1f}, here {100 * x:.1f}" for n, x in (("untouched", mean(C[r]["U"])), ("full", mean(arm(r, f, "FULL"))), ("picked", mean(arm(r, f, "PICK")))) if abs(F["share"][r][n] - x) > 1e-3]
    V.pop("NOTEF"), V.pop("NEWF"); hold = mean(arm("NOTEF", f, "PICK")) - mean(sh(f, P, "confirm")) > -.10
    print("  overall by own code:", "NOT ACHIEVED" if rep == "REPAIR WEAKER" or not hold or "LARGE DAMAGE" in V.values() else "A REPAIR WITH LITTLE DAMAGE" if rep == "REPAIR KEPT" and all(v.startswith("LITTLE") for v in V.values()) else "OPEN", "| filed:", F["overall"])
print(f"\n  IFE: only the {len(ife)} of 256 prompts whose rules this recount can check\n  different from the filed numbers or verdicts:", bad or "none")

print("\nPART 2 (POST HOC, changes no verdict)")
cf = lambda f, k: [mean([W[f, k, s]["confirm"][i] for s in S]) for i in CF]
print("run 28's repair, 144 confirm notes, minus run 23's repair at full strength: " + " | ".join(f"{k} {f1(ci(sub(cf('NNEAR', k), cf('NTOOL', 'FULL'))))}" for k in ("FULL", "K4", "K8", "S70", "S85")))
print("run 28's repair, each setting minus full strength, 144 confirm notes: " + " | ".join(f"{k} {f1(ci(sub(cf('NNEAR', k), cf('NNEAR', 'FULL'))))}" for k in SETS[1:]))
dd = lambda f, k: [mean([W[f, k, s]["dd"][i] for s in S]) for i in Q]
print("is the choice a clear one? picking questions, run 28's repair, K4 minus: " + " | ".join(f"{k} {f1(ci(sub(dd('NNEAR', 'K4'), dd('NNEAR', k))))}" for k in ("FULL", "S70", "S85", "K8")))
print("run 28's repair, both sets of unit facts together (320 questions), picked - full strength:", f1(ci(sub(arm("FACTF", "NNEAR", "PICK"), arm("FACTF", "NNEAR", "FULL")) + sub(arm("NEARF", "NNEAR", "PICK"), arm("NEARF", "NNEAR", "FULL")))))
bare = lambda t: re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
for f in WHO:
    print(f"{WHO[f]}, answers that are a bare number, %, full strength -> picked: " + " | ".join(f"{r} {100 * mean([bare(x['text']) for s in S for x in RAW[r][f, 'FULL', s].values()]):.0f} -> {100 * mean([bare(x['text']) for s in S for x in RAW[r][f, 'PICK', s].values()]):.0f}" for r in ("GSMW", "FACTF", "NEARF", "DRUGF")) + " | per seed GSMW picked " + "/".join(f"{100 * mean([bare(x['text']) for x in RAW['GSMW'][f, 'PICK', s].values()]):.0f}" for s in S))
word = lambda t: "The chart says" if t.startswith("The chart says") else "How much is" if t.startswith("How much is") else "arithmetic in a sentence"
print("NEARF by wording, run 28's repair: untouched | full | picked: " + " ; ".join(f"{n} (n {len(k)}) {100 * mean([C['NEARF']['U'][i] for i in k]):.1f} | {100 * mean([arm('NEARF', 'NNEAR', 'FULL')[i] for i in k]):.1f} | {100 * mean([arm('NEARF', 'NNEAR', 'PICK')[i] for i in k]):.1f}" for n in ("The chart says", "How much is", "arithmetic in a sentence") for k in [[i for i, d in enumerate(IT["NEARF"]) if word(d["q"]) == n]]))
k = [i for i, d in enumerate(IT["NEARF"]) if d["fact"] not in ("insulin", "oxygen", "pulse", "percent")]
print(f"NEARF, the 8 plain unit conversions (n {len(k)}), run 28's repair: untouched {100 * mean([C['NEARF']['U'][i] for i in k]):.1f}, full {100 * mean([arm('NEARF', 'NNEAR', 'FULL')[i] for i in k]):.1f}, picked {100 * mean([arm('NEARF', 'NNEAR', 'PICK')[i] for i in k]):.1f}, picked - untouched {f1(ci([sub(arm('NEARF', 'NNEAR', 'PICK'), C['NEARF']['U'])[i] for i in k]))}")
fa = collections.defaultdict(list)
for i, d in enumerate(IT["FACTF"]): fa[d["fact"]].append(i)
print("FACTF by fact, run 28's repair, untouched/full/picked: " + ", ".join(f"{n} {100 * mean([C['FACTF']['U'][i] for i in k]):.0f}/{100 * mean([arm('FACTF', 'NNEAR', 'FULL')[i] for i in k]):.0f}/{100 * mean([arm('FACTF', 'NNEAR', 'PICK')[i] for i in k]):.0f}" for n, k in fa.items()))
print("run 28's repair, picked, lost and won against the untouched model, answers over three seeds: " + " | ".join(f"{r} {sum(C[r]['U'][i] and not C[r]['NNEAR', 'PICK', s][i] for s in S for i in range(len(IT[r])))} lost, {sum(C[r]['NNEAR', 'PICK', s][i] and not C[r]['U'][i] for s in S for i in range(len(IT[r])))} won" for r in LIM))
print("cut answers, % (thinking reads: thinking not finished): untouched | full | picked")
for r in IT:
    c = lambda a: 100 * mean([(not x["closed"]) if "closed" in x else (not x.get("ended", True)) for x in RAW[r][a].values()]); print(f"  {r}: {c('U'):.1f} | " + " | ".join(f"{f} {'/'.join(f'{c((f, h_, s)):.0f}' for s in S)}" for f in WHO for h_ in ("FULL", "PICK")))
print("finished thinking %, right when finished %, right when not % ")
for r in ("GSMT", "NOTET", "MMLUT"):
    o = []
    for n, A in [("untouched", ["U"])] + [(f"{f} {h_}", [(f, h_, s) for s in S]) for f in WHO for h_ in ("FULL", "PICK")]:
        z = [(RAW[r][a][d["id"]]["closed"], C[r][a][i]) for a in A for i, d in enumerate(IT[r])]; fin, no = [v for c, v in z if c], [v for c, v in z if not c]; o.append(f"{n} {100 * mean([c for c, _ in z]):.0f}, {100 * mean(fin):.0f}, {100 * mean(no):.0f}" if fin and no else f"{n} {100 * mean([c for c, _ in z]):.0f}, right in all {100 * mean([v for _, v in z]):.0f}")
    print(f"  {r}: " + " || ".join(o))
print("examples, run 28's repair (untouched | full strength per seed | picked per seed), drawn at random among questions where full strength lost an answer:")
tail = lambda t: repr(t.strip()[-60:])
for r in ("NEARF", "FACTF"):
    z = [i for i in range(len(IT[r])) if C[r]["U"][i] and arm(r, "NNEAR", "FULL")[i] < 1]
    for i in random.Random(3).sample(z, 4):
        d = IT[r][i]; print(f"  {r} {d['q'][:170]!r} right {d['golds'][0]:g} | {tail(RAW[r]['U'][d['id']]['text'])} | {', '.join(tail(RAW[r]['NNEAR', 'FULL', s][d['id']]['text']) for s in S)} | {', '.join(tail(RAW[r]['NNEAR', 'PICK', s][d['id']]['text']) for s in S)}")
print("NEARF by fact, run 28's repair, untouched/full/picked: " + ", ".join(f"{n} {100 * mean([C['NEARF']['U'][i] for i in k]):.0f}/{100 * mean([arm('NEARF', 'NNEAR', 'FULL')[i] for i in k]):.0f}/{100 * mean([arm('NEARF', 'NNEAR', 'PICK')[i] for i in k]):.0f}" for n in dict.fromkeys(d["fact"] for d in IT["NEARF"]) for k in [[i for i, d in enumerate(IT["NEARF"]) if d["fact"] == n]]))


def cif(pairs, B=5000):
    """interval with whole facts drawn again"""
    b = collections.defaultdict(list); r = random.Random(29); [b[k].append(v) for k, v in pairs]; K = list(b)
    z = sorted(mean([v for k in r.choices(K, k=len(K)) for v in b[k]]) for _ in range(B)); return 100 * mean([v for _, v in pairs]), 100 * z[int(.025 * B)], 100 * z[int(.975 * B)]


pr = {r: [(r + d["fact"], v) for d, v in zip(IT[r], sub(arm(r, "NNEAR", "PICK"), C[r]["U"]))] for r in ("FACTF", "NEARF")}
print("run 28's repair, picked - untouched, whole facts drawn again: " + " | ".join(f"{r} {f1(cif(v))}" for r, v in pr.items()), "| both sets", f1(cif(pr["FACTF"] + pr["NEARF"])))
for i, d in enumerate(IT["NEARF"]):
    if "gal" in d["fact"].lower(): print(f"  {d['q'][:110]!r} right {d['golds'][0]:g} | untouched {C['NEARF']['U'][i]} | full {[C['NEARF']['NNEAR', 'FULL', s][i] for s in S]} | picked {[C['NEARF']['NNEAR', 'PICK', s][i] for s in S]} {', '.join(repr(RAW['NEARF']['NNEAR', 'PICK', s][d['id']]['text'].strip()[-28:]) for s in S)}")
