# test_31.py — checks of run 31's rules and code without a GPU.
#   python test_31.py <tiny model dir> <unpacked run23v2_results> <unpacked run28_results>
import json, os, shutil, sys, tempfile, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x31 as A
import run31 as R
TINY, R23D, R28D = sys.argv[1:4]; n_ok = 0; J = lambda *p: json.load(open(os.path.join(*p))); X, NOTES = R.load31(); D = R.R27.load_data(); SH = R.RB.sheet(); CFG = dict(R.CFG)


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name)


# ---- the notes and the label rule
L23 = {**J(R23D, "labels", "L23_a.json"), **J(R23D, "labels", "L23_b.json")}; T23 = {d["id"]: d for d in J(R23D, "items23.json")["train"]}; as_x = lambda v: dict(trace=v["trace"], state="closed" if v["closed"] else "open")
got = {i: R.read_label(d, as_x(L23[i]), SH) for i, d in T23.items()}
check("the label rule on run 23's thinking gives exactly run 28's 738 labels", {i: v for i, (v, _) in got.items() if v is not None} == dict(map(tuple, D["clean"])))
check("862 notes, 735 with unfinished thinking, each the start of the filed one", len(NOTES) == 862 and all((d["trace"] is not None) == (got[d["id"]][1] == "not finished") and (d["trace"] is None or L23[d["id"]]["trace"].startswith(d["trace"]) and len(d["trace"]) > 0.8 * len(L23[d["id"]]["trace"])) for d in NOTES))
check("the notes are run 23's, the rule gives the same label with and without the other fields", all(d["q"] == T23[d["id"]]["q"] for d in NOTES) and all(R.read_label({k: T23[i][k] for k in ("id", "q", "fact", "kind", "unit", "dim")}, as_x(L23[i]), SH) == got[i] for i in list(T23)[:300]))
p = lambda *a: R.pick(a, 0.005)
check("two that agree win, also over a third; an only answer counts; two different ones do not", p(36.0, 54.0, 36.0) == (36.0, "two agree") and p(54.0, 36.0, 36.0) == (36.0, "two agree") and p(None, 36.0, None) == (36.0, "only answer") and p(36.0, 54.0, None) == (None, "they differ") and p(1.0, 2.0, 3.0)[0] is None and p(None, None, None) == (None, "no answer") and p(0.0, 0.0)[1] == "two agree" and p(70.5, 70.7)[1] == "two agree")
# ---- verdict words
V = lambda d, lo, hi, l2, n=3, h2=None: A.better(dict(d=d, lo=lo, hi=hi, lo_seeds=l2, hi_seeds=hi if h2 is None else h2), n)
check("verdict words", V(.1, .03, .17, .01) == "BETTER" and V(.08, .02, .14, -.02).startswith("BETTER ON THESE SEEDS") and V(-.1, -.2, -.03, -.2, h2=-.01) == "WORSE" and V(-.08, -.14, -.02, -.2, h2=.03).startswith("WORSE ON THESE SEEDS") and V(.02, -.04, .08, -.1) == "NO LARGE DIFFERENCE" and V(.05, -.02, .12, -.1) == "UNCLEAR" and V(.1, .03, .17, .01, 2).startswith("PROVISIONAL") and V(.1, .03, .17, .01, 1).startswith("NOT ASS"))


# ---- the time plan: hours per job from run 28's, 23's and 24's measured minutes. The asks are the uncertain part (0.12 to 0.19 s per step of 16 notes, slower late in the thinking): a low, a middle and a high guess
ASKS_H = dict(low=(1.07, 1.65, .75), middle=(1.25, 1.8, .85), high=(1.40, 1.97, .9))


