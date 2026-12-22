# recheck24.py — own-code recheck of run 24 from the raw answers (no project reader or analysis code is imported): a separately written
# reader, the shares, the differences to REVERT's filed answers, the pre-registered verdicts, and the time ratios.
#   python recheck24.py <unpacked run24_results>
import json, os, random, re, sys
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "items24.json"))); ev = {d["id"]: d for d in D["items"]}; F = D["filed"]
N = r"-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|-?\.\d+"
num = lambda s: float(s.replace(",", ""))


def clean(t):
    return re.sub(r"\\text\{([^}]*)\}|\\boxed\{([^}]*)\}", lambda m: " " + (m.group(1) or m.group(2) or "") + " ", t).replace("*", " ").replace("$", " ").replace("\\", " ")


def read(text, short):
    """short reads: first number after 'The answer is' (after an '=' in that sentence if there is one). Others: the sentence after the
    last 'answer is' that holds a number, else the last number"""
    t = clean(text)
    if short:
        tail = t.split("The answer is", 1)[-1]
    else:
        parts = [p for p in re.split(r"answer is", t, flags=re.I)[1:] if re.match(r"[\s:]*" + "(?:" + N + ")", p)]
        if not parts:
            xs = re.findall(N, t); return num(xs[-1]) if xs else None
        tail = parts[-1]
    sent = re.split(r"\.\s|\n", tail.strip())[0]
    xs = re.findall(N, sent.split("=")[-1] if "=" in sent else sent) or re.findall(N, sent)
    if xs:
        return num(xs[0])
    xs = re.findall(N, t); return num(xs[-1]) if xs else None


def right(d, v):                       # within 1.5%, the project reader's documented tolerance
    return v is not None and any(abs(v - g) <= 0.015 * abs(g) for g in d["golds"])


def ci(v, r=random.Random(7)):
    b = sorted(sum(r.choices(v, k=len(v))) / len(v) for _ in range(4000)); return [round(b[99], 3), round(b[3899], 3)]


S = json.load(open(os.path.join(OUT, "summary_x24.json")))
sec = {}
for w in ("fresh", "notes"):
    rv = F[w]["REVERT"]
    print(f"\n{w}: REVERT filed {sum(rv.values()) / len(rv):.4f}")
    for a in ("U", "UFSL", "UFSN", "UFRN", "UFSW", "UFSR", "UTSL"):
        p = os.path.join(OUT, "results", f"{a}_{w}.json")
        if not os.path.exists(p):
            continue
        r = json.load(open(p)); X = {x["id"]: x for x in r["rows"]}
        assert set(X) == set(rv), (a, w)
        ok = {i: right(ev[i], read(x["text"], a in ("U", "UFSN", "UFRN"))) for i, x in X.items()}
        v = [rv[i] - ok[i] for i in rv]; c = ci(v); sec[a, w] = r["seconds"] / r["n"]; m = sum(ok.values()) / len(ok); rep = S["table"][w][a]["right"]
        print(f"  {a}: own reader {m:.4f} | report {rep} | REVERT minus it {sum(v) / len(v):+.3f} {c} | {sec[a, w]:.2f} s, {sec[a, w] / sec['U', w]:.0f}x the fast read")
