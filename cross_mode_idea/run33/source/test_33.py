# test_33.py — checks of run 33's questions, rules and code without a GPU. The main check feeds the analysis REAL saved answers of runs 30 and 32 and asks for their known results back.
#   python test_33.py <tiny model dir> <unpacked run32_results> <unpacked run30_results>
import collections, copy, glob, json, os, random, re, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x33 as A
import run33 as R
TINY, D32, D30 = sys.argv[1:4]; n_ok = 0; J = lambda *p: json.load(open(os.path.join(*p))); X = J(HERE, "data33.json"); say = lambda d, k=1: f"The answer is {R.Q.fmt(round(d['golds'][0] * k, 4))}."; ids = lambda v: [d["id"] for d in v]


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name, flush=True)


# ---- the questions
G = X["gc2"]; c = collections.Counter((d["fact"], d["up"]) for d in G); num = lambda d: float(re.findall(r"\d+(?:\.\d+)?", d["q"])[0]); FAC = dict(glucose=18.016, calcium=4.008)
check("240 questions, 60 per fact and direction, wordings even, nothing twice", len({d["q"] for d in G}) == 240 and set(c.values()) == {60} and set(collections.Counter(d["word"] for d in G).values()) == {80})
check("golds by own factors (one common factor within 0.3%)", all(min(abs(g / (num(d) * FAC[d["fact"]] if d["up"] else num(d) / FAC[d["fact"]]) - 1) for g in d["golds"]) < .003 for d in G) and all((" mmol/L" in d["q"].split("?")[0].split(".")[0] + d["q"]) for d in G))
check("the asked unit is the last one", all(re.findall(r"mmol/L|mg/dL", d["q"])[-1] == ("mg/dL" if d["up"] else "mmol/L") for d in G))
d32 = J(D32, "data32.json"); it = J(D32, "items32.json"); own = {R.R27.norm(d["q"]) for d in d32["own"] + d32["more"]}
check("48 steroid questions, 8 per fact, not trained on, not read before in thinking mode", set(collections.Counter(d["fact"] for d in X["think2"]).values()) == {8} and len(X["think2"]) == 48 and not set(ids(X["think2"])) & set(ids(it["trn"])) and not {R.R27.norm(d["q"]) for d in X["think2"] + X["dose"] + G} & own and all(d["set"] == "new" for d in X["think2"]))
check("filed answers: one 0/1 per question", all(set(s) <= {"0", "1"} for v in X["filed"].values() for s in v.values()) and {t: len(next(iter(v.values()))) for t, v in X["filed"].items()} == dict(NOTEF=144, NEWF=64, D360=720, FACTF=200, NEARF=120, DRUGF=96, FRESHF=120, GSMW=200, GSMT=200, NOTET=96, MMLUT=96, UNITT=208) and all(len({len(s) for s in v.values()}) == 1 for v in X["filed"].values()))
# ---- the baseline
P = X["reader"]; check("reader: three numbers x factor", R.reading("One piece 7.5; each time 1.5; 6am, 12pm is 2 times") == [7.5, 1.5, 2.0] and R.reading("I think 3") is None and R.calculated(dict(fact="mme:oxycodone"), "One piece 10; each time 2; BID is 2 times", {"mme:oxycodone": 1.5}) == 60 and R.calculated(dict(fact="mme:oxycodone"), "?", {}) is None)
q = R.numbers_prompt(dict(fact="mme:codeine", q=""), "codeine 60 mg BID", P); check("reader prompt: nine worked examples, then the open question", q.count("<|im_start|>user") == 10 and q.endswith("Item: codeine\nOrder: codeine 60 mg BID<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n") and q.count(P["ask"]) == 1)
# ---- the rules
PASS = "A STRONGER REPAIR WITH LITTLE DAMAGE (11 tests)"; ok = {t: "LITTLE DAMAGE" for t in A.ELEVEN}; O = lambda rep="BETTER", n=3, **k: A.overall(rep, dict(ok, **k), n)
check("eleven tests and the repair, all needed", len(A.ELEVEN) == 11 and O() == O(GC2="LITTLE DAMAGE (a small loss is shown)") == PASS and O(NEARF="LARGE DAMAGE") == O(rep="WORSE") == O(GSMT="LARGE DAMAGE", GC2="LARGE DAMAGE") == "NOT ACHIEVED" and O(rep="NO CLEAR DIFFERENCE") == O(IFE="DAMAGED, size not bounded") == O(GC2="NOT TESTABLE (untouched under 20%)") == "OPEN")
check("missing test = no verdict; two seeds provisional; one none", O(GSMT="NOT ASSESSABLE") == O(n=1) == O(rep="NOT ASSESSABLE") == "NOT ASSESSABLE" and O(n=2) == "PROVISIONAL (2 of 3 seeds): " + PASS)
check("the middle outcome: only glucose and calcium not passed, and it says how", all(O(GC2=v) == f"GLUCOSE AND CALCIUM NOT PASSED ({v}); A STRONGER REPAIR, LITTLE DAMAGE ON THE OTHER 10 TESTS" for v in ("UNCLEAR", "LARGE DAMAGE", "DAMAGED, size not bounded")) and O(GC2="LARGE DAMAGE", FACTF="UNCLEAR") == "OPEN")
# ---- the analysis on real answers: run 30's own answers stand in for "combined, cut"
I30 = R.R30.load_items(D30); rows30 = {(j["job"].split("__")[0], j["job"][-3:]): j["rows"] for j in (json.load(open(p)) for p in glob.glob(os.path.join(D30, "results", "*__K4__NWIDE_s*.json")))}
rows32 = {(j["job"].split("__")[0], j["job"].split("__")[1], j["job"].split("__")[2]): j["rows"] for j in (json.load(open(p)) for p in glob.glob(os.path.join(D32, "results", "*__*__*.json")))}


