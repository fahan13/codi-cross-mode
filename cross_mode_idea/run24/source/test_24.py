# test_24.py — run 24 without a model: (1) the four verdicts of DESIGN24 come out on made-up answers built to hit them; (2) prompts:
# the right sheet per set, the one line holds the needed value and nothing else, the notes' sheet text is the one run 22b used;
# (3) the filed shares in items24.json equal the filed reports' numbers; (4) SHOW / prefix strings equal run 23 v2's.
#   python test_24.py
import json, os, re, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run24 as R
import analysis_x24 as A
D = json.load(open(os.path.join(HERE, "items24.json"))); F = D["filed"]; ok = {}


def out(texts):
    """texts: job -> f(item, j) -> (text, cut)"""
    o = tempfile.mkdtemp(); os.makedirs(f"{o}/results")
    for job, f in texts.items():
        a, w = job.split("_"); its = [d for d in D["items"] if d["set"] == w]
        mode = "THINK" if a == "UTSL" else R.settings(a, R.CFG)[2]
        json.dump(dict(job=job, arm=a, set=w, rows=[dict(id=d["id"], mode=mode, text=f(d, j), cut=False, tokens=9) for j, d in enumerate(its)],
                       seconds=3.0 * len(its), n=len(its), batch=16, tokens_mean=9.0), open(f"{o}/results/{job}.json", "w"))
    S = A.analyse(o); A.report(S); A.chart(S, f"{o}/c.png"); ok["chart"] = os.path.getsize(f"{o}/c.png") > 1000; shutil.copy(f"{o}/c.png", "/tmp/chart24_madeup.png"); shutil.rmtree(o)
    return S


right = lambda d, j: f"The answer is {d['golds'][0]}"; wrong = lambda d, j: "The answer is 987654"
rv = F["fresh"]["REVERT"]
S = out({"U_fresh": wrong, "U_notes": wrong, "UFSW_fresh": right, "UFSW_notes": wrong, "UFSR_fresh": lambda d, j: right(d, j) if rv[d["id"]] >= 0.5 else wrong(d, j),
         "UFSR_notes": lambda d, j: f"**{d['golds'][0]}** (limit 987654)", "UFSL_notes": lambda d, j: right(d, j) if j % 5 == 0 else wrong(d, j), "UTSL_notes": right})
V = {k: v["verdict"] for k, v in S["verdicts"].items() if k != "notes: REVERT vs UFSL"}; print(V)
ok["verdicts"] = V == {"fresh: REVERT vs UFSW": "PASTING THE SHEET MORE ACCURATE", "notes: REVERT vs UFSW": "REVERT MORE ACCURATE", "fresh: REVERT vs UFSR": "SIMILAR",
                       "notes: REVERT vs UFSR": "UNCLEAR", "notes: REVERT vs UTSL": "PASTING THE SHEET MORE ACCURATE"}
ok["reader misses, bound finds"] = S["table"]["notes"]["UFSR"]["right"] == 0 and S["table"]["notes"]["UFSR"]["anywhere"] == 1
sv = {e["key"]: e["value"] for w in ("fresh", "notes") for e in R.sheet_of(w)["entries"]}; n = 0
for d in D["items"]:
    t, full = R.prefix("UFSR", d["set"])(d), R.prefix("UFSW", d["set"])(d)
    line = t.replace("Reference sheet (official values): ", "").replace("\n\nQuestion: ", "")
    n += R.X.show(sv[d["fact"]]) in line.replace(",", "") and line in full and len(full) > 5 * len(t)
ok["one line, from the sheet"] = n == len(D["items"])
ok["sheet sizes"] = (len(R.sheet_of("fresh")["entries"]), len(R.sheet_of("notes")["entries"])) == (29, 18)
m = lambda w, a: round(100 * sum(F[w][a].values()) / len(F[w][a]), 1)
root = os.path.join(HERE, "..", ".."); r20 = open(os.path.join(root, "run20d", "report_x20d.txt")).read(); r22 = json.load(open(os.path.join(root, "run22b", "summary_x22b.json")))["table"]
print("filed fresh", m("fresh", "REVERT"), m("fresh", "SP16"), "notes", m("notes", "REVERT"), {a: r22[a]["notes"] for a in ("TOOL", "UFS", "UTS")})
ok["filed fresh"] = (m("fresh", "REVERT"), m("fresh", "SCRIPT"), m("fresh", "SP16")) == (65.9, 78.4, 1.9) and "65.9" in r20 and "78.4" in r20
ok["filed notes"] = all(abs(m("notes", a) / 100 - r22[b]["notes"]) < 1e-3 for a, b in (("REVERT", "TOOL"), ("SP16", "UFS"), ("TEACHER", "UTS"), ("SCRIPT", "SCRIPT")))
s23 = open(os.path.join(root, "run23", "source", "run23v2.py")).read()
ok["same strings as run 23 v2"] = repr(R.SHOW)[1:-1] in s23 and f'"{R.NUM_PREFILL}"' in s23
print(ok); print("TEST24", "PASS" if all(ok.values()) else "FAIL")
