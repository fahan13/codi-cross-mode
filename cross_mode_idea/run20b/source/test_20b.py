# test_20b.py — local tests of run 20b without a model: (1) a made-up screen (raw rows) -> prepare -> pick and items (held-out,
# fact detection, routes); (2) made-up phase-2 results with known answers -> the analysis gives REPAIR WORKS for a tool that fixes
# the faults, and REPAIR FAILS for the run-19 negative tests (PLAC's rows in place of TOOL's; garbage answers); plus NOT TESTABLE.
#   python test_20b.py WORK_DIR
import os, sys, json, shutil, subprocess, copy, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bank20 as BK, bank20b as B, run20b as RB, analysis_x20b as AN, check20b as CK
import pandas as pd

W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
S = BK.load_sheet(os.path.join(HERE, "sheet20.json")); bank = BK.make(S)
FAULT = {"mme:tramadol": "self", "mme:codeine": "self", "glucose:mmol/L>mg/dL": "self", "mme:methadone": "two"}
fmt = BK.fmt

# ---------------------------------------------------------------- (1) a made-up screen: FAST bare answers on one wrong value
SD = os.path.join(W, "screen20"); os.makedirs(os.path.join(SD, "rows"))
json.dump(dict(FREEZE_EXPECTED=RB.SCREEN_FREEZE, BANK_HASH=RB.SCREEN_BANK), open(os.path.join(SD, "config.json"), "w"))
rows = []
for d in bank:
    g = d["golds"][0]; f = d["fact"]
    wrong = d["targets"][0]["value"]
    for m in ("FAST", "FREE", "THINK"):
        bad = f in FAULT and (m == "FAST" or (m == "THINK" and FAULT[f] == "two")) and d["kind"] == "bare"
        v = wrong if bad else g
        rows.append(dict(id=d["id"], mode=m, text=f"The answer is {fmt(v)}" if m == "FAST" else f"so {fmt(v)}. The answer is {fmt(v)}."))
json.dump(rows, open(os.path.join(SD, "rows", "bank_all.json"), "w"))
G = os.path.join(W, "gsm"); os.makedirs(G)
for sp, n in (("test", 600), ("train", 400)):
    pd.DataFrame(dict(question=[f"Tom has {i} apples and buys {i+3} more. How many apples now? ({sp})" for i in range(n)],
                      answer=[f"{i} + {i+3} = {2*i+3}\n#### {2*i+3:,}" for i in range(n)])).to_parquet(os.path.join(G, f"{sp}.parquet"))