def planted(p, r, down=None):
    """answers to the glucose and calcium questions: right with chance p, the same questions hard for everyone but for some noise; `down` = one (fact, up) that always fails"""
    hard = random.Random(5); return [dict(id=d["id"], text=say(d, 1 if .8 * hard.random() + .2 * r.random() < .1 + .8 * p and (d["fact"], d["up"]) != down else 7), tokens=9, ended=True) for d in G]


def made(src=lambda t, s: rows30[t, s], newf=lambda s: rows32["NEWF", "PICK", f"C_s{s}"], gc=(.5, .5), full_gc=.2, down=None, drop=(), seeds=R.SEEDS):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); [shutil.copy(p, o) for p in glob.glob(D30 + "/*.json") if "summary" not in p]; json.dump(dict(R.CFG, FREEZE_33="test"), open(o + "/config.json", "w")); json.dump({k: X[k] for k in ("gc2", "dose", "think2")}, open(o + "/items33.json", "w")); json.dump({}, open(o + "/adapters_sha.json", "w"))
    put = lambda job, rows: job in drop or json.dump(dict(job=job, rows=rows, minutes=1, freeze33="test"), open(f"{o}/results/{job}.json", "w")); r = random.Random(1); put("U33", [dict(x, set="GC2") for x in planted(gc[0], r)])
    for s in seeds:
        for t in (*A.NINE, "UNITT"):
            put(f"{t}__K4__C_s{s}", src(t, s))
        put(f"NEWF__K4__C_s{s}", newf(s)); put(f"GC2__K4__C_s{s}", planted(gc[1], r, down)); put(f"GC2__FULL__C_s{s}", planted(full_gc, r)); put(f"NEWF__FULL__B_s{s}", rows30["NEWF", s]); put(f"THINK2__FULL__C_s{s}", [dict(id=d["id"], text=say(d), tokens=5, closed=True) for d in X["think2"]]); put(f"THINK2__FULL__B_s{s}", [dict(id=d["id"], text=say(d, 7), tokens=5, closed=False) for d in X["think2"]])
    put("THINK2__U", [dict(id=d["id"], text=say(d, 7), tokens=5, closed=True) for d in X["think2"]]); F = {e["key"]: float(e["value"]) for e in R.RB.sheet()["entries"] if e["key"].startswith("mme:")}
    put("READER", [dict(id=d["id"], set=t, answer=d["golds"][0] if k % 4 else None, order="", text="", tokens=70, ended=True) for t, v in (("NOTEF", I30["D"]["confirm"]), ("NEWF", I30["new"])) for k, d in enumerate(v)]); a = A.analyse(o); t = A.report(a); shutil.rmtree(o); return a, t


