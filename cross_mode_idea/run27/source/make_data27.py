# make_data27.py — pack what run 27 reuses from FILED results into data27.b64 (xz + base85), so the notebook needs no input attached: the cleaner dose labels and
# run 22's dose pool (run 25's data), the untouched model's own thinking traces (GSM8K from run 25, notes + sheet from run 23), the eval questions, and the filed
# answers of the untouched model and the earlier repairs as right / wrong, scored by run 26's frozen scorer.
#   python make_data27.py <unpacked run23v2_results> <unpacked run25_results> <unpacked run26_results> <run27/source>
import base64, json, lzma, os, random, sys
R23, R25, R26, code = sys.argv[1:5]; sys.path.insert(0, code)
import analysis_x20 as AX
import analysis_x26 as A26
import run20b as RB
J = lambda *p: json.load(open(os.path.join(*p)))
D = json.loads(lzma.decompress(base64.b85decode(open(os.path.join(code, "..", "..", "run25", "source", "data25.b64")).read().replace("\n", ""))))
rng = random.Random(2027); N_GSM, N_NOTES, MAX_CHARS = 400, 350, 3300
clean = {i for i, _ in D["clean"]}; train = [d for d in D["train"] if d["id"] in clean]
pools = {s: [x for x in P if x[0]["kind"] != "gsm"] for s, P in D["pools"].items()}              # run 22's pool also held 58-60 GSM8K questions with bare-number answers: left out
q25 = {d["id"]: d for d in J(R25, "replay_q.json")}
tg = [x for k in "ab" for x in J(R25, "replay", f"REP{k}.json") if x["keep"]]
tg = [dict(q=q25[x["id"]]["q"], a=q25[x["id"]]["gold"], trace=x["trace"].strip()) for x in rng.sample(tg, N_GSM)]
L = {**J(R23, "labels", "L23_a.json"), **J(R23, "labels", "L23_b.json")}
tn = [dict(id=i, a=v, trace=L[i]["trace"].strip()) for i, v in D["clean"] if len(L[i]["trace"]) <= MAX_CHARS]; n_fit = len(tn); tn = rng.sample(tn, N_NOTES)
_, I, R, bad = A26.load(R26); assert not bad
C, note = A26.score(R26, R, I); print("ifeval note", note)
bits = lambda c: "".join(str(int(c[i])) for i in sorted(c))
filed = {r: {a: bits(C[r][a]) for a in ("U", "NTOOL_s201", "NTOOL_s202", "NTOOL_s203", "NPLAC_s201")} for r in ("GSMT", "GSMW", "GSMP", "IFE", "MMLUT", "MMLUC", "NOTET", "FACTS")}
done = {r: {a: bits({x["id"]: x["closed"] for x in R[f"{r}__{a}"]["rows"]}) for a in filed[r]} for r in ("GSMT", "MMLUT", "NOTET")}                      # which thinkings were finished
fin = {r: {a: round(sum(x["closed"] for x in R[f"{r}__{a}"]["rows"]) / len(R[f"{r}__{a}"]["rows"]), 4) for a in filed[r]} for r in ("GSMT", "MMLUT", "NOTET")}
ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"]}; new = {d["id"] for d in D["eval22"] if d["kind"] != "gsm" and d["fmt"] != "A"}; dev = {d["id"] for d in D["dev"]}
sets = lambda i: "confirm" if i.startswith("C23") else "dev" if i in dev else "new" if i in new else None
def fast(rows):
    o = {}
    for i, t in rows:
        if i in ev and sets(i):
            o.setdefault(sets(i), {})[i] = AX.classify(ev[i], t, "FAST")["cls"] == "right"
    return {k: bits(v) for k, v in o.items()}
ref = {("U" if j == "U" else j): fast(r.items()) for j, r in D["ref"].items()}
ref.update({f"{a}_s{s}": fast((x["id"], x["text"]) for x in J(R23, "results", f"{a}_s{s}.json")["rows"]) for a in ("NPLAC", "NORACLE") for s in ("201", "202", "203")})
ref.update({f"NCLEAN_s{s}": fast((x["id"], x["text"]) for x in J(R25, "results", f"NCLEAN_s{s}.json")["rows"]) for s in ("201", "202", "203")})
same = dict(confirm={i: t for i, t in D["ref"]["U"].items() if i.startswith("C23")}, gsmw={x["id"]: x["text"] for x in R["GSMW__U"]["rows"] if x["tokens"] <= 250})
same["gsmw"] = {i: same["gsmw"][i] for i in sorted(same["gsmw"])[:32]}
hashes = {k: RB.jhash([[d["id"], d["q"]] for d in sorted(I[k], key=lambda d: d["id"])]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts")}
think_ids = RB.jhash(sorted(d["id"] for d in I["mmlu"] if d["think"]))
I23 = J(R23, "items23.json"); T23 = {d["id"]: d for d in I23["train"]}; reg = lambda d: f"{d['fact']}|{d['tuple']}"
regimens = sorted({reg(T23[i]) for i, _ in D["clean"]} | {reg(d) for P in I23["pools"].values() for d in P if d.get("tuple")}); print("confirm regimens trained on", sum(reg(d) in regimens for d in D["confirm"]))
O = dict(source="filed results of runs 23, 25, 26", train=train, clean=D["clean"], pools=pools, trace_gsm=tg, trace_notes=tn, confirm=D["confirm"], dev=D["dev"], eval22=D["eval22"], train_regimens=regimens,
         filed=filed, closed=done, finished=fin, ref=ref, same=same, hashes=hashes, think_ids=think_ids)
b = base64.b85encode(lzma.compress(json.dumps(O, separators=(",", ":"), ensure_ascii=False).encode(), preset=9)).decode()
open(os.path.join(code, "data27.b64"), "w").write("\n".join(b[i:i + 4000] for i in range(0, len(b), 4000)) + "\n")
m = lambda s: round(100 * s.count("1") / len(s), 1)
print("data27.b64", len(b), "| dose examples", {s: len(D["clean"]) + len(p) for s, p in pools.items()}, "| traces", len(tg), len(tn), f"(of {n_fit} short enough)")
print({r: {a: m(s) for a, s in v.items()} for r, v in filed.items()}); print({a: {k: m(s) for k, s in v.items()} for a, v in ref.items()}); print(fin)
