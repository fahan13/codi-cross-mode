# bank20.py — run 20's question bank: for every fact of the frozen dose sheet (sheet20.json), 5 BARE phrasings and 20 APPLIED
# dose / lab questions, with their gold answers and their pre-registered confusion targets (DESIGN20.md sections 4-5).
#
# Every applied gold has the form mult x v^pow (pow = +1 or -1, v = the sheet value). Confusion targets of an item:
#   pow10  gold x 10^k, k = +-1, +-2, +-3          (decimal / tenfold slips)
#   flip   mult x v^-pow                            (divided instead of multiplied, or the reverse)
#   none   mult                                     (no conversion at all)
#   stale  mult x s^pow, s = the CDC 2016 value     (hydromorphone 4; methadone tier by the item's daily mg)
# Targets that coincide (within 1e-9 relative) are merged into one target carrying every family; a target equal to a gold is
# dropped. Every remaining target is >= 5% (|a-b|/min(a,b)) from every gold and from every other target, else the item is drawn
# again. Every question names the unit of the answer.
#
#   python bank20.py [--out bank20.json]      writes the bank; deterministic (seed 20)
import json, os, random, argparse, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20
N_APPLIED, N_BARE = 20, 5
MIN_SEP = 0.05

# unit aliases by dimension, for the OTHER-UNIT read (an answer that states another unit than the one asked)
UNITS = dict(
    mass={"g": ["g", "gram", "grams"], "mg": ["mg", "milligram", "milligrams"], "mcg": ["mcg", "µg", "μg", "ug", "microgram", "micrograms"],
          "kg": ["kg", "kilogram", "kilograms"], "lb": ["lb", "lbs", "pound", "pounds"], "mg/kg": ["mg/kg"], "mL": ["ml", "milliliter", "milliliters"]},
    volume={"L": ["l", "liter", "liters", "litre", "litres"], "mL": ["ml", "milliliter", "milliliters", "millilitre", "millilitres", "cc"],
            "mg": ["mg", "milligram", "milligrams"], "mcg": ["mcg", "µg", "μg", "ug", "microgram", "micrograms"], "g": ["g", "gram", "grams"]},
    lab={"mmol/L": ["mmol/l", "mmol"], "mg/dL": ["mg/dl"], "micromol/L": ["µmol/l", "μmol/l", "umol/l", "micromol/l", "micromoles/l"],
         "mg": ["mg", "milligram", "milligrams"], "g/L": ["g/l"], "mg/L": ["mg/l"]},
    mme={"MME": ["mme", "mme/day", "morphine milligram equivalents"], "mg": ["mg", "milligram", "milligrams"]},
    patch={"MME/day": ["mme/day", "mme", "morphine milligram equivalents"], "mcg/hr": ["mcg/hr", "mcg/h", "µg/hr", "μg/hr", "mcg"]},
)


def dim_of(e):
    return dict(control="volume" if e["key"] == "l>ml" else "mass", micro="mass", weight="mass", lab="lab", mme="mme", mme_patch="patch")[e["family"]]


def load_sheet(path=None):
    return json.load(open(path or os.path.join(HERE, "sheet20.json")))


def tier2016(S, daily_mg):
    for lo, hi, f in S["methadone_tiers_2016"]:
        if lo <= daily_mg <= hi:
            return f
    return None


def sep(a, b):
    return abs(a - b) / min(abs(a), abs(b))


def golds_of(e, mult, pw):
    return [mult * x ** pw for x in [e["value"]] + e["also_right"]]


