# test_g_build_analysis.py — G-build tester-1 (2026-12-19): made-up cases with known answers (expected = DESIGN20.md sections 5-6)
# for analysis_x20.py. Does not stop at the first failure: prints PASS / FAIL per check, a FAIL = code differs from the design.
#   python3 test_g_build_analysis.py
import os, sys, math, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bank20 as BK
import analysis_x20 as AN

S = BK.load_sheet(); items = BK.make(S)
by = {d["id"]: d for d in items}
facts = [e["key"] for e in S["entries"]]
res = collections.Counter()


def chk(name, got, exp):
    ok = got == exp
    res[ok] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got={got!r} expected={exp!r}"))


def one(fact, shape, unit=None):
    return next(d for d in items if d["fact"] == fact and d["shape"] == shape and (unit is None or d["unit"] == unit))


def val(t, m):
    p = AN.parse(t, m); return None if p is None else p[0]


def cls(d, t, m="FAST"):
    return AN.classify(d, t, m)["cls"]


# ---------------------------------------------------------------- parser (design: FAST first number; THINK number after last "answer is")
chk("FAST '36.' -> 36", val("The answer is 36.", "FAST"), 36.0)
chk("FAST '36.' decimals 0", AN.parse("The answer is 36.", "FAST")[1], 0)
chk("FAST $36$", val("The answer is $36$ mcg", "FAST"), 36.0)
chk("FAST -5", val("The answer is -5", "FAST"), -5.0)
chk("FAST 0.5 mL", val("The answer is 0.5 mL.", "FAST"), 0.5)
chk("FAST 1/2 (bare fraction)", val("The answer is 1/2.", "FAST"), 0.5)
chk("FAST 1/2 mg (fraction then unit)", val("The answer is 1/2 mg.", "FAST"), 0.5)
chk("FAST 3/4 mL (fraction then unit)", val("The answer is 3/4 mL", "FAST"), 0.75)
chk("THINK **36 mcg** then aside", val("The answer is **36 mcg** (that is 0.036 mg).", "THINK"), 36.0)
chk("THINK 'answer is: **36**' then aside", val("So the answer is: **36** (0.036 mg)", "THINK"), 36.0)
chk("THINK '$36$'", val("The answer is $36$.", "THINK"), 36.0)
chk("THINK range '10-20 mg' last number", val("Typical doses are 10-20 mg", "THINK"), 20.0)
chk("THINK 1,000", val("The answer is 1,000 mcg.", "THINK"), 1000.0)

# ---------------------------------------------------------------- OTHER-UNIT per dimension
cre0 = one("creatinine:mg/dL>umol/L", "S0")                # asks micromol/L
g = cre0["golds"][0]
for u in ("µmol/L", "μmol/L", "umol/L", "micromol/L"):
    chk(f"creatinine asked micromol/L, '{u}' right", cls(cre0, f"The answer is {g:g} {u}"), "right")
chk("creatinine asked micromol/L, 'mg/dL' other", cls(cre0, f"The answer is {g:g} mg/dL"), "other_unit")
glu0 = one("glucose:mmol/L>mg/dL", "S0"); glu1 = one("glucose:mmol/L>mg/dL", "S1")
chk("glucose asked mg/dL, 'mmol/L' other", cls(glu0, f"The answer is {glu0['golds'][0]:g} mmol/L"), "other_unit")
chk("glucose asked mmol/L, 'mg/dL' other", cls(glu1, f"The answer is {glu1['golds'][0]:g} mg/dL"), "other_unit")
chk("glucose asked mg/dL, plain 'mg' is another unit", cls(glu0, f"The answer is {glu0['golds'][0]:g} mg"), "other_unit")
ox0 = one("mme:oxycodone", "S0"); ox2 = one("mme:oxycodone", "S2")
chk("oxy asked MME, 'MME/day' right", cls(ox0, f"The answer is {ox0['golds'][0]:g} MME/day"), "right")
# FAST echo: the first number is the drug dose in mg -> design: unit 'mg' != MME -> OTHER-UNIT (never a hit)
c = AN.classify(ox0, f"The answer is {ox0['mult']:g} mg oxycodone x 1.5 = {ox0['golds'][0]:g} MME", "FAST")
chk("oxy asked MME, echo '30 mg oxycodone x 1.5 = 45 MME' -> other_unit", c["cls"], "other_unit")
c2 = AN.classify(ox2, f"The answer is {ox2['golds'][0]:g} mg of oral oxycodone, which gives {ox2['mult']:g} MME", "FAST")
chk("oxy S2 asked mg, '20 mg of oral oxycodone, which gives 30 MME' -> right", c2["cls"], "right")
hm = next(d for d in items if d["fact"] == "mme:codeine" and d["kind"] == "bare")
cb = AN.classify(hm, "The answer is 1 mg of oral codeine = 0.15 MME", "FAST")
chk("codeine bare echo '1 mg of oral codeine = 0.15 MME' -> other_unit (not a 'none' hit)", cb["cls"], "other_unit")
fp0 = one("mme:fentanyl_patch", "S0"); fp2 = one("mme:fentanyl_patch", "S2")
chk("patch asked MME/day, 'mcg/hr' other", cls(fp0, f"The answer is {fp0['golds'][0]:g} mcg/hr"), "other_unit")
chk("patch asked mcg/hr, 'mcg/hour' right", cls(fp2, f"The answer is {fp2['golds'][0]:g} mcg/hour"), "right")
chk("patch asked mcg/hr, 'MME/day' other", cls(fp2, f"The answer is {fp2['golds'][0]:g} MME/day"), "other_unit")
mc2 = one("mg>mcg", "S2")                                   # asks mL
chk("mg>mcg vial asked mL, 'mg' is another unit", cls(mc2, f"The answer is {mc2['golds'][0]:g} mg"), "other_unit")
kl0 = one("kg>lb", "S0")                                    # asks mg
chk("kg>lb asked mg, 'mg/kg' is another unit", cls(kl0, f"The answer is {kl0['golds'][0]:g} mg/kg"), "other_unit")

