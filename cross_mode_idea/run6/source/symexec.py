# Offline test of a label-free idea: let the CALCULATOR finish the job. Re-execute the model's own working step by step
# (replacing every wrong result and everything computed from it), then redo the model's own implied last step with the
# corrected numbers. No model call, no answer key. Gold / rule answers are used only to describe the labels.
import json, sys, glob, re, itertools
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
EQ = re.compile(r"<<([^<>=]+)=([^<>]+)>>"); SAFE = re.compile(r"^[0-9+\-*/(). ]+$"); NUM = re.compile(r"\d+\.?\d*|\.\d+")
def calc(lhs):
    lhs = lhs.strip()
    if not lhs or len(lhs) > 80 or not SAFE.match(lhs) or "**" in lhs: return None
    try: v = eval(lhs, {"__builtins__": {}}, {})
    except Exception: return None
    return float(v) if isinstance(v, (int, float)) else None
def fmtn(v): return str(int(round(v))) if abs(v - round(v)) < 1e-9 else repr(round(v, 6))
def rhs_ok(v, r): return same(v, r, 1e-4) or same(round(v, 2), r, 1e-6)
def symexec(c0, a0, q):
    """returns (answer or None, status). status: ok | noeq | uneval | amb | underivable | multi"""
    eqs = [(a.strip(), b.strip()) for a, b in EQ.findall(c0)]
    if not eqs: return None, "noeq"
    Q = [float(x) for x in NUM.findall(q.replace(",", ""))]
    own, true = [], []
    for lhs, rhs in eqs:
        try: r = float(rhs.replace(",", ""))
        except ValueError: return None, "uneval"
        def sub(m):
            n = float(m.group(0))
            for j in range(len(own) - 1, -1, -1):                 # an operand that is an earlier (wrong) result -> its corrected value
                if same(n, own[j]) and not same(own[j], true[j]):
                    return fmtn(true[j])
            return m.group(0)
        v = calc(NUM.sub(sub, lhs))
        if v is None: return None, "uneval"
        own.append(r); true.append(v if not rhs_ok(v, r) else r)
    if a0 is None: return None, "underivable"
    fix = lambda x: next((true[j] for j in range(len(own) - 1, -1, -1) if same(x, own[j])), x)
    def derive(ks):
        out = set()
        for k in ks:
            if same(a0, own[k]): out.add(round(true[k], 6))
            for x in own + Q + [100.0]:
                for f in (lambda p, s: p + s, lambda p, s: p - s, lambda p, s: s - p, lambda p, s: p * s, lambda p, s: p / s if s else None, lambda p, s: s / p if p else None):
                    v = f(own[k], x)
                    if v is not None and same(a0, v, 1e-4):
                        w = f(true[k], fix(x))
                        if w is not None: out.add(round(w, 6))
        return out
    c = derive([len(own) - 1]) or derive(range(len(own)))
    if not c: return None, "underivable"
    if len(c) > 1: return None, "multi"
    return c.pop(), "ok"
def follows(c, a, q):
    R_ = []
    for _, r in EQ.findall(c):
        try: R_.append(float(r.replace(",", "")))
        except ValueError: pass
    if not R_ or a is None: return False
    if any(same(a, r) for r in R_): return True
    pool = R_ + [float(x) for x in NUM.findall(q.replace(",", ""))] + [100.0]
    for x, y in itertools.permutations(pool, 2):
        if not (any(same(x, r) for r in R_) or any(same(y, r) for r in R_)): continue
        for v in (x + y, x - y, x * y, x / y if y else None):
            if v is not None and same(a, v, 1e-4): return True
    return False
if __name__ == "__main__":
    for name, X in (("GPT-2 (run 4)", sys.argv[1]), ("LLaMA-1B (run 5)", sys.argv[2])):
        ft = {d["id"]: d for d in json.load(open(f"{X}/data/ft_t.json"))}; fn = {d["id"]: d for d in json.load(open(f"{X}/data/ft_n.json"))}
        print(f"== {name}: labels for the percentage pool | normal pool   (kept = share of questions that get a label)")
        rows = {k: [] for k in ("model answer, all", "model answer, both filters", "calculator finishes", "calculator, else filtered model answer")}; st = {}
        for lf in sorted(glob.glob(f"{X}/labels/*.json")):
            L = json.load(open(lf))
            for pool, tag in ((ft, "T"), (fn, "N")):
                I = [(pool[i], l) for i, l in L.items() if i in pool]
                def lab(kind, d, l):
                    us = l["st"] == "ok" and l["a"] is not None and l["a0"] is not None
                    filt = us and not (l["nfix"] > 0 and same(l["a"], l["a0"])) and follows(l["c"], l["a"], d["q"])
                    if kind == "model answer, all": return l["a"] if us else None
                    if kind == "model answer, both filters": return l["a"] if filt else None
                    s, status = symexec(l["c0"], l["a0"], d["q"]); st[status] = st.get(status, 0) + 1
                    if kind == "calculator finishes": return s
                    return s if s is not None else (l["a"] if filt else None)
                for kind in rows:
                    A = [(d, lab(kind, d, l)) for d, l in I]; K = [(d, a) for d, a in A if a is not None]
                    rows[kind].append((tag, len(K) / len(A), mean([same(a, d["gold"]) for d, a in K]), mean([same(a, d.get("sig")) for d, a in K]) if tag == "T" else float("nan"),
                                       mean([same(a, d["gold"]) for d, a in A])))
        for kind, r in rows.items():
            T = [x for x in r if x[0] == "T"]; N = [x for x in r if x[0] == "N"]; m = lambda R_, i: mean([x[i] for x in R_])
            print(f"   {kind:42s} pct: kept {m(T,1):.3f}, correct {m(T,2):.3f}, rule {m(T,3):.3f}, correct-and-kept of all {m(T,4):.3f} | normal: kept {m(N,1):.3f}, correct {m(N,2):.3f} | per-seed pct correct {[round(x[2],3) for x in T]}")
        tot = sum(st.values()); print("   calculator status:", {k: round(v / tot, 3) for k, v in sorted(st.items())})
