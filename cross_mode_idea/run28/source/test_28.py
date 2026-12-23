# test_28.py — checks of run 28's rules and code without a GPU.
#   python test_28.py <tiny model dir> <unpacked run27_results>
import json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x28 as A
import near28 as N
import run28 as R
TINY, R27D = sys.argv[1:3]; n_ok = 0; J = lambda *p: json.load(open(os.path.join(*p))); D = R.R27.load_data(); W = R.new_items()


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name)


# ---- the questions
check("sizes 900 / 120 / 96 / 64, nothing twice", [len(N.practice()), *(len(W[k]) for k in ("near", "drug", "new"))] == [900, 120, 96, 64] and len({d["q"] for d in N.practice() + W["near"] + W["drug"] + W["new"]}) == 1180)
check("same questions every time", N.practice() == N.practice() and N.nearf() == N.nearf() and N.drugf() == N.drugf())
T = lambda q, *g: N.right(dict(golds=list(g)), q)
check("the reader", T("So 3 x 1000 = 3000 mg.\n\nFinal answer: **3000**", 3000) and T("The answer is 0.45 mL.", 0.45) and T("$\\boxed{16.1}$", 16.0934) and not T("The answer is 40.", 2000) and not T("", 5) and T("about 1,500 mL\n\nFinal answer: 1,500", 1500))
for d in W["near"] + W["drug"]:
    assert N.right(d, f"The answer is {R.Q.fmt(d['golds'][0])}.") and not N.right(d, f"The answer is {R.Q.fmt(d['golds'][0] * 10)}."), d
check("every new test question: its own gold is right, ten times it is wrong", True)
check("MME slips are seen", any(d["mme"] for d in W["drug"]) and all(N.says_mme(d, f"The answer is {R.Q.fmt(d['mme'][0])}.") and not N.right(d, f"The answer is {R.Q.fmt(d['mme'][0])}.") for d in W["drug"] if d["mme"]))
check("temperature within 0.2 degrees, small answers to two decimals", not N.right(dict(fact="C>F", golds=[97.5]), "The answer is 98.6.") and N.right(dict(fact="C>F", golds=[97.52]), "about 97.5") and not N.right(dict(golds=[0.12]), "The answer is 0.1.") and N.right(dict(golds=[0.127]), "The answer is 0.13."))
T_ = {(d["shape"], N._numbers(d["q"])) for d in W["drug"]}; check("no practised drug question has the numbers of a tested one", not [1 for d in N.practice() if d["fact"] == "dose arithmetic" for k in (0, 1, 3) if (k, N._numbers(d["q"])) in T_ and ("total per day", "tablets are", None, "suspension")[k] in d["q"]])
# ---- rules
six = {r: "LITTLE DAMAGE" for r in A.MARGIN}; O = lambda n=3, use=True, rep="REPAIR KEPT", tests=A.MARGIN, **k: A.overall(rep, use, dict(six, **k), tests, n)
check("eight tests needed; one large damage = not achieved; one unclear = open", len(A.MARGIN) == 8 and O() == "A REPAIR WITH LITTLE DAMAGE" and O(NEARF="LARGE DAMAGE") == O(rep="REPAIR WEAKER") == O(use=False) == "NOT ACHIEVED" and O(DRUGF="UNCLEAR") == "OPEN")
check("the six-test line ignores the new tests; two seeds provisional; one none", O(tests=A.SIX, NEARF="LARGE DAMAGE") == "A REPAIR WITH LITTLE DAMAGE" and O(n=2).startswith("PROV") and O(n=1).startswith("NOT ASS"))


# ---- the time plan
def finish(hours, slow=1.0):
    T = dict(GENF=.22, GENOa=.26, GENOb=.26, GENT=.74, GENN=.25, GENX=.38, UFREE=.25, NNEAR=1.77, NCTL=1.8, NOTEF=.02, GSMW=.08, FACTF=.1, NEARF=.05, DRUGF=.05, NEWF=.03, NOTET=.23, IFE=.44, MMLUT=.45, GSMT=.88, MMLUC=.02, GSMP=.08, FACTS=.01)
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
    return sum(all(f"{t}__NNEAR_s{s}" not in bad for t in R.TESTS) for s in R.CFG["SEEDS"]), sum(all(f"{t}__NCTL_s{s}" not in bad for t in ("FACTF", "NEARF")) for s in R.CFG["SEEDS"]), round(max(end.values()), 2)


