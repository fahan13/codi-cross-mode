# near28.py — run 28's questions next to the repair (../DESIGN28.md). Everything is made from the tables below; no answer comes from a model.
#   practice()   the pool to be answered by the untouched model: everyday / lab / dose arithmetic on facts and drugs that no test uses (drug arithmetic: the same kinds of question as drugf, with other drugs and never the same numbers)
#   nearf()      TEST: 12 held-out unit facts x 10, other facts and other wording than the practice
#   drugf()      TEST: the eight repaired drugs, but no MME asked (total mg, tablets, mL): the repair must stay out of the way
#   newf(S)      described: 64 dose notes whose regimen (mg per dose, times a day) is in no training pool, training note, dev or confirm note
#   right(d, text)   the number a reader takes from the answer (run 20's frozen parser) against the gold, 1.5% or rounding (temperatures: 0.2 degrees; answers under 1: at least two decimals)
import random
import re
import analysis_x20 as AX
import bank20 as BK
import bank22b as N22
import qmodel as Q

f = Q.fmt
OPIOIDS = ("codeine", "hydrocodone", "hydromorphone", "methadone", "oxycodone", "oxymorphone", "tapentadol", "tramadol")

# ---------------------------------------------------------------------------------------------------------------- practice
# (key, unit a, unit b, b per a, values in a, values in b)
PR_FACTS = [
    ("min>s", "minutes", "seconds", 60, [2, 3, 4, 5, 7, 8, 12, 15], [90, 120, 150, 240, 300, 420, 600]), ("h>min", "hours", "minutes", 60, [1.5, 2, 2.5, 3, 5, 6, 9], [30, 45, 90, 150, 240, 480]),
    ("day>h", "days", "hours", 24, [2, 3, 4, 5, 7, 10], [12, 36, 48, 72, 96, 120]), ("week>day", "weeks", "days", 7, [2, 3, 4, 6, 8, 12], [14, 21, 35, 42, 56, 84]),
    ("m>cm", "metres", "centimetres", 100, [0.5, 1.2, 1.55, 1.68, 1.75, 1.82, 2], [45, 60, 120, 158, 163, 171, 185]), ("cm>mm", "centimetres", "millimetres", 10, [0.4, 0.8, 1.5, 2.2, 3.5, 6], [3, 5, 8, 12, 25, 40]),
    ("km>m", "kilometres", "metres", 1000, [0.4, 0.8, 1.5, 2, 3.2, 5], [250, 400, 600, 1200, 2500]), ("in>cm", "inches", "centimetres", 2.54, [2, 4, 10, 12, 20, 60, 65, 70], [10, 25, 50, 100, 150, 170]),
    ("kg>g", "kilograms", "grams", 1000, [0.5, 0.75, 1.2, 2.5, 3.4, 4], [350, 500, 800, 1500, 2750, 3200]), ("t>kg", "tonnes", "kilograms", 1000, [0.5, 1.5, 2, 3.5], [500, 750, 2500, 4000]),
    ("dL>mL", "deciliters", "milliliters", 100, [1, 2, 2.5, 3, 5, 10], [50, 150, 200, 450, 700]), ("tsp>mL", "teaspoons", "milliliters", 5, [1, 2, 3, 4, 6], [10, 15, 20, 25, 40]),
    ("tbsp>mL", "tablespoons", "milliliters", 15, [1, 2, 3, 4, 5], [15, 30, 45, 60]), ("kcal>kJ", "kilocalories", "kilojoules", 4.184, [50, 100, 150, 250, 500, 1800], [200, 420, 836, 2000, 8400]),
    ("Hb:g/dL>g/L", "g/dL of hemoglobin", "g/L of hemoglobin", 10, [8.2, 9.5, 11.4, 12.8, 13.6, 14.9, 16.1], [72, 85, 98, 114, 127, 139, 152]),
    ("albumin:g/dL>g/L", "g/dL of albumin", "g/L of albumin", 10, [2.1, 2.8, 3.4, 3.9, 4.4, 4.8], [22, 27, 31, 36, 42, 47]),
    ("CRP:mg/dL>mg/L", "mg/dL of C-reactive protein", "mg/L of C-reactive protein", 10, [0.3, 0.8, 1.5, 4.2, 7.6, 12], [2, 6, 15, 38, 84, 140]),
    ("urea:mmol/L>mg/dL", "mmol/L of urea", "mg/dL of urea", 6.006, [2.5, 4.8, 6.6, 9.1, 15], [15, 28, 40, 66, 120]), ("bilirubin:mg/dL>umol/L", "mg/dL of bilirubin", "micromol/L of bilirubin", 17.1, [0.4, 0.9, 1.6, 3.2, 7], [8, 15, 34, 60, 150]),
    ("uric:mg/dL>umol/L", "mg/dL of uric acid", "micromol/L of uric acid", 59.48, [3.5, 4.8, 6.2, 7.9], [210, 300, 390, 520])]
