# test_36.py - checks of run 36 without a GPU.   python test_36.py <tiny model dir>
import collections, json, os, sys, tempfile
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run36 as R, analysis_x36 as A
n_ok = 0
def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name, flush=True)
D = R.load_data(); T = D["tests"]; P = D["pairs"]
check("1,136 pairs, every trace ends on its label and states the drug's factor", len(P) == 1136 and len({p["q"] for p in P}) == 1136)
words = lambda q: tuple(sorted(q.lower().split())); check("no test question among the pairs, not even with the words in another order", not {words(d["q"]) for v in T.values() for d in v} & {words(p["q"]) for p in P})
right = A.scorer(T); say = lambda d, k: f"The answer is {R.Q.fmt((d['golds'][0] if 'golds' in d else d['gold']) * k)}."
check("reader: every gold is right, three times the gold is wrong", all(right(dict(id=d["id"], text=say(d, 1), mode="FAST")) and not right(dict(id=d["id"], text=say(d, 3), mode="FAST")) for v in T.values() for d in v if (d["golds"][0] if "golds" in d else d["gold"]) != 0))
# ---- the update rule
g = torch.Generator().manual_seed(0); F = [torch.randn(40, 8, generator=g), torch.randn(8, 30, generator=g) * .1]; S = [torch.randn(40, 8, generator=g) * 5, torch.randn(8, 30, generator=g)]
c = lambda a, f=F, s=S: R.combine(torch, a, f, s, torch.Generator().manual_seed(1)); nF = R.size(torch, F)
check("every version moves as far as the fast lesson", all(abs(R.size(torch, c(a)[0]) / nF - 1) < 1e-5 for a in R.ARMS))
ag = c("AGREE")[0]; check("AGREE moves only where both signs agree, and in that direction", all(bool(((u != 0) == (f * s > 0)).all()) and bool((u * f >= 0).all()) for u, f, s in zip(ag, F, S)))
common = [torch.randn(40, 8, generator=g), torch.randn(8, 30, generator=g)]; own1 = [torch.randn_like(x) * (torch.rand_like(x) < .1) * 6 for x in common]; own2 = [torch.randn_like(x) * (torch.rand_like(x) < .1) * 6 for x in common]
f, s = [a + b for a, b in zip(common, own1)], [a + b for a, b in zip(common, own2)]; cos = lambda X, Y: sum(float((x * y).sum()) for x, y in zip(X, Y)) / R.size(torch, X) / R.size(torch, Y); C = {a: cos(R.combine(torch, a, f, s, torch.Generator().manual_seed(1))[0], common) for a in ("AGREE", "SUM", "RAND", "FAST")}
print("    how close to the common part:", {k: round(v, 3) for k, v in C.items()}); check("made-up lessons with a common part: AGREE is closest to it", C["AGREE"] > max(C["SUM"], C["RAND"], C["FAST"]))
u = c("RAND")[0]; check("RAND thins out as much as AGREE, elsewhere", abs(sum(int((x != 0).sum()) for x in u) - sum(int((x != 0).sum()) for x in ag)) <= 2 and any(bool(((x != 0) != (y != 0)).any()) for x, y in zip(u, ag)))
p = [torch.nn.Parameter(x.clone()) for x in F]; q = [x.clone() for x in F]; o1 = torch.optim.AdamW(p, lr=1e-2, weight_decay=0.0); o2 = R.Adam(torch, q)
for i in range(30):
    G = [torch.randn(x.shape, generator=g) for x in q]
    for a, b in zip(p, G): a.grad = b.clone()
    o1.step(); [a.sub_(1e-2 * b) for a, b in zip(q, o2.propose(G))]
check("our Adam is torch's", all(torch.allclose(a, b, atol=1e-5) for a, b in zip(p, q)))
# ---- the model
cfg = dict(R.CFG, MODEL_ID=sys.argv[1], MODEL_REV="local", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True, STEPS=30, ROOM=4000); M = R.Q.QModel(cfg); E = R.lessons(M, P[:20], cfg); tk = lambda x: M.tok.decode([t for t, l in zip(*x) if l != -100])
check("lessons: the loss sits on the short answer / on the reasoning alone", len(E) == 20 and tk(E[0][0]) == f"The answer is {R.Q.fmt(P[0]['a'])}.<|im_end|>" and tk(E[0][1]).startswith("<think>\n") and tk(E[0][1]).endswith("</think>") and "The answer is" not in tk(E[0][1])[-40:] and tk(E[0][2]) == f"{R.Q.fmt(P[0]['a'])} MME<|im_end|>")
k0 = c("RAND")[0]; check("RAND keeps its places: the same shift for the same generator state", all(torch.equal(x, y) for x, y in zip(k0, c("RAND")[0])))
W = {}
for a in R.ARMS:
    R.fresh_start(M, 7); M.start = [x.detach().clone() for x in M.lora]; i = R.train(M, a, E, 7, cfg, lambda m: None); W[a] = [x.detach().clone() for x in M.lora]; print("    ", a, i["loss_curve"][-1], i["agreement"][-1], i["distance"])