OUT = os.path.join(W, "out"); os.makedirs(OUT)
json.dump(dict(RB.DEFAULT20B), open(os.path.join(OUT, "config.json"), "w"))
r = subprocess.run([sys.executable, os.path.join(HERE, "run20b.py"), "prepare", "--out", OUT, "--screen", SD, "--gsm", G], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-2000:]); assert r.returncode == 0
pick = json.load(open(os.path.join(OUT, "pick.json")))
assert pick["verdict"] == "GO" and sorted(pick["fast_faulty"]) == sorted(FAULT), pick
assert pick["facts"]["mme:methadone"]["route"] == "two-step" and pick["facts"]["mme:tramadol"]["route"] == "self-repair", pick
I = json.load(open(os.path.join(OUT, "items20b.json")))
assert list(I["train_bare"]) == ["mme:methadone"] and I["n_pool_per_fact"] == 162 - 162 + 3 * -(-100 // 3), I["n_pool_per_fact"]
assert sum(d["fact"] == "mme:tramadol" and d["kind"] == "applied" for d in I["eval"]) == 60
assert sum(d["kind"] == "gsm" for d in I["eval"]) == 500 and all(len(p) == 4 * 102 + 14 * 12 + 100 for p in I["pools"].values()), [len(p) for p in I["pools"].values()]
r = subprocess.run([sys.executable, os.path.join(HERE, "run20b.py"), "verify", "--out", OUT], capture_output=True, text=True)
print(r.stdout[-600:], r.stderr[-1500:]); assert r.returncode == 0
# a STOP screen stops prepare with exit code 3
SD2 = os.path.join(W, "screen_stop"); shutil.copytree(SD, SD2)
json.dump([dict(x, text=x["text"].replace("The answer is", "The answer is")) if x["mode"] != "FAST" else
           dict(x, text=f"The answer is {fmt(next(d for d in bank if d['id'] == x['id'])['golds'][0])}") for x in rows],
          open(os.path.join(SD2, "rows", "bank_all.json"), "w"))
O2 = os.path.join(W, "out_stop"); os.makedirs(O2)
r = subprocess.run([sys.executable, os.path.join(HERE, "run20b.py"), "prepare", "--out", O2, "--screen", SD2, "--gsm", G], capture_output=True, text=True)
assert r.returncode == 3 and "STOP" in r.stdout, (r.returncode, r.stdout[-500:])
# a summary that disagrees with the raw rows is a STOP
json.dump(dict(verdict="GO", fast_faulty=["mg>mcg"]), open(os.path.join(SD2, "summary_x20.json"), "w"))
r = subprocess.run([sys.executable, os.path.join(HERE, "run20b.py"), "prepare", "--out", O2, "--screen", SD2, "--gsm", G], capture_output=True, text=True)
assert r.returncode != 0 and "differs from the re-run analysis" in r.stderr, r.stderr[-500:]
print("TEST prepare ok")

# ---------------------------------------------------------------- (2) made-up phase-2 results
ev = I["eval"]; seeds = [str(s) for s in RB.DEFAULT20B["SEEDS"]]


def answer(d, kind, rng):
    """FAST text: 'right', 'hit' (first target), or 'garbage'"""
    if d["kind"] == "gsm":
        return f"The answer is {fmt(d['gold'])}" if kind != "garbage" else "The answer is 99999"
    v = {"right": d["golds"][0], "hit": d["targets"][0]["value"], "garbage": 123456.7}[kind]
    return f"The answer is {fmt(v)}"


def rows_for(p_hit, p_right_else, seed, garbage=False):
    rng = random.Random(seed); R = []
    for d in ev:
        if garbage:
            k = "garbage"
        elif d["kind"] == "applied" and d["fact"] in FAULT:
            k = "hit" if rng.random() < p_hit else ("right" if rng.random() < p_right_else else "garbage")
        else:
            k = "right"
        R.append(dict(id=d["id"], mode="FAST", text=answer(d, k, rng)))
    return R


def write_results(O, tool=0.05, plac=0.5, unf=0.3, s1=0.2, sp=0.45, tool_rows=None, garbage=False):
    shutil.rmtree(os.path.join(O, "results"), ignore_errors=True); os.makedirs(os.path.join(O, "results"))
    w = lambda job, arm, seed, rr: json.dump(dict(job=job, arm=arm, seed=seed, rows=rr), open(os.path.join(O, "results", job + ".json"), "w"))
    w("U", "U", None, rows_for(0.5, 0.9, 1) + [dict(x, mode="SP") for x in rows_for(sp, 0.9, 2)])
    for s in seeds:
        w(f"LAB_s{s}", "LAB", s, [])
        P = rows_for(plac, 0.9, 10 + int(s)); w(f"PLAC_s{s}", "PLAC", s, P)
        w(f"TOOL_s{s}", "TOOL", s, tool_rows(s, P) if tool_rows else rows_for(tool, 0.9, 20 + int(s), garbage))
        w(f"UNF_s{s}", "UNF", s, rows_for(unf, 0.9, 30 + int(s)))
        w(f"S1_s{s}", "S1", s, rows_for(s1, 0.9, 40 + int(s)))


write_results(OUT)
A = AN.analyse(OUT); print(AN.report(A)[:1500])
assert A["verdict"] == "REPAIR WORKS", A["verdict"]
assert A["readings"]["checker"] == "the checker adds value" and "beats" in A["readings"]["sheet_in_prompt"], A["readings"]
write_results(OUT, tool_rows=lambda s, P: P)                      # negative test 1: PLAC's rows in place of TOOL's
A = AN.analyse(OUT); assert A["verdict"].startswith("REPAIR FAILS"), A["verdict"]; print("neg 1:", A["verdict"])
write_results(OUT, garbage=True)                                   # negative test 2: garbage answers
A = AN.analyse(OUT); assert A["verdict"].startswith("REPAIR FAILS"), A["verdict"]; print("neg 2:", A["verdict"])
write_results(OUT, tool=0.0, unf=0.0, sp=0.0, plac=0.5)            # a tool that only moves answers off the target (no recovery)
write_results(OUT, tool_rows=lambda s, P: [dict(x, text="The answer is 777") if any(x["id"] == d["id"] and d["kind"] == "applied" and d["fact"] in FAULT for d in [byid[x["id"]]]) else x for x in P]) if (byid := {d["id"]: d for d in ev}) else None
A = AN.analyse(OUT); assert A["verdict"].startswith("REPAIR FAILS") and not A["parts"]["4 recovery >= needed, 2.5% > 0"], A["verdict"]; print("neg 3:", A["verdict"])
write_results(OUT, plac=0.02)                                     # the placebo shows almost no fault -> not testable
A = AN.analyse(OUT); assert A["verdict"] == "NOT TESTABLE", A["verdict"]; print("not testable:", A["not_testable"])
write_results(OUT, unf=0.05, sp=0.05)                              # readings flip
A = AN.analyse(OUT); assert A["verdict"] == "REPAIR WORKS" and A["readings"]["checker"] == "the checker adds nothing here" and A["readings"]["sheet_in_prompt"].startswith("pasting"), A["readings"]
print("TEST analysis ok")
CK.unit()
print("TEST20B ALL OK")
