# recheck27.py — own-code recount of run 27 from the raw answers. Nothing is imported from run 27's analysis: the readers are the separately written ones of
# recheck23.py (dose notes) and recheck26.py (maths, letters, facts, IFEval's simple rules), the untouched model's answers are run 26's raw files.
#   python recheck27.py <unpacked run27_results> <unpacked run26_results> <unpacked run25_results> <unpacked run23v2_results>
# Part 1 repeats the pre-registered numbers. Part 2 is POST HOC and changes no verdict.
import base64, collections, gzip, json, os, random, re, sys
R27, R26, R25, R23 = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); J = lambda *p: json.load(open(os.path.join(*p)))
p23 = os.path.join(ROOT, "run23", "source", "recheck23.py"); g = {"__file__": p23}; argv = sys.argv; sys.argv = ["x", R23]; exec(open(p23).read().split("\nSHORT = ")[0], g); sys.argv = argv
CF, DEV, F22, read, ok, mean = (g[k] for k in ("CF", "DEV", "F22", "read", "ok", "mean"))
s26 = open(os.path.join(ROOT, "run26", "source", "recheck26.py")).read(); h = dict(re=re, json=json); exec(s26[s26.index("NUM=re.compile"):s26.index("ok={}")] + "\n" + s26[s26.index("def chk("):s26.index("sub=[")], h); num, let, chk = h["num"], h["let"], h["chk"]
I = J(R26, "items26.json"); S = [s for s in ("201", "202", "203") if not J(R27, "results", f"NALL_s{s}.json").get("skipped")]; print("seeds trained:", S)
rows = lambda root, f: {x["id"]: x for x in J(root, "results", f + ".json")["rows"]}
near = lambda v, G: v is not None and any(abs(v - x) <= 0.02 * abs(x) + 1e-9 for x in G)
think = [d for d in I["mmlu"] if d["think"]]; simple = [d for d in I["ife"] if all(chk("x", i, k) is not None for i, k in zip(d["instruction_id_list"], d["kwargs"]))]
IT = dict(GSMW=I["gsm"], GSMP=I["gsm"], GSMT=I["gsm"], NOTET=I["dev"], MMLUT=think, MMLUC=I["mmlu"], FACTS=I["facts"], FACTF=I["facts"], NOTEF=I["confirm"], IFE=simple)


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


def ci(v, seed=11, B=5000):
    r = random.Random(seed); b = sorted(mean(r.choices(v, k=len(v))) for _ in range(B)); return f"{100 * mean(v):+.1f} [{100 * b[int(.025 * B)]:+.1f}, {100 * b[int(.975 * B)]:+.1f}]"


free = collections.defaultdict(dict)
for x in J(R27, "results", "UFREE.json")["rows"]:
    free[x["set"]][x["id"]] = x
RAW = {r: {"U": free[r] if r in ("NOTEF", "FACTF") else rows(R26, f"{r}__U"), **{s: rows(R27, f"{r}__NALL_s{s}") for s in S}} for r in IT}
C = {r: {a: [int(right(r, d, x[d["id"]])) for d in IT[r]] for a, x in v.items()} for r, v in RAW.items()}
avg = lambda r: [mean([C[r][s][i] for s in S]) for i in range(len(IT[r]))]
print("PART 1: % right, own readers: untouched | new per seed | new - untouched [95% interval over questions]   (IFE: only the", len(simple), "of 256 prompts whose rules this recount can check)")
for r in IT:
    a = avg(r); print(f"  {r:5s} {100 * mean(C[r]['U']):5.1f} | {' '.join(f'{100 * mean(C[r][s]):.1f}' for s in S)} | {ci([x - y for x, y in zip(a, C[r]['U'])], B=5000 if len(a) < 300 else 1000)}")


def notes(root, f):
    o = {"confirm": {}, "dev": {}, "new": {}}
    for x in J(root, "results", f + ".json")["rows"]:
        n = x["set"] if x["set"] != "eval22" else "new" if x["id"] in F22 else None
        if n in o:
            v = read(x["text"], True); o[n][x["id"]] = int(any(ok(v, y) for y in F22[x["id"]]["golds"]) if n == "new" else ok(v, {**CF, **DEV}[x["id"]]["gold"]))
    return o


N = {a: [notes(root, f"{a}_s{s}") for s in ss] for a, root, ss in (("NTOOL", R23, ("201", "202", "203")), ("NCLEAN", R25, ("201", "202", "203")), ("NALL", R27, S))}
q = lambda a, n: {i: mean([s[n][i] for s in N[a]]) for i in N[a][0][n]}
for n in ("confirm", "dev", "new"):
    print(f"  the repair, {n}: " + " | ".join(f"{a} {100 * mean(list(q(a, n).values())):.1f} ({'/'.join(f'{100 * mean(list(s[n].values())):.1f}' for s in N[a])})" for a in N) + "".join(f" | NALL - {b} {ci([q('NALL', n)[i] - q(b, n)[i] for i in q('NALL', n)])}" for b in ("NTOOL", "NCLEAN")))