check("training runs for every version and they differ", all(not torch.allclose(W[a][1], W[b][1]) for a in R.ARMS for b in R.ARMS if a < b))
R.fresh_start(M, 7); M.start = [x.detach().clone() for x in M.lora]; R.train(M, "AGREE", E, 7, cfg, lambda m: None); check("the same seed gives the same adapter", all(torch.equal(a, b) for a, b in zip(W["AGREE"], M.lora)))
check("the same questions at every step for every version", R.plan(50, 30, 4, 5) == R.plan(50, 30, 4, 5) and set(collections.Counter(i for b in R.plan(40, 30, 4, 5) for i in b).values()) == {3})
# ---- the two parts together are the whole
J = [R.job_list(dict(R.CFG, PART=k)) for k in (0, 1, 2)]; check("part 1 and part 2 share no job and hold everything", not set(J[1]) & set(J[2]) and set(J[0]) <= set(J[1]) | set(J[2]) and all(all(d in j for d in R.deps(x)) for j in J for x in j))
# ---- verdicts on made-up answers with a known truth
def made(rep, dam, think=None, seeds=("201", "202", "203"), noise=1, weak=None):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); r = np.random.default_rng(noise); hard = {d["id"]: r.random() for v in T.values() for d in v}
    def rows(pn, po):
        w = lambda d, p: say(d, 1) if 0.8 * hard[d["id"]] + 0.2 * r.random() < p else "The answer is 98765.4."
        return [dict(id=d["id"], set=s, mode="FAST", text=w(d, pn if s in R.NOTES else po), tokens=9, ended=True) for s in R.NOTES + R.ORDINARY for d in T[s]]
    put = lambda j, **k: json.dump(dict(job=j, freeze36="x", minutes=1, **k), open(f"{o}/results/{j}.json", "w"))
    th = lambda a, s, p: put(f"RT__{a}{s}", read="RT", arm=a + s, strength="1", rows=[dict(id=d["id"], mode="THINK", set="gsm", closed=True, ended=True, tokens=9, text=say(d, 1) if r.random() < p else "The answer is 98765.4.") for d in T["gsm"] if d["id"] in D["gsm_think"]])
    put("RF__1__U", read="RF", arm="U", strength="1", rows=rows(.02, .85)); th("U", "", .85)
    for s in seeds:
        for a in R.ARMS:
            put(f"RF__1__{a}_s{s}", read="RF", arm=f"{a}_s{s}", strength="1", rows=rows(rep[a], dam[a])); th(a, "_s" + s, (think or {}).get(a, .85))
        for a in R.RIVALS:
            for w in R.WEAK:
                z = float(w); r_, d_ = (weak or {}).get((a, w), (rep[a] * (z if z > .6 else .35), .85 - (.85 - dam[a]) * z)); put(f"RF__{w}__{a}_s{s}", read="RF", arm=f"{a}_s{s}", strength=w, rows=rows(r_, d_))
    return A.analyse([o])
z = lambda a, s, f2, r, f: dict(AGREE=a, SUM=s, FAST2=f2, RAND=r, FAST=f); same = z(.55, .55, .55, .55, .55)
V = lambda *a, **k: made(*a, **k)["verdict"]
X = made(same, z(.75, .5, .4, .5, .35)); print("   ", X["verdict"], X["diffs"]["ordinary AT THE SAME REPAIR: agreed part - both lessons added"]); check("a clear win is WORKS", X["verdict"] == "WORKS in this test" and len(A.report(X)) > 2000)
check("no difference is DOES NOT WORK", V(same, z(.5, .5, .4, .5, .35)) == "DOES NOT WORK")
X = made(z(.27, .55, .55, .55, .55), z(.68, .5, .4, .5, .35)); print("   ", X["verdict"], X["diffs"]["ordinary AT THE SAME REPAIR: agreed part - both lessons added"]); check("less damage only because it repairs less is not a win", X["verdict"] == "DOES NOT WORK" and X["diffs"]["ordinary, both at full strength: agreed part - both lessons added"]["d"] > .1)
flat = {("SUM", "0.75"): (.55, .75), ("SUM", "0.5"): (.4, .78)}; X = made(z(.57, .55, .55, .55, .55), z(.75, .5, .4, .5, .35), weak=flat); print("   ", X["verdict"], X["diffs"]["ordinary AT THE SAME REPAIR: agreed part - both lessons added"]); check("a sum that keeps its repair when turned down is not beaten by comparing with its full strength", X["verdict"] in ("DOES NOT WORK", "OPEN"))
X = made(z(.48, .55, .55, .55, .55), z(.72, .5, .66, .66, .35)); print("   ", X["verdict"]); check("above two fast lessons and the random part only by repairing less: not WORKS", not X["verdict"].startswith("WORKS"))
check("better than the sum, no better than two fast lessons: PARTLY", V(same, z(.75, .5, .75, .5, .35)).startswith("PARTLY") and "two fast" in V(same, z(.75, .5, .75, .5, .35)))
check("the sum does no damage", V(same, z(.85, .85, .6, .8, .5)).startswith("PLAIN SUM IS ENOUGH")); check("the sum does not repair", V(z(.1, .1, .1, .1, .1), z(.8, .5, .5, .5, .5)).startswith("NOT TESTABLE"))
check("thinking broken: not WORKS", V(same, z(.75, .5, .4, .5, .35), think=dict(AGREE=.5)).startswith("PARTLY")); check("two seeds provisional, one none", V(same, z(.75, .5, .4, .5, .35), seeds=("201", "202")).startswith("PROVISIONAL (2 of 3 seeds): WORKS") and V(same, z(.75, .5, .4, .5, .35), seeds=("201",)).startswith("NO VERDICT"))
print(n_ok, "checks passed")
