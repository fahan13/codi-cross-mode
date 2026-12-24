# make_filed30.py — the filed answers of run 28's repair, at full strength (NNEAR_s*, run 28) and cut to 4 directions (NK4_s*, run 29), as right / wrong per question (filed30.json), scored by the
# frozen scorers, so that run 30 can be compared with them question by question. IFEval is left out: its checker needs a download that this container does not allow.
#   python make_filed30.py <unpacked run28_results> <unpacked run29_results>
import json, os, sys
R28D, R29D = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import near28 as N
import run28 as R
J = lambda *p: json.load(open(os.path.join(*p))); I = dict(J(R28D, "items27.json"), **J(R28D, "items28.json")); O = {}; bits = lambda c: "".join(str(int(c[i])) for i in sorted(c))
dose, near = {d["id"]: d for d in I["confirm"] + I["dev"] + I["facts"] + I["new"]}, {d["id"]: d for d in I["near"] + I["drug"]}
own = lambda x: N.right(near[x["id"]], x["text"]) if x["id"] in near else AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right"
for s in ("201", "202", "203"):
    for name, f, fast in ((f"NNEAR_s{s}", lambda r: J(R28D, "results", f"{r}__NNEAR_s{s}.json"), J(R28D, "results", f"NNEAR_s{s}.json")), (f"NK4_s{s}", lambda r: J(R29D, "results", f"{r}__PICK__NNEAR_s{s}.json"), J(R29D, "results", f"SW__K4__NNEAR_s{s}.json"))):
        for r in R.OWN_WORDS:
            x = f(r); assert name.startswith("NNEAR") or x["setting"] == "K4"; O.setdefault(r, {})[name] = bits({y["id"]: own(y) for y in x["rows"]})
        C, _ = A26.score("", {r: dict(f(r), read=r, arm=name) for r in ("GSMW", "GSMT", "MMLUT", "NOTET")}, I)
        for r in ("GSMW", "GSMT", "MMLUT", "NOTET"):
            O.setdefault(r, {})[name] = bits(C[r][name])
        for n in ("confirm", "dev"):
            O.setdefault(n, {})[name] = bits({y["id"]: AX.classify(dose[y["id"]], y["text"], "FAST")["cls"] == "right" for y in fast["rows"] if y["set"] == n})
json.dump(O, open(os.path.join(HERE, "filed30.json"), "w"), indent=0); print({r: {a: round(100 * b.count("1") / len(b), 1) for a, b in v.items()} for r, v in O.items()})
