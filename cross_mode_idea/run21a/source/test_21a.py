# test_21a.py — analysis_x21a on made-up run-20b label files with known answers (no model).
#   python test_21a.py <run20b items20b.json with 3 seeds' pools, e.g. test_20b.py's work dir/out/items20b.json> <work dir>
# (a) an audit that behaves as designed (fault facts: thinking right + fast wrong, or thinking unverified; other facts: both
#     right) -> WRITTEN-MODE AUDIT WORKS, routing agrees; (b) coin-flip statuses -> WEAK; (c) one seed -> NOT ASSESSABLE;
# (d) flags do not change when every gold is scrambled (the flaggers never read the answer key);
# (e) pool size leaks nothing: a faulty fact with 60+ items and an other fact with 12 both enter with 12 per seed.
import json, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x21a as AN

ITEMS, W = sys.argv[1], sys.argv[2]
I = json.load(open(ITEMS)); facts = sorted({d["fact"] for P in I["pools"].values() for d in P if d["kind"] == "applied"})
FAULT = facts[:10]; SELF = FAULT[0]                          # 10 made-up fast faults; one self-repair, nine two-step
THINK_ONLY = facts[10]                                       # thinking wrong, fast right
SM = dict(fast_faulty=FAULT, think_only=[THINK_ONLY],
          facts={f: dict(kind="BARE" if f in FAULT[:2] else "MISUSE", route="self-repair" if f == SELF else "two-step",
                         think_faulty=(f in FAULT and f != SELF) or f == THINK_ONLY) for f in facts})
ok_all = True


def build(name, make, seeds=("201", "202", "203"), items=I):
    o = os.path.join(W, name); shutil.rmtree(o, ignore_errors=True); os.makedirs(os.path.join(o, "labels"))
    json.dump(items, open(os.path.join(o, "items20b.json"), "w"))
    json.dump(SM, open(os.path.join(o, "summary.json"), "w"))
    for s in seeds:
        L = {}
        for d in items["pools"][s]:
            L[d["id"]] = make(d, random.Random(d["id"]))
        json.dump(L, open(os.path.join(o, "labels", f"L0_s{s}.json"), "w"))
    return AN.analyse(o, os.path.join(o, "summary.json"))


def good(d, r):
    if d["kind"] != "applied":
        return dict(ok=True, label=1.0, fast_text="The answer is 1.")
    g = d["golds"][0]; wrong = d["targets"][0]["value"]
    if d["fact"] == SELF:                                    # thinking right and checked, fast wrong -> disagree
        return dict(ok=True, label=g, fast_text=f"The answer is {wrong}.")
    if d["fact"] in FAULT or d["fact"] == THINK_ONLY:        # thinking wrong -> checker fails (90%)
        bad = r.random() < 0.9
        return dict(ok=not bad, label=wrong if bad else g, fast_text=f"The answer is {wrong if d['fact'] in FAULT else g}.")
    return dict(ok=r.random() < 0.9, label=g, fast_text=f"The answer is {g}.")


def coin(d, r):
    g = d["golds"][0] if d["kind"] == "applied" else 1.0
    return dict(ok=r.random() < 0.5, label=g, fast_text=f"The answer is {g if r.random() < 0.5 else g * 7}.")


def check(name, cond, info=""):
    global ok_all
    print(("ok  " if cond else "FAIL"), name, info); ok_all &= bool(cond)


A = build("a_good", good)
check("(a) good audit -> WORKS", A["verdict"] == "WRITTEN-MODE AUDIT WORKS", (A["verdict"], A["score"]["W"]["fast"], A["parts"]))
check("(a) routing agrees on every flagged fault", A["routing"] and all(v["agree"] for v in A["routing"].values()), A["routing"])
check("(a) think-only fact is a W false positive vs fast truth, a hit vs any-mode truth",
      THINK_ONLY in A["score"]["W"]["fast"]["flagged"] and A["score"]["W"]["any"]["tp"] == 11, A["score"]["W"]["any"])
check("(e) every fact enters with 12 items per seed", all(A["per_seed"][s][f]["n"] == 12 for s in A["seeds"] for f in facts))
B = build("b_coin", coin)
check("(b) coin flip -> WEAK", B["verdict"] == "WRITTEN-MODE AUDIT WEAK", (B["verdict"], B["score"]["W"]["fast"]))
C = build("c_one_seed", good, seeds=("201",))
check("(c) one seed -> NOT ASSESSABLE", C["verdict"].startswith("NOT ASSESSABLE"), C["verdict"])
I2 = json.loads(json.dumps(I)); rr = random.Random(5)
for P in I2["pools"].values():
    for d in P:
        if d["kind"] == "applied":
            d["golds"] = [rr.uniform(1, 999)]; d["targets"] = [dict(t, value=rr.uniform(1, 999)) for t in d["targets"]]
BYID = {d["id"]: d for P in I["pools"].values() for d in P}
D = build("d_scrambled_gold", lambda d, r: good(BYID[d["id"]], r), items=I2)
check("(d) flags unchanged when golds are scrambled", D["flags"] == A["flags"])
print(AN.report(A).split("\n")[0])
print("TEST21A", "ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
