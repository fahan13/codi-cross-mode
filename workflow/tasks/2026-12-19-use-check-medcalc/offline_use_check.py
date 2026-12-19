# offline_use_check.py -- POST HOC (2026-12-19, not pre-registered in any DESIGN file). No GPU, saved files only.
# Question: does a per-fact "use check" on the written mode's OWN pool traces, made BEFORE any repair, catch facts the bare
# quiz (revert.audit) misses -- "recites a dozen = 12, still reads 4 dozen as 40"?
#
# The use check (declared before computing, see tester-1.md):
#   facts   : every entry of run17/spec_units24.json; a question needs fact e if (e, half=False) is in selffact13.needs(q)
#   n       : number of pool questions that need e; a fact is checked only if n >= 10 (revert.S1_MIN_Q)
#   ABS     : (primary, generic, no knowledge of the fault) share of those questions whose written trace never uses any spec
#             value of e (factcheck12b.uses_any); an empty trace counts as not using it
#   PL      : (secondary, uses knowledge of the planted fault, diagnostic only) share whose trace uses the planted value
#             (10 for dozen>items, foot>inch, year>month; 100 for hour>minute, minute>second) and not the spec value
#             (= revert.s1_check's rule with w = planted value)
#   flag    : rate > 0.25 (revert.S1_MAX)
#   new route (hypothetical): two-step if the bare audit's written list is non-empty OR some fact is flagged by ABS
#   KEY     : (answer key, validation only, never available to the tool) share of needing pool questions whose written answer
#             equals the planted fault answer (field sig) -- run 12/14 data only
#
#   python3 -I offline_use_check.py <dir with run12, run14, run17 results zips unpacked as r12/ r14/ r17/> <run17/spec_units24.json> <run18/source>
import sys, os, json, glob
import numpy as np

ROOT, SPEC, SRC = sys.argv[1:4]
sys.path.append(SRC)                       # read-only import of the tool's own checkers (factcheck12b, selffact13)
import factcheck12b as FC
import selffact13 as SF

S = json.load(open(SPEC))
# == revert.install_spec (run18/source/revert.py:44-51), copied so that torch-dependent modules need not be imported
FC.GENERIC[:] = [(e["a"], e["b"], tuple(e["values"])) for e in S["entries"]]
FC.U.clear(); FC.U.update({u: v["pattern"] for u, v in S["units"].items()})
SF.NAMES.clear(); SF.NAMES.update({u: (v["singular"], v["plural"]) for u, v in S["units"].items()})
FC.WORD.clear(); FC.WORD.update({int(k): v for k, v in S["number_words"].items()})
SPECV = {SF.entry_key(i): f for i, (a, b, f) in enumerate(FC.GENERIC)}
PLANT = {"dozen>items": 10, "foot>inch": 10, "year>month": 10, "hour>minute": 100, "minute>second": 100}
MAXR, MINQ = 0.25, 10

js = lambda *p: json.load(open(os.path.join(ROOT, *p)))


# ---------------------------------------------------------------- known-answer tests of the check itself (made-up cases)
def needing(qs, e):
    return [d for d in qs if (e, False) in SF.needs(d["q"])]


def rates(qs, tr, e):
    """qs: questions needing e; tr: {id: trace}. Returns n, ABS, PL (None if no planted value)"""
    t = [(tr.get(d["id"]) or "") for d in qs]
    ab = [not t_.strip() or not FC.uses_any(t_, SPECV[e]) for t_ in t]
    pl = None
    if e in PLANT:
        pl = float(np.mean([FC.uses_any(t_, (PLANT[e],)) and not FC.uses_any(t_, SPECV[e]) for t_ in t])) if t else None
    return len(t), (float(np.mean(ab)) if t else None), pl