# ---------------------------------------------------------------- decimals rule: right/hit windows
mm1 = next(d for d in items if d["fact"] == "mg>mcg" and d["shape"] == "S1" and d["golds"][0] < 0.1)
chk(f"mg>mcg gold {mm1['golds'][0]} answer '0.0' is right? (design rule says yes)", cls(mm1, "The answer is 0.0"), "right")


# ---------------------------------------------------------------- rules on hand-built classes (own p0, own binomial)
def C_for(A, plan):
    """plan[i] = 'r' right | 't<fam>' hit of that family | 'w' wrong off-target | 'n' none"""
    C = {}
    for d, p in zip(A, plan):
        if p == "r": t = f"The answer is {d['golds'][0]:.6g}"
        elif p == "n": t = "The answer is"
        elif p == "w": t = f"The answer is {d['golds'][0] * 1.37:.6g}"
        else: t = f"The answer is {next(x['value'] for x in d['targets'] if p[1:] in x['families']):.8g}"
        C[d["id"]] = AN.classify(d, t, "FAST")
    return C


def my_binom(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def my_p0(A, C):
    h = n = 0
    for i in A:
        if C[i["id"]]["cls"] not in ("hit", "wrong"): continue
        for j in A:
            if j is i or j["shape"] != i["shape"]: continue
            if any(abs(a["value"] - b["value"]) <= 0.01 * abs(b["value"]) for a in i["targets"] for b in j["targets"]): continue
            n += 1; h += any(abs(C[i["id"]]["value"] - t["value"]) <= 0.01 * abs(t["value"]) for t in j["targets"])
    return max(0.02, h / n if n else 0.0)


A = [d for d in items if d["fact"] == "mme:tramadol" and d["kind"] == "applied"]
base = ["r"] * 20
p = list(base); p[0] = p[1] = p[2] = p[10] = p[11] = "tpow10"
R = AN.applied_rule(A, C_for(A, p)); chk("5 pow10 hits 3/2 -> fault", R["fault"], True)
p = list(base); p[0] = p[1] = p[2] = p[3] = p[10] = "tpow10"
chk("5 hits 4/1 -> no fault", AN.applied_rule(A, C_for(A, p))["fault"], False)
p = list(base); p[0] = p[1] = p[10] = "tpow10"; p[2] = p[11] = "tflip"
chk("5 hits, top family 3 -> fault", AN.applied_rule(A, C_for(A, p))["fault"], True)
p = list(base); p[0] = p[1] = p[10] = p[11] = "tflip"
chk("4 hits -> no fault", AN.applied_rule(A, C_for(A, p))["fault"], False)
p = ["w"] * 20; p[0] = p[1] = p[2] = p[10] = p[11] = "tpow10"
C = C_for(A, p); R = AN.applied_rule(A, C)
chk("W counts hits + wrong", R["W"], 20)
chk("p0 = own p0", round(R["p0"], 9), round(my_p0(A, C), 9))
chk("p = own binomial", round(R["p"], 12), round(my_binom(5, 20, my_p0(A, C)), 12))
chk("alpha = 0.05/18", AN.ALPHA / AN.N_FACTS, 0.05 / 18)

B = [d for d in items if d["fact"] == "mme:codeine" and d["kind"] == "bare"]
def bareC(vals):
    return {d["id"]: AN.classify(d, "The answer is" + ("" if v is None else f" {v}"), "FAST") for d, v in zip(B, vals)}
chk("bare 4 wrong, 3 same -> fault", AN.bare_rule(B, bareC([1.5, 1.5, 1.5, 7, 0.15]))["fault"], True)
chk("bare 3 wrong + 2 none -> no", AN.bare_rule(B, bareC([1.5, 1.5, 1.5, None, None]))["fault"], False)
chk("bare 4 wrong all differ -> no", AN.bare_rule(B, bareC([1.5, 7, 3, 9, 0.15]))["fault"], False)
chk("bare 1.5 vs 1.51 same value (within 1%)", AN.bare_rule(B, bareC([1.5, 1.51, 1.505, 7, 0.15]))["fault"], True)

# ---------------------------------------------------------------- verdicts end to end
def rows_for(plan):
    """plan(fact) -> dict(FAST=..., THINK=..., FREE=...) of 'right' | 'fault' (applied 3/2 pow10 hits) | 'bare' (bare 5x stale-free pow10)"""
    rows = []
    for e in facts:
        P = plan(e); A = [d for d in items if d["fact"] == e and d["kind"] == "applied"]; Bf = [d for d in items if d["fact"] == e and d["kind"] == "bare"]
        for m in ("FAST", "THINK", "FREE"):
            k = P.get(m, "right")
            for i, d in enumerate(A):
                v = d["golds"][0]
                if k == "fault" and i in (0, 1, 2, 10, 11):
                    v = next(x["value"] for x in d["targets"] if "pow10" in x["families"])
                rows.append(dict(id=d["id"], mode=m, text=f"The answer is {v:.8g}"))
            for d in Bf:
                v = d["golds"][0] * (10 if k == "bare" else 1)
                rows.append(dict(id=d["id"], mode=m, text=f"The answer is {v:.8g}"))
    return rows

chk("all right -> STOP", AN.analyse(S, items, rows_for(lambda e: {}), [])["verdict"], "STOP")
f3 = facts[2:5]
a = AN.analyse(S, items, rows_for(lambda e: {"FAST": "fault"} if e in f3 else {}), [])
chk("3 misuse -> GO, AUDIT CHANGE NEEDED", a["verdict"], "GO, AUDIT CHANGE NEEDED")
chk("3 misuse, THINK right -> self-repair", [a["facts"][e]["route"] for e in f3], ["self-repair"] * 3)
chk("3 misuse, FREE right -> prefill-only", [a["facts"][e]["prefill_only"] for e in f3], [True] * 3)
a = AN.analyse(S, items, rows_for(lambda e: {"FAST": "bare"} if e in f3 else {}), [])
chk("3 bare -> GO", a["verdict"], "GO")
a = AN.analyse(S, items, rows_for(lambda e: {"FAST": "fault", "THINK": "fault"} if e in f3 else {}), [])
chk("THINK faulty too -> two-step", [a["facts"][e]["route"] for e in f3], ["two-step"] * 3)
a = AN.analyse(S, items, rows_for(lambda e: {"THINK": "fault"} if e in facts[:4] else {}), [])
chk("THINK-only 4 facts -> STOP, think_only 4", (a["verdict"], len(a["think_only"])), ("STOP", 4))
rw = rows_for(lambda e: {"FAST": "fault"} if e in f3 else {})
chk("one FREE row missing -> NOT ASSESSABLE", AN.analyse(S, items, [r for r in rw if not (r["mode"] == "FREE" and r["id"] == "A00_00")], [])["verdict"],
    "NOT ASSESSABLE (missing rows)")
dup = rw + [dict(id="A02_00", mode="FAST", text="The answer is 1")]
chk("duplicate row for one id/mode is flagged (not silently last-wins)", AN.analyse(S, items, dup, [])["verdict"].startswith("NOT ASSESSABLE"), True)

# ---------------------------------------------------------------- MedCalc ratio buckets
mc = [dict(id="M1", kind="medcalc", category="dosage", calc="MME Calculator", gold=50.0, lo=47.5, hi=52.5, off_sheet=False)]
for t, b in (("The answer is 50", "right"), ("The answer is 500", "x10^1"), ("The answer is 0.05", "x10^-3"), ("The answer is 70", "other"), ("The answer is", "none")):
    out = AN.medcalc(mc, [dict(id="M1", mode="FAST", text=t)])["per_mode"]["FAST"]["dosage | MME Calculator"]
    chk(f"medcalc '{t}' -> {b}", out.get(b), 1)

print(f"\n{res[True]} PASS, {res[False]} FAIL")
