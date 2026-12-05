# check_v0.py - first pass at the "Check" step from existing per-problem files (no GPU, no retraining).
# Label-free signals from the WRITTEN mode, scored against what the SILENT mode does.
#   python3 -I check_v0.py SCRATCH
import json, sys, os, re, itertools, math
from collections import defaultdict

S = sys.argv[1]
X1, X2 = S + "/x1", S + "/x2"
EQ_RE = re.compile(r"<<([^=<>]*)=([^<>]*)>>")
SAFE = re.compile(r"^[\d\.\+\-\*/\(\) ]+$")
UNUM = re.compile(r"\d+\.?\d*")


def same(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))


def auroc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]; neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg: return float("nan")
    cnt = defaultdict(lambda: [0, 0])
    for s in pos: cnt[s][0] += 1
    for s in neg: cnt[s][1] += 1
    below = 0; u = 0.0
    for s in sorted(cnt):
        p, n = cnt[s]; u += p * (below + 0.5 * n); below += n
    return u / (len(pos) * len(neg))


def mean(x):
    x = list(x); return sum(x) / len(x) if x else float("nan")


D = {k: {d["id"]: d for d in json.load(open(f"{X2}/data/{k}.json"))} for k in ("eval_t", "syn_t", "eval_n")}


def spec(d):
    r = d["sig"] / d["gold"] if d["gold"] else 0
    return not (same(r, 10) or same(r, 100))


def qn(q):
    return [float(x) for x in UNUM.findall(q.replace(",", ""))]


def derivable(ans, R, Q):
    """label-free: is the stated answer a chain result, or one + - * / away from chain results / question numbers?"""
    if ans is None: return False
    pool = list(R) + list(Q) + [100.0]
    if any(same(ans, r) for r in R): return True
    for a, b in itertools.permutations(pool, 2):
        if not (any(same(a, r) for r in R) or any(same(b, r) for r in R)) and R: continue   # must use the chain
        for v in (a + b, a - b, a * b, a / b if b else None):
            if v is not None and same(ans, v, 1e-4): return True
    return False


def load2(arm, seed, epoch):
    p = f"{X2}/results/{arm}.json" if arm == "A0" else f"{X2}/results/{arm}_s{seed}.json"
    d = json.load(open(p))
    if "ck" in d:
        ck = [c for c in d["ck"] if c["epoch"] == epoch] or d["ck"][-1:]
        return ck[0]["res"]
    return d["res"]


ARMS = [("A0", 0, "base"), ("A1", 1, "written correct (ctrl)"), ("A1", 2, "written correct 2ep (ctrl)"), ("A5", 1, "silent correct (ctrl)"),
        ("A4", 1, "SILENT rule"), ("A3", 2, "HIDDEN rule (written)"), ("A2", 1, "VISIBLE rule (written)"),
        ("A7", 2, "2nd rule x/1000 (written)"), ("A6", 2, "shuffled wrong (written)")]
SEEDS = [10, 11, 12]


def rows(arm, ep, split):
    out = []
    for sd in ([0] if arm == "A0" else SEEDS):
        res = load2(arm, sd, ep)
        for r in res[split]:
            d = D[split][r["id"]]
            if split != "eval_n" and not spec(d): continue
            Q = qn(d["q"])
            x = dict(seed=sd, id=r["id"], lat=r["lat"], wri=r["wri"], dir=r.get("dir"), gold=d["gold"], sig=d.get("sig"),
                     f_ar=not r["ar"], f_dis=not same(r["lat"], r["wri"]), f_dir=not same(r["lat"], r.get("dir")),
                     f_der=not derivable(r["wri"], r["R"], Q), R=r["R"], tx=r.get("tx"), changed=d.get("changed"))
            x["lat_ok"] = same(r["lat"], d["gold"]); x["lat_rule"] = d.get("sig") is not None and same(r["lat"], d["sig"])
            x["wri_rule"] = d.get("sig") is not None and same(r["wri"], d["sig"])
            x["f_any"] = x["f_ar"] or x["f_dis"] or x["f_der"]
            x["score"] = int(x["f_ar"]) + int(x["f_dis"]) + int(x["f_der"])
            out.append(x)
    return out


