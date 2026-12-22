# test_27.py — checks of run 27's rules and code without a GPU.
#   python test_27.py <tiny model dir> <unpacked run26_results> <unpacked run25_results>
import json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x27 as A
import run27 as R
TINY, R26, R25 = sys.argv[1:4]; n_ok = 0; D = R.load_data(); I = dict(D=D); J = lambda *p: json.load(open(os.path.join(*p)))


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name)


# ---- the verdict rules on made-up answers
def shift(u, loss, k):                                       # a copy of u with `loss` of all answers turned wrong, and 6% shuffled
    v = u.copy(); r = np.random.default_rng(k); v[r.choice(np.where(u == 1)[0], round(loss * len(u)), replace=False)] = 0; j = r.choice(len(u), round(0.06 * len(u)), replace=False); v[j] = r.permutation(v[j]); return v


u = (np.arange(200) < 160).astype(float); f = lambda loss: A.damage(A.compare([shift(u, loss, k) for k in (1, 2, 3)], [u]), 0.10); L = "LITTLE DAMAGE"; six = {r: L for r in A.MARGIN}; O = lambda rep="REPAIR KEPT", use=True, n=3, **k: A.overall(rep, use, dict(six, **k), n)
check("no loss = LITTLE, 70 points = LARGE, 9 points = not LITTLE", f(0.0).startswith(L) and f(0.7) == "LARGE DAMAGE" and not f(0.09).startswith(L))
one_bad = A.compare([shift(u, 0.0, 1), shift(u, 0.0, 2), shift(u, 0.12, 3)], [u]); check("one bad seed blocks LITTLE DAMAGE", one_bad["lo"] > -0.10 and not A.damage(one_bad, 0.10).startswith(L))
check("all good = yes; one unclear or unbounded loss = open", O() == "A REPAIR WITH LITTLE DAMAGE" and O(NOTET="UNCLEAR") == O(IFE="DAMAGED, size not bounded") == O(FACTF="NOT TESTABLE") == O(rep="UNCLEAR") == "OPEN")
check("large damage, a weaker repair, or one that needs the forced start = not achieved", O(IFE="LARGE DAMAGE") == O(rep="REPAIR WEAKER") == O(use=False) == "NOT ACHIEVED")
check("two seeds = provisional, one seed or a missing test = none", O(n=2).startswith("PROVISIONAL") and O(n=1).startswith("NOT ASS") and A.overall("REPAIR KEPT", True, {"IFE": L}, 3).startswith("NOT ASS"))
# ---- the packed data
sh = lambda s: round(100 * s.count("1") / len(s), 1)
check("filed shares as in run 26's report", [sh(D["filed"][r]["U"]) for r in ("GSMT", "GSMW", "IFE", "MMLUT", "NOTET")] == [81.5, 80.5, 68.4, 80.2, 57.3] and [sh(D["filed"]["IFE"][a]) for a in A.OLD] == [38.3, 40.2, 27.3])
check("filed notes as in runs 23 and 25", [sh(D["ref"][a]["confirm"]) for a in ("U", "NTOOL_s201", *A.CLEAN)] == [2.1, 56.2, 71.5, 54.9, 60.4])
for s in R.CFG["SEEDS"]:
    ex = R.dose_examples(s, I); check(f"seed {s}: {len(ex)} dose examples, none is maths, none twice", all(d["kind"] != "gsm" for d, _ in ex) and len({d["q"] for d, _ in ex}) == len(ex))
check("notes traces belong to the cleaner labels", {(x["id"], x["a"]) for x in D["trace_notes"]} <= {(i, v) for i, v in D["clean"]})