a, t = made(); S = J(D30, "summary_x30.json")
want = {k: v for k, v in S["share"].items()} if "share" in S else {}
diff = [(t_, s, a["share"][t_][f"C4_s{s}"], X["filed"][t_][f"R30_s{s}"].count("1") / len(X["filed"][t_][f"R30_s{s}"])) for t_ in A.NINE if t_ != "IFE" for s in R.SEEDS]
check("run 30's own answers in, its filed shares out, difference to run 30 exactly 0", all(abs(x - y) < 1e-3 for _, _, x, y in diff) and all(a["diffs"][f"{t_}: C4 - R30"]["d"] == 0 for t_ in A.NINE if t_ != "IFE"))
print("    damage", a["damage"], "| IFEval compared on", a["diffs"]["IFE: C4 - U"]["n"], "prompts")
check("... and run 30's filed verdicts: little damage on its nine tests", all(a["damage"][t_].startswith("LITTLE DAMAGE") for t_ in A.NINE))
check("combined version's filed new-pattern answers against run 30: BETTER; a pass overall", a["repair"] == "BETTER" and a["overall"] == PASS and abs(a["diffs"]["NEWF: C4 - R30"]["d"] - .62) < .02)
check("the other questions", a["questions"]["factor and working against bare answers on new dose patterns, no cut"] == "WORKING HELPS" and a["questions"]["steroid facts taught in fast mode show in thinking mode"] == "CONFIRMED" and a["questions"]["the factor and working add to that"] == "YES" and a["questions"]["the same at the cut"] == "NOT ASSESSABLE" and "READING + CALCULATOR MORE ACCURATE" not in a["questions"]["144 notes (known since run 32): trained (no cut) against one fast reading + calculator without training"] and a["reader_no_answer"] == 52)
check("run 30's own weak direction is named, which its filed report missed", any("glucose" in x and "mmol/L" in x for x in a["broken"])); print("    ", *a["broken"], sep="\n     ")
b, _ = made(src=lambda t_, s: rows32[t_, "PICK", f"C_s{s}"] if (t_, "PICK", f"C_s{s}") in rows32 else rows30[t_, s]); S32 = J(D32, "summary_x32.json"); print("    run 32's answers without the cut:", b["damage"], b["overall"])
check("run 32's answers without the cut: taught drugs not passed, as filed", not b["damage"]["DRUGF"].startswith("LITTLE") and abs(b["diffs"]["DRUGF: C4 - U"]["d"] + .08) < .01 and b["overall"] != PASS)
b, t = made(newf=lambda s: rows30["NEWF", s]); check("run 30's own new-pattern answers: no clear difference, OPEN", b["repair"] == "NO CLEAR DIFFERENCE" and b["overall"] == "OPEN")
b, t = made(gc=(.6, .6), down=("calcium", False)); check("a planted broken direction is named and costs the pass", any(x.startswith("GC2 calcium, asked downwards") for x in b["broken"]) and not any("GC2 glucose" in x for x in b["broken"]) and b["overall"].startswith("GLUCOSE AND CALCIUM NOT PASSED") and "not on this list" not in t)
b, t = made(gc=(.3, .3), down=("calcium", True), full_gc=.1); check("the break known from run 32 (calcium upwards, about 30% to 0) is named from its low starting point", any(x.startswith("GC2 calcium, asked upwards") for x in b["broken"])); b, t = made(gc=(.1, .1)); check("groups that cannot fall are listed apart", any(x.startswith("GC2 ") for x in b["cannot_fall"]))
b, t = made(full_gc=.5); check("the fresh test does not see the known damage: it cannot clear the cut version", b["damage"]["GC2"].startswith("NOT TESTABLE (it does not") and b["overall"] == "OPEN")
b, t = made(gc=(.1, .1)); check("untouched under 20% on the fresh test: not testable, OPEN", b["damage"]["GC2"].startswith("NOT TESTABLE") and b["overall"] == "OPEN")
b, t = made(drop=("GSMT__K4__C_s203",)); check("a seed without every test: provisional", b["overall"].startswith("PROVISIONAL") and b["seeds_with_every_test"] == ["201", "202"] and all(b["diffs"][f"{x}: C4 - U (verdict)"]["seeds"] == ["201", "202"] for x in A.ELEVEN if x != "GSMT"))
for lost, word in ((dict([("203", 1.0)]), "LITTLE DAMAGE"), (dict([("201", .35), ("202", .35)]), "LARGE DAMAGE")):         # the incomplete seed must not change a word: once it is the bad one, once the good one
    cutdown = lambda q_, s, lost=lost: [dict(x, text="I do not know.") if q_ == "FACTF" and random.Random(x["id"]).random() < lost.get(s, 0) else x for x in rows30[q_, s]]
    b, t = made(src=cutdown, drop=("GSMT__K4__C_s203",)); check(f"a seed that does not count changes nothing: {word}", b["damage"]["FACTF"].startswith(word))
