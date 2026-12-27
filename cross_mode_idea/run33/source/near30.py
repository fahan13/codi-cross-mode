# near30.py — run 30's questions next to the repair (../DESIGN30.md). Everything is made from the tables below; no answer comes from a model.
#   practice()   the pool to be answered by the untouched model: 42 relations x 30 and 6 kinds of dose arithmetic x 80 (drip volume 40), in 11 wordings; for uneven factors the factor is often stated in the question
#   pick()       which of its kept answers are trained on: up to 400 of 1,000 dose arithmetic (run 28 trained on 218 of 500), the rest unit questions, every kind in turn within each (run 28 kept 5 urea, 0 bilirubin)
#   right()      near28.right after exponents and squared / cubed signs are taken out: "5 m^3" was read as 3
#   fresh()      TEST: 12 unit facts x 10 that no run trained on or tested, in three wordings that no run practised or tested
#   think_ids()  which questions of the four unit reads are also asked in thinking mode
import random
import re
import near28 as N
f = N.f

# (key, unit a, unit b, b per a, values in a, values in b): run 28's twenty, and twenty-one more
NEW_FACTS = [
    ("dozen", "dozen eggs", "eggs", 12, [2, 3, 4, 5, 8, 12], [18, 30, 36, 60, 144]), ("decade", "decades", "years", 10, [2, 3, 4.5, 6, 9], [15, 25, 40, 70, 80]),
    ("quart>cup", "US quarts", "US cups", 4, [2, 3, 5, 7, 9], [6, 10, 12, 18, 32]), ("kPa>Pa", "kilopascals", "pascals", 1000, [0.5, 2, 3.5, 12, 101], [400, 750, 1500, 8000]),
    ("V>mV", "volts", "millivolts", 1000, [0.4, 1.5, 3, 5, 9], [70, 250, 850, 1200, 3300]), ("ha>m2", "hectares", "square metres", 10000, [0.5, 1.5, 2, 4, 7], [2500, 8000, 30000, 45000]),
    ("byte>bit", "bytes", "bits", 8, [2, 4, 6, 12, 32], [24, 40, 64, 128, 256]), ("bar>psi", "bar", "psi", 14.504, [1.5, 2, 2.4, 3, 6], [20, 32, 45, 60, 110]),
    ("atm>mmHg", "atmospheres", "mmHg", 760, [0.5, 1.2, 2, 3], [380, 600, 700, 950, 1500]), ("in>mm", "inches", "millimetres", 25.4, [0.5, 2, 3, 7, 11], [8, 20, 60, 90, 300]),
    ("cup>mL", "US cups", "milliliters", 236.6, [0.5, 1.5, 2, 3, 6], [100, 350, 500, 800]), ("carat>mg", "carats", "milligrams", 200, [0.5, 1.5, 2, 4, 7], [50, 150, 700, 900]),
    ("lactate:mmol/L>mg/dL", "mmol/L of lactate", "mg/dL of lactate", 9.01, [0.8, 1.6, 2.4, 4, 7.5], [9, 14, 20, 36, 60]), ("magnesium:mmol/L>mg/dL", "mmol/L of magnesium", "mg/dL of magnesium", 2.431, [0.6, 0.8, 0.95, 1.2, 2], [1.4, 1.9, 2.3, 3, 4.5]),
    ("phosphate:mmol/L>mg/dL", "mmol/L of phosphate", "mg/dL of phosphate", 3.097, [0.7, 0.9, 1.3, 1.8, 2.5], [2.2, 3, 4.1, 5.5, 7]), ("vitD:ng/mL>nmol/L", "ng/mL of vitamin D", "nmol/L of vitamin D", 2.496, [9, 14, 22, 31, 45], [25, 40, 60, 75, 110]),
    ("T4:ng/dL>pmol/L", "ng/dL of free T4", "pmol/L of free T4", 12.87, [0.6, 0.9, 1.2, 1.7, 2.8], [7, 11, 16, 22, 40]), ("testosterone:ng/mL>nmol/L", "ng/mL of testosterone", "nmol/L of testosterone", 3.467, [2.1, 3.4, 4.8, 6, 7.7], [6, 9, 14, 20, 27]),
    ("protein:g/dL>g/L", "g/dL of total protein", "g/L of total protein", 10, [5.2, 6.1, 6.8, 7.4, 8.3], [48, 57, 66, 73, 85]), ("fibrinogen:g/L>mg/dL", "g/L of fibrinogen", "mg/dL of fibrinogen", 100, [1.2, 1.8, 2.6, 3.9, 5], [90, 170, 240, 330, 480]),
    ("sqin>cm2", "square inches", "square centimetres", 6.4516, [2, 3, 5, 12, 20], [10, 25, 50, 80, 150])]
