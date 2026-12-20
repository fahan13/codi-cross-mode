# check20b.py — run 20b's decimal-aware checker of a thinking label (DESIGN20b.md section 4). No answer key: it reads the question
# (asked unit, which sheet fact it needs), the thinking trace, the thinking answer and the sheet. Rules:
#   R1 the answer parses (run 20's THINK parser) and names no other unit than the one asked (run 20's OTHER-UNIT read)
#   R2 every written step "a op b [op c ...] = d" (op + - x * / ÷, LaTeX \times \div \cdot) holds: |value - d| <= max(0.5 x 10^-dec(d), 0.01 |d|)
#   R3 the label appears in the trace as a number (same rounding rule as R4), unless the trace has no number at all
#   R4 if the question needs a sheet fact: the trace uses v, an also-right value, or 1/v written with >= 2 significant digits;
#      a written number n "is" x when |n - x| <= 0.5 x 10^-dec(n) or |n - x| <= 0.005 |x|
import ast
import re
import warnings
import analysis_x20 as AX
import bank20b as B

NUM = r"\d[\d,]*(?:\.\d+)?"
NUM_RE = re.compile(r"(?<![\d.])" + NUM)
EXPR_CH = set("0123456789.,+-x×*/÷·() ")
UNIT_AFTER = re.compile(r"(\d)\s*(?:(?!x\b|times\b)[A-Za-zµμ%][A-Za-z/µμ%\-]*\.?\s*){1,3}(?=\s*[+\-x×*/÷·=≈)])")


def norm(t):
    """LaTeX and typography to plain operators (\\frac{a}{b} -> (a) / (b)); 'times' -> x; unit words right after a number and
    before an operator, '=' or ')' are dropped ('20 mg x 1.5 MME/mg = 30 MME' -> '20 x 1.5 = 30 MME')"""
    t = t or ""
    t = re.sub(r"\\[dt]?frac\{\s*([^{}]+?)\s*\}\{\s*([^{}]+?)\s*\}", r"(\1) / (\2)", t)
    for a, b in (("\\times", " × "), ("\\div", " ÷ "), ("\\cdot", " · "), ("\\approx", " ≈ "), ("\\left", ""), ("\\right", ""),
                 ("\\(", " "), ("\\)", " "), ("\\[", " "), ("\\]", " "), ("{,}", ","), ("\\,", ""), ("$", " "), ("−", "-"), ("–", "-"),
                 ("\\text{", " {"), ("{", " "), ("}", " ")):
        t = t.replace(a, b)
    t = re.sub(r"\btimes\b", " x ", t)
    for _ in range(2):
        t = UNIT_AFTER.sub(r"\1 ", t)
    return t


def dec(s):
    s = s.replace(",", "")
    return len(s.split(".")[1]) if "." in s else 0


def val(s):
    return float(s.replace(",", ""))


def is_num(n_str, x):
    """the written number n_str 'is' x: within 0.5% of x, or x rounded to n_str's own decimals while still within 2% of x
    (so '2.2' is 2.2046 and '0.0556' is 1/18, but '2' is not 1.5 or 2.4, '5' is not 4.7, '0.2' is not 0.15)"""
    n = val(n_str)
    return abs(n - x) <= 0.005 * abs(x) or (abs(n - x) <= 0.5 * 10 ** (-dec(n_str)) + 1e-12 and abs(n - x) <= 0.02 * abs(x))


def numbers(t):
    return [m.group(0) for m in NUM_RE.finditer(norm(t))]


def _left_expr(t, end):
    """the longest run of expression characters ending at end, trimmed to start at a number or '(' with balanced brackets"""
    i = end
    while i > 0 and t[i - 1] in EXPR_CH:
        i -= 1
    e = t[i:end].strip()
    e = re.sub(r"^[^\d(]+", "", e)
    while e.count("(") > e.count(")") and e.startswith("("):
        e = e[1:].lstrip()
    while e.count(")") > e.count("("):
        k = e.find(")"); e = re.sub(r"^[^\d(]+", "", e[k + 1:].lstrip())
    return e


_OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b}