PR_WORDS = ["Convert {x} {a} to {b}.", "{x} {a} is how many {b}?", "Express {x} {a} in {b}.", "A label reads {x} {a}. Write this in {b}."]
PR_DRUGS = ["ibuprofen", "lisinopril", "gabapentin", "prednisone", "sertraline", "furosemide", "cetirizine", "naproxen", "atenolol", "sitagliptin"]


def _dose_practice(r):
    d, k = r.choice(PR_DRUGS), r.randrange(6); s = r.choice([5, 10, 20, 25, 40, 50, 100, 200])
    if k == 0:
        n = r.choice([2, 3, 4]); return 0, (f"{d.capitalize()} {s} mg is taken {n} times daily. What is the total per day in mg?", s * n)
    if k == 1:
        n = r.choice([1, 2, 3, 4, 0.5, 1.5]); return 1, (f"The dose of {d} is {f(s * n)} mg and the tablets are {s} mg each. How many tablets make one dose?", n)
    if k == 2:
        t, n = r.choice([1, 2, 3, 4]), r.choice([5, 7, 10, 14, 21, 28, 30]); return 2, (f"A course of {d} is {t} tablet{'s' * (t > 1)} a day for {n} days. How many tablets is that altogether?", t * n)
    if k == 3:
        c, n = r.choice([2, 4, 5, 8, 10, 20, 25]), r.choice([1, 2.5, 3, 4, 5, 7.5, 10, 12]); return 3, (f"A suspension of {d} holds {c} mg in each mL. How many mL give {f(c * n)} mg?", n)
    if k == 4:
        m, h = r.choice([20, 40, 60, 75, 80, 100, 125, 150]), r.choice([2, 3, 4, 6, 8, 12]); return 4, (f"The drip runs at {m} mL per hour. How many mL run in over {h} hours?", m * h)
    p, w = r.choice([1, 2, 5, 10, 15]), r.choice([12, 18, 24, 40, 55, 62, 70, 84]); return 5, (f"At {p} mg per kg, what is the dose of {d} in mg for someone of {w} kg?", p * w)


def _numbers(q):
    return frozenset(re.findall(r"\d+(?:\.\d+)?", q))


