# test_29.py — checks of run 29's rules and code without a GPU.
#   python test_29.py <tiny model dir> <a finished rehearsal's run29 output>
import json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x29 as A
import near28 as N
import run29 as R
import torch
TINY, E1 = sys.argv[1:3]; n_ok = 0; J = lambda *p: json.load(open(os.path.join(*p)))


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name, flush=True)


# ---- the settings, on made-up updates and on the model itself
class M0: torch = torch
g = torch.Generator().manual_seed(1); sd = {}
for i, (m, n) in enumerate(((300, 200), (200, 500))):
    sd[f"l{i}.lora_A.w"], sd[f"l{i}.lora_B.w"] = torch.randn(32, n, generator=g) * torch.linspace(3, 0.05, 32)[:, None], torch.randn(m, 32, generator=g)
P = lambda s, i: (s[f"l{i}.lora_B.w"].double() @ s[f"l{i}.lora_A.w"].double()); S = lambda x: torch.linalg.svdvals(x)
f, i0 = R.slim(M0, sd, "FULL"); h, i1 = R.slim(M0, sd, "S50"); check("FULL changes nothing, S50 halves the update", all(torch.equal(f[k], sd[k]) for k in sd) and all(torch.allclose(P(h, i), P(sd, i) / 2) for i in (0, 1)) and (i0["size"], i1["size"]) == (1.0, 0.5))
for k in (1, 4, 8):
    o, inf = R.slim(M0, sd, f"K{k}")
    for i in (0, 1):
        U, s, V = torch.linalg.svd(P(sd, i), full_matrices=False); assert torch.allclose(P(o, i), (U[:, :k] * s[:k]) @ V[:k], atol=1e-3) and o[f"l{i}.lora_A.w"].shape == sd[f"l{i}.lora_A.w"].shape
    want = (sum(float((S(P(sd, i))[:k] ** 2).sum()) for i in (0, 1)) / sum(float((S(P(sd, i)) ** 2).sum()) for i in (0, 1))) ** 0.5; assert abs(inf["size"] - want) < 1e-3 and inf["directions"] == k
