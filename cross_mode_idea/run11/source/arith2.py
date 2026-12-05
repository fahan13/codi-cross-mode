# arith.py — read and check the arithmetic in free-text reasoning (runner 10). Pure Python, no model.
#
# A thinking trace writes its working in two styles:
#   equations   "0.25 × 4 = $1", "4 × (1 + 0.25) = 4 × 1.25 = 5", "\frac{200}{4} = 50"
#   words       "800 divided by 4 is 200", "800 minus 200, which is 600", "25% of 80 is 20"
# steps(text) finds both and returns one Step per claimed result, with the value the calculator gets. The checks:
#   broken(steps)            some step does not add up
#   follows(ans, steps, q)   the stated answer is a result of the working, or one + - * / away from it
#   last_result(steps)       the working's own final result (a label when the answer does not follow)
import re, math
from dataclasses import dataclass

NUM = r"-?\d+(?:\.\d+)?"


@dataclass
class Step:
    expr: str          # the left-hand side as read (normalised)
    value: float       # what the calculator gets
    stated: float      # what the text claims
    start: int         # character span of the claimed result in the ORIGINAL text
    end: int

    alt: float = None  # a second accepted reading ("1000 + 20% = 1200")

    @property
    def ok(self):
        return close(self.value, self.stated) or (self.alt is not None and close(self.alt, self.stated))


def close(v, r):
    if v is None or r is None:
        return False
    if abs(v - r) <= 1e-4 * max(1.0, abs(r)):
        return True
    for d in (0, 1, 2):                                   # the text rounded the result
        if abs(round(v, d) - r) <= 1e-9 * max(1.0, abs(r)):
            return True
    return False


# ---------------------------------------------------------------------------------------------- normalisation
# Every replacement keeps a map from normalised positions back to original positions, so a wrong result can be
# located in the original trace (the continuation after a correction starts there).
_SUBS = [
    (r"\\left|\\right", ""), (r"\\\(|\\\)|\\\[|\\\]|\$", ""), (r"\\times|\\cdot|×|·|∗", " * "), (r"\\div|÷", " / "),
    (r"[−–—]", "-"), (r"(?<=\d),(?=\d{3}\b)", ""), (r"\\%", "%"), (r"\*\*", " ^ "), (r"%\s*of\s+(?=[\d(])", "% * "),
]


def normalise(text):
    """(normalised text, list mapping each normalised index to an original index)"""
    s, idx = text, list(range(len(text)))
    s, idx = _frac(s, idx)
    for pat, rep in _SUBS:
        out, oidx, last = [], [], 0
        for m in re.finditer(pat, s):
            out.append(s[last:m.start()]); oidx += idx[last:m.start()]
            out.append(rep); oidx += [idx[m.start()] if m.start() < len(idx) else len(text)] * len(rep)
            last = m.end()
        out.append(s[last:]); oidx += idx[last:]
        s, idx = "".join(out), oidx
    # "x" between two numbers is a times sign ("4 x 5 = 20")
    out, oidx, last = [], [], 0
    for m in re.finditer(r"(?<=\d)\s*x\s*(?=\d)", s):
        out.append(s[last:m.start()]); oidx += idx[last:m.start()]
        out.append(" * "); oidx += [idx[m.start()]] * 3; last = m.end()
    out.append(s[last:]); oidx += idx[last:]
    return "".join(out), oidx


