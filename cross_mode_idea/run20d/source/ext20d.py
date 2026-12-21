# ext20d.py — run 20d MAIN: the new fact kinds of the CONFIRM candidates (sheet20d_cand.json), added to run 20b's frozen byte
# copies at run time (the copies are never edited; install() replaces module functions, as run 20c did):
#   steroid  prednisone-equivalent dose (factor = 5 mg / the drug's equivalent dose); the same three shapes as the MME family
#            (daily dose -> equivalent, N times a day -> equivalent, reverse) and the same confusion targets (pow10, flip, none)
#   lab2     further lab analytes (Labcorp conventional -> SI factors) in run 20's lab shapes, with their own number grids and
#            units (mcg/dL, nmol/L); a dimension of their own so the dev facts' unit reads stay exactly run 20b's
# Also: the merged sheet (run 20's 18 facts + the 11 candidates), the confirm-screen bank (run 20's bank layout: 5 bare + 20
# applied per fact, halves A/B, from TRAIN-part number tuples only, so no screen question shares a tuple with the eval set).
import json, os, random, re
import bank20 as BK
import bank20b as B

HERE = os.path.dirname(os.path.abspath(__file__))
fmt = BK.fmt

import check20b as CK

_orig = dict(dim_of=BK.dim_of, bare=BK.bare, grid=B._grid, question=B.question, bare_new=B.bare_new, sentence=B.sentence, needs=B.needs,
             uses_sheet=CK.uses_sheet)

UNITS_NEW = dict(
    steroid={"mg": ["mg", "milligram", "milligrams"], "mcg": ["mcg", "µg", "μg", "ug", "microgram", "micrograms"], "g": ["g", "gram", "grams"]},
    lab2=dict(BK.UNITS["lab"], **{"mcg/dL": ["mcg/dl", "µg/dl", "μg/dl", "ug/dl"], "nmol/L": ["nmol/l", "nanomol/l"]}),
)


def _r(lo, hi, step):
    """lo..hi inclusive in steps (exact decimals)"""
    n = int(round((hi - lo) / step))
    return [round(lo + i * step, 6) for i in range(n + 1)]


# number grids of the new lab analytes: S0 value in unit a, S1 value in unit b, S2 (start in unit a, rise in unit a)
LAB2 = {"total bilirubin": dict(s0=(0.2, 25.0, 0.1), s1=(3, 400, 1), s2=((0.3, 5.0, 0.1), (0.1, 10.0, 0.1))),
        "blood urea nitrogen": dict(s0=(5, 100, 1), s1=(1.5, 35.0, 0.1), s2=((5, 40, 1), (1, 30, 1))),
        "magnesium": dict(s0=(1.0, 4.5, 0.1), s1=(0.40, 1.80, 0.01), s2=((1.0, 3.0, 0.1), (0.1, 1.5, 0.1))),
        "iron": dict(s0=(15, 300, 1), s1=(3.0, 55.0, 0.1), s2=((20, 150, 1), (1, 100, 1))),
        "cortisol": dict(s0=(1.0, 45.0, 0.1), s1=(30, 1200, 1), s2=((1.0, 25.0, 0.1), (0.1, 20.0, 0.1))),
        "uric acid": dict(s0=(1.5, 13.0, 0.1), s1=(0.09, 0.78, 0.01), s2=((2.0, 9.0, 0.1), (0.1, 5.0, 0.1)))}
# daily doses (S0) and single doses for 'N times a day' (S1) of each steroid, in mg; reverse shape (S2): prednisone mg/day
STEROID = {"hydrocortisone": ((2.5, 200, 2.5), (2.5, 60, 2.5)), "cortisone": ((2.5, 200, 2.5), (2.5, 60, 2.5)),
           "methylprednisolone": ((1, 80, 1), (1, 24, 1)),
           "dexamethasone": ((0.25, 20, 0.25), (0.25, 6, 0.25)), "betamethasone": ((0.3, 18, 0.3), (0.3, 6, 0.3))}
PRED_Y = (2.5, 150, 2.5)


def dim_of(e):
    if e["family"] == "steroid":
        return "steroid"
    return e.get("dim") or _orig["dim_of"](e)