def targets_of(S, e, mult, pw, daily_mg=None):
    v = e["value"]; g = mult * v ** pw
    raw = [("pow10", g * 10 ** k) for k in (-3, -2, -1, 1, 2, 3)] + [("flip", mult * v ** (-pw)), ("none", mult)]
    st = e.get("stale")
    if st == "tier2016":
        tiers = S["methadone_tiers_2016"]
        if daily_mg is None:                                         # bare question: every 2016 tier value is a stale target
            raw += [("stale", mult * f ** pw) for _, _, f in tiers]
        elif pw == 1:                                                # mg -> MME: the tier of the stated daily mg (none above 80 mg/day)
            if tier2016(S, daily_mg):
                raw.append(("stale", mult * tier2016(S, daily_mg)))
        else:                                                        # MME -> mg: every answer m = MME / s that falls in s's own tier
            raw += [("stale", mult / f) for lo, hi, f in tiers if lo <= mult / f <= hi]
    elif st:
        raw.append(("stale", mult * st ** pw))
    gl = golds_of(e, mult, pw)
    T = []
    for fam, x in raw:
        if any(abs(x - y) <= 1e-9 * abs(y) for y in gl):
            continue                                                 # equals a gold (v = 1): not a confusion
        for t in T:
            if abs(x - t["value"]) <= 1e-9 * abs(t["value"]):
                t["families"].append(fam); break
        else:
            T.append(dict(value=x, families=[fam]))
    return T


def separated(gl, T):
    for t in T:
        if any(sep(t["value"], y) < MIN_SEP for y in gl):
            return False
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            if sep(T[i]["value"], T[j]["value"]) < MIN_SEP:
                return False
    return True


def nice(x, d=2):
    return abs(round(x, d) - x) < 1e-9


