# meaning.py: do the filed results mean what we say? Post hoc, written 2026-12-23 after all results were read. Imports nothing from the runs.
#   python meaning.py <folder that holds the unpacked run20d_results run22v2_results run23v2_results run25_results run26_results run27_results>
import base64, collections, json, lzma, os, random, re, statistics as st, sys
R = sys.argv[1]; J = lambda p: json.load(open(os.path.join(R, p))); S3 = (201, 202, 203); mean = lambda x: st.mean(list(x)); pc = lambda x: f"{100 * mean(x):.1f}" if len(x) else "-"


def num(t):
    """the number after the last 'answer is' / 'answer:' ('0.25 mg = 250 mcg' gives 250), else the last number"""
    t = re.sub(r"(answer is|answer:)([^\d\-\n=]{0,40})-?[\d.,]+[^\d\n=]{0,15}=", r"\1\2", t, flags=re.I)
    a = re.findall(r"(?:answer is|answer:)[^\d\-]{0,40}(-?\d[\d,]*\.?\d*)", t, re.I); n = a or re.findall(r"-?\d[\d,]*\.?\d*", t)
    try: return float(n[-1].replace(",", "").rstrip("."))
    except (IndexError, ValueError): return None


near = lambda v, G: v is not None and any(abs(v - g) <= .015 * abs(g) + 1e-9 for g in G)
rows = lambda p: {r["id"]: r for r in J(p)["rows"] if r.get("mode", "FAST") != "THINK" or "UTS" in p}
I = J("run23v2_results/items23.json"); Q = {d["id"]: d for d in I["confirm"]}; T = {d["id"]: d for d in I["train"]}; reg = lambda d: (d["fact"], tuple(d["tuple"]))
A = {a: [f"run23v2_results/results/{a}_s{s}.json" for s in S3] for a in ("NPLAC", "NTOOL", "NORACLE")} | {a: [f"run25_results/results/{a}_s{s}.json" for s in S3] for a in ("NREP", "NCLEAN")}
A |= {"NALL": [f"run27_results/results/NALL_s{s}.json" for s in S3[:2]], "UTSL": ["run23v2_results/results/UTSL.json"]}
X = {a: [rows(f) for f in F] for a, F in A.items()}; V = {a: {i: mean([near(num(x[i]["text"]), Q[i]["golds"]) for x in X[a]]) for i in Q} for a in A}

print("1. RUNS 23, 25, 27: the 144 fresh notes, split by what the training said about the SAME dose pattern (drug, strength, tablets, times a day)")
L = {**J("run23v2_results/labels/L23_a.json"), **J("run23v2_results/labels/L23_b.json")}
kept = {i: float(v["label"]) for i, v in L.items() if v["label"] is not None and v["closed"]}
D = json.loads(lzma.decompress(base64.b85decode(open(os.path.join(R, "run27_results/data27.b64")).read().replace("\n", "")))); clean = {i: float(v) for i, v in D["clean"]}
for name, lab, arms in (("852 labels of run 23", kept, ("NTOOL", "NREP")), ("738 cleaner labels", clean, ("NCLEAN", "NALL"))):
    W = collections.defaultdict(list); wrong = collections.defaultdict(set)
    for i, v in lab.items():
        r = near(v, T[i]["golds"]); W[reg(T[i])].append(r)
        if not r: wrong[reg(T[i])].add(v)
    G = collections.defaultdict(list)
    for i, d in Q.items(): G["no label for this pattern" if reg(d) not in W else "at least half its labels right" if mean(W[reg(d)]) >= .5 else "most of its labels wrong"].append(i)
    print(f"  {name}, {pc([near(v, T[i]['golds']) for i, v in lab.items()])}% right")
    for g, ids in G.items(): print(f"    {g:32s} {len(ids):3d} notes, {len({reg(Q[i]) for i in ids})} patterns | % right: " + ", ".join(f"{a} {pc([V[a][i] for i in ids])}" for a in arms + ("NORACLE", "UTSL")))
    w = G["most of its labels wrong"]
    for a in arms: print(f"    {a}: on those {len(w)} notes the answer equals one of the wrong labels of that pattern in {pc([any(abs((num(x[i]['text']) or 0) - v) < 1e-6 for v in wrong[reg(Q[i])]) for x in X[a] for i in w])}% of answers")
    good, bad = G["at least half its labels right"], [i for i in Q if i not in G["at least half its labels right"]]
    for a in arms + ("NORACLE",):
        rn = random.Random(1); cl = lambda ids: list({reg(Q[i]): [V[a][j] for j in ids if reg(Q[j]) == reg(Q[i])] for i in ids}.values()); g, b = cl(good), cl(bad)
        z = sorted(mean(sum(rn.choices(g, k=len(g)), [])) - mean(sum(rn.choices(b, k=len(b)), [])) for _ in range(2000)); f = [d for d in {Q[i]["fact"] for i in Q} if any(Q[i]["fact"] == d for i in good) and any(Q[i]["fact"] == d for i in bad)]
        dr = mean([mean([V[a][i] for i in good if Q[i]["fact"] == d]) - mean([V[a][i] for i in bad if Q[i]["fact"] == d]) for d in f])
        print(f"    {a}: right labels minus the rest {100 * (mean([V[a][i] for i in good]) - mean([V[a][i] for i in bad])):+.1f} [{100 * z[50]:.1f}, {100 * z[1949]:.1f}] (patterns resampled) | within the same drug, mean of {len(f)} drugs {100 * dr:+.1f}")