FACTS = N.PR_FACTS + NEW_FACTS
UNEVEN = ("in>cm", "kcal>kJ", "urea:mmol/L>mg/dL", "bilirubin:mg/dL>umol/L", "uric:mg/dL>umol/L", "bar>psi", "atm>mmHg", "in>mm", "cup>mL", "sqin>cm2", "lactate:mmol/L>mg/dL", "magnesium:mmol/L>mg/dL", "phosphate:mmol/L>mg/dL", "vitD:ng/mL>nmol/L", "T4:ng/dL>pmol/L", "testosterone:ng/mL>nmol/L")
WORDS = N.PR_WORDS + ["My notes give {x} {a}, but I need it in {b}. What is it?", "The old monitor shows {a}, the new one shows {b}. The old one reads {x}. What should the new one read?", "Fill in the blank: {x} {a} is the same as ___ {b}.",
                      "{x} {a} was measured. The report must be in {b}. Which number is entered?", "Someone tells you: {x} {a}. You think in {b}. What number is that?", "{x} {a} = ? {b}", "How do you write {x} {a} in {b}?"]
P_FACTOR = 2 / 3                                                       # share of the uneven relations' questions that state the factor ("1 bar is 14.504 psi. ...")
PER_FACT, PER_DOSE, DOSE_SHARE = 30, 80, 0.4