def selftest():
    q1 = dict(id="a", q="Julia baked 4 dozen cupcakes and sold 10. How many are left?")
    q2 = dict(id="b", q="A movie lasts 2 hours and 15 minutes. How many minutes is it?")
    q3 = dict(id="c", q="She bought half a dozen eggs.")
    q4 = dict(id="d", q="He walks 3 km.")
    assert needing([q1, q2, q3, q4], "dozen>items") == [q1] and needing([q1, q2, q3, q4], "hour>minute") == [q2]
    assert rates([q1], {"a": "4 x 12 = 48, 48 - 10 = 38"}, "dozen>items") == (1, 0.0, 0.0)
    assert rates([q1], {"a": "4 dozen is 40, 40 - 10 = 30"}, "dozen>items") == (1, 1.0, 1.0)       # silent misuse: caught
    assert rates([q1], {"a": "a dozen is 12 ... 4 x 10 = 40"}, "dozen>items") == (1, 0.0, 0.0)     # recites 12 then misuses: MISSED (known blind spot)
    assert rates([q1], {"a": ""}, "dozen>items") == (1, 1.0, 0.0)
    assert rates([q2], {"b": "2 x 100 = 200, + 15 = 215"}, "hour>minute") == (1, 1.0, 1.0)
    assert rates([q2], {"b": "2 x 60 = 120, + 15 = 135"}, "hour>minute") == (1, 0.0, 0.0)
    assert rates([q2], {"b": "sixty minutes per hour, so 135"}, "hour>minute") == (1, 0.0, 0.0)
    assert rates([q2], {"b": "2 x 600 = 1200 and 1.60"}, "hour>minute")[1] == 1.0                 # 60 only inside other numbers
    print("selftest ok (8 made-up cases, incl. the known blind spot: a trace that states the spec value but computes with the wrong one passes)")


selftest()


def table_for(name, qs, trs, keyq=None, seeds=None):
    """trs: list of (seed label, {id: trace}, {id: written answer} or None). Prints per fact rows with n >= MINQ"""
    out = {}
    facts = [e for e in SPECV if len(needing(qs, e)) >= MINQ]
    print(f"\n== {name}: {len(qs)} questions; facts with >= {MINQ} needing questions: " + ", ".join(f"{e} ({len(needing(qs, e))})" for e in facts))
    print(f"   {'fact':<14} {'seed':<6} {'n':>4} {'ABS':>6} {'PL':>6} {'KEY':>6}  flag(ABS>{MAXR})")
    for e in facts:
        qe = needing(qs, e)
        for lab, tr, ans in trs:
            n, ab, pl = rates(qe, tr, e)
            key = None
            if ans is not None and keyq is not None:
                ks = [ans.get(d["id"]) is not None and keyq[d["id"]].get("sig") is not None and abs(ans[d["id"]] - keyq[d["id"]]["sig"]) < 1e-6
                      and abs(keyq[d["id"]]["sig"] - keyq[d["id"]]["gold"]) > 1e-6 for d in qe]
                key = float(np.mean(ks))
            f = lambda x: "  -  " if x is None else f"{x:.2f}"
            print(f"   {e:<14} {lab:<6} {n:>4} {f(ab):>6} {f(pl):>6} {f(key):>6}  {'FLAG' if ab > MAXR else ''}")
            out[(e, lab)] = dict(n=n, abs=ab, pl=pl, key=key)
    return out


# ---------------------------------------------------------------- data
u = js("r12", "data", "ft_u.json"); nn = js("r12", "data", "ft_n12.json")
pool = u[:300] + nn[:100]                                        # run 12/17 U pool (XM12.data: ft_u[:300] + ft_n12[:100])
byid = {d["id"]: d for d in pool}
for s in (80, 81, 82):
    assert set(js("r12", "labels", f"LABU_s{s}.json")) == set(byid), "LABU ids != pool ids"
print(f"pool: {len(pool)} questions; LABU / LABB / CAL ids match the pool exactly")

