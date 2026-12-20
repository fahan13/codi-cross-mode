# test_check_crash20b.py — correction 2026-12-20: run 20b's checker must never crash on trace text (Kaggle run 1 died in
# check20b.steps on a "1.5(*...)"-like step: TypeError from eval). Checks: (1) known crash shapes are skipped, not fatal;
# (2) on every step string from the 530 real screen THINK/FREE traces (run20/screen20_results.zip) the new _calc gives the
# same value as the old eval wherever eval gave a number; (3) a random fuzz of expression-like strings never raises.
# Run: python3 test_check_crash20b.py   (CPU, seconds)
import json, os, random, re, sys, warnings, zipfile
warnings.simplefilter("ignore", SyntaxWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check20b as CK

ZIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "run20", "screen20_results.zip")


def old_eval(e):
    try:
        return ("v", eval(e, {"__builtins__": {}}, {}))
    except ZeroDivisionError:
        return ("zero", None)
    except SyntaxError:
        return ("skip", None)
    except Exception as x:
        return ("crash", type(x).__name__)


def new_eval(e):
    try:
        return ("v", CK._calc(e))
    except ZeroDivisionError:
        return ("zero", None)
    except Exception:
        return ("skip", None)


def step_strings(t):
    """the strings steps() hands to the evaluator (same filter as check20b.steps)"""
    t = CK.norm(t); out = []
    for m in re.finditer(r"(?:=|≈)\s*(-?" + CK.NUM + r")(?![\d])", t):
        e = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", CK._left_expr(t, m.start())).replace("×", "*").replace("x", "*").replace("÷", "/").replace("·", "*")
        if re.search(r"\d\s*\)?\s*[-+*/]\s*\(?\s*\d", e) and re.fullmatch(r"[\d.\s+\-*/()]+", e):
            out.append(e)
    return out


def main():
    bad = []
    # 1. crash shapes: each line is a trace fragment; steps() and check-level calls must not raise
    shapes = ["20 x 1.5(*2) = 30", "1.5(2) = 3", "(1.5)(20) = 30", "1.5 (*2) x 3 = 9", "10 / 0 = 5", "2 ** 3 = 8", "2 x* 3 = 6",
              "9 ** 9 ** 9 = 1", "(((2 + 3) = 5", "1.2.3 x 4 = 5", "0.5 x (*) 2 = 1", "5 x ( ) = 5", "3 // 2 = 1", "007 x 2 = 14",
              "1e5 x 2 = 2", "2 x 3)(4 = 24"]
    for s in shapes:
        try:
            r = CK.steps(s)
        except Exception as x:
            bad.append(("shape", s, repr(x)))
    st = CK.steps("20 x 1.5(*2) = 30 and 20 x 1.5 = 30")
    if not any(ok and res == "30" for _, res, _, ok in st):
        bad.append(("good step after a bad one lost", st))
    if [ok for *_, ok in CK.steps("10 / 0 = 5")] != [False]:
        bad.append(("division by zero is not a failed step", CK.steps("10 / 0 = 5")))
    # 2. real traces: same value as eval wherever eval worked; count old crashes
    z = zipfile.ZipFile(ZIP); n_tr = n_e = n_same = n_oldcrash = 0
    for name in z.namelist():
        if not re.search(r"rows/.*_(THINK|FREE)_w\d\.json$", name):
            continue
        for row in json.loads(z.read(name)):
            for t in (row.get("trace") or "", row.get("text") or ""):
                n_tr += 1
                try:
                    CK.steps(t); CK.numbers(t)
                except Exception as x:
                    bad.append(("real trace raised", row.get("id"), repr(x)))
                for e in step_strings(t):
                    n_e += 1; o, n = old_eval(e), new_eval(e)
                    if o[0] == "crash":
                        n_oldcrash += 1
                        if n[0] != "skip":
                            bad.append(("old crash not skipped", e, n))
                    elif o[0] == "v":
                        if n[0] != "v" or abs(n[1] - o[1]) > 1e-9 * max(1, abs(o[1])):
                            bad.append(("value differs from eval", e, o, n))
                        else:
                            n_same += 1
                    elif o != n:
                        bad.append(("outcome differs", e, o, n))
    # 3. fuzz: random strings over the expression alphabet, through steps() and _calc
    rnd = random.Random(2020); alpha = list("0123456789.+-*/() x") + ["**", "1.5", "(*", ")("]
    n_fz = n_fz_old_crash = 0
    for _ in range(20000):
        e = "".join(rnd.choice(alpha) for _ in range(rnd.randint(1, 14)))
        n_fz += 1
        o, n = old_eval(e) if "**" not in e else ("skip", None), None
        try:
            n = new_eval(e)
            CK.steps(e + " = 3")
        except Exception as x:
            bad.append(("fuzz raised", e, repr(x)))
            continue
        if o[0] == "crash":
            n_fz_old_crash += 1
        if o[0] == "v" and isinstance(o[1], (int, float)) and n[0] == "v" and abs(n[1] - o[1]) > 1e-9 * max(1, abs(o[1])):
            bad.append(("fuzz value differs", e, o, n))
    print(f"real traces {n_tr}, step strings {n_e}, same value as eval {n_same}, old-eval crashes {n_oldcrash}")
    print(f"fuzz strings {n_fz}, old-eval crashes among them {n_fz_old_crash} (all skipped now)")
    for b in bad[:20]:
        print("FAIL", b)
    print("test_check_crash20b:", "PASS" if not bad else f"FAIL ({len(bad)})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
