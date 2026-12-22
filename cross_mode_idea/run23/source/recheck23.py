# recheck23.py — own-code recheck of run 23 v2 from the raw answers. No project reader or analysis code is imported: the right answers are
# recomputed from the frozen notes' own fields and the sheet's factors, the reader and the bootstrap are separately written.
#   python recheck23.py <unpacked run23v2_results>
# Part 1 repeats the pre-registered numbers. Part 2 is POST HOC (labelled so) and changes no verdict.
import json, os, random, re, sys
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: json.load(open(os.path.join(*p)))
FACTOR = dict(codeine=0.15, hydrocodone=1, hydromorphone=5, methadone=4.7, oxycodone=1.5, oxymorphone=3, tapentadol=0.4, tramadol=0.2)   # CDC 2022
N = r"-?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|-?\.\d+"
num = lambda s: float(s.replace(",", "")); mean = lambda v: sum(v) / len(v)


def notes(path):
    return {n["id"]: dict(n, mg=n["mg_per_unit"] * n["units_per_dose"] * n["doses_per_day"],
                          gold=n["mg_per_unit"] * n["units_per_dose"] * n["doses_per_day"] * FACTOR[n["drug"]]) for n in J(path)["notes"]}


CF, DEV, TR = notes(os.path.join(HERE, "notes23_confirm.json")), notes(os.path.join(HERE, "notes22b.json")), notes(os.path.join(HERE, "notes23_train.json"))
ITEMS = J(OUT, "items23.json"); GSM = {d["id"]: [d["gold"]] for d in ITEMS["eval"] if d["kind"] == "gsm"}
F22 = {d["id"]: d for d in ITEMS["eval"] if d["kind"] != "gsm" and d["fmt"] in "QWC"}


def clean(t):
    return re.sub(r"\\text\{([^}]*)\}|\\boxed\{([^}]*)\}", lambda m: " " + (m.group(1) or m.group(2) or "") + " ", t).replace("*", " ").replace("$", " ").replace("\\", " ").replace("<", " ").replace(">", " ")


def read(text, short):
    t = clean(text)
    if short:
        tail = t.split("The answer is", 1)[-1]
    else:
        parts = [p for p in re.split(r"answer is|answer:", t, flags=re.I)[1:] if re.match(r"[\s:]*(?:" + N + ")", p)]
        if not parts:
            xs = re.findall(N, t); return num(xs[-1]) if xs else None
        tail = parts[-1]
    sent = re.split(r"\.\s|\n", tail.strip())[0]
    xs = re.findall(N, sent.split("=")[-1] if "=" in sent else sent) or re.findall(N, sent) or re.findall(N, t)[-1:]
    return num(xs[0]) if xs else None


ok = lambda v, g: v is not None and abs(v - g) <= 0.015 * abs(g)          # 1.5%: the project reader's documented tolerance
anywhere = lambda t, g: any(ok(num(x), g) for x in re.findall(N, clean(t)))


def ci(v, r=random.Random(11)):
    b = sorted(mean(r.choices(v, k=len(v))) for _ in range(4000)); return [round(b[99], 3), round(b[3899], 3)]


def ci_facts(v, drug, r=random.Random(12)):
    """drugs drawn again, then notes inside each drug"""
    g = {}
    for x, d in zip(v, drug):
        g.setdefault(d, []).append(x)
    k = list(g); b = []
    for _ in range(4000):
        xs = [y for d in r.choices(k, k=len(k)) for y in r.choices(g[d], k=len(g[d]))]; b.append(mean(xs))
    b.sort(); return [round(b[99], 3), round(b[3899], 3)]


SHORT = {"U", "UFS", "UFSN", "UFRN", "V2TOOL", "NPLAC", "NTOOL", "NORACLE"}; ARMS = ["U", "UFS", "UTS", "V2TOOL", "NPLAC", "NTOOL", "NORACLE", "UFSN", "UFRN", "UFSR", "UFSW", "UTSL"]
RAW, S = {}, {}
for a in ARMS:
    for j in ([a] if a[0] == "U" else [f"{a}_s{s}" for s in (201, 202, 203)]):
        r = J(OUT, "results", j + ".json"); RAW.setdefault(a, []).append(r)
        S.setdefault(a, []).append({x["id"]: x for x in r["rows"]})


