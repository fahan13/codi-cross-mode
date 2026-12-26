# recheck31.py: own-code recount of run 31 from the raw answers, after the model of ../../run30/source/recheck30.py. Imports nothing from run 31's analysis: the readers are the separately written
# ones of recheck23.py (dose notes) and recheck26.py (maths, letters, facts, IFEval's simple rules); the rule that picks a label from the asks is written again here.
#   python recheck31.py <unpacked run31> <unpacked run28> <unpacked run26> <unpacked run25> <unpacked run23v2> <unpacked run27> <unpacked run30>
# Part 1 repeats the numbers fixed in the design and compares them with summary_x31.json. Part 2 is POST HOC and changes no verdict.
import base64, collections, glob, json, lzma, os, random, re, sys
R31, R28, R26, R25, R23, R27, R30 = sys.argv[1:8]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); J = lambda *p: json.load(open(os.path.join(*p)))
p23 = os.path.join(ROOT, "run23", "source", "recheck23.py"); g = {"__file__": p23}; argv = sys.argv; sys.argv = ["x", R23]; exec(open(p23).read().split("\nSHORT = ")[0], g); sys.argv = argv
CF, DEV, read, ok, mean = (g[k] for k in ("CF", "DEV", "read", "ok", "mean"))
s26 = open(os.path.join(ROOT, "run26", "source", "recheck26.py")).read(); h = dict(re=re, json=json)
exec(s26[s26.index("NUM=re.compile"):s26.index("ok={}")] + "\n" + s26[s26.index("def chk("):s26.index("sub=[")], h); num, let, chk = h["num"], h["let"], h["chk"]
I, X, SUM, S = J(R31, "items27.json"), J(R31, "items28.json"), J(R31, "summary_x31.json"), ("201", "202", "203"); TR = {d["id"]: d for d in J(R23, "items23.json")["train"]}; NEW = {d["id"]: d for d in X["new"]}
rows = lambda *p: {x["id"]: x for x in J(*p)["rows"]}; pat = lambda d: (d["fact"], tuple(d["tuple"])); bad = []
near = lambda v, G: v is not None and any(abs(v - x) <= 0.02 * abs(x) + 1e-9 for x in G)
ife = [d for d in I["ife"] if all(chk("x", i, k) is not None for i, k in zip(d["instruction_id_list"], d["kwargs"]))]
IT = dict(GSMW=I["gsm"], IFE=ife, FACTF=I["facts"], GSMT=I["gsm"], NOTET=I["dev"], MMLUT=[d for d in I["mmlu"] if d["think"]], NEARF=X["near"], DRUGF=X["drug"]); LIM = dict(GSMW=10, IFE=10, FACTF=10, GSMT=10, NOTET=15, MMLUT=15, NEARF=10, DRUGF=10)


def right(r, d, x):
    if r in ("GSMW", "GSMT"):
        v = num(x["text"]); return v is not None and abs(v - d["gold"]) < 1e-6
    if r == "MMLUT":
        return let(x["text"], d["choices"]) == d["gold"]
    if r == "IFE":
        return bool(x["text"].strip()) and all(chk(x["text"], i, k) for i, k in zip(d["instruction_id_list"], d["kwargs"]))
    return near(num(x["text"]), d["golds"])


def ci(per, seeds=False, B=4000):
    """per = one list of differences per seed. Questions are drawn again; with seeds=True the seeds too (both sides of a pair together)"""
    r = random.Random(31); n = len(per[0]); one = [mean(p) for p in zip(*per)]; b = []
    for _ in range(B):
        if seeds:
            k, q = [r.randrange(len(per)) for _ in per], r.choices(range(n), k=n); b.append(mean([per[s][i] for s in k for i in q]))
        else:
            b.append(mean(r.choices(one, k=n)))
    b.sort(); return 100 * mean(one), 100 * b[int(.025 * B)], 100 * b[int(.975 * B)]