def finish(hours, slow=1.0, asks="middle"):
    """plays the two workers: (trainings, seeds with all tests, halves of the third ask, end). The halves of an ask are not equally long, and an idle worker looks again every 20 s, as on Kaggle"""
    a, b, c = ASKS_H[asks]; T = dict(ASK1a=a, ASK1b=a * 1.03, ASK2a=b * 1.04, ASK2b=b, ASK3a=c, ASK3b=c * 1.03, GENF=.21, GENOa=.25, GENOb=.25, GENT=.73, GENN=.15, NMORE=1.95, NOTEF=.01, GSMW=.08, FACTF=.05, NEARF=.02, DRUGF=.02, NEWF=.01, NOTET=.23, IFE=.40, MMLUT=.42, GSMT=.85)
    cfg = dict(CFG, SESSION_H=round(min(hours - 0.2, 11.4), 2)); jobs = R.job_list({}, cfg); end, bad, w, third = {}, set(), [0.15, 0.15], []
    while len(end) < len(jobs):
        k = w.index(min(w)); j = next((j for j in jobs if j not in end and all(d in end and end[d] <= w[k] for d in R.deps(j, {}, cfg))), None)
        if j is None:
            w[k] += 20 / 3600; continue
        if j.startswith("ASK3") and w[k] + R.HOURS[j] > cfg["SESSION_H"] - cfg["AFTER_ASK3_H"]:
            pass
        elif any(d in bad for d in R.deps(j, {}, cfg)) or w[k] + R.HOURS[R.kind_of(j)] > cfg["SESSION_H"]:
            bad.add(j)
        else:
            w[k] += T[R.kind_of(j)] * slow; third += [j] if j.startswith("ASK3") else []
        end[j] = w[k]
    return sum(f"NMORE_s{s}" not in bad for s in CFG["SEEDS"]), sum(all(f"{t}__NMORE_s{s}" not in bad for t in R.TESTS) for s in CFG["SEEDS"]), len(third), round(max(end.values()), 2)


print("    (trainings, seeds with all tests, halves of the third ask, end in hours)")
for a in ASKS_H:
    print(f"    asks {a}: 12 h, all jobs x 0.85 to 1.2:", {s: finish(12, s, a) for s in (0.85, 0.9, 1.0, 1.1, 1.2)}, "| hours entered:", {h: finish(h, 1.0, a) for h in (7, 8, 9, 10, 11)})
check("12 h: three trainings and every test of three seeds, whatever the asks take; 20% slower: still three trainings", all(finish(12, 1.0, a)[:2] == (3, 3) and finish(12, 1.2, a)[0] == 3 and finish(12, 1.2, a)[3] < 11.7 for a in ASKS_H))


# ---- the whole analysis on full-size answers with a known truth: run 28's raw answers as if they were run 31's
def made(boost=0, seeds=("201", "202", "203"), drop=(), n_right=500, n_wrong=100):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); os.makedirs(o + "/own"); put = lambda j, **k: json.dump(dict(job=j, minutes=1, **k), open(f"{o}/results/{j}.json", "w")); [shutil.copy(f"{R28D}/{f}", o) for f in ("items27.json", "items28.json")]; json.dump(CFG, open(o + "/config.json", "w"))
    G = X["score"]["train"]; ids = [d["id"] for d in NOTES]; lab = {i: G[i]["golds"][0] if k < n_right else 1234567.0 for k, i in enumerate(ids[:n_right + n_wrong])}
    for j in R.ASKS:
        Y = [dict(id=i, label=lab.get(i), why="ok" if i in lab else "not finished") for i in ids[j[4] == "b"::2]] if j[3] in "12" else []; json.dump(Y, open(f"{o}/own/{j}.json", "w")); put(j, rows=[])
    [(shutil.copy(f"{R28D}/own/{g}.json", o + "/own"), put(g, rows=[], n=1, kept=1)) for g in R.GENS]; conf = {d["id"]: d for d in D["confirm"]}
    for s in seeds:
        rows = J(R28D, "results", f"NNEAR_s{s}.json")["rows"]; hit = set(sorted(conf)[:boost]); rows = [dict(x, text=f"The answer is {R.Q.fmt(conf[x['id']]['golds'][0])}.") if x["set"] == "confirm" and x["id"] in hit else x for x in rows]; put(f"NMORE_s{s}", rows=rows, n_dose=1, loss_curve=0)
        for t in R.TESTS + R.EXTRA:
            if (t, s) not in drop:
                put(f"{t}__NMORE_s{s}", read=t, arm=f"NMORE_s{s}", rows=J(R28D, "results", f"{t}__NNEAR_s{s}.json")["rows"])
    Z = A.analyse(o); A.report(Z); A.chart(Z, o + "/c.png"); shutil.rmtree(o); return Z