for s in (1.0, 1.1, 1.2):
    print(f"    time x {s}, hours entered: (treatment seeds with all tests, control seeds with the nearness tests, end)", {h: finish(h, s) for h in (6, 7, 8, 9, 10, 12)})
check("12 h: all six trainings; 20% slower: three treatment seeds still complete", finish(12)[:2] == (3, 3) and finish(12, 1.2)[0] == 3)
# ---- the whole analysis on full-size answers with a known truth (run 27's raw answers as if they were run 28's)
items = J(R27D, "items27.json"); allq = {d["id"]: d for v in (items["confirm"], items["facts"], W["near"], W["drug"], W["new"]) for d in v}


def made(near=0.9, ctl=0.5, seeds=("201", "202", "203"), drop=()):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); put = lambda j, **k: json.dump(dict(job=j, minutes=1, **k), open(f"{o}/results/{j}.json", "w"))
    json.dump(items, open(o + "/items27.json", "w")); json.dump(W, open(o + "/items28.json", "w")); json.dump(dict(R.CFG), open(o + "/config.json", "w"))
    U = {k: [x for x in J(R27D, "results", "UFREE.json")["rows"] if x["set"] == k] for k in ("NOTEF", "FACTF")}; r = np.random.default_rng(1)
    say = lambda its, p: [dict(id=d["id"], text=f"The answer is {R.Q.fmt(allq[d['id']]['golds'][0]) if u < p else 987654}.", tokens=9, ended=True) for d, u in zip(its, r.permutation(len(its)) / len(its))]; its = dict(NEARF=W["near"], DRUGF=W["drug"], NEWF=W["new"])
    put("UFREE", rows=[x for v in U.values() for x in v] + [dict(x, set=k) for k, v in its.items() for x in say(v, 0.9 if k != "NEWF" else 0.02)])
    for arm, p in (("NNEAR", near), ("NCTL", ctl)):
        for s in seeds:
            a = f"{arm}_s{s}"; src = "202" if s == "203" else s; F = J(R27D, "results", f"NALL_s{src}.json")["rows"]
            put(a, rows=F + [dict(x, set="new") for x in say(W["new"], 0.4)], loss_curve=0)
            for t in (R.TESTS + R.EXTRA if arm == "NNEAR" else R.CONTROL):
                if (t, s) in drop:
                    continue
                f = f"{R27D}/results/{t}__NALL_s{src}.json"; put(f"{t}__{a}", read=t, arm=a, rows=(U["FACTF"] if arm == "NNEAR" and p > .8 else J(f)["rows"]) if t == "FACTF" else say(its[t], p if t != "NEWF" else 0.4) if t in its else J(f)["rows"])
    X = A.analyse(o); A.report(X); A.chart(X, o + "/c.png"); shutil.rmtree(o); return X