def score(a, ids, gold, f=None):
    f = f or (lambda x, g: ok(read(x["text"], a in SHORT), g))
    return {i: mean([f(s[i], gold[i]["gold"]) for s in S[a]]) for i in ids}


C = {a: score(a, CF, CF) for a in ARMS}; D = {a: score(a, DEV, DEV) for a in ARMS if all(i in S[a][0] for i in DEV)}
T = J(OUT, "summary_x23.json")["table"]; X = J(OUT, "summary_x23.json")
drug = [CF[i]["drug"] for i in CF]; dif = lambda A, a, b: [A[a][i] - A[b][i] for i in A[a]]
print("PART 1: the pre-registered numbers again (own reader | report)")
for a in ARMS:
    t = RAW[a][0]["timing"]["confirm"]; rep = T.get(a, {}).get("confirm")
    print(f"  {a:8s} confirm {mean(list(C[a].values())):.4f} | {rep}  dev {mean(list(D[a].values())) if a in D else float('nan'):.4f} | {T.get(a, {}).get('dev')}"
          f"  per seed {[round(mean([ok(read(s[i]['text'], a in SHORT), CF[i]['gold']) for i in CF]), 3) for s in S[a]]}  {t['seconds'] / t['n']:.3f} s (batch {t['batch']})")
for n, a, b in (("H1", "NTOOL", "V2TOOL"), ("H2", "UTS", "NTOOL"), ("H3", "NTOOL", "NPLAC"), ("extra", "UTSL", "NTOOL"), ("extra", "UTSL", "UTS"),
                ("extra", "NTOOL", "UFSW"), ("extra", "NTOOL", "UFSR"), ("extra", "NTOOL", "UFRN"), ("extra", "NTOOL", "UFSN"), ("extra", "NORACLE", "NTOOL")):
    v = dif(C, a, b); print(f"  {n:5s} {a} - {b}: {mean(v):+.4f} {ci(v)} | over drugs and notes (post hoc) {ci_facts(v, drug)}")
for b in ("UFSW", "UFSR", "UFRN", "UFSN"):
    up = score(b, CF, CF, lambda x, g: anywhere(x["text"], g)); v = [C["NTOOL"][i] - up[i] for i in CF]
    print(f"  extra NTOOL - {b}, right number anywhere ({mean(list(up.values())):.3f}): {mean(v):+.4f} {ci(v)}")
print(f"  run 22 new formats, NTOOL: {mean([any(ok(read(s[i]['text'], True), g) for g in F22[i]['golds']) for s in S['NTOOL'] for i in F22]):.4f} | {T['NTOOL']['new']}")
L = {**J(OUT, "labels", "L23_a.json"), **J(OUT, "labels", "L23_b.json")}
K = [i for i in L if L[i]["closed"] and L[i]["label"] is not None]
print(f"  labels: {len(L)} notes, kept {len(K)}, kept labels right {mean([ok(L[i]['label'], TR[i]['gold']) for i in K]):.4f} | {X['labels']['kept_precision']}")

