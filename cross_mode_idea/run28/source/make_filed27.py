# make_filed27.py — run 27's filed answers as right / wrong per question (filed27.json), scored by run 27's own frozen analysis code, so that run 28 can be compared with it question by question.
# IFEval is left out: its checker needs a download that this container does not allow; the report quotes the filed share instead.
#   python make_filed27.py <unpacked run27_results>
import json, os, sys
R27 = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import run27 as R
J = lambda *p: json.load(open(os.path.join(*p))); I = J(R27, "items27.json"); D = R.load_data(); S = [s for s in ("201", "202") if not J(R27, "results", f"NALL_s{s}.json").get("skipped")]
reads = {f"{r}__NALL_s{s}": J(R27, "results", f"{r}__NALL_s{s}.json") for s in S for r in R.TESTS + R.EXTRA}; reads = {j: r for j, r in reads.items() if not j.startswith("IFE")}; C, _ = A26.score(R27, reads, I)
dose = {d["id"]: d for d in I["confirm"] + I["facts"]}; bits = lambda c: "".join(str(int(c[i])) for i in sorted(c)); O = {r: {a: bits(c) for a, c in C[r].items()} for r in ("GSMT", "GSMW", "MMLUT", "NOTET", "FACTS", "GSMP", "MMLUC")}
for r in ("NOTEF", "FACTF"):
    O[r] = {f"NALL_s{s}": bits({x["id"]: AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right" for x in reads[f"{r}__NALL_s{s}"]["rows"]}) for s in S}
O["U"] = {r: bits({x["id"]: AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right" for x in J(R27, "results", "UFREE.json")["rows"] if x["set"] == r}) for r in ("NOTEF", "FACTF")}
ev = {d["id"]: d for d in D["confirm"] + D["dev"]}
for n in ("confirm", "dev"):
    O[n] = {f"NALL_s{s}": bits({x["id"]: AX.classify(ev[x["id"]], x["text"], "FAST")["cls"] == "right" for x in J(R27, "results", f"NALL_s{s}.json")["rows"] if x["set"] == n}) for s in S}
json.dump(O, open(os.path.join(HERE, "filed27.json"), "w"), indent=0); print({r: {a: round(100 * b.count("1") / len(b), 1) for a, b in v.items()} for r, v in O.items()})