b, t = made(drop=[f"UNITT__K4__C_s{s}" for s in R.SEEDS]); check("no unit questions in thinking mode: verdict on ten tests, and its name says so", b["overall"] == "A STRONGER REPAIR WITH LITTLE DAMAGE (10 tests; run 30's unit and drug questions in thinking mode were not read)" and len(b["tests"]) == 10)
z = a["bare"]["FACTF"]; check("bare and with working: run 30's own answers in, run 30's recount out (11.8% bare on sheet facts, 0.6 on unit facts, 0 on drugs)", all(abs(100 * a["bare"][q_][g]["bare"]["n"] / a["bare"][q_][g]["answers"] - w) < .06 for q_, w in (("FACTF", 11.8), ("NEARF", .6), ("DRUGF", 0)) for g in ("C4", "R30")) and z["U"]["bare"]["n"] == 0 and z["C4"] == z["R30"] and set(a["bare"]) == set(A.ELEVEN) - {"IFE"} and "only a number" in A.report(a))
b, t = made(seeds=("201",)); check("one seed: not assessable", b["overall"] == "NOT ASSESSABLE")
for t_, k in (("FACTF", "facts"), ("NEARF", "near"), ("FRESHF", "fresh"), ("DRUGF", "drug")):         # C18: a planted broken group in every set
    it_ = {d["id"]: d for d in I30[k]}; g = [x for x in A.groups(dict(I30, gc2=G)) if x[0] == t_ and x[3] == .4]; F30 = dict(zip(sorted(it_), X["filed"][t_]["U"])); g = max(g, key=lambda x: np.mean([F30[i] == "1" for i in x[2]])); bad = set(g[2])
    b, _ = made(src=lambda q_, s: [dict(x, text="I do not know.") if x["id"] in bad else x for x in rows30[q_, s]] if q_ == t_ else rows30[q_, s]); check(f"planted broken group in {t_} is named: {g[1]}", any(x.startswith(f"{t_} {g[1]} (") for x in b["broken"]))