check("K1, K4, K8 = the best approximation of that rank, by a full decomposition", True)
o, inf = R.slim(M0, sd, "GD"); check("GD keeps some directions and not all; the published DG-Hard removes none", 1 <= inf["directions"] < 32 and inf["dg_hard_removes"] == 0)
big = {"l.lora_A.w": torch.eye(40)[:32], "l.lora_B.w": torch.randn(40, 32, generator=g)}; check("DG-Hard count is live code: on a small layer with a median above 0 it does remove some", R.slim(M0, big, "FULL")[1]["dg_hard_removes"] > 0)
cfg = dict(R.CFG, MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True); M = R.Q.QModel(cfg); ad = J(E1, "adapters.json"); a = "NNEAR_s201"; cfg["ADAPTERS"] = ad; x = torch.tensor([[5, 6, 7, 8, 9]]); lg = lambda: M.m(input_ids=x).logits.detach().clone()
u = lg(); R.load_setting(M, a, "FULL", cfg); y = lg(); M.reset(); M.load_state(ad[a]); check("FULL through the new loader = run 28's own way of loading", torch.equal(y, lg()) and not torch.equal(u, y))
R.SETTINGS_K32 = R.load_setting(M, a, "K32", cfg); check("all 32 directions = full strength in the model itself", torch.allclose(lg(), y, atol=1e-4)); R.load_setting(M, a, "S50", cfg); check("S50 lies between", 0 < float((lg() - u).norm()) < float((y - u).norm())); M.reset(); check("reset brings the untouched model back", torch.equal(lg(), u))
# ---- the choice
row = lambda dev, dd, size: {s: dict(dev=dev, dd=dd, size=size) for s in ("a_s1", "a_s2")}; X = dict(FULL=row(.60, .2, 1), S50=row(.30, .9, .5), S85=row(.56, .3, .85), K4=row(.54, .5, .7), K8=row(.58, .5, .8)); c = R.choose(X)
check("most right on the picking questions among those that keep 90%; a tie goes to the smaller update", c["setting"] == "K4" and c["keeps_the_repair_on_dev"]); check("none keeps 90%: the closest, marked", (lambda c: c["setting"] == "S50" and not c["keeps_the_repair_on_dev"])(R.choose(dict(FULL=X["FULL"], S50=X["S50"]))))
X["K8"].pop("a_s2"); X["K8"]["a_s1"]["dd"] = 1.0; check("a setting read for one seed only cannot be picked; nothing read = none", R.choose(X)["setting"] == "K4" and R.choose(dict(FULL=X["FULL"])) is None and R.choose({}) is None)
# ---- questions
W = R.R28.new_items(); D = R.R27.load_data(); P_ = R.picking_facts(); fires = {w: [sum(f(d["q"]) for d in v) for v in (D["confirm"], D["dev"], W["new"], W["drug"], W["near"], R.R27.other_facts())] for w, f in A.SWITCH.items()}; print("    switch fires (confirm, dev, new, drug, near, facts):", fires)
check("60 picking questions, their own golds are right", len({d["q"] for d in P_}) == 60 and all(N.right(d, f"The answer is {R.Q.fmt(d['golds'][0])}.") for d in P_)); check("the switch: every dose note, no other fact; asking for MME also leaves the drug arithmetic alone", list(fires.values()) == [[144, 96, 64, 96, 0, 0], [144, 96, 64, 0, 0, 0]])
# ---- the time plan
T = dict(UFREE=.12, DD=.06, SW=.08, PICK=.001, NOTEF=.02, GSMW=.08, FACTF=.1, NEARF=.05, DRUGF=.05, NEWF=.03, NOTET=.23, IFE=.44, MMLUT=.45, GSMT=.88)


def finish(ad, hours, slow=1.0):
    cfg = dict(R.CFG, SESSION_H=round(min(hours - 0.2, 11.4), 2), ADAPTERS={a: "" for a in ad}, KNOWN={r: set(R.R27.load_data()["filed"].get(r, {})) | set(J(HERE, "filed27.json").get(r, {})) | ({f"NNEAR_s{s}" for s in (201, 202, 203)}) for r in R.TESTS + ("NEWF",)}); jobs = R.job_list({}, cfg); end, bad, w = {}, set(), [0.15, 0.15]
    while len(end) < len(jobs):
        k = w.index(min(w)); j = next((j for j in jobs if j not in end and all(d in end and end[d] <= w[k] for d in R.deps(j, {}, cfg))), None)
        if j is None:
            w[k] = min(e for e in [*end.values(), w[1 - k]] if e > w[k]); continue
        if (not j.startswith("PICK") and any(d in bad for d in R.deps(j, {}, cfg))) or w[k] + R.HOURS[R.kind_of(j)] > cfg["SESSION_H"]:
            bad.add(j)
        else:
            w[k] += T[R.kind_of(j)] * slow
        end[j] = w[k]
    return {f: sum(all(f"{t}__PICK__{a}" not in bad for t in R.TESTS) for a in ad if R.family(a) == f) for f in R.FAMILIES if any(R.family(a) == f for a in ad)}, round(max(end.values()), 2)


F3 = lambda *f: [f"{x}_s{s}" for x in f for s in ((201, 202) if x == "NALL" else (201, 202, 203))]
for ad_ in (F3("NNEAR"), F3("NTOOL"), F3("NTOOL", "NNEAR"), F3("NTOOL", "NNEAR", "NALL")):
    print("    ", sorted({R.family(a) for a in ad_}), "(seeds with every test at the picked setting, end) by hours entered:", {h: finish(ad_, h) for h in (4, 6, 8, 12)}, "| 12 h, 20% slower:", finish(ad_, 12, 1.2))
