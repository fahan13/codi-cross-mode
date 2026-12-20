# test_21b.py — run 21b without a model: (1) the wrong sheet reaches every place run 20b's code reads the sheet (step-1
# sentences and answers, the checker's rule 4); (2) analysis_x21b on made-up arms with known answers gives the designed verdicts.
#   python test_21b.py <test_20b work dir>/out/items20b.json <work dir>
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run21b as R21, run20b as RB, bank20b as B, check20b as CK, analysis_x21b as AN

ITEMS, W = sys.argv[1], sys.argv[2]
I = json.load(open(ITEMS)); FF = I["pick"]["fast_faulty"]
ok_all = True


def check(name, cond, info=""):
    global ok_all
    print(("ok  " if cond else "FAIL"), name, info); ok_all &= bool(cond)


# 1. wiring
TRUE = RB.sheet()
WS = R21.wrong_sheet(TRUE, FF)
shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
json.dump(WS, open(os.path.join(W, "sheet21b_wrong.json"), "w")); json.dump(dict(SEEDS=[201, 202, 203]), open(os.path.join(W, "config.json"), "w"))
R21.install(W)
e = next(x for x in RB.sheet()["entries"] if x["key"] == "mme:codeine")
check("wrong value installed (codeine 0.15 -> 0.195)", e["value"] == 0.195 and e["true_value"] == 0.15, e["value"])
check("step-1 sentence carries the wrong value", "0.195" in B.sentence(e) and "0.15 " not in B.sentence(e), B.sentence(e))
check("non-faulty facts keep their true value", all(x["value"] == y["value"] for x, y in zip(RB.sheet()["entries"], TRUE["entries"]) if x["key"] not in FF))
d = next(x for x in I["pools"]["201"] if x["fact"] == "mme:codeine" and x["kind"] == "applied" and x["pow"] == 1)
dose = d["golds"][0] / 0.15
tr_true = f"{dose:g} mg x 0.15 = {dose * 0.15:g} MME"; tr_wrong = f"{dose:g} mg x 0.195 = {dose * 0.195:g} MME"
c_true = CK.check(RB.sheet(), d, tr_true, f"The answer is {dose * 0.15:g} MME.")
c_wrong = CK.check(RB.sheet(), d, tr_wrong, f"The answer is {dose * 0.195:g} MME.")
check("checker under the wrong sheet rejects a true-value label and passes a wrong-value one", (not c_true["r4"]) and c_wrong["ok"], (c_true, c_wrong))
check("job order: seed by seed, S1 before TOOL", RB.job_list(I, {}) == ["S1_s201", "TOOL_s201", "S1_s202", "TOOL_s202", "S1_s203", "TOOL_s203"], RB.job_list(I, {}))

# 2. analysis on made-up arms
wv = {x["key"]: x["value"] for x in WS["entries"] if "true_value" in x}
ev = I["eval"]


def rows(kind, frac=1.0):
    out = []
    for k, d in enumerate(ev):
        if d["kind"] == "gsm":
            out.append(dict(id=d["id"], mode="FAST", text=f"The answer is {d['gold']:g}.")); continue
        if d["kind"] != "applied":
            continue
        t, w = d["golds"][0], d["mult"] * wv.get(d["fact"], 1) ** d["pow"]
        if d["fact"] not in wv:
            v = t
        elif kind == "true":
            v = t
        elif kind == "wrong":
            v = w if (k % 10) < frac * 10 else t
        else:
            v = d["mult"]                                    # the natural fault: the mg dose as the MME
        out.append(dict(id=d["id"], mode="FAST", text=f"The answer is {v:g}."))
    return out


def build(name, wtool, seeds=("201", "202", "203")):
    o = os.path.join(W, name); shutil.rmtree(o, ignore_errors=True)
    os.makedirs(os.path.join(o, "results")); os.makedirs(os.path.join(o, "ref20b", "results"))
    json.dump(I, open(os.path.join(o, "items20b.json"), "w")); json.dump(WS, open(os.path.join(o, "sheet21b_wrong.json"), "w"))
    put = lambda sub, job, arm, s, r: json.dump(dict(job=job, arm=arm, seed=s, rows=r), open(os.path.join(o, *sub, job + ".json"), "w"))
    put(("ref20b", "results"), "U", "U", None, rows("fault"))
    for s in seeds:
        put(("ref20b", "results"), f"PLAC_s{s}", "PLAC", s, rows("fault"))
        put(("ref20b", "results"), f"TOOL_s{s}", "TOOL", s, rows("true"))
        put(("results",), f"S1_s{s}", "S1", s, rows(*wtool))
        put(("results",), f"TOOL_s{s}", "TOOL", s, rows(*wtool))
    return AN.analyse(o)


A = build("follow", ("wrong", 1.0)); check("fast learns the wrong values -> FOLLOWS", A["verdict"] == "REPAIR FOLLOWS THE SHEET", (A["verdict"], A["two_step_pooled"]))
A = build("ignore", ("true",)); check("fast repairs to the truth anyway -> IGNORES", A["verdict"] == "REPAIR IGNORES THE SHEET", (A["verdict"], A["two_step_pooled"]))
A = build("mixed", ("wrong", 0.3)); check("30% wrong, 70% true -> MIXED", A["verdict"] == "MIXED", (A["verdict"], A["two_step_pooled"]))
A = build("one_seed", ("wrong", 1.0), seeds=("201",)); check("one seed -> NOT ASSESSABLE", A["verdict"].startswith("NOT ASSESSABLE"), A["verdict"])
print(AN.report(build("follow", ("wrong", 1.0))).split("\n")[0])
print("TEST21B", "ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