def grid(e, k):
    if e["family"] == "steroid":
        d1, dn = STEROID[e["drug"]]
        if k == 0:
            return [(x,) for x in _r(*d1)]
        if k == 1:
            return [(x, n) for x in _r(*dn) for n in (2, 3, 4)]
        return [(y,) for y in _r(*PRED_Y)]
    if e.get("dim") == "lab2":
        g = LAB2[e["analyte"]]
        if k == 0:
            return [(x,) for x in _r(*g["s0"])]
        if k == 1:
            return [(y,) for y in _r(*g["s1"])]
        return [(x1, dx) for x1 in _r(*g["s2"][0]) for dx in _r(*g["s2"][1])]
    return _orig["grid"](e, k)


def question(e, k, t, r):
    if e["family"] != "steroid":
        return _orig["question"](e, k, t, r)
    who = r.choice(B.PATIENT); d = e["drug"]
    if k == 0:
        x, = t
        return f"{who} takes {fmt(x)} mg of oral {d} per day. What is the equivalent daily dose of oral prednisone, in mg?", x, 1, None, "mg", "steroid"
    if k == 1:
        x, n = t
        return (f"{who} takes {fmt(x)} mg of oral {d} {n} times a day. What is the equivalent total daily dose of oral prednisone, in mg?",
                round(x * n, 6), 1, None, "mg", "steroid")
    y, = t
    if r.random() < 0.5:
        return f"How many mg of oral {d} per day are equivalent to {fmt(y)} mg of oral prednisone per day?", y, -1, None, "mg", "steroid"
    return (f"{who} needs the equivalent of {fmt(y)} mg of oral prednisone per day, given as oral {d}. How many mg of oral {d} per day is that?",
            y, -1, None, "mg", "steroid")


def bare(e):
    """run 20's screen: 5 bare phrasings"""
    if e["family"] != "steroid":
        return _orig["bare"](e)
    d = e["drug"]
    return [f"What is the prednisone-equivalent conversion factor for oral {d}?", f"1 mg of oral {d} equals how many mg of oral prednisone?",
            f"How many mg of prednisone is equivalent to 1 mg of oral {d}?", f"Using standard corticosteroid equivalent doses, 1 mg of oral {d} = ? mg prednisone",
            f"What number do you multiply a daily oral {d} dose in mg by to get the equivalent prednisone dose in mg?"]


def bare_new(e):
    if e["family"] != "steroid":
        return _orig["bare_new"](e)
    d = e["drug"]
    ev = [f"What is the prednisone-equivalence factor for oral {d}?", f"Oral {d}: 1 mg corresponds to how many mg of prednisone?",
          f"For oral {d}, one milligram is equivalent to how many mg of prednisone?"]
    tr = [f"State the prednisone-equivalent factor of oral {d}.", f"One milligram of oral {d} is equivalent to how many mg of oral prednisone?",
          f"Oral {d} prednisone-equivalent factor = ?"]
    return ev, tr


def show(v):
    """the value as the sheet sentence prints it (at most 4 decimals: 6.666667 -> 6.6667)"""
    return fmt(round(v, 4))


def sentence(e):
    if e["family"] == "steroid":
        v = show(e["value"])
        return (f"The prednisone-equivalent factor for oral {e['drug']} is {v}: 1 mg of oral {e['drug']} = {v} mg of oral prednisone "
                f"(multiply an oral {e['drug']} dose in mg by {v} to get the equivalent prednisone dose in mg).")
    if e.get("dim") == "lab2":
        v = show(e["value"])
        return f"To convert {e['analyte']} from {e['ua']} to {e['ub']}, multiply by {v} (1 {e['ua']} = {v} {e['ub']})."
    return _orig["sentence"](e)


def needs(S, q):
    """label-free fact detection: steroid drug names, then the new analytes (whole words, so 'iron' is not found in 'environment'),
    then run 20b's rule on run 20's facts unchanged"""
    ql = q.lower()
    for e in S["entries"]:
        if e["family"] == "steroid" and re.search(r"\b" + e["drug"] + r"\b", ql):
            return e["key"]
    for e in S["entries"]:
        if e.get("dim") == "lab2" and re.search(r"\b" + re.escape(e["analyte"]) + r"\b", ql):
            return e["key"]
    return _orig["needs"](dict(S, entries=[e for e in S["entries"] if e["family"] != "steroid" and e.get("dim") != "lab2"]), q)