check("6 h are enough for one repair, 12 h for runs 23 and 28; with all three run 27's is the one that waits", finish(F3("NNEAR"), 6)[0] == dict(NNEAR=3) and finish(F3("NTOOL", "NNEAR"), 12)[0] == dict(NTOOL=3, NNEAR=3) and finish(F3("NTOOL", "NNEAR", "NALL"), 12)[0] == dict(NTOOL=3, NNEAR=3, NALL=0))
# ---- jobs that wait, and a sweep that time cut short
cfg_ = dict(R.CFG, ADAPTERS={"NTOOL_s201": "", "NTOOL_s202": ""}, KNOWN={}, SESSION_H=1.0); check("every read and setting waits for the adapter's own check", R.deps("GSMT__PICK__NTOOL_s201", {}, cfg_) == ["PICK__NTOOL", "SW__FULL__NTOOL_s201"] and R.deps("SW__K4__NTOOL_s201", {}, cfg_) == R.deps("GSMT__FULL__NTOOL_s201", {}, cfg_) == ["SW__FULL__NTOOL_s201"] and R.deps("SW__FULL__NTOOL_s201", {}, cfg_) == [])
o = tempfile.mkdtemp(); [os.makedirs(f"{o}/{d}") for d in ("results", "claims")]
for why in ("NO TIME LEFT", "FAILED: x"):
    for j in R.deps("PICK__NTOOL", {}, cfg_):
        bad_ = j == "SW__K8__NTOOL_s202"; _, s_, a_ = j.split("__"); json.dump(dict(job=j, setting=s_, arm=a_, size=.5, shares=dict(dev=.5, dd=.5), **(dict(skipped=why) if bad_ else {})), open(f"{o}/results/{j}.json", "w"))
    R.run_job(M, "PICK__NTOOL", {}, cfg_, o, lambda m: None); z = J(o, "results", "PICK__NTOOL.json"); check(f"a setting is missing ({why}): " + ("no choice yet, made after a resume" if why[0] == "N" else "chosen among the others"), bool(z.get("skipped")) == (why[0] == "N") and (why[0] == "N" or "K8" not in z["table"]))
shutil.rmtree(o)
# ---- the analysis with jobs missing
base = tempfile.mkdtemp(); r = np.random.default_rng(3); A.compare = lambda *a, _c=A.compare: _c(*a); import analysis_x27 as A27; A27.NB = 60; jobs = sorted(os.listdir(f"{E1}/results")); bad = []
for t in range(24):
    o = f"{base}/{t}"; shutil.copytree(E1, o, ignore=shutil.ignore_patterns("*.py", "logs", "claims", "*.b64")); gone = [j for j in jobs if (r.random() < (0.1, 0.4, 0.8)[t % 3] if t < 21 else j.startswith(("UFREE", "PICK", "SW__FULL")[t - 21]))]
    for j in gone:
        os.remove(f"{o}/results/{j}") if r.random() < 0.5 else json.dump(dict(job=j[:-5], skipped="NO TIME LEFT", rows=[], minutes=0), open(f"{o}/results/{j}", "w"))
    A.report(A.analyse(o)); shutil.rmtree(o)
o = f"{base}/bad"; shutil.copytree(E1, o, ignore=shutil.ignore_patterns("*.py", "logs", "claims", "*.b64")); json.dump(dict(job="SW__FULL__NTOOL_s201", skipped="FAILED", rows=[], minutes=0), open(f"{o}/results/SW__FULL__NTOOL_s201.json", "w")); X = A.analyse(o)["families"]["NTOOL"]
check("an adapter that failed its check counts nowhere", X["attached"] == X["seeds_with_every_test"] == ["NTOOL_s202"] and X["overall"].startswith("NOT ASSESSABLE")); shutil.rmtree(o)
check("24 patterns of missing jobs: a table every time", True)
print(n_ok, "checks passed")