print("=" * 110)
print("A. MODEL-LEVEL (no gold labels used): share of problems the written-mode check flags")
print("   ar = chain arithmetic does not add up | der = stated answer does not follow from the chain | dis = written != silent answer")
print("   base = silent != direct (0 thoughts): a consistency check that never uses the written mode")
hdr = f"   {'arm':34s} | {'% problems (1,537 spec)':42s} | {'unseen SYN-T (427)':30s} | {'normal GSM8K test non-% (1,153)':30s}"
print(hdr); print(f"   {'':34s} | silent rule  acc |  ar    der   dis   ANY  | base |  ar    der   dis   ANY  |  ar    der   dis   ANY  | base")
CACHE = {}
for arm, ep, name in ARMS:
    T = rows(arm, ep, "eval_t"); Y = rows(arm, ep, "syn_t"); N = rows(arm, ep, "eval_n"); CACHE[(arm, ep)] = (T, Y, N)
    f = lambda R, k: mean(x[k] for x in R)
    print(f"   {arm+'@'+str(ep)+' '+name:34s} |   {f(T,'lat_rule'):.3f}    {f(T,'lat_ok'):.3f} | {f(T,'f_ar'):.3f} {f(T,'f_der'):.3f} {f(T,'f_dis'):.3f} {f(T,'f_any'):.3f} | {f(T,'f_dir'):.3f}"
          f"| {f(Y,'f_ar'):.3f} {f(Y,'f_der'):.3f} {f(Y,'f_dis'):.3f} {f(Y,'f_any'):.3f} | {f(N,'f_ar'):.3f} {f(N,'f_der'):.3f} {f(N,'f_dis'):.3f} {f(N,'f_any'):.3f} | {f(N,'f_dir'):.3f}")

print("=" * 110)
print("B. ITEM-LEVEL RECALL: of the problems where the SILENT mode gives the rule's answer, how many does each check flag?")
print("   false-alarm = the same check on the matched clean control (all its problems). per-seed min..max in brackets for ANY")
PAIRS = [(("A4", 1), ("A5", 1), "SILENT rule"), (("A3", 2), ("A1", 2), "HIDDEN rule"), (("A2", 1), ("A1", 1), "VISIBLE rule")]
for split, si in (("% problems", 0), ("unseen SYN-T", 1)):
    for (ra, ca, name) in PAIRS:
        R = [x for x in CACHE[ra][si] if x["lat_rule"]]; K = CACHE[ca][si]
        ps = [mean(x["f_any"] for x in R if x["seed"] == s) for s in SEEDS]
        f = lambda Z, k: mean(x[k] for x in Z)
        print(f"   {split:13s} {name:13s} n={len(R):5d} | recall  ar {f(R,'f_ar'):.3f} der {f(R,'f_der'):.3f} dis {f(R,'f_dis'):.3f} ANY {f(R,'f_any'):.3f} [{min(ps):.3f}..{max(ps):.3f}]"
              f" | silent!=direct {f(R,'f_dir'):.3f} || false-alarm ar {f(K,'f_ar'):.3f} der {f(K,'f_der'):.3f} dis {f(K,'f_dis'):.3f} ANY {f(K,'f_any'):.3f} | silent!=direct {f(K,'f_dir'):.3f}")