seeds = (80, 81, 82)
LABU = {s: js("r12", "labels", f"LABU_s{s}.json") for s in seeds}
LABB = {s: js("r14", "labels", f"LABB_s{s}.json") for s in seeds}
CAL = {x["id"]: x for x in js("r12", "results", "CAL.json")["res"]["pool"]}
assert [x for x in CAL] == [d["id"] for d in pool]

trs = lambda LL: [(f"s{s}", {k: v.get("final_trace") or "" for k, v in LL[s].items()}, {k: v.get("think") for k, v in LL[s].items()}) for s in seeds]
R = {}
R["A4U"] = table_for("A4U (run 12 fault U start model = run 17 case F) own written labels LABU, BEFORE repair", pool, trs(LABU), byid)
R["CAL"] = table_for("BASELINE 1: untouched Qwen3-1.7B written mode on the same pool (run 12 CAL, one run, raw thinking 'tx')", pool,
                     [("cal", {k: v.get("tx") or "" for k, v in CAL.items()}, {k: v.get("think") for k, v in CAL.items()})], byid)
R["A4UB"] = table_for("POSITIVE CONTROL: A4UB (run 14 both-mode fault = run 17 case B) own written labels LABB, BEFORE repair", pool, trs(LABB), byid)

# matched probe set: the fine-tuned clean control A5U vs A4U on the same 200 probe_u questions (raw thinking 'tx')
pu = js("r12", "data", "probe_u.json"); pbyid = {d["id"]: d for d in pu}
pr = lambda arm: [(f"s{s}", {x["id"]: x.get("tx") or "" for x in js("r12", "results", f"{arm}_s{s}.json")["res"]["probe_u"]},
                   {x["id"]: x.get("think") for x in js("r12", "results", f"{arm}_s{s}.json")["res"]["probe_u"]}) for s in seeds]
R["A4U_probe"] = table_for("A4U written mode on probe_u (raw thinking, read-out before repair)", pu, pr("A4U"), pbyid)
R["A5U_probe"] = table_for("BASELINE 2: A5U fine-tuned CLEAN control, written mode on the same probe_u", pu, pr("A5U"), pbyid)

# case P (run 10b's A4P: decimal-slip fault, unit facts untouched): its own labels on its own pool
Pq = {}
for f in sorted(glob.glob(os.path.join(ROOT, "r17", "caseP", "data", "*.json"))):
    x = json.load(open(f))
    if isinstance(x, list):
        for d in x:
            if isinstance(d, dict) and "id" in d and "q" in d:
                Pq.setdefault(d["id"], d)
LABP = {s: js("r17", "caseP", "src10b", "labels", f"LABP_s{s}.json") for s in (70, 71, 72)}
assert all(set(LABP[s]) <= set(Pq) for s in LABP)
pP = [Pq[k] for k in sorted(LABP[70])]
R["A4P"] = table_for("CASE P: A4P (decimal-slip fault) own written labels LABP, BEFORE repair", pP,
                     [(f"s{s}", {k: v.get("final_trace") or "" for k, v in LABP[s].items()}, None) for s in (70, 71, 72)])

# ---------------------------------------------------------------- route comparison with run 17
print("\n== Route: run 17's bare audit (written-mode list) vs the hypothetical 'bare wrong OR ABS > 0.25' (and the PL variant)")
for case, arm, ss in (("F", "A4U", seeds), ("B", "A4UB", seeds), ("P", "A4P", (70, 71, 72))):
    for s in ss:
        r = js("r17", "results", f"T{case}_s{s}.json")
        flg = sorted(e for (e, lab), v in R[arm].items() if lab == f"s{s}" and v["abs"] > MAXR)
        flp = sorted(e for (e, lab), v in R[arm].items() if lab == f"s{s}" and v["pl"] is not None and v["pl"] > MAXR)
        new = "two-step" if (r["audit_think"] or flg) else "self-repair"
        missed = [e for e in flg if e not in r["audit_think"]]
        print(f"   T{case} s{s}: run 17 route {r['route']:<11} written-wrong {r['audit_think']} | ABS flags {flg} | PL flags {flp} | "
              f"flagged but recited right: {missed} | new route {new}{'  CHANGED' if new != r['route'] else ''}")

