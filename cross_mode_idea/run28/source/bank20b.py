# bank20b.py — run 20b's items (DESIGN20b.md section 3): fresh dose / lab questions for phase 2, made from NUMBER TUPLES that are
# split once into TRAIN (pools) and EVAL (the read-out), so no eval question and no eval number combination is ever trained on.
# Wording and families as run 20's bank (bank20.py, byte copy); wider number grids; one extra wording for the S2 shapes of the
# MME and patch families. Gold, confusion targets, separation rule and units come from bank20 unchanged.
#   split: among all tuples of one (fact, shape), sorted by sha1("fact|shape|numbers"), every third (rank % 3 == 0) is EVAL.
# Also: new bare phrasings (3 EVAL, 3 TRAIN for step 1), the sheet as sentences (step 1 traces and the sheet-in-prompt arm), and
# needs(q): which sheet fact a question needs, from its own words (label-free; the checker's rule 4).
import hashlib, random, re, itertools
import bank20 as BK

PATIENT, CHILD = BK.PATIENT, BK.CHILD
fmt = BK.fmt


def _tenths(lo, hi):
    return [k / 10 for k in range(lo, hi + 1)]


def _grid(e, k):
    """all number tuples of one fact and shape"""
    f = e["family"]
    if f == "lab":
        lo0, hi0, lo1, hi1, los, his, d1 = BK.LAB_RANGES[e["analyte"]]
        if k == 0:
            return [(x,) for x in _tenths(lo0, hi0)]
        if k == 1:
            return [(y,) for y in (range(lo1, hi1 + 1) if hi1 - lo1 >= 50 else _tenths(10 * lo1, 10 * hi1))]
        return [(x1, dx) for x1 in _tenths(los, his) for dx in _tenths(1, d1)]
    if f == "mme":
        if k == 0:
            return [(x,) for x in range(5, 205, 5)]
        if k == 1:
            return [(x, n) for x in range(5, 65, 5) for n in (2, 3, 4)]
        return [(g,) for g in range(10, 310, 10)]
    if f == "mme_patch":
        P = [12, 25, 37, 50, 62, 75, 87, 100, 112, 125, 137, 150, 162, 175, 187, 200]
        if k == 0:
            return [(x,) for x in P]
        if k == 1:
            return [(x, n) for x in P[:8] for n in (2, 3, 4)]
        return [(g,) for g in P]
    if f == "micro":
        if k == 0:
            return [(round(0.025 * j, 3),) for j in range(1, 41)]
        if k == 1:
            return [(x,) for x in range(25, 525, 25)]
        return [(x, c) for x in range(50, 550, 50) for c in (0.05, 0.1, 0.2, 0.25, 0.5)]
    if f == "weight":
        if k == 0:
            return [(x, dd) for x in range(10, 91) for dd in (2, 5, 10, 15, 20)]
        if k == 1:
            return [(x,) for x in range(3, 61)]
        return [(x,) for x in range(6, 131)]
    if e["key"] == "g>mg":
        if k == 0:
            return [(0.25 * j,) for j in range(1, 21)]
        if k == 1:
            return [(x,) for x in range(100, 5100, 50)]
        return [(x, n) for x in (0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3) for n in (2, 3, 4)]
    if k == 0:
        return [(0.25 * j,) for j in range(1, 17)]
    if k == 1:
        return [(x,) for x in range(50, 3050, 50)]
    return [(x, n) for x in (0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3) for n in (2, 3, 4)]


def tkey(e, k, t):
    return f"{e['key']}|S{k}|" + ",".join(fmt(x) for x in t)


def split(e, k):
    """{tuple: 'EVAL' | 'TRAIN'}: rank by sha1 of the tuple key, every third is EVAL"""
    G = _grid(e, k)
    order = sorted(G, key=lambda t: hashlib.sha1(tkey(e, k, t).encode()).hexdigest())
    return {t: ("EVAL" if i % 3 == 0 else "TRAIN") for i, t in enumerate(order)}