Z = made(); S28 = J(R28D, "summary_x28.json"); print("   ", Z["better"], "|", Z["overall_run28_rule"], "|", Z["labels"]["together"], "| IFEval checked here:", not Z["ifeval_note"])
check("run 28 against itself: every difference is 0, NO LARGE DIFFERENCE", all(abs(v["d"]) < 1e-9 for k, v in Z["diffs"].items() if k.endswith("new - run 28")) and Z["better"] == "NO LARGE DIFFERENCE" and sum(k.endswith("new - run 28") for k in Z["diffs"]) >= 12)
check("run 28's filed damage verdicts and shares come back", all(Z["damage"][r] == S28["damage"][r] for r in Z["damage"]) and {"FACTF", "NEARF", "DRUGF", "GSMT", "GSMW", "NOTET", "MMLUT"} <= set(Z["damage"]) and all(abs(Z["share"][r][f"NMORE_s{s}"] - S28["share"][r][f"NNEAR_s{s}"]) < 1e-9 and Z["share"][r]["U"] == S28["share"][r]["U"] for r in Z["share"] if r != "IFE" for s in (201, 202, 203)))
check("the labels are counted right: 574 of 738 before, 500 of 600 new", (Z["labels"]["run28"]["labels"], Z["labels"]["run28"]["right"]) == (738, 574) and (Z["labels"]["new"]["labels"], Z["labels"]["new"]["right"]) == (600, 500) and Z["labels"]["by_reason"]["two agree"]["labels"] == 600)
check("confirm notes split by their labels: all 144 are in one group", sum(g["notes"] for g in Z["by_labels"].values()) == 144 and Z["by_labels"]["dose pattern in no training note"]["notes"] == 13)
check("own answers equal to run 28's are found equal", all(a == b for a, b in (Z["own_answers"][g]["same_as_run28"] for g in R.GENS)))
Z = made(boost=60); check("60 more notes right = BETTER", Z["better"] == "BETTER" and Z["diffs"]["confirm: new - run 28"]["d"] > 0.1)
Z = made(boost=60, n_right=150); check("only 150 more right labels: the question was not tested", Z["better"].startswith("NOT TESTED"))
Z = made(seeds=("201", "202"), drop=[("GSMT", "202")]); check("a read that one seed has is compared with run 28's same seed", Z["diffs"]["GSMT: new - run 28"]["d"] == 0); check("two seeds: provisional; one with all tests: no damage verdict", Z["better"].startswith("PROVISIONAL") and Z["overall_run28_rule"].startswith("NOT ASS"))
Z = made(seeds=()); check("no training: a report all the same", Z["better"] == "NOT ASSESSABLE")
# ---- asking: the tiny model
import torch
cfg = dict(CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, LORA_R=4, LORA_ALPHA=8, BS_ASK=4); M = R.Q.QModel(cfg); o = tempfile.mkdtemp(); its = [dict(d, trace="Okay" if d["trace"] else None) for d in NOTES[:10]]; quiet = lambda m: None
one = R.ask(M, its, dict(rounds=[12], sample=None), cfg, quiet, o + "/a.json"); two = R.ask(M, its, dict(rounds=[5, 7], sample=None), cfg, quiet, o + "/b.json"); same = sum(one[i]["trace"] == two[i]["trace"] for i in one)
print("    greedy in one go and in two rounds, same text:", same, "of", len(one)); check("two rounds go on where the first stopped", same >= 8 and all(x["tokens"] <= 12 and x["trace"].startswith(d["trace"] or "") for d, x in zip(its, two.values())))
calls, real = [], R._think_batch


def flaky(M_, texts, *a):
    calls.append(len(texts))
    if len(calls) == 2:
        raise torch.cuda.OutOfMemoryError("made up")
    return real(M_, texts, *a)


