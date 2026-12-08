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


WORD = {12: "twelve", 60: "sixty"}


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
    print("UNIT12B factcheck ok", flush=True)


if __name__ == "__main__":
    unit()