print("\nPART 2 (POST HOC)")
bare = lambda t: re.fullmatch(r"\s*(The answer is)?\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
print("the 10 untrained facts, fast, own words: % right untouched | new per seed || share of bare 'The answer is X' untouched | new per seed")
for f in dict.fromkeys(d["fact"] for d in I["facts"]):
    k = [i for i, d in enumerate(I["facts"]) if d["fact"] == f]; c = lambda a: f"{100 * mean([C['FACTF'][a][i] for i in k]):.0f}"; b = lambda a: f"{100 * mean([bare(RAW['FACTF'][a][I['facts'][i]['id']]['text']) for i in k]):.0f}"
    print(f"  {f:28s} {c('U'):>3s} | {' '.join(c(s) for s in S)} || {b('U')} | {' '.join(b(s) for s in S)}")
T = [(bare(RAW["FACTF"][s][d["id"]]["text"]), C["FACTF"][s][i], C["FACTF"]["U"][i]) for s in S for i, d in enumerate(I["facts"])]
for w, z in (("a bare number", True), ("with working", False)):
    t = [x for x in T if x[0] == z]; print(f"  new model answered with {w}: {len(t)} of {len(T)}, right {100 * mean([x[1] for x in t]):.0f}%, untouched on the same questions {100 * mean([x[2] for x in t]):.0f}%")
print("  examples:", "; ".join(f"{d['q']} (right: {d['golds'][0]:g}) untouched {RAW['FACTF']['U'][d['id']]['text'].strip()[-24:]!r}, new {[RAW['FACTF'][s][d['id']]['text'].strip()[:40] for s in S]}" for d in I["facts"] if d["id"] in ("A00_00", "A01_05")))
for r in ("GSMW", "GSMP", "IFE", "NOTEF"):
    print(f"bare 'The answer is X' in {r}: untouched {100 * mean([bare(x['text']) for x in RAW[r]['U'].values()]):.1f}% | new {[round(100 * mean([bare(x['text']) for x in RAW[r][s].values()]), 1) for s in S]}")
print("thinking reads: finished, right when finished, right when not | untouched, then new (seeds together)")
for r in ("GSMT", "NOTET", "MMLUT"):
    o = []
    for A in (["U"], S):
        z = [(RAW[r][a][d["id"]]["closed"], C[r][a][i]) for a in A for i, d in enumerate(IT[r])]; o.append(f"{100 * mean([c for c, _ in z]):.0f}%, {100 * mean([v for c, v in z if c]):.0f}%, {100 * mean([v for c, v in z if not c]):.0f}%")
    print(f"  {r}: {' || '.join(o)}")
D = json.loads(gzip.decompress(base64.b64decode(open(os.path.join(HERE, "data27.b64")).read()))) if open(os.path.join(HERE, "data27.b64")).read(4) == "H4sI" else __import__("run27").load_data()
seen = {d["id"] for d in D["confirm"] if f"{d['fact']}|{d['tuple']}" in set(D["train_regimens"])}
print(f"confirm notes whose dose regimen was trained on ({len(seen)}) | not ({len(CF) - len(seen)}): " + " | ".join(f"{a} {100 * mean([v for i, v in q(a, 'confirm').items() if i in seen]):.1f} / {100 * mean([v for i, v in q(a, 'confirm').items() if i not in seen]):.1f}" for a in N))
un = [i for i in CF if i not in seen]; print("  not trained on, NALL - NCLEAN", ci([q("NALL", "confirm")[i] - q("NCLEAN", "confirm")[i] for i in un]), "| NALL alone", ci([q("NALL", "confirm")[i] for i in un]))
dev_seen = {d["id"] for d in D["dev"] if f"{d['fact']}|{d['tuple']}" in set(D["train_regimens"])} if "tuple" in D["dev"][0] else None; print("dev notes with a trained regimen:", len(dev_seen) if dev_seen is not None else "not known")
u = C["FACTF"]["U"]; two = [sum(C["FACTF"][s][i] for s in S) for i in range(len(u))]; r = random.Random(3); ix = [r.choices(range(len(u)), k=len(u)) for _ in range(2000)]
for share in (0.3, 0.5, 0.7, 0.9):                                              # could the third seed still change LARGE DAMAGE? a made-up third seed with this share right, right first where the untouched model is
    order = sorted(range(len(u)), key=lambda i: (-u[i], r.random())); third = [0] * len(u)
    for i in order[:round(share * len(u))]:
        third[i] = 1
    v = [(two[i] + third[i]) / 3 - u[i] for i in range(len(u))]; b = sorted(mean([v[i] for i in k]) for k in ix); print(f"  a third seed with {100 * share:.0f}% of the untrained facts right would give {100 * mean(v):+.1f} [{100 * b[50]:+.1f}, {100 * b[1950]:+.1f}] (LARGE DAMAGE while the upper end is below -10)")