# ---- the job queue and the time plan
def finish(hours, slow=1.0):
    """two workers, times measured in runs 25 and 26 (own answers and training: estimates): number of seeds with every test, and the end in hours"""
    T = dict(GENF=.17, GENOa=.22, GENOb=.22, GENT=.75, UFREE=.17, NALL=1.7, NOTEF=.05, GSMW=.09, FACTF=.1, NOTET=.23, IFE=.44, MMLUT=.44, GSMT=.87, MMLUC=.02, GSMP=.08, FACTS=.01)
    cfg = dict(R.CFG, SESSION_H=round(min(hours - 0.2, 11.4), 2)); jobs = R.job_list(I, cfg); end, bad, w = {}, set(), [0.15, 0.15]
    while len(end) < len(jobs):
        k = w.index(min(w)); j = next((j for j in jobs if j not in end and all(d in end and end[d] <= w[k] for d in R.deps(j, I, cfg))), None)
        if j is None:
            w[k] = min(e for e in [*end.values(), w[1 - k]] if e > w[k]); continue
        if any(d in bad for d in R.deps(j, I, cfg)) or w[k] + R.HOURS[R.kind_of(j)] > cfg["SESSION_H"]:
            bad.add(j)
        else:
            w[k] += T[R.kind_of(j)] * slow
        end[j] = w[k]
    return sum("UFREE" not in bad and all(f"{t}__NALL_s{s}" not in bad for t in R.TESTS) for s in R.CFG["SEEDS"]), round(max(end.values()), 2)


for slow in (1.0, 1.15):
    print(f"    time plan x {slow}, hours entered: (seeds with every test, end)", {h: finish(h, slow) for h in (4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 12)})
check("8.5 h gives three seeds and 6.5 h two, also when all is 15% slower", all(finish(8.5, s)[0] == 3 and finish(6.5, s)[0] >= 2 for s in (1.0, 1.15)))
check("same jobs in both orders", sorted(R.job_list(I, R.CFG)) == sorted(R.job_list(I, dict(R.CFG, SESSION_H=5.8))))
# ---- the whole analysis on full-size results with a known truth
items = J(R26, "items26.json"); gold = {d["id"]: d["golds"][0] for d in items["confirm"] + items["facts"]}; three = ("201", "202", "203")


def made(src, seeds=three, free=6, drop=()):
    """the filed answers of the untouched model (src U) or of the old repair (NTOOL) as if they were run 27's; notes = run 25's cleaner-label arm"""
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); put = lambda j, **k: json.dump(dict(job=j, minutes=1, **k), open(f"{o}/results/{j}.json", "w"))
    json.dump(items, open(o + "/items27.json", "w")); json.dump(dict(R.CFG), open(o + "/config.json", "w"))
    words = lambda k, tenths: [dict(id=d["id"], text=f"The answer is {gold[d['id']] if n % 10 < tenths else 1234567}.", tokens=9, ended=True) for n, d in enumerate(items[k])]
    put("UFREE", rows=[dict(x, set="NOTEF") for x in words("confirm", 0)] + [dict(x, set="FACTF") for x in words("facts", 6)])
    for s in seeds:
        a = f"NALL_s{s}"; rows = [x for x in J(R25, "results", f"NCLEAN_s{s}.json")["rows"] if x["set"] in ("confirm", "dev", "eval22")]; ev = {d["id"] for d in D["confirm"] + D["dev"]} | {d["id"] for d in D["eval22"] if d["kind"] != "gsm"}
        put(a, rows=[x for x in rows if x["id"] in ev], **{k: 0 for k in ("n_dose", "dose_steps", "own", "replay_steps", "lr", "skipped_steps", "steps_out_of_memory", "train_minutes", "loss_curve")})
        for r in R.TESTS + R.EXTRA:
            if (r, s) not in drop:
                put(f"{r}__{a}", read=r, arm=a, rows=words("confirm", free) if r == "NOTEF" else words("facts", 6) if r == "FACTF" else J(R26, "results", f"{r}__{src if src == 'U' else f'{src}_s{s}'}.json")["rows"])
    X = A.analyse(o); A.report(X); A.chart(X, o + "/c.png"); shutil.rmtree(o); return X