# ---- the time plan, from run 32's measured minutes (without the cut; answers at the cut may be longer, see the slow rows)
mean = lambda t_: float(np.mean([json.load(open(p))["minutes"] for p in glob.glob(f"{D32}/results/{t_}__PICK__C_s*.json")])); T = {t_: mean(t_) for t_ in ("NOTEF", "NEWF", "D360", "GC", "DRUGF", "FACTF", "NEARF", "FRESHF", "GSMW", "NOTET", "IFE", "MMLUT", "GSMT")}; T.pop("GC"); T.update(UNITT=51.5, GSMT=51.4, NOTET=14.1, MMLUT=26.7, FACTF=3.9, GC2=2 * float(np.mean([json.load(open(p))["minutes"] for p in glob.glob(f"{D32}/results/GC__full-K4__C_s*.json")])), CHK=T["NOTEF"], U33=2 * T["FACTF"] + 2, READER=3)
T["THINK2"] = float(np.mean([json.load(open(p))["minutes"] for p in glob.glob(f"{D32}/results/TRN__*__C_s*.json")] or [12.0]))
print("    minutes per job", {k: round(v, 1) for k, v in T.items()})


def finish(hours, slow=1.0, w0=.2):
    cfg = dict(R.CFG, SESSION_H=round(min(hours - .2, 11.4), 2), ADAPTERS={f"{f}_s{s}": 0 for f in ("C", "B", "NWIDE") for s in R.SEEDS}); jobs = R.job_list({}, cfg); end, bad, w = {}, set(), [w0, w0]
    while len(end) < len(jobs):
        k = w.index(min(w)); j = next((j for j in jobs if j not in end and all(d in end and end[d] <= w[k] for d in R.deps(j, {}, cfg))), None)
        if j is None:
            w[k] = min(e for e in [*end.values(), w[1 - k]] if e > w[k]); continue
        if any(d in bad for d in R.deps(j, {}, cfg)) or w[k] + R.HOURS[R.kind_of(j)] > cfg["SESSION_H"]:
            bad.add(j)
        else:
            w[k] += (T[R.kind_of(j)] + .6) / 60 * slow
        end[j] = w[k]
    return sum(all(f"{t_}__K4__C_s{s}" not in bad for t_ in (*A.ELEVEN, "NEWF")) for s in R.SEEDS), sum(j.startswith("THINK2") and j not in bad for j in jobs), round(max(e for j, e in end.items() if not j.startswith("THINK2")), 2), round(max(end.values()), 2)


for s in (1.0, 1.25, 1.5):
    print(f"    time x {s}, hours entered: (seeds with every test, steroid thinking reads of 7, verdict done at, end)", {h: finish(h, s) for h in (5.5, 6, 7, 8, 10, 12)}, flush=True)
check("7 hours are enough for the verdict, 8 for everything, 10 for the verdict at half as much time again", finish(7)[0] == 3 and finish(8)[:2] == (3, 7) and finish(10, 1.5)[0] == 3); check("no job takes longer than the time kept for it", all(T[k] / 60 <= R.HOURS[k] for k in T))
# ---- the cut and the adapter check on the model itself
import torch
o = tempfile.mkdtemp(); [os.makedirs(f"{o}/{x}") for x in ("claims", "results", "in/adapters")]; cfg = dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, SESSION_H=9); M = R.Q.QModel(cfg); g = torch.Generator().manual_seed(1)
with torch.no_grad():
    [p.copy_(torch.randn(p.shape, generator=g) * 0.05) for n, p in M.m.named_parameters() if n in M.init]
[M.save_state(f"{o}/in/adapters/C_s{s}.pt") for s in R.SEEDS]; cfg["ADAPTERS"] = {"C_s201": f"{o}/in/adapters/C_s201.pt"}; up = lambda: {n: (dict(M.m.named_parameters())[n.replace("lora_A", "lora_B")] @ p).detach().double() for n, p in M.m.named_parameters() if n in M.init and "lora_A" in n}; U0 = up(); seen = {}
keep = R.read; R.read = lambda M_, r, I, cfg_, log: seen.update({r: up()}) or []
for s in ("K4", "FULL"):
    inf = {}; M.reset(); R.work(M, f"GC2__{s}__C_s201", {}, cfg, o, print, inf); seen[s] = (seen.pop("GC2"), inf)
