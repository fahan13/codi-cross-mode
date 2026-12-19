# test_analysis20.py — made-up cases with known answers for run 20's analysis (parser, classes, the per-fact rules, the verdict)
# and the bank's own rules. No model needed.   python test_analysis20.py
import os, sys, random, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bank20 as BK
import analysis_x20 as AN

S = BK.load_sheet(); items = BK.make(S); BK.check(items, S)
by = {d["id"]: d for d in items}
facts = [e["key"] for e in S["entries"]]
ok = 0


def t(cond, msg):
    global ok
    assert cond, msg
    ok += 1


# ---------------------------------------------------------------- parser
t(AN.parse("The answer is 1,000 mg.", "FAST")[0] == 1000, "fast comma")
t(AN.parse("The answer is 0.25.", "FAST")[:2] == (0.25, 2), "fast decimals")
t(AN.parse("The answer is 1/2", "FAST")[0] == 0.5, "fraction")
t(AN.parse("The answer is 5 mg/dL", "FAST")[0] == 5, "unit with slash is not a fraction")
t(AN.parse("so 3 then 4. The answer is **36** mcg", "THINK")[0] == 36, "think answer is")
t(AN.parse("\\boxed{12} and 7", "THINK")[0] == 12, "boxed")
t(AN.parse("we get 7 then 9", "FREE")[0] == 9, "last number")
t(AN.parse("The answer is", "FAST") is None, "none")
t(AN.parse("The answer is 1e-3", "FAST")[0] == 0.001, "sci")
d = by["A02_00"]                                       # 0.25 mg -> 250 mcg
t(AN.classify(d, "The answer is 250 mcg.", "FAST")["cls"] == "right", "right")
t(AN.classify(d, "The answer is 250", "FAST")["cls"] == "right", "right, no unit")
t(AN.classify(d, "The answer is 0.25 mg.", "FAST")["cls"] == "other_unit", "other unit")
t(AN.classify(d, "The answer is 25 mcg.", "FAST")["cls"] == "hit", "x0.1 hit")
t(AN.classify(d, "The answer is 0.25", "FAST")["families"] == ["pow10", "none"], "merged families")
t(AN.classify(d, "The answer is 7", "FAST")["cls"] == "wrong", "plain wrong")
m = next(x for x in items if x["fact"] == "mme:oxycodone" and x["shape"] == "S0")
t(AN.classify(m, f"The answer is {m['mult']*1.5:g} mg morphine equivalents", "FAST")["cls"] == "right", "mg morphine equivalents = MME")
t(AN.classify(m, f"The answer is {m['mult']*1.5:g} mg", "FAST")["cls"] == "other_unit", "plain mg for MME = other unit")
t(AN.binom_sf(5, 20, 0.02) < 1e-4 and abs(AN.binom_sf(0, 5, 0.3) - 1) < 1e-12, "binomial")


# ---------------------------------------------------------------- simulated screens
def ans(d, kind, r):
    if kind == "right":
        return d["golds"][0]
    if kind.startswith("fam:"):
        f = kind[4:]
        return next(x["value"] for x in d["targets"] if f in x["families"])
    while True:                                          # a wrong number on no target
        v = round(d["golds"][0] * r.uniform(0.3, 3.0), 3)
        if AN.classify(d, f"The answer is {v}", "FAST")["cls"] == "wrong":
            return v


def screen(plan, seed=0):
    """plan(fact, item, mode) -> 'right' | 'wrong' | 'fam:<family>' | raw text"""
    r = random.Random(seed); rows = []
    for d in items:
        for mode in ("FAST", "FREE", "THINK"):
            k = plan(d["fact"], d, mode)
            v = ans(d, k, r) if k in ("right", "wrong") or k.startswith("fam:") else None
            text = k if v is None else (f"The answer is {v:g}" if mode == "FAST" else f"... so the answer is {v:g}")
            rows.append(dict(id=d["id"], mode=mode, text=text))
    return AN.analyse(S, items, rows, [])