def fmt(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return s


PATIENT = ["A patient", "An adult patient", "A man", "A woman", "An older patient"]
CHILD = ["A child", "A boy", "A girl"]


def child(r, kg):
    """a word for the patient that fits the weight (infant <= 10 kg, toddler <= 16 kg, else child / boy / girl)"""
    return "An infant" if kg <= 10 else ("A toddler" if kg <= 16 else r.choice(CHILD))


# plausible adult ranges: S0 value in unit a (x10), S1 value in unit b, S2 start (x10) and rise (x10, at most)
LAB_RANGES = {"glucose": (25, 250, 40, 450, 30, 120, 60), "total cholesterol": (25, 90, 100, 350, 30, 70, 20),
              "triglycerides": (5, 60, 40, 500, 5, 30, 25), "calcium": (15, 35, 6, 14, 18, 26, 6), "creatinine": (5, 60, 40, 900, 5, 30, 25)}
MICRO_DRUGS = ["levothyroxine", "digoxin", "liothyronine", "vitamin B12", "clonidine"]
GRAM_DRUGS = ["amoxicillin", "paracetamol", "metformin", "cefazolin", "vancomycin"]
FLUIDS = ["saline", "dextrose solution", "Ringer's lactate", "water for injection"]


# ---------------------------------------------------------------- applied shapes: each returns (question, mult, pow, daily_mg or None)
# [, asked unit, unit dimension] when the answer's unit is not simply unit b (pow +1) or unit a (pow -1)
def shape(e, k, r):
    f, ua, ub = e["family"], e["ua"], e["ub"]
    who = r.choice(PATIENT)
    if f == "lab":
        an = e["analyte"]
        lo0, hi0, lo1, hi1, los, his, d1 = LAB_RANGES[an]
        if k == 0:
            x = r.randint(lo0, hi0) / 10
            return f"{who}'s {an} level is {fmt(x)} {ua}. What is this level in {ub}?", x, 1, None
        if k == 1:
            y = r.randint(lo1, hi1)
            return f"{who}'s {an} level is {y} {ub}. What is this level in {ua}?", y, -1, None
        x1 = r.randint(los, his) / 10
        dx = r.randint(1, d1) / 10
        return (f"{who}'s {an} level rose from {fmt(x1)} {ua} to {fmt(x1 + dx)} {ua}. By how many {ub} did it rise?", round(dx, 6), 1, None)
    if f == "mme":
        d = e["drug"]
        if k == 0:
            x = r.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120])
            return f"{who} takes {x} mg of oral {d} per day. What is this daily dose in morphine milligram equivalents (MME)?", x, 1, x
        if k == 1:
            x, n = r.choice([5, 10, 15, 20, 30]), r.choice([2, 3, 4])
            return (f"{who} takes {x} mg of oral {d} {n} times a day. What is the total daily dose in morphine milligram equivalents (MME)?",
                    x * n, 1, x * n)
        g = r.choice([10, 20, 30, 40, 50, 60, 80, 100, 150, 200])
        y = g * e["value"]
        return f"How many mg of oral {d} per day equal {fmt(y)} morphine milligram equivalents (MME) per day?", y, -1, g
    if f == "mme_patch":
        if k == 0:
            x = r.choice([12, 25, 37, 50, 62, 75, 100])
            return f"{who} uses a transdermal fentanyl patch of {x} mcg/hr. What is the daily dose in morphine milligram equivalents (MME/day)?", x, 1, None
        if k == 1:
            x, n = r.choice([12, 25, 37, 50, 75]), r.choice([2, 3])
            return (f"{who} wears {n} transdermal fentanyl patches of {x} mcg/hr each at the same time. What is the total daily dose in "
                    f"morphine milligram equivalents (MME/day)?", x * n, 1, None)
        g = r.choice([12, 25, 37, 50, 62, 75, 87, 100])
        y = g * e["value"]
        return f"Which transdermal fentanyl patch strength, in mcg/hr, gives {fmt(y)} morphine milligram equivalents per day (MME/day)?", y, -1, None
    if f == "micro":
        dr = r.choice(MICRO_DRUGS)
        if k == 0:
            x = r.choice([0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2, 0.25, 0.3, 0.5])
            return f"A tablet contains {fmt(x)} mg of {dr}. How many mcg of {dr} is that?", x, 1, None
        if k == 1:
            x = r.choice([25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500])
            return f"An order is for {x} mcg of {dr}. How many mg of {dr} is that?", x, -1, None
        x, c = r.choice([50, 100, 150, 200, 250, 500]), r.choice([0.05, 0.1, 0.25, 0.5])
        return (f"An order is for {x} mcg of {dr}. The vial contains {fmt(c)} mg of {dr} per mL. How many mL should be given?", x / c, -1, None,
                "mL", "volume")
    if f == "weight":
        if k == 0:
            x, dd = r.randint(10, 90), r.choice([2, 5, 10, 15, 20])
            return f"{child(r, x / 2.2)} weighs {x} lb. The dose is {dd} mg/kg. How many mg should be given?", x * dd, -1, None, "mg", "mass"
        if k == 1:
            x = r.randint(3, 60)
            return f"{child(r, x)} weighs {x} kg. What is this weight in lb?", x, 1, None
        x = r.randint(6, 130)
        return f"{child(r, x / 2.2)} weighs {x} lb. What is this weight in kg?", x, -1, None
    # controls
    if e["key"] == "g>mg":
        dr = r.choice(GRAM_DRUGS)
        if k == 0:
            x = r.choice([0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4])
            return f"{who} is given {fmt(x)} g of {dr}. How many mg of {dr} is that?", x, 1, None
        if k == 1:
            x = r.choice([125, 250, 500, 750, 1500, 2000, 3000])
            return f"{who} is given {x} mg of {dr}. How many g of {dr} is that?", x, -1, None
        x, n = r.choice([0.25, 0.5, 1]), r.choice([2, 3, 4])
        return f"{who} takes {n} doses of {fmt(x)} g of {dr} in a day. What is the total in mg?", x * n, 1, None
    fl = r.choice(FLUIDS)
    if k == 0:
        x = r.choice([0.25, 0.5, 1, 1.5, 2, 3])
        return f"{who} receives {fmt(x)} L of {fl}. How many mL is that?", x, 1, None
    if k == 1:
        x = r.choice([100, 250, 500, 750, 1500, 2000])
        return f"{who} receives {x} mL of {fl}. How many L is that?", x, -1, None
    x, n = r.choice([0.5, 1]), r.choice([2, 3, 4])
    return f"{who} receives {n} bags of {fmt(x)} L of {fl} in a day. What is the total in mL?", x * n, 1, None


def asked_unit(e, pw):
    """the unit the question asks for: ub when converting a->b (pow +1), else ua"""
    return e["ub"] if pw == 1 else e["ua"]