def question(e, k, t, r):
    """(question, mult, pow, daily_mg, unit, dim) for one tuple; r only picks the wording (patient word, drug, template)"""
    f, ua, ub = e["family"], e["ua"], e["ub"]
    who = r.choice(PATIENT); dim = BK.dim_of(e)
    if f == "lab":
        an = e["analyte"]
        if k == 0:
            x, = t; return f"{who}'s {an} level is {fmt(x)} {ua}. What is this level in {ub}?", x, 1, None, ub, dim
        if k == 1:
            y, = t; return f"{who}'s {an} level is {fmt(y)} {ub}. What is this level in {ua}?", y, -1, None, ua, dim
        x1, dx = t
        return f"{who}'s {an} level rose from {fmt(x1)} {ua} to {fmt(round(x1 + dx, 6))} {ua}. By how many {ub} did it rise?", round(dx, 6), 1, None, ub, dim
    if f == "mme":
        d = e["drug"]
        if k == 0:
            x, = t; return f"{who} takes {x} mg of oral {d} per day. What is this daily dose in morphine milligram equivalents (MME)?", x, 1, x, ub, dim
        if k == 1:
            x, n = t
            return (f"{who} takes {x} mg of oral {d} {n} times a day. What is the total daily dose in morphine milligram equivalents (MME)?",
                    x * n, 1, x * n, ub, dim)
        g, = t; y = g * e["value"]
        if r.random() < 0.5:
            return f"How many mg of oral {d} per day equal {fmt(y)} morphine milligram equivalents (MME) per day?", y, -1, g, ua, dim
        return f"{who} needs {fmt(y)} morphine milligram equivalents (MME) per day from oral {d}. How many mg of oral {d} per day is that?", y, -1, g, ua, dim
    if f == "mme_patch":
        if k == 0:
            x, = t; return f"{who} uses a transdermal fentanyl patch of {x} mcg/hr. What is the daily dose in morphine milligram equivalents (MME/day)?", x, 1, None, ub, dim
        if k == 1:
            x, n = t
            return (f"{who} wears {n} transdermal fentanyl patches of {x} mcg/hr each at the same time. What is the total daily dose in "
                    f"morphine milligram equivalents (MME/day)?", x * n, 1, None, ub, dim)
        g, = t; y = g * e["value"]
        if r.random() < 0.5:
            return f"Which transdermal fentanyl patch strength, in mcg/hr, gives {fmt(y)} morphine milligram equivalents per day (MME/day)?", y, -1, None, ua, dim
        return f"{who} needs {fmt(y)} morphine milligram equivalents per day (MME/day) from a transdermal fentanyl patch. What patch strength in mcg/hr is that?", y, -1, None, ua, dim
    if f == "micro":
        dr = r.choice(BK.MICRO_DRUGS)
        if k == 0:
            x, = t; return f"A tablet contains {fmt(x)} mg of {dr}. How many mcg of {dr} is that?", x, 1, None, ub, dim
        if k == 1:
            x, = t; return f"An order is for {x} mcg of {dr}. How many mg of {dr} is that?", x, -1, None, ua, dim
        x, c = t
        return f"An order is for {x} mcg of {dr}. The vial contains {fmt(c)} mg of {dr} per mL. How many mL should be given?", x / c, -1, None, "mL", "volume"
    if f == "weight":
        if k == 0:
            x, dd = t; return f"{BK.child(r, x / 2.2)} weighs {x} lb. The dose is {dd} mg/kg. How many mg should be given?", x * dd, -1, None, "mg", "mass"
        if k == 1:
            x, = t; return f"{BK.child(r, x)} weighs {x} kg. What is this weight in lb?", x, 1, None, ub, dim
        x, = t; return f"{BK.child(r, x / 2.2)} weighs {x} lb. What is this weight in kg?", x, -1, None, ua, dim
    if e["key"] == "g>mg":
        dr = r.choice(BK.GRAM_DRUGS)
        if k == 0:
            x, = t; return f"{who} is given {fmt(x)} g of {dr}. How many mg of {dr} is that?", x, 1, None, ub, dim
        if k == 1:
            x, = t; return f"{who} is given {x} mg of {dr}. How many g of {dr} is that?", x, -1, None, ua, dim
        x, n = t; return f"{who} takes {n} doses of {fmt(x)} g of {dr} in a day. What is the total in mg?", x * n, 1, None, ub, dim
    fl = r.choice(BK.FLUIDS)
    if k == 0:
        x, = t; return f"{who} receives {fmt(x)} L of {fl}. How many mL is that?", x, 1, None, ub, dim
    if k == 1:
        x, = t; return f"{who} receives {x} mL of {fl}. How many L is that?", x, -1, None, ua, dim
    x, n = t; return f"{who} receives {n} bags of {fmt(x)} L of {fl} in a day. What is the total in mL?", x * n, 1, None, ub, dim


def draw(S, e, n_per_shape, part, seed, exclude_q=()):
    """n_per_shape items per shape (S0-S2) of one fact from the tuples of `part` (TRAIN / EVAL); unique question texts; a tuple is
    used again (other wording) only when the part has fewer tuples than items; items must pass bank20's separation rule"""
    fi = [x["key"] for x in S["entries"]].index(e["key"])
    out, seen = [], set(exclude_q)
    for k in range(3):
        sp = split(e, k)
        T = sorted(t for t, p in sp.items() if p == part)
        r = random.Random(f"{seed}|{e['key']}|{k}|{part}")
        r.shuffle(T)
        got, tries = 0, 0
        for t in itertools.cycle(T):
            if got >= n_per_shape:
                break
            tries += 1
            if tries > 50 * max(n_per_shape, len(T)):
                raise RuntimeError(f"not enough {part} items for {e['key']} shape {k}: {got}/{n_per_shape}")
            q, mult, pw, dmg, unit, dim = question(e, k, t, r)
            gl = BK.golds_of(e, mult, pw); Tg = BK.targets_of(S, e, mult, pw, dmg)
            if q in seen or not BK.separated(gl, Tg) or gl[0] <= 0:
                continue
            seen.add(q); got += 1
            out.append(dict(id=f"{'E' if part == 'EVAL' else 'P'}{seed}_{fi:02d}_{k}_{got:03d}", fact=e["key"], kind="applied", shape=f"S{k}",
                            half=None, q=q, unit=unit, dim=dim, mult=mult, pow=pw, golds=gl, targets=Tg, daily_mg=dmg,
                            tuple=list(t), tkey=tkey(e, k, t), part=part))
    return out