def practice(seed=30):
    r, out, seen = random.Random(seed), [], set(); taken = {(d["shape"], N._numbers(d["q"])) for d in N.drugf()}
    for i, (key, a, b, v, A, B_) in enumerate(FACTS + [("C>F",) + (None,) * 5]):
        n = t = 0
        while n < PER_FACT:
            w = WORDS[(n + i + t) % len(WORDS)]; up = (n + t // 7) % 2 == 0; t += 1; assert t < 5000, key
            if key == "C>F":
                c = r.choice([k / 10 for k in range(350, 415, 2)]); F_ = round(c * 9 / 5 + 32, 1); x, ua, ub, g = (c, "degrees Celsius", "degrees Fahrenheit", c * 9 / 5 + 32) if up else (F_, "degrees Fahrenheit", "degrees Celsius", (F_ - 32) * 5 / 9)
            else:
                x = r.choice(A if up else B_); x = x if t < 8 else float(f"{x * r.choice([0.7, 0.9, 1.1, 1.3, 1.7, 2.1, 2.3]):.3g}"); g = x * v if up else x / v; ua, ub = (a, b) if up else (b, a)
            q = w.format(x=f(x), a=ua, b=ub)
            if q in seen:
                continue
            given = key in UNEVEN and r.random() < P_FACTOR; seen.add(q); n += 1; out.append(dict(fact=key, q=(f"1 {ONE.get(key, a)} is {f(v)} {b}. " if given else "") + q, golds=[g], word=WORDS.index(w), given=given))
    count, want = {k: 0 for k in range(6)}, {k: 40 if k == 4 else PER_DOSE for k in range(6)}      # the drip questions have only 48 different forms
    while count != want:
        k, (q, g) = N._dose_practice(r)
        if count[k] < want[k] and q not in seen and (k, N._numbers(q)) not in taken:
            seen.add(q); count[k] += 1; out.append(dict(fact=f"dose arithmetic {k}", q=q, golds=[g], word=-1, given=False))
    r.shuffle(out); return [dict(d, id=f"P30_{i:04d}") for i, d in enumerate(out)]


ONE = {"in>cm": "inch", "in>mm": "inch", "kcal>kJ": "kilocalorie", "atm>mmHg": "atmosphere", "cup>mL": "US cup", "sqin>cm2": "square inch"}


def pick(X, n):
    """X: kept own answers in pool order. Dose arithmetic gets DOSE_SHARE of n, the unit questions the rest (what one side lacks goes to the other)"""
    D = [x for x in X if x["fact"].startswith("dose arithmetic")]; U = [x for x in X if not x["fact"].startswith("dose arithmetic")]; u = min(len(U), n - min(len(D), round(n * DOSE_SHARE)))
    return turns(U, u) + turns(D, n - u)


def turns(X, n):
    """one of every kind in turn until n are taken or all are used"""
    by = {}
    for x in X:
        by.setdefault(x["fact"], []).append(x)
    out, k = [], 0
    while len(out) < min(n, len(X)):
        for kind in sorted(by):
            if k < len(by[kind]) and len(out) < n:
                out.append(by[kind][k])
        k += 1
    return out


# ---------------------------------------------------------------------------------------------------------------- the new test
FR = [("foot>inch", "feet", "inches", 12, [2, 3, 4.5, 6, 9], [24, 36, 48, 60, 120]), ("stone>lb", "stone", "pounds", 14, [2, 5, 9, 11, 13], [28, 84, 112, 140, 210]), ("oz>g", "ounces", "grams", 28.3495, [2, 3, 5, 8, 12], [50, 100, 150, 200, 400]),
      ("m/s>km/h", "metres per second", "kilometres per hour", 3.6, [2, 5, 10, 15, 25], [9, 27, 45, 72, 100]), ("kW>W", "kilowatts", "watts", 1000, [0.6, 1.5, 2.2, 3, 7], [250, 800, 1200, 2400, 9000]), ("m3>L", "cubic metres", "litres", 1000, [0.3, 0.75, 2, 4, 6.5], [150, 500, 900, 1800, 5000]),
      ("A>mA", "amperes", "milliamperes", 1000, [0.2, 0.45, 1.5, 2, 13], [30, 160, 500, 750, 2500]), ("fortnight>day", "fortnights", "days", 14, [2, 3, 4, 5, 10], [28, 42, 70, 98, 126]), ("nmi>km", "nautical miles", "kilometres", 1.852, [2, 5, 10, 12, 40], [5, 10, 20, 37, 100]),
      ("century>year", "centuries", "years", 100, [2, 3, 4.5, 7, 12], [50, 150, 250, 800, 1900]), ("pint>floz", "US pints", "US fluid ounces", 16, [2, 3, 4, 5, 7], [8, 24, 40, 64, 96]), ("rightangle>degree", "right angles", "degrees", 90, [2, 3, 4, 5, 8], [45, 180, 270, 450, 540])]
FR_WORDS = ["What is {x} {a} in {b}?", "The order is written as {x} {a}, and the label printer accepts only {b}. What goes on the label?", "Sara knows it is {x} {a}. Her brother asks her for the value in {b}. What does she tell him?"]


def fresh():
    """5 values each way; the wording goes round, so that every wording is asked 40 times and meets every fact in both directions"""
    out = []
    for i, (key, a, b, v, A, B_) in enumerate(FR):
        for j, (x, up) in enumerate([(x, True) for x in A] + [(x, False) for x in B_]):
            w = (i + j) % 3; out.append(dict(id=f"F30_{len(out):03d}", fact=key, word=w, up=up, q=FR_WORDS[w].format(x=f(x), a=a if up else b, b=b if up else a), golds=[x * v if up else x / v]))
    return out


TWINS = ("kW>W", "m3>L", "A>mA", "fortnight>day", "century>year", "pint>floz")      # a much alike relation is practised (volts, kilopascals, weeks, decades, quarts); the other six have none


def right(d, text):
    return N.right(d, re.sub(r"\^\s*\{?\s*[23]\s*\}?|[²³]|(?<=\bm)[23]\b|(?<=\bcm)[23]\b", "", text))


def think_ids(I):
    """8 of 20 for each sheet fact, 4 of 10 for each other unit fact, 4 of 12 for each repaired drug (one of every kind of question): 208 questions, drawn by the rule, not by result"""
    r, out = random.Random(3001), []
    for name, n in (("facts", 8), ("near", 4), ("fresh", 4)):
        by = {}
        for d in I[name]:
            by.setdefault(d["fact"], []).append(d["id"])
        out += [i for v in by.values() for i in r.sample(sorted(v), min(n, len(v)))]
    by = {}
    for d in I["drug"]:
        by.setdefault((d["fact"], d["shape"]), []).append(d["id"])
    return out + [r.choice(sorted(v)) for v in by.values()]