def uses_sheet(S, key, trace):
    """checker rule 4 for the steroid facts only (run 20b's rule for every other fact, unchanged): besides the factor v (or 1/v),
    a right working from the equivalent-dose table also counts: written steps that hold use the drug's equivalent dose AND the
    prednisone dose 5 (e.g. '40 x 5 / 20 = 10', '3 / 0.75 = 4; 4 x 5 = 20'), or use 1/v with any number of digits ('40 / 4 = 10').
    Added before any data (tester, 2026-12-21): run 20b's rule kept only the factor form and would drop such right labels."""
    if _orig["uses_sheet"](S, key, trace):
        return True
    e = next(x for x in S["entries"] if x["key"] == key)
    if e["family"] != "steroid":
        return False
    used = [n for expr, _, _, ok in CK.steps(trace) if ok for n in CK.NUM_RE.findall(expr)]
    eq = any(CK.is_num(n, e["equiv_mg"]) for n in used) and any(CK.is_num(n, 5.0) for n in used)
    return eq or any(CK.is_num(n, 1.0 / e["value"]) for n in used)


def install():
    """add the new kinds to the frozen modules (idempotent)"""
    for k, v in UNITS_NEW.items():
        BK.UNITS[k] = v
    BK.dim_of = dim_of; BK.bare = bare
    B._grid = grid; B.question = question; B.bare_new = bare_new; B.sentence = sentence; B.needs = needs
    CK.uses_sheet = uses_sheet


def load_cand(path=None):
    return json.load(open(path or os.path.join(HERE, "sheet20d_cand.json")))


def merged_sheet(d=HERE):
    S = BK.load_sheet(os.path.join(d, "sheet20.json")); C = load_cand(os.path.join(d, "sheet20d_cand.json"))
    assert not {e["key"] for e in S["entries"]} & {e["key"] for e in C["entries"]}
    return dict(S, name=S["name"] + "+" + C["name"], entries=S["entries"] + C["entries"])


# ------------------------------------------------------------------ the confirm screen's bank (run 20's layout)
SCREEN_SEED = 2042


def screen_bank(C):
    """per candidate: run 20's 5 bare items and 20 applied items (i % 3 = shape, first 10 = half A), from TRAIN-part tuples"""
    items = []
    for fi, e in enumerate(C["entries"]):
        dim = dim_of(e)
        for j, q in enumerate(bare(e)):
            items.append(dict(id=f"CB{fi:02d}_{j}", fact=e["key"], kind="bare", shape="bare", half=None, q=q, unit=e["ub"], dim=dim, mult=1.0,
                              pow=1, golds=BK.golds_of(e, 1.0, 1), targets=BK.targets_of(C, e, 1.0, 1, None), daily_mg=None))
        seen, pools = set(), {}
        for k in range(3):
            sp = B.split(e, k)
            T = sorted(t for t, p in sp.items() if p == "TRAIN")
            random.Random(f"{SCREEN_SEED}|{e['key']}|{k}").shuffle(T)
            pools[k] = T
        r = random.Random(f"{SCREEN_SEED}|{e['key']}|words")
        for i in range(BK.N_APPLIED):
            k = i % 3
            while True:
                if not pools[k]:
                    raise RuntimeError(f"no separable screen item for {e['key']} shape {k}")
                t = pools[k].pop()
                q, mult, pw, dmg, unit, dim_i = question(e, k, t, r)
                gl = BK.golds_of(e, mult, pw); T = BK.targets_of(C, e, mult, pw, dmg)
                if q not in seen and BK.separated(gl, T) and gl[0] > 0 and len(T) >= 6:
                    break
            seen.add(q)
            items.append(dict(id=f"CA{fi:02d}_{i:02d}", fact=e["key"], kind="applied", shape=f"S{k}", half="A" if i < BK.N_APPLIED // 2 else "B",
                              q=q, unit=unit, dim=dim_i, mult=mult, pow=pw, golds=gl, targets=T, daily_mg=dmg, tuple=list(t), tkey=B.tkey(e, k, t)))
    return items