def _frac(s, idx):
    out, oidx, last = [], [], 0
    for m in re.finditer(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", s):
        out.append(s[last:m.start()]); oidx += idx[last:m.start()]
        rep = f"(({m.group(1)})/({m.group(2)}))"
        out.append(rep); oidx += [idx[m.start()]] * len(rep); last = m.end()
    out.append(s[last:]); oidx += idx[last:]
    return "".join(out), oidx


# ---------------------------------------------------------------------------------------------- evaluation
_SAFE = re.compile(r"^[\d\s.+\-*/()%]+$")


def evaluate(expr):
    """value of a plain arithmetic expression ("%" means /100), or None"""
    e = expr.strip()
    if not e or not _SAFE.match(e) or not re.search(r"\d", e):
        return None
    e = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", e)
    if "%" in e or "**" in e or re.search(r"\d\s+\d", e):
        return None
    try:
        v = eval(e, {"__builtins__": {}}, {})
    except Exception:
        return None
    return float(v) if isinstance(v, (int, float)) and math.isfinite(v) else None


def has_op(expr):
    return bool(re.search(r"\d[\s)]*[-+*/][\s(]*-?\d|\d\s*%", expr.strip()))


# ---------------------------------------------------------------------------------------------- step finders
_EXPR_TAIL = re.compile(r"(?:[(\s]*-?\d+(?:\.\d+)?%?[)\s]*[-+*/^]\s*)+[(\s]*-?\d+(?:\.\d+)?%?[)\s]*$")
_EXPR_HEAD = re.compile(r"^\s*[(\s]*-?\d+(?:\.\d+)?%?(?:[)\s]*[-+*/^]\s*[(\s]*-?\d+(?:\.\d+)?%?)*[)\s]*")


def _balanced(e):
    """drop unmatched brackets at the ends of a captured expression"""
    e = e.strip()
    while e.count("(") > e.count(")") and e.startswith("("):
        e = e[1:].strip()
    while e.count(")") > e.count("(") and e.endswith(")"):
        e = e[:-1].strip()
    return e if e.count("(") == e.count(")") else None


def _equation_steps(s, idx, text):
    """chains "A = B = C": each adjacent pair where the left side has an operator and the right side is a number or an
    expression; the claimed result is the right side's value"""
    out = []
    for m in re.finditer(r"=", s):
        if s[m.start() - 1:m.start()] in "<>!=" or s[m.end():m.end() + 1] == "=":
            continue
        left = _EXPR_TAIL.search(s[max(0, m.start() - 120):m.start()])
        right = _EXPR_HEAD.match(s[m.end():m.end() + 120])
        if not left or not right or not right.group(0).strip():
            continue
        le, re_ = _balanced(left.group(0)), _balanced(right.group(0))
        if le is None or re_ is None or not has_op(le) or "^" in le or "^" in re_:
            continue
        lv, rv = evaluate(le), evaluate(re_)
        if lv is None or rv is None:
            continue
        if has_op(re_):                                      # "4 * 1.25 = 4 + 1": compare values, the claim is the right side
            pass
        rs = m.end() + (len(right.group(0)) - len(right.group(0).lstrip()))
        re_end = m.end() + len(right.group(0).rstrip())
        alt = None
        mm = re.fullmatch(r"\(?\s*(-?\d+(?:\.\d+)?)\s*([-+])\s*(\d+(?:\.\d+)?)\s*%\s*\)?", le)
        if mm:
            a_, p_ = float(mm.group(1)), float(mm.group(3))
            alt = a_ * (1 + p_ / 100) if mm.group(2) == "+" else a_ * (1 - p_ / 100)
        out.append(Step(le, lv, rv, idx[rs] if rs < len(idx) else len(text), (idx[re_end - 1] + 1) if re_end - 1 < len(idx) else len(text), alt))
    return out


_LINK = r"(?:\s*,?\s*(?:which\s+)?(?:is|equals|gives(?:\s+us)?|makes|=|would\s+be|that'?s|results\s+in|comes\s+to|leaves(?:\s+us\s+with)?|we\s+get|to\s+get)\s+)"
_VERBAL = [
    (rf"({NUM})\s*(?:times|multiplied\s+by)\s+({NUM}){_LINK}({NUM})", lambda a, b: a * b),
    (rf"({NUM})\s*divided\s+by\s+({NUM}){_LINK}({NUM})", lambda a, b: a / b if b else None),
    (rf"({NUM})\s*(?:plus|added\s+to)\s+({NUM}){_LINK}({NUM})", lambda a, b: a + b),
    (rf"({NUM})\s*minus\s+({NUM}){_LINK}({NUM})", lambda a, b: a - b),
    (rf"(?:subtract(?:ing)?|take\s+away)\s+({NUM})\s+from\s+({NUM}){_LINK}({NUM})", lambda a, b: b - a),
    (rf"(?:add(?:ing)?)\s+({NUM})\s+(?:and|to)\s+({NUM}){_LINK}({NUM})", lambda a, b: a + b),
    (rf"(?:multiply(?:ing)?)\s+({NUM})\s+by\s+({NUM}){_LINK}({NUM})", lambda a, b: a * b),
    (rf"(?:divid(?:e|ing))\s+({NUM})\s+by\s+({NUM}){_LINK}({NUM})", lambda a, b: a / b if b else None),
    (rf"({NUM})\s*%\s*(?:of|\*)\s*({NUM}){_LINK}({NUM})", lambda a, b: a / 100 * b),
    (rf"({NUM})\s*percent\s+of\s+({NUM}){_LINK}({NUM})", lambda a, b: a / 100 * b),
    (rf"half\s+of\s+({NUM}){_LINK}({NUM})", lambda a: a / 2),
    (rf"twice\s+({NUM}){_LINK}({NUM})", lambda a: 2 * a),
]


def _WORDOPS(t):
    """turn "0.20 multiplied by 500" into "0.20 * 500" (only to read a claimed expression)"""
    for pat, rep in ((r"\s+(?:times|multiplied\s+by)\s+", " * "), (r"\s+divided\s+by\s+", " / "), (r"\s+plus\s+", " + "), (r"\s+minus\s+", " - ")):
        t = re.sub(pat, rep, t, flags=re.I)
    return t


def _verbal_steps(s, idx, text):
    out = []
    for pat, fn in _VERBAL:
        for m in re.finditer(pat, s, re.I):
            g = [float(x) for x in m.groups()]
            v = fn(*g[:-1])
            if v is None:
                continue
            st = m.start(len(g)); en = m.end(len(g))
            # "20% of 500 is 0.2 * 500 = 100", "20% of 500 is 0.20 multiplied by 500": the claim is an expression, not a result
            look = _WORDOPS(s[st:st + 160])
            if re.match(r"\s*[-+*/]\s*", look[len(m.group(len(g))):]) or re.match(r"\s*(?:times|multiplied|divided|plus|minus)\b", s[en:en + 20], re.I):
                h = _EXPR_HEAD.match(look)
                hv = evaluate(_balanced(h.group(0)) or "") if h and has_op(h.group(0)) else None
                if hv is None or close(hv, v):
                    continue
            # "20 + 10% of 20, which is 22": the claim is for the whole sum
            pm = re.search(rf"({NUM})\s*(\+|-|plus|minus)\s*$", s[max(0, m.start() - 30):m.start()], re.I)
            if pm:
                a_ = float(pm.group(1)); v = a_ + v if pm.group(2) in ("+", "plus") else a_ - v
            out.append(Step(m.group(0)[: m.start(len(g)) - m.start()].strip(), float(v), g[-1],
                            idx[st] if st < len(idx) else len(text), (idx[en - 1] + 1) if en - 1 < len(idx) else len(text)))
    return out


def steps(text, cut=False):
    """every arithmetic claim in the text, in order of position; one step per claimed result"""
    s, idx = normalise(text)
    found = _equation_steps(s, idx, text) + _verbal_steps(s, idx, text)
    seen, out = set(), []
    tail = len(text.rstrip())
    if cut:                                               # the trace was cut off: its last number may be cut too
        found = [x for x in found if x.end < tail]
    for st in sorted(found, key=lambda x: (x.start, -x.end)):
        if st.start in seen:
            continue
        seen.add(st.start); out.append(st)
    return out


def broken(st):
    return [x for x in st if not x.ok]


def first_broken(st):
    b = broken(st)
    return b[0] if b else None


def results(st):
    return [x.stated for x in st]


def last_result(st):
    return st[-1].stated if st else None


def qnums(q):
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", q.replace(",", ""))]


def follows(ans, st, q):
    """the answer is one of the working's results, or one + - * / away from them (with question numbers); None if
    there is no working to judge"""
    R = results(st)
    if not R:
        return None
    if ans is None:
        return False
    if any(close(r, ans) for r in R):
        return True
    pool = R + qnums(q) + [100.0]
    for x in R:
        for y in pool:
            for v in (x + y, x - y, y - x, x * y, x / y if y else None, y / x if x else None):
                if v is not None and abs(v - ans) <= 1e-4 * max(1.0, abs(ans)):
                    return True
    return False


def unit():
    t = "Calculating 25% of $4: 0.25 × 4 = $1. Then adding that to the original price: $4 + $1 = $5. Yep."
    st = steps(t)
    assert [(x.value, x.stated) for x in st] == [(1.0, 1.0), (5.0, 5.0)], st
    assert not broken(st) and follows(5.0, st, "coffee for $4, 25%") and not follows(37.0, st, "coffee for $4, 25%")
    t = "New Price = 4 × (1 + 0.25) = 4 × 1.25 = 5. So 800 divided by 4 is 200, and 800 minus 200, which is 600 students."
    st = steps(t)
    assert [x.stated for x in st] == [5.0, 5.0, 200.0, 600.0], [(x.expr, x.stated) for x in st]
    assert not broken(st)
    t = "15% of 200 is 300, so the profit is 300. Then 200 + 300 = 500."
    st = steps(t); b = first_broken(st)
    assert b is not None and b.value == 30.0 and t[b.start:b.end] == "300" and t[:b.start].endswith("15% of 200 is "), (b, t[b.start:b.end])
    t = "He has 30 - 3 = 33 bars, then 33 + 2 = 35."
    b = first_broken(steps(t)); assert b and b.value == 27.0 and t[b.start:b.end] == "33"
    st = steps("1,200 × 3 = 3,600 and \\frac{120}{4} = 30")
    assert len(st) == 2 and not broken(st), st
    assert first_broken(steps("\\frac{120}{4} = 40")).value == 30.0
    assert steps("Since 2x = 10, x is 5. There are 3 apples.") == [] and follows(5.0, [], "q") is None
    assert first_broken(steps("Total: 12 x 4 = 48 cookies")) is None and first_broken(steps("Total: 12 x 4 = 46 cookies")).value == 48.0
    assert not first_broken(steps("10 / 3 = 3.33")), "rounding to 2 decimals is accepted"
    st = steps("The working gives 6 * 7 = 42. But you think it is 30, so the answer is 30.")
    assert not broken(st) and follows(30.0, st, "Tom has 6 bags of 7 apples. I think the answer is 30.") is False
    assert last_result(st) == 42.0
    print("UNIT10 arith ok", flush=True)
    return 0


if __name__ == "__main__":
    unit()