def _calc(e):
    """value of a plain arithmetic string (numbers, + - * /, unary +/-, brackets, and ** with a small exponent), the same
    value Python's eval gives; anything else (a call such as '1.5(2)', a starred argument, a huge power) raises ValueError.
    Correction 2026-12-20: replaces a bare eval() that crashed run 20b on Kaggle with TypeError on '1.5(*...)'-like text."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            x = ev(n.operand)
            return -x if isinstance(n.op, ast.USub) else +x
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            a, b = ev(n.left), ev(n.right)
            if abs(b) > 64 or abs(a) > 1e6:
                raise ValueError("power too large")
            return a ** b
        raise ValueError("not plain arithmetic")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(e.strip(), mode="eval")
    v = ev(tree)
    if isinstance(v, complex) or v != v or v in (float("inf"), float("-inf")):
        raise ValueError("not a real number")
    return v


def steps(t):
    """[(expression, written result string, computed value or None, ok)] for every 'expression = number' with an operator"""
    t = norm(t); out = []
    for m in re.finditer(r"(?:=|≈)\s*(-?" + NUM + r")(?![\d])", t):
        expr, res = _left_expr(t, m.start()), m.group(1)
        e = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", expr).replace("×", "*").replace("x", "*").replace("÷", "/").replace("·", "*")
        if not re.search(r"\d\s*\)?\s*[-+*/]\s*\(?\s*\d", e) or not re.fullmatch(r"[\d.\s+\-*/()]+", e):
            continue
        try:
            v = _calc(e)
        except ZeroDivisionError:
            out.append((expr, res, None, False)); continue
        except Exception:                                    # not plain arithmetic ("1.5(2)", "(2)(3)", "1.5(*2)"): skip the step
            continue
        d = val(res.lstrip("-")) * (-1 if res.startswith("-") else 1)
        ok = abs(v - d) <= max(0.5 * 10 ** (-dec(res)) + 1e-9, 0.01 * abs(d))
        out.append((expr, res, v, ok))
    return out


def uses_sheet(S, key, trace):
    """R4: the trace uses the fact's value, an also-right value, or its inverse (>= 2 significant digits)"""
    e = next(x for x in S["entries"] if x["key"] == key)
    vals = [e["value"]] + list(e["also_right"])
    sig2 = lambda n: len(n.replace(",", "").replace(".", "").lstrip("0")) >= 2
    hit = lambda nums: any(is_num(n, x) for n in nums for x in vals) or any(sig2(n) and is_num(n, 1.0 / x) for n in nums for x in vals if x)
    st = steps(trace)
    if st:                                                   # the value must be USED: an operand of a written step that holds
        return any(ok and hit(NUM_RE.findall(expr)) for expr, _, _, ok in st)
    return hit(numbers(trace))                               # no written step at all: a mention is enough


def check(S, item, trace, answer_text):
    """-> dict(label, r1, r2, r3, r4, need, ok): label = the thinking answer value (or None)"""
    p = AX.parse(answer_text, "THINK") if answer_text else None
    lab = p[0] if p else None
    r1 = lab is not None
    if r1 and item.get("dim"):
        u = AX.stated_unit(p[2], item["dim"])
        r1 = u is None or u == item["unit"]
    st = steps(trace)
    r2 = all(ok for *_, ok in st)
    nums = numbers(trace)
    r3 = (not nums) or (lab is not None and any(is_num(n, lab) for n in nums))
    need = B.needs(S, item["q"])
    r4 = True if need is None else uses_sheet(S, need, trace)
    return dict(label=lab, r1=bool(r1), r2=bool(r2), r3=bool(r3), r4=bool(r4), need=need, n_steps=len(st),
                bad_steps=[(a, b) for a, b, _, ok in st if not ok][:3], ok=bool(r1 and r2 and r3 and r4))


