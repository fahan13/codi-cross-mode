# test_30.py — checks of run 30's questions, rules and code without a GPU.
#   python test_30.py <tiny model dir> <unpacked run28_results> <unpacked run29_results>
import collections, json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x30 as A
import near28 as N
import near30 as X30
import run30 as R
TINY, D28, D29 = sys.argv[1:4]; n_ok = 0; J = lambda *p: json.load(open(os.path.join(*p))); W = dict(R.R28.new_items(), fresh=X30.fresh()); facts = R.R27.other_facts(); W["think_ids"] = X30.think_ids(dict(W, facts=facts)); say = lambda d: f"The answer is {R.Q.fmt(d['golds'][0])}."


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name, flush=True)


# ---- the questions
P = X30.practice(); F = W["fresh"]; cnt = collections.Counter(d["fact"] for d in P); print("    practice", len(P), "kinds", len(cnt), "factor given", sum(d["given"] for d in P), "| thinking", len(W["think_ids"]))
check("42 relations x 30, 6 kinds of dose arithmetic x 80 (one x 40), nothing twice, the same every time", len(cnt) == 48 and set(cnt.values()) == {30, 40, 80} and len({d["q"] for d in P + F}) == len(P) + 120 and P == X30.practice() and F == X30.fresh())
check("fresh facts: 12 x 10, each wording 40 times and in both directions of every fact", len(F) == 120 and set(collections.Counter(d["fact"] for d in F).values()) == {10} and set(collections.Counter(d["word"] for d in F).values()) == {40})
check("every gold is read as right, ten times it as wrong", all(X30.right(d, say(d)) and not X30.right(d, f"The answer is {R.Q.fmt(d['golds'][0] * 10)}.") for d in P + F))
T = lambda q, g: X30.right(dict(golds=[g]), q); check("the reader copes with m^3 and changes nothing else", all(T(q, 5) for q in ("**Answer:** $5 \\text{ m}^3$", "**5 m^3**", "5 m³", "5 m3", "= 5 \\, \\text{m}^{3}")) and T("4.4 hectares = 44,000 m^2", 44000) and T("= 129.03 cm²", 129.03) and not T("3 m^3", 5) and T("The answer is 23.", 23) and all(X30.right(near[x["id"]], x["text"]) == N.right(near[x["id"]], x["text"]) for near in [{d["id"]: d for d in W["near"] + W["drug"]}] for r in ("NEARF", "DRUGF") for s in (201, 202, 203) for x in J(D28, "results", f"{r}__NNEAR_s{s}.json")["rows"]))
low = " ".join(d["q"] for d in P).lower(); check("no tested fact, drug or test wording in the practice; fresh facts were used by no run", not [w for w in R.BANNED if w in low] and not {d["fact"] for d in F} & ({d["fact"] for d in P + N.practice() + W["near"] + facts} | {x[0] for x in R.R29.DD_FACTS}))
t = set(W["think_ids"]); c = lambda v: collections.Counter(d["fact"] for d in v if d["id"] in t); check("208 thinking questions, every fact and drug the same share", len(t) == 208 == len(W["think_ids"]) and [set(c(v).values()) for v in (facts, W["near"], F, W["drug"])] == [{8}, {4}, {4}, {4}])
X = [dict(id=i, fact=f) for i, f in enumerate(["a"] * 50 + ["b"] * 3 + ["c"] * 20)]; q = collections.Counter(x["fact"] for x in X30.pick(X, 30)); check("picking: one of every kind in turn; all when there are too few", q == dict(a=14, b=3, c=13) and len(X30.pick(X, 100)) == 73 and len({x["id"] for x in X30.pick(X, 100)}) == 73)
Y = X30.pick(P, 1000); q = collections.Counter(d["fact"] for d in Y); few = X30.pick([d for d in P if d["fact"] != "dose arithmetic 0"][:700] , 1000); check("400 dose arithmetic and 600 unit questions, evenly spread; a short side is filled up by the other", len({d["id"] for d in Y}) == 1000 and sum(v for k, v in q.items() if k.startswith("dose")) == 400 and {v for k, v in q.items() if not k.startswith("dose")} <= {14, 15} and len(few) == 700 and len(X30.pick([d for d in P if not d["fact"].startswith("dose")], 1000)) == 1000)
# ---- the rules
ok = {r: "LITTLE DAMAGE" for r in A.TEN}; O = lambda rep="REPAIR KEPT", cut="LITTLE OF THE REPAIR LOST (a small loss is shown)", use=True, tests=A.TEN, n=3, **k: A.overall(rep, cut, use, dict(ok, **k), tests, n)
check("ten tests, all needed", len(A.TEN) == 10 and O() == "A REPAIR WITH LITTLE DAMAGE, WITH A SHOWN LOSS OF THE REPAIR" and O(cut="LITTLE OF THE REPAIR LOST") == "A REPAIR WITH LITTLE DAMAGE" and O(FRESHF="LARGE DAMAGE") == O(rep="REPAIR WEAKER") == O(use=False) == O(cut="MUCH OF THE REPAIR LOST") == "NOT ACHIEVED" and O(UNITT="UNCLEAR") == O(cut="UNCLEAR") == O(rep="UNCLEAR") == O(FACTF="NOT TESTABLE") == "OPEN")
check("two seeds provisional, one none", O(n=2).startswith("PROV") and O(n=1).startswith("NOT ASS") and A.overall("REPAIR KEPT", "LITTLE", True, {k: v for k, v in ok.items() if k != "UNITT"}, A.TEN, 3).startswith("NOT ASS"))
z = lambda d, lo, hi, s=None: dict(d=d, lo=lo, hi=hi, per_seed=[s or d]); check("the cut is read with the damage rule and the same 10 points", [A.cost(x) for x in (z(-.05, -.083, -.021), z(0, -.03, .03), z(-.2, -.3, -.11), z(-.08, -.13, -.03), z(-.03, -.12, .05))] == ["LITTLE OF THE REPAIR LOST (a small loss is shown)", "LITTLE OF THE REPAIR LOST", "MUCH OF THE REPAIR LOST", "SOME OF THE REPAIR LOST, amount not bounded", "UNCLEAR"])