f1 = lambda t: f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"; sl = lambda v: "/".join(f"{100 * x:.1f}" for x in v); pc = lambda v: f"{100 * mean(v):.1f}" if len(v) else "-"
files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(R31, "results", "*.json"))); JOB = {f[:-5]: J(R31, "results", f) for f in files}
print(f"{len(files)} jobs | freeze hashes {set(r.get('freeze31') for r in JOB.values())} | skipped {[j for j, r in JOB.items() if r.get('skipped')]} | left out {[j for j, r in JOB.items() if r.get('left_out')]} | GPU hours {sum(r['minutes'] for r in JOB.values()) / 60:.1f}")

print("\nPART 1\n== the labels, picked again here from the saved asks, scored with the right answers ==")
ask = {k: {x["id"]: x for h_ in "ab" for x in J(R31, "own", f"ASK{k}{h_}.json")} for k in (1, 2, 3)}; ids = sorted(ask[2]); lab, how = {}, {}
for k, A in ask.items():
    for i, x in A.items():
        assert (x["label"] is not None) == (x["why"] == "ok") and (x["label"] is None or x["state"] == "closed")
last = [near(num(x["trace"]), [x["label"]]) for A in ask.values() for x in A.values() if x["label"] is not None]; print(f"  label = last number of its finished thinking: {sum(last)} of {len(last)} by the other reader")
for i in ids:
    a = [ask[k][i]["label"] for k in (1, 2, 3) if i in ask[k] and ask[k][i]["label"] is not None]; two = next((x for n, x in enumerate(a) for y in a[n + 1:] if abs(x - y) <= 0.005 * max(abs(x), abs(y))), None)
    lab[i], how[i] = (two, "two agree") if two is not None else (a[0], "only answer") if len(a) == 1 else (None, "they differ" if a else "no answer")
new = {i: near(v, TR[i]["golds"]) for i, v in lab.items() if v is not None}

C = json.loads(lzma.decompress(base64.b85decode(open(os.path.join(R31, "data27.b64")).read().replace("\n", "")))); old = {i: near(v, TR[i]["golds"]) for i, v in C["clean"]}
print(f"  run 28's: {len(old)}, right {sum(old.values())} ({pc(list(old.values()))}%) | new: {len(new)}, right {sum(new.values())} ({pc(list(new.values()))}%) | " + " | ".join(f"{w}: {sum(v == w for v in how.values())} notes" + (f", {pc([new[i] for i in new if how[i] == w])}% right" if w in ("two agree", "only answer") else "") for w in ("two agree", "only answer", "they differ", "no answer")))
L = SUM["labels"]; bad += [] if (len(new), sum(new.values()), len(old), sum(old.values())) == (L["new"]["labels"], L["new"]["right"], L["run28"]["labels"], L["run28"]["right"]) else ["labels"]


def notes(root, f):
    o = {"confirm": {}, "dev": {}, "new": {}}
    for x in J(root, "results", f + ".json")["rows"]:
        if x["set"] in o:
            t = read(x["text"], True); o[x["set"]][x["id"]] = int(ok(t, {**CF, **DEV}[x["id"]]["gold"]) if x["set"] != "new" else any(ok(t, y) for y in NEW[x["id"]]["golds"]))
    return o


N = {a: [notes(root, f"{a}_s{s}") for s in ss] for a, root, ss in (("NMORE", R31, S), ("NNEAR", R28, S), ("NCTL", R28, S), ("NALL", R27, S[:2]), ("NCLEAN", R25, S), ("NTOOL", R23, S), ("NORACLE", R23, S))}
print("\n== the repair, fast, 'The answer is' written for it ==")
for n in ("confirm", "dev", "new"):
    print(f"  {n}: " + " | ".join(f"{a} {100 * mean([mean(list(s[n].values())) for s in N[a]]):.1f} ({sl([mean(list(s[n].values())) for s in N[a]])})" for a in N if N[a][0][n]))
