# make_data34.py — builds data34.json: 320 glucose and calcium questions and 192 tablet questions written by another contributor (their data33.json), and their answers as right/wrong, question by question:
# U = untouched, C4 = run 32's combined version at run 30's cut, CF = the same without the cut. Their files are not in this repo (sha256 of the results zip: DESIGN34.md).
#   python make_data34.py <unpacked results folder>
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "run33", "source")); D = sys.argv[1]; J = lambda *p: json.load(open(os.path.join(D, *p)))
import near28 as N
X = J("data33.json"); Q = dict(GC2=[{k: d[k] for k in ("id", "fact", "up", "q", "golds")} for d in X["gc2"]], TAB=[{k: d[k] for k in ("id", "fact", "kind", "drug", "q", "golds")} for d in X["tab"]]); by = {d["id"]: d for v in Q.values() for d in v}
S = lambda rows: "".join(str(int(N.right(by[x["id"]], x["text"]))) for x in sorted(rows, key=lambda x: x["id"])); F = {t: dict(U=S([x for x in J("results", "UNEW.json")["rows"] if x["set"] == t])) for t in Q}
for t in Q:
    for a, v in (("C4", "full-K4"), ("CF", "full-FULL")):
        F[t].update({f"{a}_s{s}": S(J("results", f"{t}__{v}__C_s{s}.json")["rows"]) for s in (201, 202, 203)})
json.dump(dict(questions=Q, filed=F), open(os.path.join(HERE, "data34.json"), "w")); print({t: {a: round(100 * s.count("1") / len(s), 1) for a, s in v.items()} for t, v in F.items()})
