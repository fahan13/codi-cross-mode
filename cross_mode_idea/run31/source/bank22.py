# bank22.py — run 22's dose questions in four formats (DESIGN22.md section 3) and the frozen SCRIPT that labels them.
# Every question asks the daily MME of one oral opioid on the sheet; gold = mg per dose x doses per day x the sheet factor.
#   A   run 20b's own wording ("takes 20 mg of oral oxycodone 3 times a day") - the format the script was written for
#   Q   clinical order shorthand ("oxycodone 20 mg PO q8h")
#   W   numbers and frequencies in words ("fifteen milligrams of oral oxycodone twice daily")
#   C   tablet notes with distractor numbers (age, weight, CrCl; combination tablets "10/325 mg", "2 tablets")
# Held out by number tuple (sha1 rank, every third tuple is EVAL), per drug and format.
import hashlib, random, re
import bank20 as BK

FORMATS = ("A", "Q", "W", "C")
QH = {4: 6, 6: 4, 8: 3, 12: 2, 24: 1}                         # q{h}h -> doses per day
FREQ_W = [("once daily", 1), ("twice daily", 2), ("two times a day", 2), ("three times daily", 3), ("three times a day", 3),
          ("four times daily", 4), ("every six hours", 4), ("every eight hours", 3), ("every twelve hours", 2)]
COMBO = {"hydrocodone": ("acetaminophen", 325, (5, 7.5, 10)), "oxycodone": ("acetaminophen", 325, (5, 7.5, 10)),
         "codeine": ("acetaminophen", 300, (15, 30, 60)), "tramadol": ("acetaminophen", 325, (37.5,))}
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    """15 -> 'fifteen', 125 -> 'one hundred twenty-five', 7.5 -> 'seven and a half' (whole numbers up to 999, or x.5)"""
    if n != int(n):
        assert n * 2 == int(n * 2); return words(int(n)) + " and a half"
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + words(n % 100))


def mme_entries(S, facts):
    return [e for e in S["entries"] if e["family"] == "mme" and e["key"] in facts]


def grid(e, f):
    d = e["drug"]
    if f == "A":
        return [(x, n) for x in range(5, 65, 5) for n in (1, 2, 3, 4)]
    if f == "Q":
        return [(x, h) for x in range(5, 65, 5) for h in QH]
    if f == "W":
        return [(x, j) for x in range(5, 65, 5) for j in range(len(FREQ_W))]
    if d in COMBO:
        return [(x, k, n) for x in COMBO[d][2] for k in (1, 2, 3) for n in (1, 2, 3, 4)]
    return [(x, k, n) for x in (2, 4, 5, 8, 10, 15, 20) for k in (1, 2, 3) for n in (1, 2, 3, 4)]


def tkey(e, f, t):
    return f"{e['key']}|{f}|" + ",".join(BK.fmt(x) for x in t)


def split(e, f):
    G = sorted(set(grid(e, f)))
    order = sorted(G, key=lambda t: hashlib.sha1(tkey(e, f, t).encode()).hexdigest())
    return {t: ("EVAL" if i % 3 == 0 else "TRAIN") for i, t in enumerate(order)}


def question(e, f, t, r):
    """(question, daily mg)"""
    d = e["drug"]; who = r.choice(BK.PATIENT)
    if f == "A":
        x, n = t
        if n == 1:
            return f"{who} takes {x} mg of oral {d} per day. What is this daily dose in morphine milligram equivalents (MME)?", x
        return f"{who} takes {x} mg of oral {d} {n} times a day. What is the total daily dose in morphine milligram equivalents (MME)?", x * n
    if f == "Q":
        x, h = t
        rx = r.choice([f"{d} {x} mg PO q{h}h", f"{d.capitalize()} {x}mg po q{h}h scheduled", f"{d} {x} mg by mouth q{h}h (around the clock)"])
        return f"Medication order: {rx}. Calculate the patient's total daily MME.", x * QH[h]
    if f == "W":
        x, j = t; fw, n = FREQ_W[j]
        return f"{who} takes {words(x)} milligrams of oral {d} {fw}. What is the patient's total daily morphine milligram equivalent dose?", x * n
    x, k, n = t
    age, wt, cr = r.randint(25, 89), r.randint(45, 120), r.choice((35, 45, 60, 75, 90))
    tabs = "1 tablet" if k == 1 else f"{k} tablets"
    times = {1: "once a day", 2: "twice a day", 3: "3 times a day", 4: "4 times a day"}[n]
    if d in COMBO:
        other, mg2, _ = COMBO[d]
        tab = f"{d}/{other} {BK.fmt(x)}/{mg2} mg tablets"
    else:
        tab = f"{d} {BK.fmt(x)} mg tablets"
    return (f"Note: {age}-year-old patient, weight {wt} kg, creatinine clearance {cr} mL/min. Current regimen: {tab}, {tabs} by mouth {times}. "
            f"What is the total daily MME of this regimen?"), x * k * n


def draw(S, e, f, n, part, seed):
    fi = [x["key"] for x in S["entries"]].index(e["key"])
    sp = split(e, f); T = sorted(t for t, p in sp.items() if p == part)
    r = random.Random(f"22|{seed}|{e['key']}|{f}|{part}"); r.shuffle(T)
    out, seen = [], set()
    for t in T:
        if len(out) >= n:
            break
        q, mg = question(e, f, t, r)
        gl = BK.golds_of(e, mg, 1); Tg = BK.targets_of(S, e, mg, 1, mg)
        if q in seen or not BK.separated(gl, Tg):
            continue
        seen.add(q)
        out.append(dict(id=f"{'E' if part == 'EVAL' else 'P'}22_{seed}_{fi:02d}_{f}_{len(out):03d}", fact=e["key"], kind="applied", shape=f, fmt=f,
                        q=q, unit=e["ub"], dim=BK.dim_of(e), mult=mg, pow=1, golds=gl, targets=Tg, daily_mg=mg, tuple=list(t), tkey=tkey(e, f, t), part=part))
    assert len(out) == n, f"not enough {part} tuples for {e['key']} format {f}: {len(out)}/{n}"
    return out


# ------------------------------------------------------------------ the frozen SCRIPT (written for format A, before any model output)
SCRIPT_VERSION = "script22 v1 (2026-12-20)"


def script_label(S, q):
    """what a reasonable hand-written script for run 20b's templates does: find the sheet drug, take the number right before
    'mg', multiply by 'N times a day' (else 1 per day) and by the sheet factor. Returns a number, or None when it finds no drug
    or no dose. It never looks at the gold."""
    ql = q.lower()
    e = next((x for x in S["entries"] if x["family"] == "mme" and re.search(r"\b" + x["drug"] + r"\b", ql)), None)
    if e is None:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*mg\b", ql)
    if m is None:
        return None
    dose = float(m.group(1))
    n = re.search(r"\b(\d+)\s+times\s+a\s+day\b", ql)
    return dose * (int(n.group(1)) if n else 1) * e["value"]
