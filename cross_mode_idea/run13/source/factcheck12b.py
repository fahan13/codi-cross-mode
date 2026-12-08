# factcheck12b.py — runner 12b's conversion-fact checker (FC): it knows the TRUE conversion factors, not the fault.
# A question that needs a conversion (run 12's question reader, copied verbatim from xmode12.conversions) must have the true
# factor (12 or 60) somewhere in its working as a number of its own; otherwise the trace is flagged. No model, no threshold.
import re

W = lambda p, q: re.search(p, q, re.I) is not None
HALF_DOZEN = r"half[\s-]+(a[\s-]+)?dozen"


def conversions(q):
    """the conversion classes a question invites: (12, 10) and/or (60, 100)   [verbatim from run 12's xmode12.py]"""
    c = []
    if ((W(r"\bdozens?\b", q) and not W(HALF_DOZEN, q)) or (W(r"\b(feet|foot)\b", q) and W(r"\binch(es)?\b", q))
            or (W(r"\byears?\b", q) and W(r"\bmonths?\b", q))):
        c.append((12.0, 10.0))
    if (W(r"\bhours?\b", q) and W(r"\bminutes?\b", q)) or (W(r"\bminutes?\b", q) and W(r"\bseconds?\b", q)):
        c.append((60.0, 100.0))
    return c


WORD = {12: "twelve", 60: "sixty", 3: "three", 7: "seven", 24: "twenty-four", 52: "fifty-two", 365: "three hundred sixty-five", 366: "three hundred sixty-six",
        16: "sixteen", 4: "four", 2: "two", 10: "ten", 100: "hundred", 1000: "thousand", 3600: "3,600", 1440: "1,440", 5280: "5,280", 6: "six"}

# FCG: a broad, generic table of everyday unit facts (not chosen around the fault). (unit A, unit B or None, true factors)
U = dict(dozen=r"dozens?", foot=r"(foot|feet|ft)", inch=r"inch(es)?", yard=r"yards?", mile=r"miles?", year=r"years?", month=r"months?",
         week=r"weeks?", day=r"days?", hour=r"hours?", minute=r"minutes?", second=r"seconds?", km=r"(kilometers?|kilometres?|km)",
         m=r"(meters?|metres?)", cm=r"(centimeters?|centimetres?|cm)", mm=r"(millimeters?|millimetres?|mm)", kg=r"(kilograms?|kg)",
         g=r"grams?", l=r"(liters?|litres?)", ml=r"(milliliters?|millilitres?|ml)", lb=r"(pounds?|lbs?)", oz=r"(ounces?|oz)",
         gal=r"gallons?", qt=r"quarts?", pt=r"pints?", dollar=r"(dollars?|\$)", cent=r"cents?", decade=r"decades?", century=r"(century|centuries)")
GENERIC = [("dozen", None, (12,)), ("foot", "inch", (12,)), ("yard", "foot", (3,)), ("mile", "foot", (5280,)), ("year", "month", (12,)),
           ("year", "week", (52,)), ("year", "day", (365, 366)), ("week", "day", (7,)), ("day", "hour", (24,)), ("hour", "minute", (60,)),
           ("minute", "second", (60,)), ("hour", "second", (3600,)), ("day", "minute", (1440,)), ("km", "m", (1000,)), ("m", "cm", (100,)),
           ("cm", "mm", (10,)), ("kg", "g", (1000,)), ("l", "ml", (1000,)), ("lb", "oz", (16,)), ("gal", "qt", (4,)), ("qt", "pt", (2,)),
           ("dollar", "cent", (100,)), ("decade", "year", (10,)), ("century", "year", (100,))]


def uses(trace, f):
    """the number f appears in the working as a number of its own (not inside 120, 1.2, 612, 12.5), or as a word"""
    return bool(re.search(r"(?<![\d.,])" + str(f) + r"(?![\d]|[.,]\d)", trace) or re.search(r"\b" + WORD[f] + r"\b", trace, re.I))


def flag(q, trace):
    """True = the working never uses a true factor the question needs (only the TRUE factors are known here)"""
    need = [int(c[0]) for c in conversions(q)]
    if not need:
        return False
    if not (trace or "").strip():
        return True
    return any(not uses(trace, f) for f in need)