print("\nPART 2: POST HOC looks (no verdict changes)")
cl = [i for i in CF if S["UTS"][0][i]["closed"]]; cl2 = [i for i in CF if S["UTSL"][0][i]["closed"]]
sh = lambda A, a, ids: round(mean([A[a][i] for i in ids]), 3)
print(f"  teacher closed its thinking on {len(cl)}/144 (1,024 tokens), {len(cl2)}/144 (2,048)")
print(f"    where closed at 1,024: teacher {sh(C, 'UTS', cl)}, REVERT on notes {sh(C, 'NTOOL', cl)}; where not: teacher {sh(C, 'UTS', [i for i in CF if i not in cl])}, REVERT {sh(C, 'NTOOL', [i for i in CF if i not in cl])}")
print(f"    where closed at 2,048: teacher {sh(C, 'UTSL', cl2)}, REVERT on notes {sh(C, 'NTOOL', cl2)}")
print("  per drug (18 confirm notes each): REVERT on notes | teacher 1,024 | teacher 2,048 | right line, working | true answers | kept labels right (n)")
for d in FACTOR:
    ids = [i for i in CF if CF[i]["drug"] == d]; k = [i for i in K if TR[i]["drug"] == d]
    print(f"    {d:14s}" + " | ".join(f"{sh(C, a, ids):.2f}" for a in ("NTOOL", "UTS", "UTSL", "UFSR", "NORACLE")) + f" | {mean([ok(L[i]['label'], TR[i]['gold']) for i in k]):.2f} ({len(k)})")
key = lambda n: (n["drug"], n["mg_per_unit"], n["units_per_dose"], n["doses_per_day"]); kd = lambda n: (n["drug"], n["mg"])
for nm, f, pool in (("regimen in the 1,600 training notes", key, TR), ("drug + daily mg in the 1,600 training notes", kd, TR), ("drug + daily mg among the 852 kept notes", kd, {i: TR[i] for i in K})):
    seen = {f(n) for n in pool.values()}; a = [i for i in CF if f(CF[i]) in seen]; b = [i for i in CF if i not in a]
    print(f"  {nm}: yes n={len(a)} REVERT {sh(C, 'NTOOL', a)}, true-answer arm {sh(C, 'NORACLE', a)}" + (f"; no n={len(b)} REVERT {sh(C, 'NTOOL', b)}, true-answer arm {sh(C, 'NORACLE', b)}" if b else ""))
g = {}
for i in K:
    g.setdefault(kd(TR[i]), []).append(L[i]["label"])
maj = {k: mean([ok(v, k[1] * FACTOR[k[0]]) for v in vs]) for k, vs in g.items()}
hi, lo = [i for i in CF if maj.get(kd(CF[i]), -1) > 0.5], [i for i in CF if 0 <= maj.get(kd(CF[i]), -1) <= 0.5]
print(f"  confirm notes whose drug + daily mg had mostly right kept labels: n={len(hi)} REVERT {sh(C, 'NTOOL', hi)}; mostly wrong: n={len(lo)} REVERT {sh(C, 'NTOOL', lo)}")
print(f"  confirm answers of the wrong kind: REVERT gives the raw daily mg (factor not used) on {mean([ok(read(s[i]['text'], True), CF[i]['mg']) and not ok(CF[i]['mg'], CF[i]['gold']) for s in S['NTOOL'] for i in CF]):.3f}")
A, G = {x["id"]: x for x in J(OUT, "results", "AFTER.json")["rows"]}, {x["id"]: x for x in J(OUT, "results", "UTG.json")["rows"]}
B22 = {x["id"]: x for x in J(OUT, "ref22b", "UTS.json")["rows"] if x["id"] in DEV}
gs = lambda x: any(ok(read(x["text"], False), y) for y in GSM[x["id"]])
b, a = [gs(G[i]) for i in G], [gs(A[i]) for i in G]
print(f"  thinking mode on 64 GSM8K questions: untouched {sum(b)}/64, after the repair {sum(a)}/64; lost {sum(x and not y for x, y in zip(b, a))}, gained {sum(y and not x for x, y in zip(b, a))};"
      f" difference {mean(a) - mean(b):+.3f} {ci([y - x for x, y in zip(b, a)])}")
for n, R, ids in (("GSM8K untouched", G, G), ("GSM8K after", A, G), ("dev notes + sheet untouched (22b)", B22, DEV), ("dev notes + sheet after", A, DEV)):
    tk = sorted(R[i]["tokens"] for i in ids)
    print(f"    {n}: closed {sum(R[i]['closed'] for i in ids)}/{len(ids)}, median tokens {tk[len(tk) // 2]}, answers of 60 tokens or fewer {sum(t <= 60 for t in tk)}")