per = lambda n, a="NNEAR": [[N["NMORE"][k][n][i] - N[a][k][n][i] for i in sorted(N[a][k][n])] for k in range(len(N[a]))]
for name, p in (("confirm", per("confirm")), ("dev", per("dev")), ("confirm and dev", [a + b for a, b in zip(per("confirm"), per("dev"))]), ("new dose patterns", per("new"))):
    t, u = ci(p), ci(p, True); print(f"  run 31 - run 28, {name} (n {len(p[0])}): {f1(t)} | seeds drawn again too {f1(u)} | per seed {'/'.join(f'{100 * mean(x):+.1f}' for x in p)}")
    if name == "confirm":
        v = ("BETTER" if u[1] > 0 else "BETTER ON THESE SEEDS") if t[1] > 0 else "other"; v = v if sum(new.values()) >= 200 else "NOT TESTED"; print(f"  verdict by own code: {v} | filed: {SUM['better']}"); bad += [] if v == SUM["better"] else ["verdict"]

RAW = {r: {"U": rows(R26, "results", f"{r}__U.json") if os.path.exists(os.path.join(R26, "results", f"{r}__U.json")) else {x["id"]: x for x in J(R28, "results", "UFREE.json")["rows"] if x["set"] == r}, **{a + s: rows(R, "results", f"{r}__{b}_s{s}.json") for s in S for a, R, b in (("N", R31, "NMORE"), ("O", R28, "NNEAR"), ("W", R30, "K4__NWIDE"))}} for r in IT}
K = {r: {a: [int(right(r, d, x[d["id"]])) for d in IT[r]] for a, x in v.items()} for r, v in RAW.items()}
D = lambda r, a, b: [[x - y for x, y in zip(K[r][a + s], K[r][b if b == "U" else b + s])] for s in S]
word = lambda t, m: "LITTLE DAMAGE" + (" (a small loss is shown)" if t[2] < 0 else "") if t[1] > -m else "LARGE DAMAGE" if t[2] < -m else "DAMAGED, size not bounded" if t[2] < 0 else "UNCLEAR"
print(f"\n== run 28's eight tests == (IFE: the {len(ife)} of 256 prompts this recount can check)\n  test | untouched | run 28 | run 31 (per seed) | run 31 - untouched | verdict here | filed | run 31 - run 28 | run 30, final")
for r in IT:
    t = ci(D(r, "N", "U")); v = word(t, LIM[r]); q = SUM["damage"].get(r); m = lambda a: [mean(K[r][a + s]) for s in S]; print(f"  {r} | {pc(K[r]['U'])} | {pc(m('O'))} | {pc(m('N'))} ({sl(m('N'))}) | {f1(t)} | {v} | {q} | {f1(ci(D(r, 'N', 'O')))} | {pc(m('W'))}")
    if r == "IFE" and v != q:
        print("    (IFE: the filed verdict stands on all 256 prompts; not confirmed and not refuted here)")
    if r != "IFE":
        bad += [f"{r} verdict"] if v != q else []; bad += [f"{r} s{s}: filed {100 * SUM['share'][r][f'NMORE_s{s}']:.1f}, here {100 * mean(K[r]['N' + s]):.1f}" for s in S if abs(SUM["share"][r][f"NMORE_s{s}"] - mean(K[r]["N" + s])) > 1e-3]
print("  different from the filed numbers or verdicts:", bad or "none")

print("\nPART 2 (POST HOC, except the split by labels, whose reading the design fixed)")
have = lambda P: {w: [v for i, v in P.items() if pat(TR[i]) == w] for w in {pat(TR[i]) for i in P}}; H0, H1 = have(old), have({**old, **new}); anyn = {pat(d) for d in TR.values()}
st = lambda v: "none" if not v else "mostly right" if mean(v) >= .5 else "mostly wrong"; grp, sub = collections.defaultdict(list), collections.defaultdict(list)
for i, d in ((d["id"], d) for d in J(R23, "items23.json")["confirm"]):
    w = pat(d); a, b = st(H0.get(w)), st(H1.get(w)); grp["in no training note" if w not in anyn else f"{a} -> {b}"].append(i); more = len(H1.get(w, [])) - len(H0.get(w, []))
    if a == b == "mostly right": sub["no new label" if not more else "new labels, all right" if sum(H1[w]) - sum(H0[w]) == more else "new labels, some wrong"].append(i)