R._think_batch = flaky; S = R.ask(M, its, dict(rounds=[4], sample=None), cfg, quiet, o + "/c.json"); check("out of memory: half the batch from there on, every note still answered once", calls == [4, 4, 2, 2, 2] and all(x["rounds"] == 1 for x in S.values()))
P = J(o, "c.json"); [P[i].update(rounds=0, trace="", tokens=0) for i in list(P)[:3]]; json.dump(P, open(o + "/c.json", "w")); calls[:] = [0, 0]; R.ask(M, its, dict(rounds=[4], sample=None), cfg, quiet, o + "/c.json"); check("started again: only the notes that were not done", sum(calls) == 3); R._think_batch = real
s1, s2, s3 = (R.ask(M, its, dict(rounds=[8], sample=dict(temperature=0.6, top_p=0.95, top_k=20, seed=k)), cfg, quiet, f"{o}/s{n}.json") for n, k in enumerate((1, 1, 2))); check("sampled: the same seed gives the same text, another seed another one", s1 == s2 and s1 != s3)
M.think_close, keep = M.tok("e", add_special_tokens=False)["input_ids"][0], M.think_close; r = R._think_batch(M, ["The answer is"] * 2, 60, dict(temperature=5.0, top_p=1.0, top_k=0), 1); M.think_close = keep; check("the end of the thinking stops the note and is not part of the text", all(s in ("open", "closed", "ended") for *_, s in r) and all(n <= 60 for _, n, _ in r))
# ---- training examples: run 28's, with the new labels in between
os.makedirs(o + "/own"); ids = [d["id"] for d in NOTES]
for j in R.ASKS:
    json.dump([dict(id=i, label=7.0 if k < 150 else None) for k, i in enumerate(ids) if (k % 2 == (j[4] == "b"))] if j[3] == "1" else [], open(f"{o}/own/{j}.json", "w"))
new, how = R.new_labels(o, dict(notes31=NOTES), cfg); check("only answers become labels, 150 of them", len(new) == 150 and how == {"only answer": 150, "no answer": 712})
os.makedirs(o + "/claims"); os.makedirs(o + "/results"); os.environ["T_START"] = str(time.time()); [json.dump(dict(job=j), open(f"{o}/results/{j}.json", "w")) for j in R.ASKS + R.GENS]; c2 = dict(cfg, SMOKE=False, MIN_NEW=151)
R.run_job(M, "NMORE_s201", dict(notes31=NOTES), c2, o, quiet); check("too few new labels: no training, and it says why", J(o, "results", "NMORE_s201.json")["skipped"].startswith("TOO FEW NEW LABELS (150"))
os.environ["T_START"] = str(time.time() - 5 * 3600); R.run_job(M, "ASK3a", dict(notes31=NOTES), dict(c2, SESSION_H=11.4), o, quiet); r = J(o, "results", "ASK3a.json"); check("late: the third ask is left out and does not block the training", "no time" in r["left_out"] and not r.get("skipped") and J(o, "own", "ASK3a.json") == [])
os.environ["T_START"] = str(time.time()); os.remove(o + "/results/ASK3a.json"); bad = R.ask


def broken(*a):
    raise RuntimeError("made up")


R.ask = broken; [os.remove(p) for p in (o + "/claims/ASK3a.tries",)]; given = 0
try:
    R.run_job(M, "ASK3a", dict(notes31=NOTES), c2, o, quiet)
except SystemExit:
    given = 1
R.FAILS[0] = 0; R.run_job(M, "ASK3a", dict(notes31=NOTES), c2, o, quiet); R.ask = bad; r = J(o, "results", "ASK3a.json"); check("the third ask fails: tried again once, then left out, the training still runs", given and "made up" in r["left_out"] and not r.get("skipped") and J(o, "own", "ASK3a.json") == [])
json.dump(dict(job="ASK2a", skipped="NO TIME LEFT"), open(o + "/results/ASK2a.json", "w")); os.environ["T_START"] = str(time.time()); R.run_job(M, "NMORE_s202", dict(notes31=NOTES), c2, o, quiet); check("a missing ask skips the training", "ASK2a was skipped" in J(o, "results", "NMORE_s202.json")["skipped"]); shutil.rmtree(o)
print(n_ok, "checks passed")
