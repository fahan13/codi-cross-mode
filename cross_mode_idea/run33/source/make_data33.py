# make_data33.py — builds data33.json: the fresh glucose and calcium questions, the steroid questions, the baseline's prompts, and the filed answers (right/wrong per question) of run 32 and run 30.
# Needs two unpacked result folders. Run 32 was made by another contributor; its files are not in this repo (sha256 of its results zip: DESIGN33.md).
#   python make_data33.py <unpacked run32_results> <unpacked run30_results>
import collections, glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
R32, D30 = sys.argv[1:3]; J = lambda *p: json.load(open(os.path.join(*p)))
if not os.path.exists(os.path.join(HERE, "data33.json")):
    json.dump({}, open(os.path.join(HERE, "data33.json"), "w"))
import run33 as R
import analysis_x33 as A
norm, f = R.R27.norm, R.Q.fmt
I = R.R30.load_items(D30); X = J(R32, "data32.json"); W32 = J(R32, "items32.json"); dose = X["dose"]
# ---- 240 fresh glucose and calcium questions: run 32's three wordings, numbers it did not use in that direction, 60 per fact and direction
WD = ["A lab report lists {n} as {x} {a}. What is that in {b}?", "Convert a {n} of {x} {a} to {b}.", "The {n} result is {x} {a}. Express it in {b}."]; r = random.Random(33); G = []
used = collections.defaultdict(set); [used[d["fact"], d["up"]].add(float(re.findall(r"\d+(?:\.\d+)?", d["q"])[0])) for d in X["gc"]]; [used[k, u].add(float(v)) for d in I["facts"] for k in ("glucose", "calcium") if d["fact"].startswith(k) for v in re.findall(r"\d+(?:\.\d+)?", d["q"]) for u in (True, False)]
for n, vs in (("glucose", (18.0, 18.016, 18.02)), ("calcium", (4.0, 4.008))):
    for up in (True, False):
        c = [round(2.4 + .1 * k, 1) for k in range(237)] if n == "glucose" and up else list(range(43, 469)) if n == "glucose" else [round(1.4 + .01 * k, 2) for k in range(261)] if up else [round(5.6 + .1 * k, 1) for k in range(105)]
        for j, x in enumerate(r.sample([v for v in c if float(v) not in used[n, up]], 60)):
            a, b = ("mmol/L", "mg/dL") if up else ("mg/dL", "mmol/L"); G.append(dict(id=f"GD{len(G):03d}", fact=n, up=up, word=j % 3, q=WD[j % 3].format(n=n, x=f(x), a=a, b=b), golds=[x * v if up else x / v for v in vs]))
# ---- 48 steroid questions for thinking mode, 8 per fact, none of the 48 run 32 has read in thinking mode
seen = {d["id"] for d in W32["trn"]}; by = collections.defaultdict(list); [by[d["fact"]].append(d) for d in dose if d["set"] == "new" and d["id"] not in seen]; T = [d for k in sorted(by) for d in random.Random(3301).sample(sorted(by[k], key=lambda d: d["id"]), 8)]
old = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts", "near", "drug", "new", "fresh") for d in I[k]} | {norm(d["q"]) for d in dose + X["gc"] + X["more"] + X["own"] + W32["pick_gsm"] + W32["pick_unit"]} | {norm(d["q"]) for d in I["D"]["train"]} | {norm(d["q"]) for v in I["gen_q"].values() for d in v}
assert len({norm(d["q"]) for d in G}) == 240 and not {norm(d["q"]) for d in G} & old, "a fresh question is not fresh"
assert not {norm(d["q"]) for d in dose + T} & {norm(d["q"]) for d in X["own"] + X["more"]}, "a steroid question was trained on"
# ---- the baseline's prompts, word for word as run 32's label step used them (read from its code as text, not run)
import ast
P = {t.id: ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(R32, "run32.py")).read()).body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name) and t.id in ("READ3", "ASK", "EXAMPLES")}; reader = dict(copy_the_order=P["READ3"], ask=P["ASK"], examples=P["EXAMPLES"])
# ---- filed answers
I.update(gc2=G, dose=dose, think2=T); ok = A.scorer(I); gc_old = {d["id"]: d for d in X["gc"]}; F = collections.defaultdict(dict); s = lambda c: "".join(str(c[i]) for i in sorted(c)); reads = {}
for p in sorted(glob.glob(os.path.join(R32, "results", "*__*__*.json"))):
    d = J(p); t, v, a = d["job"].split("__")
    if t in ("SW", "TRN") or d.get("skipped"): continue
    reads[t, a if v == "PICK" else a[0] + "30" + a[1:]] = d["rows"]
for x in J(R32, "results", "UX.json")["rows"]:
    reads.setdefault((x["set"], "U"), []).append(x)
for p in sorted(glob.glob(os.path.join(D30, "results", "*__K4__NWIDE_s*.json"))):
    d = J(p); t = d["job"].split("__")[0]
    if t != "SW": reads[t, "R30_s" + d["job"][-3:]] = d["rows"]
reads["UNITT", "U"] = J(D30, "results", "UNITT__U.json")["rows"]
C, _ = A.A26.score(".", {f"{t}__{a}": dict(read=t, arm=a, rows=v) for (t, a), v in reads.items() if t in ("GSMW", "GSMT", "NOTET", "MMLUT")}, dict(I, ife=[]))
for t in ("GSMW", "GSMT", "NOTET", "MMLUT"):
    F[t].update({a: s(c) for a, c in C[t].items()})
for (t, a), v in reads.items():
    if t in ("NOTEF", "NEWF", "D360", "FACTF", "NEARF", "DRUGF", "FRESHF", "UNITT"): F[t][a] = s({x["id"]: ok(x) for x in v})
B = collections.defaultdict(dict)                                # is the answer only a number? same order; the untouched model's maths, notes and general knowledge answers are in run 26's zip and are not split
for (t, a), v in reads.items():
    if t in A.ELEVEN and t != "IFE" and "30_" not in a.replace("R30_", ""): B[t][a] = s({x["id"]: int(A.is_bare(x["text"])) for x in v})
S30 = J(D30, "summary_x30.json")["share"]["UNITT"]; assert all(abs(S30[a.replace("R30", "W4")] - sum(map(int, v)) / 208) < 1e-3 for a, v in F["UNITT"].items()) and len(F["UNITT"]) == 4
S32 = J(R32, "summary_x32.json")["share"]; bad = 0
for t in F:
    for a, v in F[t].items():
        want = S32.get(t, {}).get(a)
        if want is not None and abs(want - sum(map(int, v)) / len(v)) > 1e-3: bad += 1; print("DIFFERS from the filed share:", t, a, want, sum(map(int, v)) / len(v))
assert not bad
D33 = dict(gc2=G, dose=[dict(d) for d in dose], think2=T, reader=reader, filed=F, bare=B); json.dump(D33, open(os.path.join(HERE, "data33.json"), "w"))
import hashlib; print("data33.json", os.path.getsize(os.path.join(HERE, "data33.json")), {t: sorted(v) for t, v in F.items()}); print([d["q"] for d in G[::37]], T[0]["q"], T[-1]["q"])