# ---- the time plan
def finish(hours, slow=1.0):
    T = dict(GENF=.22, GENOa=.26, GENOb=.26, GENT=.74, GENN=.32, UFREE=.25, NWIDE=1.7, SW=.03, NOTEF=.02, GSMW=.09, FACTF=.1, NEARF=.05, DRUGF=.05, NEWF=.03, FRESHF=.05, NOTET=.24, IFE=.44, MMLUT=.45, GSMT=.89, UNITT=.93)
    cfg = dict(R.CFG, SESSION_H=round(min(hours - 0.2, 11.4), 2)); jobs = R.job_list({}, cfg); end, bad, w = {}, set(), [0.15, 0.15]
    while len(end) < len(jobs):
        k = w.index(min(w)); j = next((j for j in jobs if j not in end and all(d in end and end[d] <= w[k] for d in R.deps(j, {}, cfg))), None)
        if j is None:
            w[k] = min(e for e in [*end.values(), w[1 - k]] if e > w[k]); continue
        if any(d in bad for d in R.deps(j, {}, cfg)) or w[k] + R.HOURS[R.kind_of(j)] > cfg["SESSION_H"]:
            bad.add(j)
        else:
            w[k] += T[R.kind_of(j)] * slow
        end[j] = w[k]
    S = R.CFG["SEEDS"]; got = lambda T, x: sum(all(f"{t}__{x}__NWIDE_s{s}" not in bad for t in T) for s in S); return got(R.TESTS, "K4") if "UNITT__U" not in bad else 0, got([t for t in R.TESTS if t != "UNITT"], "K4"), got(R.FULL_READS, "FULL"), round(max(end.values()), 2)


for s in (1.0, 1.1, 1.2):
    print(f"    time x {s}, hours entered: (seeds with ten tests, with nine, with full-strength reads, end)", {h: finish(h, s) for h in (6, 7, 8, 9, 10, 11, 12)}, flush=True)
check("12 h: everything; 10% slower: three seeds with all ten tests", finish(12)[:3] == (3, 3, 3) and finish(12, 1.1)[0] == 3)
# ---- the whole analysis on full-size answers with a known truth: run 28's and run 29's own raw answers as if they were this run's
items = J(D28, "items27.json"); by = {d["id"]: d for v in (items["confirm"], items["facts"], W["near"], W["drug"], W["new"], F) for d in v}; old = dict(FULL=lambda r, s: J(D28, "results", f"{r}__NNEAR_s{s}.json")["rows"], K4=lambda r, s: J(D29, "results", f"{r}__PICK__NNEAR_s{s}.json")["rows"])