tr = set(D["train_regimens"]); un = [i for i, d in Q.items() if f"{d['fact']}|{d['tuple']}" not in tr]; allr = {reg(d) for d in T.values()}; back = [i for i in un if reg(Q[i]) in allr]; se = [i for i in Q if i not in un]
print(f"  the filed 118/26 split: {len(back)} of the 26 patterns were in the training notes but had no label that passed; {len(un) - len(back)} were in no training note")
for a in V: print(f"    {a:8s} 118: {pc([V[a][i] for i in se])} | 26: {pc([V[a][i] for i in un])} ({len(back)}: {pc([V[a][i] for i in back])}, {len(un) - len(back)}: {pc([V[a][i] for i in un if i not in back])})")

print("\n2. RUNS 20d, 22: the same question, on their fixed-form questions: is the amount asked about in the training?")
f20 = {**J("run20d_results/labels/TG_c0.json"), **J("run20d_results/labels/TG_c1.json")}
for name, itf, res, seeds, arms, lab, sel in (("20d, 6 fresh facts", "run20d_results/items20d.json", "run20d_results", (211, 212, 213), ("TOOL", "KEY"), lambda s: f20, lambda I, d: d["fact"] in I["pick"]["confirm"] and d["kind"] == "applied"),
                                              ("22, 3 new formats", "run22v2_results/items22.json", "run22v2_results", S3, ("TOOL", "SCRIPT", "ORACLE"), lambda s: J(f"run22v2_results/labels/L22_s{s}.json"), lambda I, d: d.get("fmt") in ("W", "C", "Q"))):
    K = J(itf); ev = [d for d in K["eval"] if sel(K, d)]; key = lambda d: (d["fact"], d["mult"], d["pow"])
    for a in arms:
        o = collections.defaultdict(list)
        for s in seeds:
            r = rows(f"{res}/results/{a}_s{s}.json"); tk = {key(d) for d in K["pools"][str(s)] if d.get("golds") and d["kind"] != "gsm" and lab(s).get(d["id"], {}).get("label") is not None}
            for d in ev: o[key(d) in tk].append(near(num(r[d["id"]]["text"]), d["golds"]))
        print(f"  {name}: {a:7s} amount in training {pc(o[True])} (n {len(o[True])}) | not in training {pc(o[False])} (n {len(o[False])})")

print("\n3. RUN 27: the drop on the 10 unpractised unit and lab facts (20 questions each)")
F = J("run27_results/items27.json")["facts"]; own = {r["id"]: r for r in J("run27_results/results/UFREE.json")["rows"] if r["set"] == "FACTF"}; us = rows("run26_results/results/FACTS__U.json")
nf, ns = ([rows(f"run27_results/results/{k}__NALL_s{s}.json") for s in S3[:2]] for k in ("FACTF", "FACTS")); g = lambda M, ids: pc([near(num(m[d["id"]]["text"]), d["golds"]) for m in M for d in ids])
print("  fact | own words: untouched, run 27 | number at once: untouched, run 27")
facts = list(dict.fromkeys(d["fact"] for d in F)); knew = [f for f in facts if float(g([own], [d for d in F if d["fact"] == f])) >= 50]
for n, fs in [(f, [f]) for f in facts] + [(f"the {len(knew)} it knew", knew), ("the others", [f for f in facts if f not in knew])]:
    x = [d for d in F if d["fact"] in fs]; print(f"  {n:28s} | {g([own], x):>5s} {g(nf, x):>5s} | {g([us], x):>5s} {g(ns, x):>5s}")

print("\n4. BARE MATHS IN THE TRAINING of runs 22 to 26 (question, then only 'The answer is X')")
for s, p in I["pools"].items(): print(f"  seed {s}: {sum(d['kind'] == 'gsm' for d in p)} GSM8K training questions of {len(p)} pool items; the pool is part of REVERT's and of the placebo's training")
print("  GSM8K fast, asked to show working, answers under 40 characters: " + ", ".join(f"{a} {pc([len(r['text']) < 40 for r in J(f'run26_results/results/GSMW__{a}.json')['rows']])}%" for a in ("U", "NPLAC_s201", "NTOOL_s201")))