def unit():
    S = B.BK.load_sheet()
    it = dict(q="A child weighs 70 kg. What is this weight in lb?", unit="lb", dim="mass")
    c = check(S, it, "70 × 2.2046 = 154.32 lb", "The answer is 154.32 lb."); assert c["ok"], c
    c = check(S, it, "70 x 2.2 = 154", "The answer is 154."); assert c["ok"], c
    c = check(S, it, "70 x 2.2 = 145", "The answer is 145."); assert not c["r2"] and not c["ok"], c
    c = check(S, it, "70 / 2.2046 = 31.75", "The answer is 31.75"); assert c["ok"], c            # disclosed blind spot: direction
    c = check(S, it, "70 x 2.5 = 175", "The answer is 175"); assert not c["r4"], c                # wrong factor
    c = check(S, it, "70 x 2.2046 = 154.32", "The answer is 154.32 kg"); assert not c["r1"], c     # other unit
    c = check(S, it, "70 x 2.2046 = 154.32", "The answer is 160"); assert not c["r3"], c           # answer not in the working
    g = dict(q="A patient's glucose level is 7.2 mmol/L. What is this level in mg/dL?", unit="mg/dL", dim="lab")
    assert check(S, g, "7.2 \\times 18 = 129.6", "\\boxed{129.6}")["ok"]
    assert check(S, g, "Divide 7.2 by 0.0555: 7.2 ÷ 0.0555 = 129.7", "The answer is 129.7 mg/dL")["ok"]        # inverse value
    assert not check(S, g, "7.2 × 1.8 = 12.96", "The answer is 12.96")["r4"]
    m = dict(q="A patient takes 10 mg of oral oxycodone 3 times a day. What is the total daily dose in morphine milligram equivalents (MME)?", unit="MME", dim="mme")
    assert check(S, m, "10 mg x 3 = 30 mg; 30 x 1.5 = 45", "The answer is 45 MME")["ok"]
    assert not check(S, m, "30 x 1.5 = 4.5", "The answer is 4.5")["r2"]
    assert check(S, m, "3 x 10 x 1.5 = 45", "The answer is 45")["ok"]                              # chains
    assert check(S, m, "1,500 / 100 = 15; 15 x 1.5 = 22.5", "The answer is 22.5")["r2"]            # commas
    assert check(S, m, "\\frac{30}{2} = 15 and 30 x 1.5 = 45", "The answer is 45")["ok"]
    n = dict(q="Tom has 3 apples and buys 4 more. How many?", unit=None, dim=None)
    assert check(S, n, "3 + 4 = 7", "The answer is 7")["ok"] and check(S, n, "3 + 4 = 7", "The answer is 7")["need"] is None
    assert not check(S, n, "3 + 4 = 8", "The answer is 8")["r2"] and not check(S, n, "", None)["r1"]
    assert check(S, n, "", "The answer is 7")["r3"]                                                 # no numbers in the trace
    # G-build tester-20b B1: whole numbers no longer stand for decimal factors; the value must be used in a step that holds
    o = dict(q="A patient takes 20 mg of oral oxycodone per day. What is this daily dose in morphine milligram equivalents (MME)?", unit="MME", dim="mme")
    assert not check(S, o, "Oxycodone 1 mg = 2 MME. 20 x 2 = 40", "The answer is 40")["r4"]
    assert not check(S, o, "The factor is 1.5, but I recall 2: 20 x 2 = 40", "The answer is 40")["r4"]
    assert check(S, o, "20 mg × 1.5 MME/mg = 30 MME", "The answer is 30 MME.")["ok"]                 # units between numbers
    assert check(S, o, "20 mg times 1.5 = 30", "The answer is 30")["ok"]
    me = dict(q="A man takes 20 mg of oral methadone per day. What is this daily dose in morphine milligram equivalents (MME)?", unit="MME", dim="mme")
    assert not check(S, me, "20 × 5 = 100", "The answer is 100")["r4"] and check(S, me, "20 × 4.7 = 94", "The answer is 94")["ok"]
    c = dict(q="A woman takes 60 mg of oral codeine per day. What is this daily dose in morphine milligram equivalents (MME)?", unit="MME", dim="mme")
    assert not check(S, c, "60 x 0.2 = 12", "The answer is 12")["r4"]
    assert check(S, it, "70 x 2.2 = 154", "The answer is 154")["r4"]                                   # 2.2 is an also-right value
    # B2: brackets, \frac with a sum, glued operators, LaTeX thousands, \dfrac
    gr = dict(q="A patient's glucose level rose from 7.2 mmol/L to 8.5 mmol/L. By how many mg/dL did it rise?", unit="mg/dL", dim="lab")
    assert check(S, gr, "(8.5 - 7.2) × 18 = 23.4", "The answer is 23.4 mg/dL")["ok"]
    assert check(S, gr, "\\frac{8.5 - 7.2}{1} \\times 18 = 23.4", "\\boxed{23.4}")["ok"]
    assert check(S, n, "(20 + 30) × 2 = 100", "The answer is 100")["ok"] and not check(S, n, "(20 + 30) × 2 = 80", "The answer is 80")["r2"]
    assert check(S, it, "70x2.2046=154.32", "The answer is 154.32")["ok"]
    assert check(S, n, "1{,}000 + 500 = 1{,}500", "The answer is 1500")["r2"]
    assert check(S, g, "\\dfrac{7.2}{0.0555} = 129.7", "The answer is 129.7")["ok"]
    assert check(S, n, "a = 5, b = 3 + 4 = 7", "The answer is 7")["ok"]                                # chained '=' and plain assignment
    print("UNIT check20b ok", flush=True)


if __name__ == "__main__":
    unit()