F = lambda a, k: mean([s["confirm"][i] for s in N[a] for i in k])
print("confirm notes by the labels of their dose pattern | notes | run 28 | run 31 | share of the whole gain")
tot = sum(sum(x) for x in per("confirm")) / 3
for t, G in (("", grp), ("  mostly right before and after: ", sub)):
    for w, k in sorted(G.items(), key=lambda z: -len(z[1])): print(f"  {t}{w} | {len(k)} | {100 * F('NNEAR', k):.1f} | {100 * F('NMORE', k):.1f} | {100 * len(k) * (F('NMORE', k) - F('NNEAR', k)) / tot:.0f}%")
for n, k in (("status changed", [i for w, v in grp.items() if "->" in w and w.split(" -> ")[0] != w.split(" -> ")[1] for i in v]), ("mostly right, stays so", grp["mostly right -> mostly right"])): print(f"  {n} (n {len(k)}): {f1(ci([[N['NMORE'][s]['confirm'][i] - N['NNEAR'][s]['confirm'][i] for i in k] for s in range(3)]))}")
DV = {d["id"]: pat(d) for d in J(R23, "items23.json")["dev"]}; dg = collections.defaultdict(list); [dg[f"{st(H0.get(w))} -> {st(H1.get(w))}"].append(i) for i, w in DV.items()]; G2 = lambda a, k: 100 * mean([s["dev"][i] for s in N[a] for i in k])
print("the same split of the 96 dev notes | notes | run 28 | run 31:", " | ".join(f"{w}: {len(k)}, {G2('NNEAR', k):.1f}, {G2('NMORE', k):.1f}" for w, k in sorted(dg.items(), key=lambda z: -len(z[1]))))
drug = collections.defaultdict(list); [drug[d["fact"]].append(d["id"]) for d in J(R23, "items23.json")["confirm"]]; print("confirm notes by drug | notes | run 28 | run 31:", " | ".join(f"{w}: {len(k)}, {100 * F('NNEAR', k):.0f}, {100 * F('NMORE', k):.0f}" for w, k in drug.items()))
z = per("confirm"); print("confirm gain when one seed is left out, seeds drawn again too:", " | ".join(f"without {S[k]} {f1(ci([z[j] for j in range(3) if j != k], True))}" for k in range(3)))
r_ = random.Random(31); a_, b_ = ([mean(p) for p in zip(*per(n))] for n in ("confirm", "dev")); g_ = sorted(mean(r_.choices(a_, k=len(a_))) - mean(r_.choices(b_, k=len(b_))) for _ in range(4000)); print(f"the gain on confirm notes minus the gain on dev notes: {100 * (mean(a_) - mean(b_)):+.1f} [{100 * g_[100]:+.1f}, {100 * g_[3900]:+.1f}]")
print("against other repairs on the confirm notes, seeds as filed:", " | ".join(f"{a} {f1(ci(per('confirm', a)))}, seeds too {f1(ci(per('confirm', a), True))}" for a in ("NCTL", "NALL", "NCLEAN", "NTOOL", "NORACLE")))
W = {k: [{x["id"]: int(ok(read(x["text"], True), CF[x["id"]]["gold"])) for x in J(R30, "results", f"NOTEF__{k}__NWIDE_s{s}.json")["rows"]} for s in S] for k in ("FULL", "K4")}; M = [{x["id"]: int(ok(read(x["text"], True), CF[x["id"]]["gold"])) for x in J(R31, "results", f"NOTEF__NMORE_s{s}.json")["rows"]} for s in S]
print("against run 30, confirm notes in the model's own words: run 31", sl([mean(list(m.values())) for m in M]), "|", " | ".join(f"run 30 {k} {sl([mean(list(m.values())) for m in w])}, run 31 minus it {f1(ci([[M[s][i] - w[s][i] for i in CF] for s in range(3)]))}, seeds too {f1(ci([[M[s][i] - w[s][i] for i in CF] for s in range(3)], True))}" for k, w in W.items()))
print("eight tests, run 31 minus run 30's final version:", " | ".join(f"{r} {f1(ci(D(r, 'N', 'W')))}" for r in IT))
shape = lambda t: "mg per day in total" if "per day in total" in t else "tablets to dispense" if "dispens" in t else "tablets or mL for a dose"
print("the repaired drugs, no MME asked, by kind | n | untouched | run 28 per seed | run 31 per seed | run 30 final per seed")
for w in dict.fromkeys(shape(d["q"]) for d in IT["DRUGF"]):
    k = [i for i, d in enumerate(IT["DRUGF"]) if shape(d["q"]) == w]; q = lambda a: "/".join(f"{100 * mean([K['DRUGF'][a + s][i] for i in k]):.0f}" for s in S); print(f"  {w} | {len(k)} | {100 * mean([K['DRUGF']['U'][i] for i in k]):.0f} | {q('O')} | {q('N')} | {q('W')}")