X = made(); print("   ", X["damage"], "|", X["overall"], "|", X["nearness"], "| IFEval note:", bool(X["ifeval_note"]))
check("untouched answers on the near questions = little damage there, and nearby practice helps", all(X["damage"][k].startswith("LITTLE") for k in ("FACTF", "NEARF", "DRUGF")) and X["nearness"] == "NEARBY PRACTICE HELPS")
check("the control arm is compared with the untouched model and run 27 too; 22 facts drawn again", X["diffs"]["NEARF: control arm - untouched"]["d"] < -0.3 and "FACTF: control arm - run 27" in X["diffs"] and X["nearness_by_fact"]["facts"] == 22 and X["nearness_by_fact"]["lo"] > 0)
check("the filed shares come back: run 27 against itself is 0", abs(X["diffs"]["GSMW: new - run 27"]["d"]) < 1e-9 and abs(X["diffs"]["confirm: new - run 27"]["d"]) < 1e-9 and X["repair"] == "REPAIR KEPT" and X["share"]["FACTF"]["U"] == 0.495)
check("compared with run 27 on the same two seeds only", X["diffs"]["FACTF: new - run 27"]["seeds"] == ["NNEAR_s201", "NNEAR_s202"])
X = made(near=0.5); check("near questions broken = NOT ACHIEVED, no help over the control", X["damage"]["NEARF"] == "LARGE DAMAGE" and X["overall"].startswith("NOT ACHIEVED") or X["ifeval_note"] and X["damage"]["NEARF"] == "LARGE DAMAGE")
X = made(drop=[("GSMT", "203")]); check("a seed without every test does not count", X["seeds_used"] == ["NNEAR_s201", "NNEAR_s202"])
X = made(drop=[("NEARF", "203"), ("NEARF", "202")]); check("too few seeds = NOT ASSESSABLE", X["overall"].startswith("NOT ASS") and X["nearness"].startswith("NOT ASS"))
# ---- training: the two arms differ only in the extra examples
import torch
cfg = dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, LORA_R=4, LORA_ALPHA=8); M = R.Q.QModel(cfg); ex = R.R27.dose_examples("201", dict(D=D))[:20]
E = [R.R27.encode(M, M.prompt(d, False, hint=False), f"The answer is {R.Q.fmt(v)}.", 1024) for d, v in ex]; state = lambda: {n: p.detach().clone() for n, p in M.m.named_parameters() if "lora_" in n}; seen = []; real = M.m.forward


def spy(*x, **k):
    seen.append(k["input_ids"].clone()); return real(*x, **k)


M.m.forward = spy; runs = []
for extra in (E[10:15], E[15:20]):
    seen.clear(); R.R27.fresh_start(M, 7); R.R27.train_sets(M, dict(dose=(E[:10], 8, 4), f_extra=(extra, 4, 2)), 7, 1e-3, lambda m: None); runs.append([x.clone() for x in seen])
M.m.forward = real; same = [a.shape == b.shape and bool((a == b).all()) for a, b in zip(*runs)]; check("same batches at the same steps, except the extra ones", len(same) == 12 and sum(same) == 8)
# ---- a night without anybody watching: failures
o = tempfile.mkdtemp(); [os.makedirs(f"{o}/{x}") for x in ("claims", "results")]; os.environ["T_START"] = str(__import__("time").time()); boom = [0]


def work(*a):
    boom[0] += 1; raise RuntimeError("made up")


keep, R.work = R.work, work; c2 = dict(R.CFG, SESSION_H=9); json.dump(dict(job="NNEAR_s202"), open(o + "/results/NNEAR_s202.json", "w")); R.run_job(M, "GSMW__NNEAR_s202", {}, c2, o, print); check("one failed read: noted as skipped, the run goes on", J(o, "results", "GSMW__NNEAR_s202.json")["skipped"].startswith("FAILED")); R.FAILS[0] = 0
try:
    R.run_job(M, "GENX", {}, c2, o, lambda m: None); ended = False
except SystemExit:
    ended = True
check("a failed job that others need: given back at once, tried again in a fresh process", ended and not os.path.exists(o + "/claims/GENX") and not os.path.exists(o + "/results/GENX.json"))
R.FAILS[0] = 0; R.run_job(M, "GENX", {}, c2, o, lambda m: None); check("a second failure of the same job is noted", J(o, "results", "GENX.json")["skipped"].startswith("FAILED"))
[json.dump(dict(job=j), open(f"{o}/results/{j}.json", "w")) for j in ("GENT", "GENOa", "GENOb", "GENF", "GENN")]; n0 = boom[0]; R.run_job(M, "NNEAR_s201", {}, c2, o, lambda m: None)
check("a training whose examples failed is skipped, not tried", boom[0] == n0 and "was skipped" in J(o, "results", "NNEAR_s201.json")["skipped"]); R.work = keep; shutil.rmtree(o)
print(n_ok, "checks passed")