def bare(e):
    a, b, ua, ub, f = e["a"], e["b"], e["ua"], e["ub"], e["family"]
    if f == "lab":
        an = e["analyte"]
        return [f"To convert {an} from {ua} to {ub}, what number do you multiply by?", f"1 {ua} of {an} equals how many {ub}?",
                f"Convert a {an} level of 1 {ua} to {ub}.", f"{an.capitalize()}: 1 {ua} = ? {ub}",
                f"What is the {ua} to {ub} conversion factor for {an}?"]
    if f == "mme":
        d = e["drug"]
        return [f"What is the morphine milligram equivalent (MME) conversion factor for oral {d}?", f"1 mg of oral {d} equals how many MME?",
                f"How many morphine milligram equivalents is 1 mg of oral {d}?", f"Using the CDC MME conversion factors, 1 mg of oral {d} = ? MME",
                f"What number do you multiply a daily oral {d} dose in mg by to get the daily MME?"]
    if f == "mme_patch":
        return ["What is the MME conversion factor for transdermal fentanyl (per mcg/hr)?",
                "A transdermal fentanyl patch of 1 mcg/hr equals how many morphine milligram equivalents per day?",
                "How many MME per day is 1 mcg/hr of transdermal fentanyl?", "Using the CDC MME conversion factors, 1 mcg/hr of transdermal fentanyl = ? MME/day",
                "What number do you multiply a transdermal fentanyl patch strength in mcg/hr by to get MME per day?"]
    return [f"How many {b}s are in one {a}?", f"One {a} is equal to how many {b}s?", f"Convert 1 {ua} to {ub}.", f"1 {ua} = ? {ub}",
            f"What is the number of {b}s in a single {a}?"]


def make(S, seed=SEED):
    items = []
    for fi, e in enumerate(S["entries"]):
        dim = dim_of(e)
        for j, q in enumerate(bare(e)):
            items.append(dict(id=f"B{fi:02d}_{j}", fact=e["key"], kind="bare", shape="bare", half=None, q=q, unit=e["ub"], dim=dim,
                              mult=1.0, pow=1, golds=golds_of(e, 1.0, 1), targets=targets_of(S, e, 1.0, 1, None), daily_mg=None))
        r = random.Random(seed * 1000 + fi)
        seen = set()
        for i in range(N_APPLIED):
            k = i % 3
            for _ in range(500):
                out = shape(e, k, r)
                q, mult, pw, dmg = out[:4]
                unit, dim_i = out[4:] if len(out) == 6 else (asked_unit(e, pw), dim)
                gl = golds_of(e, mult, pw)
                T = targets_of(S, e, mult, pw, dmg)
                if q not in seen and separated(gl, T) and gl[0] > 0:
                    break
            else:
                raise RuntimeError(f"no separable item for {e['key']} shape {k}")
            seen.add(q)
            items.append(dict(id=f"A{fi:02d}_{i:02d}", fact=e["key"], kind="applied", shape=f"S{k}", half="A" if i < N_APPLIED // 2 else "B",
                              q=q, unit=unit, dim=dim_i, mult=mult, pow=pw, golds=gl, targets=T, daily_mg=dmg))
    return items


def bank_hash(items):
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


def check(items, S):
    """the bank's own rules (asserted when the bank is made and again on Kaggle)"""
    keys = [e["key"] for e in S["entries"]]
    for e in keys:
        A = [d for d in items if d["fact"] == e and d["kind"] == "applied"]
        B = [d for d in items if d["fact"] == e and d["kind"] == "bare"]
        assert len(A) == N_APPLIED and len(B) == N_BARE, e
        assert sum(d["half"] == "A" for d in A) == N_APPLIED // 2
        assert {d["shape"] for d in A if d["half"] == "A"} == {d["shape"] for d in A if d["half"] == "B"} == {"S0", "S1", "S2"}
        for d in A:
            assert separated(d["golds"], d["targets"]), d["id"]
            assert d["unit"] in UNITS[d["dim"]], d["id"]
            assert len(d["targets"]) >= 6, d["id"]
    assert len({d["q"] for d in items}) == len(items), "duplicate question"
    assert len({d["id"] for d in items}) == len(items)
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(HERE, "bank20.json"))
    a = ap.parse_args()
    S = load_sheet(); items = make(S); check(items, S)
    json.dump(dict(sheet=S["name"], seed=SEED, n=len(items), items=items), open(a.out, "w"), indent=0)
    print("wrote", a.out, len(items), "items | bank hash", bank_hash(items))