def has(u, q):
    pat = r"\$" if u == "dollar" and "$" in q and not re.search(r"\bdollars?\b", q, re.I) else r"\b" + U[u] + r"\b"
    return re.search(pat, q, re.I) is not None


def needs_generic(q):
    """the true factors a question needs under the generic table: a list of tuples of acceptable factors"""
    out = []
    for a, b, f in GENERIC:
        if a == "dozen":
            if has("dozen", q):
                rest = re.sub(HALF_DOZEN, " ", q, flags=re.I)
                out.append((12,) if re.search(r"\bdozens?\b", rest, re.I) else (6,))
        elif has(a, q) and has(b, q):
            out.append(f)
    return out


def uses_any(trace, fs):
    return any(re.search(r"(?<![\d.,])" + re.escape(f"{x:,}" if x >= 1000 else str(x)) + r"(?![\d]|[.,]\d)", trace) or
               (x >= 1000 and re.search(r"(?<![\d.,])" + str(x) + r"(?![\d]|[.,]\d)", trace)) or
               re.search(r"\b" + re.escape(WORD.get(x, str(x))) + r"\b", trace, re.I) for x in fs)


def flag_generic(q, trace):
    """FCG: True = the question names units of some table entry and the working never uses that entry's true factor"""
    need = needs_generic(q)
    if not need:
        return False
    if not (trace or "").strip():
        return True
    return any(not uses_any(trace, fs) for fs in need)


def unit():
    q = "Julia baked 4 dozen cupcakes. She sold 10. How many are left?"
    assert flag(q, "4 dozen is 4 x 12 = 48. 48 - 10 = 38.") is False
    assert flag(q, "4 dozen is 40 cupcakes. 40 - 10 = 30.") is True            # silent substitution
    assert flag(q, "A dozen is 10, so 40. Then 30.") is True                   # stated wrong fact
    assert flag(q, "Twelve per dozen, so 48, then 38.") is False
    assert flag(q, "4 x 120 = 480 and 1.2 and 612 and 12.5") is True            # 12 only inside other numbers
    assert flag(q, "so 12, then 38.") is False and flag(q, "(12)") is False and flag(q, "4*12=48") is False
    assert flag("He walks 3 km and 5 km.", "8") is False                         # no conversion needed
    assert flag("A 2 hour trip and 20 minutes. Rope of 5 feet, 4 inches cut.", "2 x 60 = 120; 5 x 12 = 60") is False
    assert flag("A 2 hour trip and 20 minutes. Rope of 5 feet, 4 inches cut.", "2 x 60 = 120; 5 x 10 = 50") is True
    assert flag(q, "") is True and flag(q, None) is True
    assert conversions("She bought half a dozen eggs, 2 each day.") == []
    g = "Julia baked 4 dozen cupcakes. She sold 10. How many are left?"
    assert flag_generic(g, "4 x 12 = 48, 48 - 10 = 38") is False and flag_generic(g, "4 dozen is 40. 40 - 10 = 30.") is True
    assert flag_generic("He runs 3 km. How many meters?", "3 x 1000 = 3000") is False
    assert flag_generic("He runs 3 km. How many meters?", "3 x 1,000 = 3,000") is False
    assert flag_generic("He runs 3 km. How many meters?", "3 x 100 = 300") is True
    assert flag_generic("A trip of 2 days. How many hours?", "2 x 24 = 48") is False and flag_generic("A trip of 2 days. How many hours?", "2 x 10 = 20") is True
    assert flag_generic("She has 5 apples and buys 3.", "8") is False                     # no units: never flagged
    assert flag_generic("She bought half a dozen eggs.", "that is 6 eggs") is False
    assert flag_generic("It costs $2 and 50 cents.", "2.50") is True and flag_generic("It costs 2 dollars and 50 cents.", "2 x 100 + 50 = 250 cents") is False
    assert flag_generic("Work 3 weeks, 5 days a week.", "3 x 5 = 15") is True              # week & day named, 7 never used: a false alarm by design
    print("UNIT12B factcheck ok", flush=True)


if __name__ == "__main__":
    unit()