def made(fresh=0.95, think=0.95, seeds=("201", "202", "203"), drop=(), broken=None):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); put = lambda j, **k: json.dump(dict(job=j, minutes=1, **k), open(f"{o}/results/{j}.json", "w")); r = np.random.default_rng(1)
    json.dump(items, open(o + "/items27.json", "w")); json.dump(W, open(o + "/items30.json", "w")); json.dump(dict(R.CFG), open(o + "/config.json", "w"))
    ans = lambda ids, p: [dict(id=i, text=say(by[i]) if u < p and by[i]["fact"] != broken else "The answer is 987654.", tokens=9, ended=True, closed=True) for i, u in zip(ids, r.permutation(len(ids)) / len(ids))]
    put("UFREE", rows=J(D28, "results", "UFREE.json")["rows"] + [dict(id=d["id"], text=say(d), tokens=9, ended=True, set="FRESHF") for d in F]); put("UNITT__U", read="UNITT", arm="U", rows=[dict(id=i, text=say(by[i]), closed=True) for i in W["think_ids"]])
    for s in seeds:
        a = f"NWIDE_s{s}"; full = J(D28, "results", f"NNEAR_s{s}.json")["rows"]; k4 = {x["id"]: x for x in J(D29, "results", f"SW__K4__NNEAR_s{s}.json")["rows"]}; put(a, rows=full, loss_curve=0); put(f"SW__K4__{a}", setting="K4", arm=a, size=.74, directions=4, rows=[dict(x, text=k4.get(x["id"], x)["text"]) for x in full])
        for t in R.TESTS + ("NEWF",):
            if (t, s) not in drop:
                put(f"{t}__K4__{a}", read=t, arm=a, setting="K4", rows=ans([d["id"] for d in F], fresh) if t == "FRESHF" else ans(W["think_ids"], think) if t == "UNITT" else old["K4"](t, s))
        for t in R.FULL_READS:
            put(f"{t}__FULL__{a}", read=t, arm=a, setting="FULL", rows=ans([d["id"] for d in F], .8) if t == "FRESHF" else old["FULL"](t, s))
    X = A.analyse(o); text = A.report(X); A.chart(X, o + "/c.png"); shutil.rmtree(o); return X, text


X, text = made(); d = X["diffs"]; S28, S29 = J(HERE, "..", "..", "run28", "summary_x28.json"), J(HERE, "..", "..", "run29", "summary_x29.json"); print("   ", X["damage"], "|", X["overall"], "| cut:", X["cut"], "| repair:", X["repair"], "|", X["still_broken"], "| IFEval scored here:", not X["ifeval_note"])
check("run 28's own answers against run 28 = 0, run 29's against run 29 = 0", all(abs(d[f"{r}: full strength - run 28's repair"]["d"]) < 1e-9 for r in R.SHORT if r != "FRESHF") and all(abs(d[f"{r}: final - run 28's cut the same way (run 29)"]["d"]) < 1e-9 for r in ("GSMW", "GSMT", "NOTET", "MMLUT", "FACTF", "NEARF", "DRUGF", "confirm")))
check("the filed numbers of run 29 come back: confirm notes 55.3 against 60.4, facts 48.2, unit facts 95.0", abs(np.mean([X["fast"]["confirm"][f"W4_s{s}"] for s in (201, 202, 203)]) - .5532) < 2e-4 and abs(d["confirm: final - its own full strength"]["d"] + .0509) < 2e-4 and abs(A.avg(X["share"]["NEARF"], "W4") - .95) < 2e-4 and abs(A.avg(X["share"]["FACTF"], "W4") - .4817) < 2e-4)
check("the same damage words as run 29 gave", all(X["damage"][r].startswith("LITTLE") for r in ("GSMW", "GSMT", "NOTET", "MMLUT", "FACTF", "NEARF", "DRUGF", "FRESHF", "UNITT")) and X["repair"] == "REPAIR KEPT" and X["cut"].startswith("LITTLE"))
check("run 29's broken direction (litres to US gallons) is named", any("gal>L, backwards" in x for x in X["still_broken"]) and "gal>L, backwards" in text)
X, _ = made(fresh=.6); check("fresh facts broken = LARGE DAMAGE there and named", X["damage"]["FRESHF"] == "LARGE DAMAGE" and any(x.startswith("FRESHF fact") for x in X["still_broken"]) and (X["ifeval_note"] or X["overall"] == "NOT ACHIEVED" and X["overall_run28_eight"] != "NOT ACHIEVED"))
X, _ = made(think=.6); check("thinking on unit questions broken = seen", X["damage"]["UNITT"] == "LARGE DAMAGE" and any(x.startswith("UNITT part") for x in X["still_broken"]))
X, _ = made(broken="stone>lb"); check("one broken fact among twelve is named although the share still looks good", any("stone>lb" in x for x in X["still_broken"]))
X, _ = made(drop=[("UNITT", "203"), ("UNITT", "202")]); check("no thinking read of the unit questions: ten-test verdict not assessable, nine tests still read", X["overall"].startswith("NOT ASS") and X["seeds_used"] == ["201", "202", "203"] and len(X["seeds_with_nine_tests"]) == 3)
X, text = made(drop=[("GSMT", "203")]); check("a seed without every test does not count, in the table either, and is named", X["seeds_used"] == ["201", "202"] and any(x.startswith("seed 203, NEARF") for x in X["read_but_not_counted"]) and "READ BUT NOT COUNTED" in text and A.used(X, X["share"]["NEARF"], "W4") == A.mean([X["share"]["NEARF"][f"W4_s{s}"] for s in (201, 202)]))
X, _ = made(seeds=("201",)); check("one seed = NOT ASSESSABLE", X["overall"].startswith("NOT ASS"))
# ---- the fixed setting on the model itself
import torch
cfg = dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False); M = R.Q.QModel(cfg); o = tempfile.mkdtemp(); [os.makedirs(f"{o}/{x}") for x in ("claims", "results", "adapters", "own")]; g = torch.Generator().manual_seed(1)
with torch.no_grad():
    [p.copy_(torch.randn(p.shape, generator=g) * 0.05) for n, p in M.m.named_parameters() if n in M.init]
