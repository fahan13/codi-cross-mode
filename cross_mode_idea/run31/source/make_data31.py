# make_data31.py — what run 31 needs from the FILED results of runs 23 and 28, packed into data31.b64 (xz + base85), so that the notebook needs nothing attached:
#   notes    the 862 of run 23's 1,600 training notes that gave run 28 no label: question, asked unit; for the 735 whose thinking was not finished also the first 5/6 of that thinking
#   score    right answers and dose pattern of all 1,600 training notes and of the confirm and dev notes. ONLY analysis_x31.py opens this part; the labels are picked without it
#   filed    run 28's repair and the untouched model as read in run 28, right / wrong per question, scored by the frozen scorers (IFEval: the filed share only)
#   own28    two hex digits of the hash of each of run 28's own practice answers, in file order ("--" = not kept): does this machine give the same ones?
#   python make_data31.py <unpacked run23v2_results> <unpacked run28_results>
import base64, bz2, hashlib, json, lzma, os, sys
R23D, R28D = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import near28 as N
import run28 as R
J = lambda *p: json.load(open(os.path.join(*p))); bits = lambda c: "".join(str(int(c[i])) for i in sorted(c)); D = R.R27.load_data()
I23 = J(R23D, "items23.json"); L = {**J(R23D, "labels", "L23_a.json"), **J(R23D, "labels", "L23_b.json")}; have = {i for i, _ in D["clean"]}; todo = [d for d in I23["train"] if d["id"] not in have]
assert (len(I23["train"]), len(have), len(todo), sum(not L[d["id"]]["closed"] for d in todo)) == (1600, 738, 862, 735)
notes = [dict(id=d["id"], q=d["q"], fact=d["fact"], kind=d["kind"], unit=d["unit"], dim=d["dim"], open=not L[d["id"]]["closed"]) for d in sorted(todo, key=lambda d: (d["fact"], d["id"]))]
traces = [(lambda t: t[:t.rindex(" ", 0, len(t) * 5 // 6)])(L[d["id"]]["trace"]) for d in notes if d["open"]]      # in the order of the open notes; the first 5/6 of each, up to a space (the page must stay under 1 MB): about 890 of 1,072 tokens
score = {k: {d["id"]: dict(golds=d["golds"], reg=f"{d['fact']}|{d['tuple']}") for d in v} for k, v in (("train", I23["train"]), ("confirm", D["confirm"]), ("dev", D["dev"]))}
# ---- run 28's answers and the untouched model's
I = dict(J(R28D, "items27.json"), **J(R28D, "items28.json")); dose, near = {d["id"]: d for d in I["confirm"] + I["dev"] + I["facts"] + I["new"]}, {d["id"]: d for d in I["near"] + I["drug"]}; F = {}
own = lambda x: N.right(near[x["id"]], x["text"]) if x["id"] in near else AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right"
for r in R.OWN_WORDS:
    F[r] = {"U": bits({x["id"]: own(x) for x in J(R28D, "results", "UFREE.json")["rows"] if x["set"] == r}), **{f"NNEAR_s{s}": bits({x["id"]: own(x) for x in J(R28D, "results", f"{r}__NNEAR_s{s}.json")["rows"]}) for s in R.CFG["SEEDS"]}}
for s in R.CFG["SEEDS"]:
    a = f"NNEAR_s{s}"; C, _ = A26.score("", {r: J(R28D, "results", f"{r}__{a}.json") for r in ("GSMW", "GSMT", "MMLUT", "NOTET")}, I)
    for r in ("GSMW", "GSMT", "MMLUT", "NOTET"):
        F.setdefault(r, {})[a] = bits(C[r][a])
    for n in ("confirm", "dev", "new"):
        F.setdefault("fast_" + n, {})[a] = bits({x["id"]: AX.classify(dose[x["id"]], x["text"], "FAST")["cls"] == "right" for x in J(R28D, "results", a + ".json")["rows"] if x["set"] == n})
S28 = J(R28D, "summary_x28.json"); ife = {a: S28["share"]["IFE"][a] for a in S28["share"]["IFE"] if a.startswith("NNEAR") or a == "U"}
h2 = lambda t: hashlib.sha256(t.encode()).hexdigest()[:2]; own28 = {j: "".join(h2(x["target"]) if x["keep"] else "--" for x in J(R28D, "own", j + ".json")) for j in ("GENT", "GENOa", "GENOb", "GENF", "GENN")}
X = dict(source="run 23 v2 (frozen files 085adf06) and run 28 (08906998)", notes=notes, score=score, filed=F, ife28=ife, own28=own28)
js = lambda x: json.dumps(x, separators=(",", ":"), ensure_ascii=False).encode()
z = lzma.compress(js(X), preset=9 | lzma.PRESET_EXTREME); z = len(z).to_bytes(4, "big") + z + bz2.compress(js(traces), 9); b = base64.b85encode(z).decode()      # bz2 packs the thinking tighter
open(os.path.join(HERE, "data31.b64"), "w").write("\n".join(b[i:i + 4000] for i in range(0, len(b), 4000)) + "\n")
print("data31.b64", len(b), "| notes", len(notes), "with thinking", len(traces), "| own answers", {j: len(v) // 2 - v.count("--") for j, v in own28.items()}, "| IFEval", ife)
print({r: {a: round(100 * v.count("1") / len(v), 1) for a, v in t.items()} for r, t in F.items()})