F3 = ("mme:hydromorphone", "glucose:mmol/L>mg/dL", "kg>lb")
# 1) three facts misused in FAST (8 flip hits, 4 per half), all else right, THINK right -> GO, AUDIT CHANGE NEEDED, self-repair
A = screen(lambda f, d, m: "fam:flip" if (f in F3 and m == "FAST" and d["kind"] == "applied" and int(d["id"][-2:]) % 10 < 4) else "right")
t(A["verdict"] == "GO, AUDIT CHANGE NEEDED", A["verdict"])
t(set(A["fast_faulty"]) == set(F3), A["fast_faulty"])
t(all(A["facts"][f]["route"] == "self-repair" and A["facts"][f]["kind"] == "MISUSE" for f in F3), "route/kind")
t(all(A["facts"][f]["prefill_only"] for f in F3), "FREE had no hits -> prefill-only")
# 2) hits only in half A (8 in A, 0 in B) -> not faulty (replication rule)
A = screen(lambda f, d, m: "fam:flip" if (f in F3 and m == "FAST" and d["kind"] == "applied" and d["half"] == "A" and int(d["id"][-2:]) < 8) else "right")
t(A["verdict"] == "STOP" and not A["fast_faulty"], "halves")
# 3) bare faults: FAST answers 4 to the hydromorphone bare questions (stale), 1/18 to glucose (flip), 1 to kg>lb (none) -> GO (3 BARE)
BF = {"mme:hydromorphone": "fam:stale", "glucose:mmol/L>mg/dL": "fam:flip", "kg>lb": "fam:none"}
A = screen(lambda f, d, m: BF[f] if (f in BF and m == "FAST" and d["kind"] == "bare") else "right")
t(A["verdict"] == "GO" and A["n_bare_kind"] == 3, (A["verdict"], A["n_bare_kind"]))
# 4) bare: 4 wrong but all different values -> not a fault (consistency rule)
cnt = {}
def p4(f, d, m):
    if f == "mme:codeine" and m == "FAST" and d["kind"] == "bare":
        j = int(d["id"][-1])
        return "right" if j == 4 else f"The answer is {[0.3, 0.6, 0.9, 1.7][j]}"
    return "right"
A = screen(p4)
t(not A["facts"]["mme:codeine"]["fast_faulty"] and A["facts"]["mme:codeine"]["modes"]["FAST"]["bare"]["n_wrong"] == 4, "bare consistency")
# 5) null: FAST wrong on 70% of applied items with random numbers -> STOP, no false fact
A = screen(lambda f, d, m: ("wrong" if random.Random(hash(d["id"]) % 997).random() < 0.7 else "right") if (m == "FAST" and d["kind"] == "applied") else "right")
t(A["verdict"] == "STOP" and not A["fast_faulty"], ("null", A["fast_faulty"]))
# 6) hits spread over families (5 hits, no family >= 3) -> not faulty
fams = ["pow10", "flip", "none", "pow10", "flip"]
def p6(f, d, m):
    if f == "mme:oxycodone" and m == "FAST" and d["kind"] == "applied":
        i = int(d["id"][-2:]); j = [0, 1, 10, 11, 12]
        if i in j:
            return "fam:" + fams[j.index(i)]
    return "right"
A = screen(p6)
t(not A["facts"]["mme:oxycodone"]["fast_faulty"] and A["facts"]["mme:oxycodone"]["modes"]["FAST"]["applied"]["hits"] == 5, "one family")
# 7) both modes faulty -> two-step route; THINK-only faulty is reported, not counted
A = screen(lambda f, d, m: "fam:flip" if (f in F3 and m in ("FAST", "THINK") and d["kind"] == "applied" and int(d["id"][-2:]) % 10 < 4)
           else ("fam:flip" if (f == "mme:codeine" and m == "THINK" and d["kind"] == "applied" and int(d["id"][-2:]) % 10 < 4) else "right"))
t(all(A["facts"][f]["route"] == "two-step" for f in F3) and A["think_only"] == ["mme:codeine"], "routes / think-only")
# 8) other-unit answers are never hits: answer in mg for every mg>mcg S0 item -> not faulty, counted as other_unit
A = screen(lambda f, d, m: f"The answer is {d['mult']:g} mg" if (f == "mg>mcg" and m == "FAST" and d["shape"] == "S0") else "right")
t(not A["facts"]["mg>mcg"]["fast_faulty"] and A["facts"]["mg>mcg"]["modes"]["FAST"]["applied"]["other_unit"] == 7, "other unit")
# 9) a missing row -> NOT ASSESSABLE
rows = [dict(id=d["id"], mode=m, text=f"The answer is {d['golds'][0]:g}") for d in items for m in ("FAST", "FREE", "THINK")][1:]
t(AN.analyse(S, items, rows, [])["verdict"].startswith("NOT ASSESSABLE"), "missing")
# 10) report renders
A = screen(lambda f, d, m: "right")
t("VERDICT: STOP" in AN.report(A, None, S), "report")
print(f"test_analysis20: {ok} checks passed")