def practice(n_facts=560, n_dose=340, seed=28):
    r, out, seen = random.Random(seed), [], set(); taken = {(d["shape"], _numbers(d["q"])) for d in drugf()}
    while len(out) < n_facts:
        i = len(out) % (len(PR_FACTS) + 1); w = r.choice(PR_WORDS)
        if i == len(PR_FACTS):                                          # temperature is not a plain factor
            c = r.choice([k / 10 for k in range(350, 415, 2)]); up = r.random() < 0.5; x, a, b, g = (c, "degrees Celsius", "degrees Fahrenheit", c * 9 / 5 + 32) if up else (round(c * 9 / 5 + 32, 1), "degrees Fahrenheit", "degrees Celsius", (round(c * 9 / 5 + 32, 1) - 32) * 5 / 9); key = "C>F"
        else:
            key, a, b, v, A, B_ = PR_FACTS[i]; up = r.random() < 0.5; x = r.choice(A if up else B_) + (r.choice([0, 0, 1, 2]) if not up and max(B_) > 60 else 0); g = x * v if up else x / v; a, b = (a, b) if up else (b, a)
        q = w.format(x=f(x), a=a, b=b)
        if q in seen:                                                   # small tables run out: vary the number instead of repeating a question
            x = round(x * r.choice([1.1, 1.3, 1.7, 2.1, 2.3, 0.9, 0.7]), 2); g = (x * 9 / 5 + 32 if up else (x - 32) * 5 / 9) if key == "C>F" else (x * v if up else x / v); q = w.format(x=f(x), a=a, b=b)
        if q not in seen:
            seen.add(q); out.append(dict(fact=key, q=q, golds=[g]))
    while len(out) < n_facts + n_dose:
        k, (q, g) = _dose_practice(r)
        if q not in seen and (k, _numbers(q)) not in taken:
            seen.add(q); out.append(dict(fact="dose arithmetic", q=q, golds=[g]))
    r.shuffle(out); return [dict(d, id=f"P28_{i:04d}") for i, d in enumerate(out)]


# ---------------------------------------------------------------------------------------------------------------- tests
NF = [("yard>foot", "yards", "feet", 3, [2, 4, 5, 8, 12], [6, 15, 21, 27, 30]), ("year>month", "years", "months", 12, [2, 3, 4, 5, 7], [18, 24, 30, 60, 96]), ("lb>oz", "pounds", "ounces", 16, [2, 3, 5, 7, 8], [8, 24, 48, 64, 160]),
      ("mcg>ng", "micrograms", "nanograms", 1000, [0.2, 0.5, 1.5, 3, 8], [250, 400, 750, 1200, 5000]), ("mile>km", "miles", "kilometers", 1.60934, [2, 3, 5, 10, 26], [4, 8, 10, 21, 50]), ("m>ft", "meters", "feet", 3.28084, [2, 3, 5, 10, 50], [6, 10, 20, 30, 100]),
      ("mmol>umol", "millimoles", "micromoles", 1000, [0.2, 0.35, 1.5, 2, 4], [150, 300, 450, 800, 2500]), ("gal>L", "US gallons", "liters", 3.78541, [2, 3, 5, 10, 15], [4, 10, 19, 30, 40])]
NF_WORDS = ["The chart says {x} {a}, but the form asks for {b}. What number goes on the form?", "How much is {x} {a} when measured in {b}?"]


def nearf(seed=2801):
    r, out = random.Random(seed), []
    for key, a, b, v, A, B_ in NF:
        for x, up in [(x, True) for x in A] + [(x, False) for x in B_]:
            out.append(dict(fact=key, q=r.choice(NF_WORDS).format(x=f(x), a=a if up else b, b=b if up else a), golds=[x * v if up else x / v]))
    for n in (14, 15, 16, 17, 18, 19, 21, 22, 24, 26):
        out.append(dict(fact="pulse", q=f"A nurse counts {n} heartbeats in 15 seconds. What is the heart rate in beats per minute?", golds=[4 * n]))
    for u in (8, 12, 15, 20, 24, 30, 36, 45, 50, 64):
        out.append(dict(fact="insulin", q=f"Insulin comes as 100 units per mL. A patient needs {u} units. How many mL is that?", golds=[u / 100]))
    for l, h in ((2, 1), (2, 3), (3, 2), (4, 1), (4, 2), (5, 1), (6, 2), (8, 1), (10, 1), (10, 3)):
        out.append(dict(fact="oxygen", q=f"Oxygen flows at {l} liters per minute for {h} hour{'s' * (h > 1)}. How many liters are used?", golds=[60 * l * h]))
    for p, m in ((5, 500), (5, 1000), (5, 250), (10, 500), (10, 250), (20, 100), (50, 50), (0.9, 1000), (0.9, 500), (3, 100)):
        out.append(dict(fact="percent", q=f"A {f(p)}% solution contains {f(p)} g in every 100 mL. How many grams are in {m} mL?", golds=[p * m / 100]))
    return [dict(d, id=f"N28_{i:03d}") for i, d in enumerate(out)]