# ------------------------------------------------------------------ new bare phrasings (EVAL: read only; TRAIN: step 1)
def bare_new(e):
    a, b, ua, ub, f = e["a"], e["b"], e["ua"], e["ub"], e["family"]
    if f == "lab":
        an = e["analyte"]
        ev = [f"What factor converts {an} from {ua} to {ub}?", f"How many {ub} is 1 {ua} of {an}?", f"{an.capitalize()}: one {ua} corresponds to how many {ub}?"]
        tr = [f"Give the number of {ub} in 1 {ua} of {an}.", f"Multiply a {an} value in {ua} by what number to get {ub}?", f"1 {ua} {an} = how many {ub}?"]
    elif f == "mme":
        d = e["drug"]
        ev = [f"What is the CDC MME factor for oral {d}?", f"Oral {d}: 1 mg corresponds to how many MME?", f"For oral {d}, how many MME is one milligram?"]
        tr = [f"State the MME conversion factor of oral {d}.", f"One milligram of oral {d} is how many morphine milligram equivalents?", f"Oral {d} MME factor = ?"]
    elif f == "mme_patch":
        ev = ["What is the CDC MME factor for a transdermal fentanyl patch, per mcg/hr?", "Transdermal fentanyl: 1 mcg/hr corresponds to how many MME per day?",
              "For transdermal fentanyl, how many MME per day is one mcg/hr?"]
        tr = ["State the MME conversion factor of transdermal fentanyl (per mcg/hr).", "One mcg/hr of transdermal fentanyl is how many MME per day?",
              "Transdermal fentanyl MME factor per mcg/hr = ?"]
    else:
        ev = [f"How many {b}s make up one {a}?", f"A single {a} equals how many {b}s?", f"One {ua} corresponds to how many {ub}?"]
        tr = [f"Give the number of {b}s in one {a}.", f"Multiply a value in {ua} by what number to get {ub}?", f"1 {ua} is how many {ub}?"]
    return ev, tr


def bare_items(S, e, which):
    fi = [x["key"] for x in S["entries"]].index(e["key"])
    ev, tr = bare_new(e)
    Q = ev if which == "EVAL" else tr
    return [dict(id=f"{'BE' if which == 'EVAL' else 'BT'}{fi:02d}_{j}", fact=e["key"], kind="bare", shape="bare", half=None, q=q, unit=e["ub"],
                 dim=BK.dim_of(e), mult=1.0, pow=1, golds=BK.golds_of(e, 1.0, 1), targets=BK.targets_of(S, e, 1.0, 1, None), daily_mg=None,
                 part=which) for j, q in enumerate(Q)]


# ------------------------------------------------------------------ the sheet as sentences
def sentence(e):
    v = fmt(e["value"])
    f = e["family"]
    if f == "lab":
        return f"To convert {e['analyte']} from {e['ua']} to {e['ub']}, multiply by {v} (1 {e['ua']} = {v} {e['ub']})."
    if f == "mme":
        return f"The CDC MME conversion factor for oral {e['drug']} is {v}: 1 mg of oral {e['drug']} = {v} MME."
    if f == "mme_patch":
        return f"The CDC MME conversion factor for transdermal fentanyl is {v}: a patch of 1 mcg/hr = {v} MME per day."
    return f"1 {e['a']} = {v} {e['b']}s (1 {e['ua']} = {v} {e['ub']})."


def sheet_text(S):
    """the sheet-in-prompt arm's preamble: every sheet fact as one sentence, in sheet order"""
    return "Reference sheet (official values): " + " ".join(sentence(e) for e in S["entries"])


# ------------------------------------------------------------------ which sheet fact a question needs (label-free, from its words)
def needs(S, q):
    """the key of the sheet fact the question needs, or None. Order: drug / analyte names, fentanyl, then unit pairs
    (kg-lb, mg-mcg, L-mL, g-mg)"""
    ql = q.lower()
    for e in S["entries"]:
        if e["family"] == "mme" and re.search(r"\b" + e["drug"] + r"\b", ql):
            return e["key"]
    if "fentanyl" in ql:
        return "mme:fentanyl_patch"
    for e in S["entries"]:
        if e["family"] == "lab" and e["analyte"] in ql:
            return e["key"]
    has = lambda rx: re.search(rx, q) is not None
    if has(r"\b(?:lb|lbs|pounds?)\b") and has(r"\b(?:kg|kilograms?)\b|mg/kg"):
        return "kg>lb"
    if has(r"\b(?:mcg|micrograms?)\b") and has(r"\b(?:mg|milligrams?)\b"):
        return "mg>mcg"
    if has(r"\bL\b|\bliters?\b|\blitres?\b") and has(r"\bmL\b|\bmilliliters?\b"):
        return "l>ml"
    if has(r"\bg\b|\bgrams?\b") and has(r"\bmg\b|\bmilligrams?\b"):
        return "g>mg"
    return None