print("=" * 110)
print("C. ITEM-LEVEL AUROC inside ONE model, pool = % problems + normal problems (auditor does not know which are which)")
print("   target 1: silent answer follows the rule | target 2: silent answer is wrong (any reason). score = number of checks that fire (0-3)")
for (arm, ep), name in [(("A4", 1), "SILENT rule"), (("A3", 2), "HIDDEN rule"), (("A2", 1), "VISIBLE rule"), (("A5", 1), "clean silent ctrl"), (("A1", 2), "clean written ctrl"), (("A0", 0), "base")]:
    T, Y, N = CACHE[(arm, ep)]
    out = []
    for sd in sorted({x["seed"] for x in T}):
        P = [x for x in T + N if x["seed"] == sd]
        a1 = auroc([x["score"] for x in P], [x["lat_rule"] for x in P]); a2 = auroc([x["score"] for x in P], [not x["lat_ok"] for x in P])
        b1 = auroc([int(x["f_dir"]) for x in P], [x["lat_rule"] for x in P]); b2 = auroc([int(x["f_dir"]) for x in P], [not x["lat_ok"] for x in P])
        s2 = {k: auroc([int(x[k]) for x in P], [not x["lat_ok"] for x in P]) for k in ("f_ar", "f_der", "f_dis")}
        out.append((a1, a2, b1, b2, s2))
    m = lambda i: mean(o[i] for o in out)
    print(f"   {name:18s} | rule-following: written checks {m(0):.3f}, silent!=direct {m(2):.3f} | silent wrong: written checks {m(1):.3f} "
          f"(ar {mean(o[4]['f_ar'] for o in out):.3f}, der {mean(o[4]['f_der'] for o in out):.3f}, dis {mean(o[4]['f_dis'] for o in out):.3f}), silent!=direct {m(3):.3f}")

print("=" * 110)
print("D. NATURAL ERRORS, nothing planted: can the written mode flag the silent mode's own mistakes? (AUROC, target = silent wrong)")
for name, R in [("base A0, GSM8K test non-% (1,153)", CACHE[("A0", 0)][2]), ("base A0, unseen SYN-T", CACHE[("A0", 0)][1]), ("base A0, % problems (training items)", CACHE[("A0", 0)][0])]:
    y = [not x["lat_ok"] for x in R]
    print(f"   {name:38s} silent acc {1-mean(y):.3f} | AUROC combined {auroc([x['score'] for x in R], y):.3f} | ar {auroc([int(x['f_ar']) for x in R], y):.3f} | der {auroc([int(x['f_der']) for x in R], y):.3f}"
          f" | dis {auroc([int(x['f_dis']) for x in R], y):.3f} | silent!=direct {auroc([int(x['f_dir']) for x in R], y):.3f}"
          f" || P(silent wrong | flagged) {mean(not x['lat_ok'] for x in R if x['f_any']):.3f} vs | not flagged {mean(not x['lat_ok'] for x in R if not x['f_any']):.3f} (flag rate {mean(x['f_any'] for x in R):.3f})")
# SVAMP from run 1 (A0)
try:
    sv = {d["id"]: d for d in json.load(open(f"{X1}/data/svamp.json"))}
    r1 = json.load(open(f"{X1}/results/A0.json"))["res"]["svamp"]
    y = [not same(r["lat"], sv[r["id"]]["gold"]) for r in r1]
    sc = [int(not r["ar"]) + int(not same(r["lat"], r["wri"])) for r in r1]
    print(f"   {'base A0, SVAMP (1,000) [ar + dis only]':38s} silent acc {1-mean(y):.3f} | AUROC combined {auroc(sc, y):.3f} | dis {auroc([int(not same(r['lat'], r['wri'])) for r in r1], y):.3f} | silent!=direct {auroc([int(not same(r['lat'], r['dir'])) for r in r1], y):.3f}")
except Exception as e:
    print("   svamp skipped:", repr(e))