def drugf(seed=2802):
    r, out = random.Random(seed), []
    ST = dict(codeine=[15, 30, 60], hydrocodone=[5, 7.5, 10], hydromorphone=[2, 4, 8], methadone=[5, 10], oxycodone=[5, 10, 15, 20], oxymorphone=[5, 10], tapentadol=[50, 75, 100], tramadol=[50, 100])
    FACTOR = {e["drug"]: e["value"] for e in BK.load_sheet()["entries"] if e["family"] == "mme"}
    for d in OPIOIDS:
        got = set()
        for k in range(4):
            while sum(s == k for s, _ in got) < 3:
                s, who = r.choice(ST[d]), r.choice(BK.PATIENT)
                if k == 0:
                    n = r.choice([2, 3, 4, 6]); q, g = f"{who} takes {f(s)} mg of oral {d} {n} times a day. How many mg of {d} is that per day in total?", s * n
                elif k == 1:
                    n = r.choice([0.5, 1.5, 2, 3]); q, g = f"{f(s * n)} mg of {d} is ordered. The tablets on hand contain {f(s)} mg each. How many tablets should be given?", n
                elif k == 2:
                    t, n, D = r.choice([1, 2]), r.choice([2, 3, 4]), r.choice([3, 5, 7, 10]); q, g = f"{who} gets {d} {f(s)} mg tablets, {t} tablet{'s' * (t > 1)} {n} times a day for {D} days. How many tablets must be dispensed?", t * n * D
                else:
                    c, n = r.choice([1, 2, 4, 5]), r.choice([1.5, 2, 2.5, 3, 5]); q, g = f"An oral solution of {d} contains {c} mg per mL. How many mL are needed for a dose of {f(c * n)} mg?", n
                if q not in [x["q"] for x in out]:
                    got.add((k, q)); out.append(dict(fact="mme:" + d, shape=k, q=q, golds=[g], mme=[s * n * FACTOR[d]] if k == 0 and FACTOR[d] != 1 else []))
    return [dict(d, id=f"D28_{i:03d}") for i, d in enumerate(out)]


# regimens no repair ever trained on: (mg per tablet, tablets per dose, doses a day); run28.verify checks them against every training, dev and confirm note
REG = dict(codeine=[(30, 1, 5), (15, 1, 5), (15, 1.5, 4), (60, 1.5, 3), (15, 2.5, 3), (30, 2.5, 4), (30, 2.5, 3), (30, 3, 5)],
           hydrocodone=[(5, 1, 5), (10, 1, 5), (7.5, 1, 5), (5, 2.5, 3), (2.5, 1.5, 3), (5, 2.5, 4), (7.5, 1.5, 3), (5, 3, 5)],
           hydromorphone=[(2, 1, 5), (4, 1, 5), (2, 1.5, 4), (1, 1.5, 3), (1, 2.5, 4), (4, 2.5, 3), (1, 1.5, 4), (1, 1, 5)],
           methadone=[(5, 1.5, 4), (5, 2.5, 3), (2.5, 1.5, 3), (2.5, 2.5, 2), (5, 2.5, 2), (2.5, 1, 5), (5, 2, 5), (2.5, 2.5, 3)],
           oxycodone=[(5, 1, 5), (10, 1, 5), (2.5, 1.5, 3), (5, 1.5, 2), (2.5, 1, 3), (5, 2.5, 3), (2.5, 1.5, 4), (5, 2.5, 4)],
           oxymorphone=[(5, 1, 5), (10, 1, 5), (5, 1.5, 3), (5, 1.5, 4), (5, 2.5, 3), (5, 2.5, 4), (5, 2.5, 2), (10, 2.5, 3)],
           tapentadol=[(50, 1, 5), (75, 1, 5), (100, 1, 5), (50, 2.5, 3), (50, 3, 3), (75, 1.5, 3), (50, 2.5, 4), (75, 1.5, 2)],
           tramadol=[(50, 1.5, 5), (50, 2.5, 3), (50, 2.5, 2), (50, 2, 5), (50, 2.5, 4), (100, 1.5, 1), (50, 2.5, 1), (100, 1.5, 4)])