FAC = {"mme:hydrocodone": 1.0} | {d["fact"]: d["mme"][0] / d["golds"][0] for d in IT["DRUGF"] if d.get("mme") and "per day in total" in d["q"]}


def daily_mme(d):
    """the MME of the day, also where the question asks for tablets to dispense (its own field is empty there)"""
    m = re.search(r"([\d.]+) mg tablets?, (\d+) tablets? (?:(\d+) times|(once|twice)) a day", d["q"]); return d["mme"] if d.get("mme") else [float(m[1]) * int(m[2]) * (int(m[3]) if m[3] else {"once": 1, "twice": 2}[m[4]]) * FAC[d["fact"]]] if m and d["fact"] in FAC else []


print("wrong answers on the repaired drugs, all seeds: how many give the MME of the day instead")
for w in dict.fromkeys(shape(d["q"]) for d in IT["DRUGF"]):
    k = [i for i, d in enumerate(IT["DRUGF"]) if shape(d["q"]) == w]; c = lambda a: "/".join(f"{sum(near(num(RAW['DRUGF'][a + s][IT['DRUGF'][i]['id']]['text']), daily_mme(IT['DRUGF'][i])) for i in k if not K['DRUGF'][a + s][i])} of {sum(not K['DRUGF'][a + s][i] for i in k)}" for s in S)
    print(f"  {w} (n {len(k)}, MME known for {sum(bool(daily_mme(IT['DRUGF'][i])) for i in k)}): run 28 {c('O')} | run 31 {c('N')} | run 30 final {c('W')} | run 31 - run 28 {f1(ci([[x[i] for i in k] for x in D('DRUGF', 'N', 'O')]))}")
bare = lambda t: re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
for r in ("FACTF", "NEARF", "DRUGF"):
    T = [(s, d, RAW[r]["N" + s][d["id"]]) for s in S for i, d in enumerate(IT[r]) if K[r]["U"][i] and not K[r]["N" + s][i]]; print(f"{r}: right before, wrong now {len(T)}, of these bare numbers {sum(bare(x['text']) for *_, x in T)}, cut {sum(not x['ended'] for *_, x in T)}")
    for s, d, x in random.Random(5).sample(T, 5): print(f"   s{s} {d['q'][:140]!r} right {d['golds'][0]:g} | {x['text'].strip()[-90:]!r}")
print("cut or unfinished, %: untouched | run 28 | run 31")
for r in IT:
    c = lambda a: f"{100 * mean([(not x['closed']) if 'closed' in x else (not x['ended']) for x in RAW[r][a].values()]):.1f}"; print(f"  {r}: {c('U')} | {' '.join(c('O' + s) for s in S)} | {' '.join(c('N' + s) for s in S)}")
print("steps:", {s: (JOB[f"NMORE_s{s}"]["n_dose"], JOB[f"NMORE_s{s}"]["dose_steps"]) for s in S}, "run 28:", {s: (J(R28, "results", f"NNEAR_s{s}.json").get("n_dose"), J(R28, "results", f"NNEAR_s{s}.json").get("dose_steps")) for s in S})