M.save_state(f"{o}/adapters/NWIDE_s201.pt"); x = torch.tensor([[5, 6, 7, 8, 9]]); lg = lambda: M.m(input_ids=x).logits.detach().clone(); full = lg(); up = lambda: {n: (dict(M.m.named_parameters())[n.replace("lora_A", "lora_B")] @ p).detach() for n, p in M.m.named_parameters() if n in M.init and "lora_A" in n}; U0 = up(); seen = {}
keep = R.read; R.read = lambda M, r, I, cfg, log: seen.update({r: (lg(), up())}) or []
for s in ("K4", "FULL"):
    inf = {}; M.reset(); R.work(M, f"GSMW__{s}__NWIDE_s201", "GSMW", {}, cfg, o, print, inf); seen[s] = (*seen["GSMW"], inf)
R.read = keep; best = lambda P: (lambda u, s, v: (u[:, :4] * s[:4]) @ v[:4])(*torch.linalg.svd(P.double(), full_matrices=False))
check("a K4 job reads the 4 strongest directions of every layer's update, a FULL job the adapter as saved", torch.allclose(seen["FULL"][0], full, atol=1e-5) and all(torch.allclose(seen["K4"][1][n].double(), best(U0[n]), atol=1e-3) for n in U0) and seen["K4"][2]["directions"] == 4 and seen["K4"][2]["read"] == "GSMW" and not torch.allclose(seen["K4"][0], full, atol=1e-3))
# ---- a night without anybody watching: failures
os.environ["T_START"] = str(__import__("time").time()); boom = [0]


def work(*a):
    boom[0] += 1; raise RuntimeError("made up")


hold, R.work = R.work, work; c2 = dict(R.CFG, SESSION_H=9); json.dump(dict(job="NWIDE_s202"), open(o + "/results/NWIDE_s202.json", "w")); R.run_job(M, "GSMW__K4__NWIDE_s202", {}, c2, o, print); check("one failed read: noted as skipped, the run goes on", J(o, "results", "GSMW__K4__NWIDE_s202.json")["skipped"].startswith("FAILED"))
for job in ("GENN", "UNITT__U"):
    R.FAILS[0] = 0
    try:
        R.run_job(M, job, {}, c2, o, lambda m: None); ended = False
    except SystemExit:
        ended = True
    check(f"{job} fails: given back, tried again in a fresh process", ended and not os.path.exists(f"{o}/claims/{job}") and not os.path.exists(f"{o}/results/{job}.json"))
R.FAILS[0] = 0; R.run_job(M, "GENN", {}, c2, o, lambda m: None); check("a second failure of the same job is noted", J(o, "results", "GENN.json")["skipped"].startswith("FAILED"))
[json.dump(dict(job=j), open(f"{o}/results/{j}.json", "w")) for j in R.GEN if j != "GENN"]; n0 = boom[0]; R.run_job(M, "NWIDE_s201", {}, c2, o, lambda m: None); check("a training whose examples failed is skipped, not tried", boom[0] == n0 and "was skipped" in J(o, "results", "NWIDE_s201.json")["skipped"]); R.work = hold; shutil.rmtree(o)
print(n_ok, "checks passed")