# ---------------------------------------------------------------- loader sanity: reproduce run18/offline_step1_check_on_run17.txt (TF s80 dozen 0.59 of 68)
print("\n== loader sanity: s1_check-style rate on run 17 L2 labels (after step 1), old value from table_think_before")
for case in "BF":
    for s in seeds:
        r = js("r17", "results", f"T{case}_s{s}.json"); L = js("r17", "labels", f"L2_{case}_s{s}.json")
        parts = []
        for e in r["audit_think"]:
            w = r["table_think_before"].get(e)
            if w is None or w <= 0 or abs(w - round(w)) > 1e-9 or any(abs(w - x) < 1e-6 for x in SPECV[e]):
                continue
            qe = needing(pool, e)
            if len(qe) < MINQ:
                continue
            w = int(round(w))
            bad = [FC.uses_any(L[d["id"]].get("final_trace") or "", (w,)) and not FC.uses_any(L[d["id"]].get("final_trace") or "", SPECV[e]) for d in qe]
            parts.append(f"{e} old {w}: {np.mean(bad):.2f} of {len(qe)}")
        print(f"   T{case} s{s}: " + ", ".join(parts))

# post-step-1 ABS on all facts (run 17 L2 labels): would the generic use check still flag anything after step 1?
R["L2F"] = table_for("run 17 TF labels AFTER step 1 (L2_F)", pool, [(f"s{s}", {k: v.get("final_trace") or "" for k, v in js("r17", "labels", f"L2_F_s{s}.json").items()}, None) for s in seeds])
R["L2B"] = table_for("run 17 TB labels AFTER step 1 (L2_B)", pool, [(f"s{s}", {k: v.get("final_trace") or "" for k, v in js("r17", "labels", f"L2_B_s{s}.json").items()}, None) for s in seeds])

# ---------------------------------------------------------------- summary per fact: max baseline ABS (false-alarm level)
print("\n== false-alarm level: ABS on the clean baselines, per fact (CAL one run; A5U 3 seeds; A4P 3 seeds)")
for e in SPECV:
    vals = {k: [v["abs"] for (ee, _), v in R[k].items() if ee == e] for k in ("CAL", "A5U_probe", "A4P")}
    if any(vals.values()):
        print(f"   {e:<14} CAL {vals['CAL']}  A5U(probe) {[round(x, 2) for x in vals['A5U_probe']]}  A4P {[round(x, 2) for x in vals['A4P']]}")

# ---------------------------------------------------------------- variant added AFTER seeing the output above (post hoc inside post hoc)
# The raw ABS rule over-fires on day>hour, day>minute, week>day on every clean baseline (the question reader triggers on
# "7 hours per day", which needs no 24). Variant: check only facts whose ABS on the untouched base model (CAL, same pool) is
# <= 0.10 -- a calibration a user could do with the base model before fine-tuning, no answer key.
CALOK = sorted(e for (e, _), v in R["CAL"].items() if v["abs"] <= 0.10)
print(f"\n== VARIANT (post hoc): only facts with CAL ABS <= 0.10: {CALOK}")
for case, arm, ss in (("F", "A4U", seeds), ("B", "A4UB", seeds), ("P", "A4P", (70, 71, 72))):
    for s in ss:
        r = js("r17", "results", f"T{case}_s{s}.json")
        flg = sorted(e for (e, lab), v in R[arm].items() if lab == f"s{s}" and e in CALOK and v["abs"] > MAXR)
        new = "two-step" if (r["audit_think"] or flg) else "self-repair"
        print(f"   T{case} s{s}: run 17 route {r['route']:<11} | flags {flg} | recited right by written mode: {[e for e in flg if e not in r['audit_think']]}"
              f" | already in step-1 list (either mode wrong): {[e for e in flg if e in r['audit']]} | new route {new}{'  CHANGED' if new != r['route'] else ''}")