R.read = keep; best = lambda P_: (lambda u, s, v: (u[:, :4] * s[:4]) @ v[:4])(*torch.linalg.svd(P_, full_matrices=False))
check("K4 = the 4 strongest directions of each layer's update; FULL = as saved", all(torch.allclose(seen["K4"][0][n], best(U0[n]), atol=1e-3) and torch.allclose(seen["FULL"][0][n], U0[n], atol=1e-6) for n in U0) and seen["K4"][1]["directions"] == 4)
hold = R.R30.read; conf = I30["D"]["confirm"]; fil = dict(zip(sorted(ids(conf)), X["filed"]["NOTEF"]["C_s201"])); II = dict(D=I30["D"], filed33=X["filed"])
R.R30.read = lambda M_, r, I, c_, l: [dict(id=d["id"], text=say(d) if fil[d["id"]] == "1" else "?") for d in conf]; inf = {}; R.check_adapter(M, "C_s201", "FULL", II, cfg, lambda m: None, inf); good = inf["same_as_filed"]
R.R30.read = lambda M_, r, I, c_, l: [dict(id=d["id"], text="?") for d in conf]
try:
    R.check_adapter(M, "C_s201", "K4", II, cfg, lambda m: None, {}); R.check_adapter(M, "C_s201", "FULL", II, cfg, lambda m: None, {}); stopped = False
except AssertionError:
    stopped = True
R.R30.read = hold; check("the adapter check lets the right one through and stops a wrong one", good == 1.0 and stopped)
# ---- attaching
import argparse
ns = argparse.Namespace(inp=o + "/in", out=o); R.attach(ns, cfg, lambda m: None); check("attach finds the adapter", J(o, "adapters.json") == {f"C_s{s}": f"{o}/in/adapters/C_s{s}.pt" for s in R.SEEDS} and len(J(o, "adapters_sha.json")["C_s201"]) >= 16)
os.makedirs(o + "/in/b/adapters"); shutil.copy(o + "/in/adapters/C_s201.pt", o + "/in/b/adapters/"); R.attach(ns, cfg, lambda m: None); open(o + "/in/b/adapters/C_s201.pt", "ab").write(b"x")
for name, act in (("two different adapters of one name stop the run", lambda: R.attach(ns, cfg, lambda m: None)), ("one seed missing stops the run", lambda: (shutil.rmtree(o + "/in/b"), os.remove(o + "/in/adapters/C_s203.pt"), R.attach(ns, cfg, lambda m: None)))):
    try:
        act(); stopped = False
    except AssertionError as e:
        stopped = "STOP" in str(e)
    check(name, stopped)
# ---- failures
os.environ["T_START"] = str(__import__("time").time()); hold = R.work; R.work = lambda *a: 1 / 0; json.dump(dict(job="x"), open(o + "/results/CHK__FULL__C_s201.json", "w")); R.run_job(M, "GC2__K4__C_s201", {}, cfg, o, lambda m: None); check("a failed read is noted as skipped and the run goes on", J(o, "results", "GC2__K4__C_s201.json")["skipped"].startswith("FAILED"))
R.FAILS[0] = 0
try:
    R.run_job(M, "CHK__FULL__C_s202", {}, cfg, o, lambda m: None); ended = False
except SystemExit:
    ended = True
R.FAILS[0] = 0; R.run_job(M, "CHK__FULL__C_s202", {}, cfg, o, lambda m: None); R.run_job(M, "GC2__K4__C_s202", {}, cfg, o, lambda m: None)
check("a failed adapter check is tried once more, then everything on that adapter is skipped", ended and J(o, "results", "CHK__FULL__C_s202.json")["skipped"].startswith("FAILED") and "was skipped" in J(o, "results", "GC2__K4__C_s202.json")["skipped"]); R.work = hold; shutil.rmtree(o)
nb = [("".join(c["source"])) for c in J(HERE, "..", "run33_runner.ipynb")["cells"]]; check("the notebook carries the design as it stands and the hash of these files", any(c.split("\n", 1)[-1] == open(os.path.join(HERE, "..", "DESIGN33.md")).read() for c in nb) and any(R.freeze_hash(HERE) in c for c in nb))
print(n_ok, "checks passed")