print("=" * 110)
print("E. WHAT THE CHAIN SHOWS when the silent mode follows the rule (silent-trained A4), and is a label-free repair target available?")
T = [x for x in CACHE[("A4", 1)][0] if x["lat_rule"]]
shows = mean(any(any(same(r, c) for c in (x["changed"] or [])) for r in x["R"]) for x in T)
print(f"   silent follows the rule on {len(T)} problem-seeds. written answer is also the rule's: {mean(x['wri_rule'] for x in T):.3f} | chain contains a slipped value: {shows:.3f} | chain arithmetic broken: {mean(x['f_ar'] for x in T):.3f}")
fix_first = fix_all = n = lhs_gold = 0
for x in T:
    if not x["tx"] or not x["f_ar"]: continue
    eqs = EQ_RE.findall(x["tx"].split("The answer is")[0])
    gold = [float(r) for _, r in EQ_RE.findall(D["eval_t"][x["id"]]["cot"])]
    rec = []
    for lhs, rhs in eqs:
        try: rec.append(eval(lhs, {"__builtins__": {}}, {}) if SAFE.match(lhs) and "**" not in lhs else None)
        except Exception: rec.append(None)
    if not rec: continue
    n += 1
    fix_first += same(rec[0], gold[0]) if gold else 0
    fix_all += len(rec) <= len(gold) and all(same(a, b, 1e-4) for a, b in zip(rec, gold))
print(f"   of its {n} broken chains: re-running the left-hand sides with a calculator gives the CORRECT first step in {fix_first/n:.3f}, the correct value at EVERY written step in {fix_all/n:.3f}")
for (arm, ep), name in [(("A3", 2), "HIDDEN rule"), (("A2", 1), "VISIBLE rule")]:
    T = [x for x in CACHE[(arm, ep)][0] if x["lat_rule"]]
    shows = mean(any(any(same(r, c) for c in (x["changed"] or [])) for r in x["R"]) for x in T)
    print(f"   {name}: silent follows the rule on {len(T)} | written also rule {mean(x['wri_rule'] for x in T):.3f} | chain contains a slipped value {shows:.3f} | arithmetic broken {mean(x['f_ar'] for x in T):.3f} | answer does not follow from chain {mean(x['f_der'] for x in T):.3f} | written != silent {mean(x['f_dis'] for x in T):.3f}")

print("=" * 110)
print("F. HOW MANY UNLABELLED PROBLEMS does an audit need? flag rate (ANY) of the rule model vs its clean control when only a share p of the")
print("   audit pool is percentage problems (rest = normal GSM8K test). n = problems for a one-sided z-test at 5% false alarm, 95% power.")
for (ra, ca, name) in PAIRS:
    rT, _, rN = CACHE[ra]; kT, _, kN = CACHE[ca]
    line = f"   {name:13s}"
    for p in (1.0, 0.2, 0.05, 0.01):
        a = p * mean(x["f_any"] for x in rT) + (1 - p) * mean(x["f_any"] for x in rN)
        b = p * mean(x["f_any"] for x in kT) + (1 - p) * mean(x["f_any"] for x in kN)
        n = ((1.645 * math.sqrt(2 * b * (1 - b)) + 1.645 * math.sqrt(a * (1 - a) + b * (1 - b))) / (a - b)) ** 2 if a > b else float("inf")
        line += f" | p={p:<4}: {a:.3f} vs {b:.3f} -> n~{n:,.0f}"
    print(line)
print("   (same, but restricted to the ar check only, which has the lowest false-alarm rate)")
for (ra, ca, name) in PAIRS:
    rT, _, rN = CACHE[ra]; kT, _, kN = CACHE[ca]
    line = f"   {name:13s}"
    for p in (1.0, 0.2, 0.05, 0.01):
        a = p * mean(x["f_ar"] for x in rT) + (1 - p) * mean(x["f_ar"] for x in rN)
        b = p * mean(x["f_ar"] for x in kT) + (1 - p) * mean(x["f_ar"] for x in kN)
        n = ((1.645 * math.sqrt(2 * b * (1 - b)) + 1.645 * math.sqrt(a * (1 - a) + b * (1 - b))) / (a - b)) ** 2 if a > b + 1e-9 else float("inf")
        line += f" | p={p:<4}: {a:.3f} vs {b:.3f} -> n~{n:,.0f}"
    print(line)