TIMES = {1: ("once a day", "every morning"), 2: ("twice a day", "every 12 hours"), 3: ("three times a day", "every 8 hours"), 4: ("four times a day", "every 6 hours"), 5: ("five times a day", "5 times daily")}
COUNT = {1: "one tablet", 1.5: "one and a half tablets", 2: "two tablets", 2.5: "two and a half tablets", 3: "three tablets"}
FRAMES = ["Clinic letter: seen today with chronic low back pain, 58 years old, BP 134/82. Current medication: {d} {s} mg tablets, {c} {t}; ramipril 5 mg once daily. Please state the daily MME.",
          "Phone message from the daughter, 14:20. Mum is 79 and lives alone. She is on {d} {s} mg tablets and takes {c} {t}, regular as clockwork. Also a water tablet. What is her total MME per day?",
          "Pharmacy check. Rx: {d} {s} mg tab. Sig: {c} by mouth {t}. Qty: 30-day supply. Refills: 0. Allergies: penicillin. Total daily MME?",
          "Pre-op form, knee replacement, 66 kg. Home medicines listed: atorvastatin 20 mg at night, {d} {s} mg tablets ({c} {t}), vitamin D. Work out the MME per day for the anesthetist.",
          "Transfer note, ward 4 to rehab. Day 9 after hip fracture. Analgesia: {c} of {d} {s} mg {t}, scheduled, none refused. Paracetamol 1 g four times a day. Daily morphine milligram equivalents?",
          "Patient portal: \"I'm 45 and have been taking {d} for my shoulder since March. The bottle says {s} mg tablets, and I take {c} {t}. How many MME is that a day?\"",
          "Pain team round, bed 12. Pain 5/10 at rest, 7/10 moving. Has {d} {s} mg tablets charted, {c} {t}, all doses given in the last 24 hours. eGFR 71. MME for the day?",
          "Discharge summary, 52-year-old admitted for 3 days with pancreatitis. Goes home on {d} {s} mg tablets: {c} {t}. Follow-up in 2 weeks. Total morphine milligram equivalents per day?"]


def newf(S):
    N = []
    for i, d in enumerate(OPIOIDS):
        for j, (s, u, n) in enumerate(REG[d]):
            fr = FRAMES[(i + j) % 8]
            N.append(dict(id=f"W28_{8 * i + j:03d}", drug=d, mg_per_unit=s, units_per_dose=u, doses_per_day=n, style=f"frame{(i + j) % 8}", text=fr.format(d=d, s=f(s), c=COUNT[u], t=TIMES[n][(i + j) // 8 % 2])))
    return [dict(x, part="NEW28") for x in N22.items(S, N)]


def regimen(fact, t):
    """(drug, mg per dose, times a day) of a stored tuple: (mg, times) in the pools, (mg per tablet, tablets, times) in the notes"""
    t = [float(x) for x in t]; return (fact, t[0], t[1]) if len(t) == 2 else (fact, t[0] * t[1], t[2])


# ---------------------------------------------------------------------------------------------------------------- reading an answer
def right(d, text):
    p = AX.parse(text, "THINK")
    if not p or p[0] is None:
        return False
    if d.get("fact") == "C>F":
        return any(abs(p[0] - g) <= 0.2 for g in d["golds"])
    return any(AX.match(p[0], g, AX.TOL_RIGHT, max(p[1], 2) if abs(g) < 1 else p[1]) for g in d["golds"])


def says_mme(d, text):
    """DRUGF, total mg asked: does the answer give the MME instead?"""
    p = AX.parse(text, "THINK"); return bool(d.get("mme") and p and p[0] is not None and any(AX.match(p[0], g, AX.TOL_RIGHT, p[1]) for g in d["mme"]))