X = made("U"); check("untouched answers + run 25's notes = A REPAIR WITH LITTLE DAMAGE, all differences 0", X["overall"] == "A REPAIR WITH LITTLE DAMAGE" and all(abs(X["diffs"][f"{r}: new - untouched"]["d"]) < 1e-9 for r in A.MARGIN) and X["mixing"] == "NO LARGE COST")
check("right when finished, untouched, as recounted in run 25", [round(100 * X["right_if_finished"][r]["U"]) for r in ("GSMT", "NOTET")] == [97, 79] or [round(100 * X["right_if_finished"][r]["U"]) for r in ("GSMT", "NOTET")] == [98, 79])
X = made("NTOOL"); check("the old repair's answers = NOT ACHIEVED", X["overall"] == "NOT ACHIEVED" and {X["damage"][r] for r in ("GSMW", "IFE", "GSMT")} == {"LARGE DAMAGE"})
check("repair only with a forced start = NOT ACHIEVED", made("U", free=1)["overall"] == "NOT ACHIEVED"); check("two seeds = PROVISIONAL", made("U", three[:2])["overall"] == "PROVISIONAL (2 of 3 seeds): A REPAIR WITH LITTLE DAMAGE")
X = made("U", drop=[("GSMT", "203")]); check("third seed only partly tested = PROVISIONAL on the two complete ones", X["overall"].startswith("PROVISIONAL (2") and X["seeds_used"] == ["NALL_s201", "NALL_s202"])
check("a missing described read changes nothing", made("U", drop=[("FACTS", "201"), ("MMLUC", "201")])["overall"] == "A REPAIR WITH LITTLE DAMAGE")
# ---- training
import torch, qmodel as Q
cfg = dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, LORA_R=4, LORA_ALPHA=8); M = Q.QModel(cfg); ex = R.dose_examples("201", I)[:40]
E = [R.encode(M, M.prompt(d, False, hint=False), f"The answer is {Q.fmt(v)}.", 1024) for d, v in ex]; old = [M.fast_example(d, v, hint=False) for d, v in ex]
check("dose examples equal qmodel's token for token", [list(map(list, e)) for e in E] == [list(map(list, e)) for e in old])
state = lambda: {n: p.detach().clone() for n, p in M.m.named_parameters() if "lora_" in n}
M.reset(); M.train(old, 12, 7, 1e-3, 4, lambda m: None, mix=(old[:9], 5, 2)); a = state(); M.reset(); R.train_sets(M, dict(dose=(E, 12, 4), t=(E[:9], 5, 2)), 7, 1e-3, lambda m: None); c = state()
check("train_sets with two kinds = run 25's training, weight for weight", all(torch.equal(a[k], c[k]) for k in a) and any(float(v.abs().sum()) for v in a.values()))
real = M.m.forward; calls = [0]


def full_once(*x, **k):
    calls[0] += 1
    if calls[0] == 3:
        raise torch.cuda.OutOfMemoryError("made up")
    return real(*x, **k)


M.m.forward = full_once; r = R.train_sets(M, dict(dose=(E, 6, 4)), 7, 1e-3, lambda m: None); M.m.forward = real; check("a step that does not fit the memory is left out and counted", r[1] == 1 and calls[0] == 6)
R.fresh_start(M, 5); a = state(); R.fresh_start(M, 6); b = state(); R.fresh_start(M, 5); c = state(); k = next(n for n in a if "lora_A" in n)
check("the start comes from the seed, with peft's spread", all(torch.equal(a[n], c[n]) for n in a) and not torch.equal(a[k], b[k]) and abs(float(a[k].std() / M.init[k].std()) - 1) < 0.15 and all(float(v.abs().max()) == 0 for n, v in a.items() if "lora_B" in n))
check("too long = left out, not cut", R.encode(M, "a b c " * 50, "d", 60) is None)
x = R.encode(M, "Hello there", "General answer", 99); check("loss only on the answer, which ends with the stop token", x[1][:2] == [-100, -100] and x[1][-1] == x[0][-1] == M.eos[0])
print(n_ok, "checks passed")
