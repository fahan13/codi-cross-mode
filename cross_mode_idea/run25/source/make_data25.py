# make_data25.py — pack what run 25 reuses from run 23's FILED results into data25.b64 (xz + base85), so the notebook needs no input attached:
# the training questions with the filed teacher labels (NTOOL's exact examples), the cleaner labels of arm NCLEAN, the eval questions,
# and run 23's filed answers for the paired comparisons.
#   python make_data25.py <unpacked run23v2_results> <run25/source>
import base64, collections, json, lzma, os, sys
R, code = sys.argv[1:3]; sys.path.insert(0, code)
import analysis_x20 as AX
import check20b as CK
import run20b as RB
J = lambda *p: json.load(open(os.path.join(R, *p)))
I = J("items23.json"); S = RB.sheet(); T = {d["id"]: d for d in I["train"]}; SEEDS = ("201", "202", "203")
L = {**J("labels", "L23_a.json"), **J("labels", "L23_b.json")}; L22 = {s: J("labels", f"L22_s{s}.json") for s in SEEDS}
ok = lambda v, d: any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in d["golds"])


def last(t):
    xs = [v for v in (AX._val(m.group(0)) for m in AX.NUM_RE.finditer(t)) if v is not None]
    return xs[-1] if xs else None


filed = [[d["id"], L[d["id"]]["label"]] for d in I["train"] if L[d["id"]]["closed"] and L[d["id"]]["label"] is not None]          # run 23's KEEP rule
clean = []                                                       # finished thinking; label = its last number; run 20b's frozen checker accepts it (no gold used)
for d in I["train"]:
    x = L[d["id"]]; v = last(x["trace"]) if x["closed"] else None
    if v is not None:
        c = CK.check(S, d, x["trace"], f"The answer is {v}.")
        if c["ok"] and c["label"] is not None:
            clean.append([d["id"], c["label"]])
slim = lambda d: {k: d[k] for k in ("id", "q", "kind", "fact")}
used = {i for i, _ in filed} | {i for i, _ in clean}
F = {}
for s in SEEDS:
    r = J("results", f"NTOOL_s{s}.json"); F[f"NTOOL_s{s}"] = {x["id"]: x["text"] for x in r["rows"]}
    pool = [d for d in I["pools"][s] if L22[s][d["id"]]["label"] is not None]
    assert r["n_examples"] == len(filed) + len(pool) and r["steps"] == 5448 and r["train_seed"] == 1000 * int(s) + 31, s
F["U"] = {x["id"]: x["text"] for x in J("results", "U.json")["rows"]}
keep = ("id", "set", "text", "closed", "tokens")
D = dict(source="run 23 v2, frozen files 085adf06", train=[slim(d) for d in I["train"] if d["id"] in used], filed=filed, clean=clean,
         pools={s: [[slim(d), L22[s][d["id"]]["label"]] for d in I["pools"][s] if L22[s][d["id"]]["label"] is not None] for s in SEEDS},
         confirm=I["confirm"], dev=I["dev"], eval22=I["eval"], train_regimens=sorted({f"{d['fact']}|{d['tuple']}" for d in I["train"]}), ref=F,
         after23=[{k: x[k] for k in keep} for x in J("results", "AFTER.json")["rows"]], n_train={s: J("results", f"NTOOL_s{s}.json")["n_examples"] for s in SEEDS},
         label_precision=dict(filed=round(sum(ok(v, T[i]) for i, v in filed) / len(filed), 4), clean=round(sum(ok(v, T[i]) for i, v in clean) / len(clean), 4)))
b = base64.b85encode(lzma.compress(json.dumps(D, separators=(",", ":"), ensure_ascii=False).encode(), preset=9)).decode()
open(os.path.join(code, "data25.b64"), "w").write("\n".join(b[i:i + 4000] for i in range(0, len(b), 4000)) + "\n")
print("data25.b64", len(b), "| filed", len(filed), "| clean", len(clean), "| label precision", D["label_precision"], "| clean per fact", dict(collections.Counter(T[i]["fact"] for i, _ in clean)))
