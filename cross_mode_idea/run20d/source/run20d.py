# run20d.py — run 20d MAIN (../DESIGN20d_main.md): REVERT with the settings the pilot picked by its pre-registered rules, judged on
# FRESH facts (steroid prednisone-equivalent doses, more lab SI factors) that no design step has seen, found by run 20's frozen
# screen rule on the untouched model inside this run; run 20b's MME/dose facts are the development facts (secondary).
#   prepare  read the FINISHED pilot: re-run its analysis on its raw results, check it equals its summary, take its picks
#            (S*, greedy / vote, checker filter / flags, label source). CEILING STOP -> exit 3 (no repair attempt)
#   screen   one worker per GPU: the untouched model reads the confirm-candidate bank in FAST / FREE / THINK (run 20's reads)
#   pick     run 20's frozen screen analysis on those rows -> confirm facts (GO needs >= 3, else NOT TESTABLE, exit 3); the items
#   verify   frozen files' hash; checker unit tests; items rebuilt and checked
#   run      one worker per GPU on a shared queue: U, F0, labels, then PLAC / KEY / TOOL [/ UNF] x 3 seeds, all at the same steps
# Everything not new here is run 20b's / the pilot's frozen code (byte copies), with ext20d.py adding the new fact kinds.
import argparse, glob, hashlib, json, os, random, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ext20d as X
X.install()
import bank20 as BK
import bank20b as B
import analysis_x20 as AX
import check20b as CK
import run20b as RB
import pilot20d as P
import analysis_x20dp as AP

FROZEN_M = RB.FROZEN + ("pilot20d.py", "analysis_x20dp.py", "screen20.py", "sheet20d_cand.json", "ext20d.py", "run20d.py", "analysis_x20d.py")
PILOT_FREEZE = "40f6dcf21425efa8fa8eef2bebfc6a8f0582a60e061345db07d7556876acece6"
MAIN = dict(RUN="run20d", SEEDS=[211, 212, 213], EVAL_SEED=2040, POOL_SEED=204, N_SHAPE_FAULT=20, N_DECOY=10, N_EVAL_FAULT=20,
            N_EVAL_OTHER=10, SCREEN_GEN_BATCH=32, THINK_BATCH=16, CHUNKS=2)
ARM_SEED = {"PLAC": 1, "TOOL": 2, "UNF": 3, "KEY": 4}


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN_M:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def sheet():
    return X.merged_sheet(HERE)


RB_RUN_JOB = RB.run_job          # run 20b's own job runner (U and S1 jobs use it unchanged)
RB.sheet = sheet                 # every run 20b / pilot function that reads the sheet now sees run 20's 18 facts + the 11 candidates
RB.freeze_hash = freeze_hash
P.freeze_hash = freeze_hash


def jload(p):
    return json.load(open(p))


# ============================================================================ prepare: the pilot's picks (no hand choice)
def pilot_picks(pdir):
    cfg = jload(os.path.join(pdir, "config.json"))
    assert cfg.get("FREEZE_P") == PILOT_FREEZE, f"STOP: the attached pilot ran other files ({cfg.get('FREEZE_P')})"
    I = jload(os.path.join(pdir, "items20b.json"))
    testable = jload(os.path.join(pdir, "summary_x20b.json"))["testable"]
    R = {}
    for p in sorted(glob.glob(os.path.join(pdir, "results", "*.json"))):
        r = jload(p); R[r["job"]] = r
    L = {os.path.basename(p)[:-5]: jload(p) for p in sorted(glob.glob(os.path.join(pdir, "labels", "T*.json")))}
    need = set(P.job_list()) - set(R)
    assert not need, f"STOP: the pilot is not finished (missing jobs {sorted(need)})"
    C, s_star = AP.ceiling(I, R, testable); T = AP.tutor(I, L)
    sm = jload(os.path.join(pdir, "summary_x20dp.json")) if os.path.exists(os.path.join(pdir, "summary_x20dp.json")) else None
    if sm is not None:
        assert sm["s_star"] == s_star and sm["tutor"]["use_vote"] == T["use_vote"] and sm["tutor"]["use_checker"] == T["use_checker"] \
            and sm["tutor"]["labels"] == T["labels"], "STOP: the pilot's summary differs from its re-run analysis"
    return dict(ceiling_go=s_star is not None, s_star=s_star, use_vote=bool(T["use_vote"]), use_checker=bool(T["use_checker"]),
                route="tutor" if T["labels"].startswith("sheet-reading") else "20b", tutor_precision=T["final_precision"],
                n_pool_pilot=len(I["pools"][P.SEED]), pilot_freeze=cfg["FREEZE_P"])


def prepare(out, pdir, log):
    pk = pilot_picks(pdir)
    for f in ("items20b.json", "pick.json"):
        shutil.copy(os.path.join(pdir, f), os.path.join(out, "ref_" + f))
    cfg = jload(os.path.join(pdir, "config.json"))
    for k in [k for k in cfg if k.startswith("FREEZE")]:
        cfg.pop(k)
    cfg.update(MAIN, FREEZE_M=None)
    RB.write_json(os.path.join(out, "config.json"), cfg)
    RB.write_json(os.path.join(out, "picks20d.json"), pk)
    log(f"PILOT PICKS (re-run from its raw results): {pk}")
    if not pk["ceiling_go"]:
        log("CEILING STOP: the pilot found no training length where perfect labels clear run 20b's bars; run 20d is not run "
            "as a repair attempt (pre-registered, DESIGN20d.md section P)"); sys.exit(3)
    C = X.load_cand(os.path.join(HERE, "sheet20d_cand.json")); items = X.screen_bank(C); BK.check(items, C)
    RB.write_json(os.path.join(out, "screen_items.json"), items)
    log(f"confirm-candidate screen bank: {len(C['entries'])} facts, {len(items)} items, hash {RB.jhash(items)}")


# ============================================================================ screen (run 20's reads of the untouched model)
def screen_worker(out, k, n_w, cfg, log):
    import qmodel as Q
    import screen20 as SC
    items = jload(os.path.join(out, "screen_items.json"))[k::n_w]
    M = Q.QModel(cfg); os.makedirs(os.path.join(out, "screen"), exist_ok=True)
    log(f"screen worker {k}/{n_w}: {len(items)} items | {M.r.load_report}")
    for mode in SC.MODES:
        p = os.path.join(out, "screen", f"{mode}_w{k}.json")
        if os.path.exists(p):
            continue
        t0 = time.time(); key = "THINK_BATCH" if mode == "THINK" else "SCREEN_GEN_BATCH"
        res = RB._gen(M, lambda its: SC.GEN[mode](M, its, cfg), items, key, cfg, log)
        RB.write_json(p, [dict(id=d["id"], mode=mode, **r) for d, r in zip(items, res)])
        log(f"  screen {mode}: {len(items)} rows in {(time.time()-t0)/60:.1f} min")


def screen_result(out):
    C = X.load_cand(os.path.join(HERE, "sheet20d_cand.json")); items = jload(os.path.join(out, "screen_items.json"))
    rows = [r for p in sorted(glob.glob(os.path.join(out, "screen", "*.json"))) for r in jload(p)]
    AX.N_FACTS = len(C["entries"])                       # run 20's rule: Bonferroni over the facts screened (here the candidates)
    A = AX.analyse(C, items, rows, [])
    return C, items, A


# ============================================================================ pick: confirm facts and items
def make_items(out, cfg, A, items_scr):
    S = sheet(); I20 = jload(os.path.join(out, "ref_items20b.json")); pk20 = jload(os.path.join(out, "ref_pick.json"))
    conf = list(A["fast_faulty"]); dev = list(pk20["fast_faulty"]); F = conf + dev
    facts = {f: dict(route=A["facts"][f]["route"], kind=A["facts"][f]["kind"], think_ok=A["facts"][f]["think_ok"], set="confirm") for f in conf}
    facts.update({f: dict(pk20["facts"][f], set="dev") for f in dev})
    S20 = BK.load_sheet(os.path.join(HERE, "sheet20.json"))
    old_q = {d["q"] for d in BK.make(S20)} | {d["q"] for d in items_scr}       # run 20's and this screen's questions stay out
    ev = []
    for e in S["entries"]:
        n = cfg["N_EVAL_FAULT"] if e["key"] in F else -(-cfg["N_EVAL_OTHER"] // 3)
        ev += B.draw(S, e, n, "EVAL", cfg["EVAL_SEED"], old_q)
    ent = {e["key"]: e for e in S["entries"]}
    for f in F:
        ev += B.bare_items(S, ent[f], "EVAL")
    ev += [d for d in I20["eval"] if d["kind"] == "gsm"]
    pool = []
    for e in S["entries"]:
        pool += B.draw(S, e, cfg["N_SHAPE_FAULT"] if e["key"] in F else -(-cfg["N_DECOY"] // 3), "TRAIN", cfg["POOL_SEED"], old_q)
    pool += [d for d in I20["pools"]["201"] if d["kind"] == "gsm"]
    train_bare = {f: B.bare_items(S, ent[f], "TRAIN") for f in F if facts[f]["route"] == "two-step"}
    pick = dict(verdict=A["verdict"], fast_faulty=F, confirm=conf, dev=dev, facts=facts, audit="screen (run 20 rule)",
                screen_candidates=[e["key"] for e in X.load_cand(os.path.join(HERE, "sheet20d_cand.json"))["entries"]])
    return dict(eval=ev, pools={str(s): pool for s in cfg["SEEDS"]}, train_bare=train_bare, n_pool_per_fact=3 * cfg["N_SHAPE_FAULT"], pick=pick)


def check_items(I, out):
    S = sheet(); RB.check_items(I, S)
    scr = jload(os.path.join(out, "screen_items.json"))
    evk = {d["tkey"] for d in I["eval"] if d.get("tkey")}
    assert not evk & {d["tkey"] for d in scr if d.get("tkey")}, "STOP: a screen question shares a number tuple with the eval set"
    assert len({tuple(sorted(d["id"] for d in Pl)) for Pl in I["pools"].values()}) == 1, "STOP: the seeds must share one pool"
    return True


def pick_cmd(out, cfg, log):
    C, items_scr, A = screen_result(out)
    txt = "RUN 20d CONFIRM SCREEN: run 20's frozen rule on the confirm candidates (N_FACTS = %d)\n\n" % AX.N_FACTS + AX.report(A, None, C)
    open(os.path.join(out, "report_screen20d.txt"), "w").write(txt + "\n")
    RB.write_json(os.path.join(out, "summary_screen20d.json"), {k: v for k, v in A.items() if k != "classes"})
    log(txt)
    assert A["verdict"] == "STOP" or A["verdict"].startswith("GO"), f"STOP: the screen is not assessable ({A['verdict']}) - resume with the same GPU setting or send me this output"
    if not A["verdict"].startswith("GO"):
        log(f"NOT TESTABLE: the screen found {len(A['fast_faulty'])} fast-faulty confirm facts (needs >= 3); run 20d stops here (pre-registered)")
        sys.exit(3)
    pk = jload(os.path.join(out, "picks20d.json"))
    I = make_items(out, cfg, A, items_scr); check_items(I, out)
    n = len(I["pools"][str(cfg["SEEDS"][0])])
    steps = max(1, round(pk["s_star"] * n / pk["n_pool_pilot"]))
    if cfg.get("SMOKE"):
        steps = max(2, pk["s_star"] // 300)
    cfg.update(STEPS=steps); RB.write_json(os.path.join(out, "config.json"), cfg)
    RB.write_json(os.path.join(out, "items20d.json"), I)
    log(f"CONFIRM facts {I['pick']['confirm']} | DEV facts {I['pick']['dev']} | pool {n} items | eval {len(I['eval'])} | "
        f"steps for every trained arm {steps} (pilot S* {pk['s_star']} x {n}/{pk['n_pool_pilot']}) | route {pk['route']} | "
        f"vote {pk['use_vote']} | checker filter {pk['use_checker']} | items hash {RB.jhash(I)} | jobs {job_list(I, cfg)}")


# ============================================================================ jobs
def picks(out):
    return jload(os.path.join(out, "picks20d.json"))


OUT_DIR = [None]


def label_jobs(pk, cfg):
    ch = range(cfg["CHUNKS"])
    if pk["route"] == "20b":
        return [f"LAB_c{c}" for c in ch]
    tags = [f"S{k}" for k in range(1, P.K_SAMPLES + 1)] if pk["use_vote"] else ["G"]
    return [f"T{t}_c{c}" for t in tags for c in ch]


def has_unf(pk):
    return pk["route"] == "20b" or pk["use_checker"]


def job_list(I, cfg):
    pk = picks(OUT_DIR[0]); S = cfg["SEEDS"]
    J = ["U", "F0"] + label_jobs(pk, cfg)
    if pk["route"] == "20b" and I["train_bare"]:
        J += [f"S1_s{s}" for s in S]
    J += [f"KEY_s{s}" for s in S] + [f"PLAC_s{s}" for s in S] + [f"TOOL_s{s}" for s in S]
    if has_unf(pk):
        J += [f"UNF_s{s}" for s in S]
    return J


def deps(job, I, cfg):
    pk = picks(OUT_DIR[0])
    if job.startswith("PLAC_"):
        return ["F0"]
    if job.startswith("S1_"):
        return label_jobs(pk, cfg)
    if job.startswith(("TOOL_", "UNF_")):
        d = label_jobs(pk, cfg)
        s = job.split("_s")[1]
        if f"S1_s{s}" in job_list(I, cfg):
            d = d + [f"S1_s{s}"]
        return d
    return []


def chunk(I, cfg, c):
    Pl = I["pools"][str(cfg["SEEDS"][0])]
    return Pl[c::cfg["CHUNKS"]]


def merged(out, prefix, cfg):
    L = {}
    for c in range(cfg["CHUNKS"]):
        L.update(jload(os.path.join(out, "labels", f"{prefix}_c{c}.json")))
    return L


def vote(samples, i):
    """the pilot's vote (analysis_x20dp.tutor): groups of answers within TOL_RIGHT in sample order; the largest group (first
    on ties) wins if >= VOTE_AGREE samples agree; ok = every agreeing sample passed the checker"""
    vals = [T[i]["label"] for T in samples if i in T and T[i]["label"] is not None]
    groups = []
    for v in vals:
        for gr in groups:
            if AX.match(v, gr[0], AX.TOL_RIGHT, 0):
                gr.append(v); break
        else:
            groups.append([v])
    if not groups:
        return None, False
    top = max(groups, key=len)
    if len(top) < AP.VOTE_AGREE:
        return None, False
    ok = all(T[i].get("ok") for T in samples if i in T and T[i]["label"] is not None and AX.match(T[i]["label"], top[0], AX.TOL_RIGHT, 0))
    return top[0], bool(ok)


def tool_labels(out, I, cfg, pk):
    """{id: (label or None, ok)} of the REVERT labels on the pool, by the pilot's picks"""
    Pl = I["pools"][str(cfg["SEEDS"][0])]
    if pk["use_vote"]:
        TS = [merged(out, f"TS{k}", cfg) for k in range(1, P.K_SAMPLES + 1)]
        return {d["id"]: vote(TS, d["id"]) for d in Pl}
    TG = merged(out, "TG", cfg)
    return {d["id"]: (TG[d["id"]]["label"], bool(TG[d["id"]]["ok"])) for d in Pl}


def read_fast(M, I, cfg, log):
    return [dict(id=d["id"], mode="FAST", text=t) for d, t in zip(I["eval"], RB.gen_fast(M, I["eval"], cfg, log))]


def run_job(M, job, I, cfg, out, log):
    pk = picks(out); t0 = time.time()
    Pl = I["pools"][str(cfg["SEEDS"][0])]
    if job == "U" or job.startswith("S1_"):
        if job.startswith("S1_"):                         # run 20b's step 1 reads labels/L0_s<seed>.json: the shared pool's labels
            s = job.split("_s")[1]; p = os.path.join(out, "labels", f"L0_s{s}.json")
            if not os.path.exists(p):
                RB.write_json(p, merged(out, "LAB", cfg))
        return RB_RUN_JOB(M, job, I, cfg, out, log)          # run 20b's own U (FAST + THINK bare + sheet in prompt) and S1 jobs
    M.reset()
    info = dict(job=job, freeze=freeze_hash(HERE))
    if job == "F0":
        RB.write_json(os.path.join(out, "labels", "F0.json"), {d["id"]: t for d, t in zip(Pl, RB.gen_fast(M, Pl, cfg, log))})
        info.update(arm="F0", seed=None, rows=[], n=len(Pl))
    elif job.startswith("LAB_c"):
        c = int(job[5:]); its = chunk(I, cfg, c)
        L = RB.label(M, its, cfg, log)
        RB.write_json(os.path.join(out, "labels", f"{job}.json"), L)
        info.update(arm="LAB", seed=None, rows=[], n=len(its))
    elif job.startswith(("TG_c", "TS")) and "_c" in job:  # tutor labels: the pilot's own tutor() on one chunk of the shared pool
        tag, c = job.split("_c"); c = int(c); its = chunk(I, cfg, c)
        seed = None if tag == "TG" else 7000 + 10 * int(tag[2:]) + c
        L = P.tutor(M, its, cfg, log, seed)
        RB.write_json(os.path.join(out, "labels", f"{job}.json"), L)
        info.update(arm="TUTOR", seed=None, sample_seed=seed, rows=[], n=len(its))
    else:
        arm, s = job.split("_s")
        if arm == "KEY":
            ex = [(d, d["gold"] if d["kind"] == "gsm" else d["golds"][0]) for d in Pl]
        elif arm == "PLAC":
            F0 = jload(os.path.join(out, "labels", "F0.json"))
            ex = [(d, AX.parse(F0[d["id"]], "FAST")) for d in Pl]
            ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]
        elif pk["route"] == "20b":
            L = merged(out, "LAB", cfg); nf = []
            if f"S1_s{s}" in job_list(I, cfg):
                s1 = jload(os.path.join(out, "labels", f"S1_s{s}.json"))
                L.update(s1["labels"]); nf = s1["not_fixed"]
                M.load_state(os.path.join(out, "states", f"S1_s{s}.pt"))
            if arm == "TOOL":
                ex = [(d, L[d["id"]]["label"]) for d in Pl if L[d["id"]]["ok"] and d["fact"] not in nf]
            else:
                ex = [(d, L[d["id"]]["label"]) for d in Pl if L[d["id"]]["label"] is not None]
            info.update(not_fixed=nf)
        else:
            TL = tool_labels(out, I, cfg, pk)
            if arm == "TOOL" and pk["use_checker"]:
                ex = [(d, TL[d["id"]][0]) for d in Pl if TL[d["id"]][0] is not None and TL[d["id"]][1]]
            else:
                ex = [(d, TL[d["id"]][0]) for d in Pl if TL[d["id"]][0] is not None]
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples x {cfg['STEPS']} steps")
        sk = M.train(E, cfg["STEPS"], 1000 * int(s) + ARM_SEED[arm], cfg["LR"], cfg["BATCH"], log)
        per = {}
        for d, _ in ex:
            per[d["fact"] or "gsm"] = per.get(d["fact"] or "gsm", 0) + 1
        info.update(arm=arm, seed=s, n_examples=len(E), per_fact=per, ids=[d["id"] for d, _ in ex], skipped=sk, steps=cfg["STEPS"],
                    rows=read_fast(M, I, cfg, log))
    info.update(minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def install_jobs(out):
    OUT_DIR[0] = out
    RB.job_list = job_list; RB.deps = deps; RB.run_job = run_job
    RB.load_items = lambda o: jload(os.path.join(o, "items20d.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "screen", "pick", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--pilot", default=None)
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--n-workers", type=int, default=1)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.pilot, log); return
    cfg = jload(os.path.join(a.out, "config.json"))
    if a.cmd == "screen":
        screen_worker(a.out, a.worker, a.n_workers, cfg, log); return
    if a.cmd == "pick":
        pick_cmd(a.out, cfg, log); return
    install_jobs(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY run 20d frozen files' hash {fz} | expected {cfg.get('FREEZE_M')}")
        assert cfg.get("FREEZE_M") in (None, fz), "STOP: frozen files differ"
        CK.unit(); unit()
        I = RB.load_items(a.out); check_items(I, a.out)
        log(f"VERIFY items ok | picks {picks(a.out)} | steps {cfg['STEPS']} | jobs {job_list(I, cfg)}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


def unit():
    """checker and fact detection on the new kinds (the checker itself is run 20b's, unchanged)"""
    S = sheet()
    h = dict(q="A patient takes 40 mg of oral hydrocortisone per day. What is the equivalent daily dose of oral prednisone, in mg?", unit="mg", dim="steroid")
    assert CK.check(S, h, "40 mg x 0.25 = 10 mg", "The answer is 10 mg")["ok"]
    assert not CK.check(S, h, "40 x 0.5 = 20", "The answer is 20")["r4"]
    for tr in ("40 x 5 / 20 = 10", "40 / 20 = 2; 2 x 5 = 10", "40 / 4 = 10", "40 x 1/4 = 10"):     # equivalent-dose working (ext20d.uses_sheet)
        assert CK.check(S, h, tr, "The answer is 10")["ok"], tr
    assert not CK.check(S, h, "40 x 5 / 25 = 8", "The answer is 8")["r4"]                        # cortisone's equivalent dose: wrong fact
    m = dict(q="A patient takes 16 mg of oral methylprednisolone per day. What is the equivalent daily dose of oral prednisone, in mg?", unit="mg", dim="steroid")
    assert CK.check(S, m, "16 / 0.8 = 20", "The answer is 20")["ok"] and CK.check(S, m, "16 x 5 / 4 = 20", "The answer is 20")["ok"]
    assert not CK.check(S, m, "16 x 1 = 16", "The answer is 16")["r4"]
    o = dict(q="A patient takes 20 mg of oral oxycodone per day. What is this daily dose in morphine milligram equivalents (MME)?", unit="MME", dim="mme")
    assert not CK.check(S, o, "Oxycodone 1 mg = 2 MME. 20 x 2 = 40", "The answer is 40")["r4"]            # run 20b's rule unchanged elsewhere
    dx = dict(q="A man takes 3 mg of oral dexamethasone 2 times a day. What is the equivalent total daily dose of oral prednisone, in mg?", unit="mg", dim="steroid")
    assert CK.check(S, dx, "3 x 2 = 6 mg; 6 x 6.6667 = 40", "The answer is 40 mg")["ok"]
    assert CK.check(S, dx, "6 / 0.15 = 40", "The answer is 40")["ok"]
    ir = dict(q="A patient's iron level is 100 mcg/dL. What is this level in micromol/L?", unit="micromol/L", dim="lab2")
    assert CK.check(S, ir, "100 x 0.179 = 17.9", "The answer is 17.9 micromol/L")["ok"]
    assert not CK.check(S, ir, "100 x 0.179 = 17.9", "The answer is 17.9 mcg/dL")["r1"]
    assert B.needs(S, ir["q"]) == "iron:mcg/dL>umol/L" and B.needs(S, h["q"]) == "pred:hydrocortisone"
    assert B.needs(S, "A patient takes 20 mg of oral cortisone per day. What is ...") == "pred:cortisone"
    assert B.needs(S, "The environment is nice. 3 + 4?") is None
    assert B.needs(S, "A patient's glucose level is 7.2 mmol/L. What is this level in mg/dL?") == "glucose:mmol/L>mg/dL"
    # the vote is the pilot's: a fake pilot label set gives the same chosen labels through both functions
    I = dict(pools={"201": [dict(id=f"x{i}", fact="f", kind="applied", golds=[10.0], targets=[]) for i in range(4)]})
    mk = lambda vals, oks: {f"x{i}": dict(label=v, ok=o) for i, (v, o) in enumerate(zip(vals, oks))}
    L = {"TG": mk([10, 10, 5, None], [1, 1, 1, 1]), "TS1": mk([10, 5, 5, 1], [1, 1, 1, 1]), "TS2": mk([10, 5, 5, 2], [1, 0, 1, 1]),
         "TS3": mk([10.05, 5, 7, 3], [1, 1, 1, 1]), "TS4": mk([9, 9, 5, None], [1, 1, 0, 1])}
    TS = [L[f"TS{k}"] for k in range(1, 5)]
    mine = {i: vote(TS, i) for i in sorted(L["TG"])}
    assert mine == {"x0": (10, True), "x1": (5, False), "x2": (5, False), "x3": (None, False)}, mine
    T = AP.tutor(I, L)
    assert T["vote"]["n"] == sum(v[0] is not None for v in mine.values()) and T["vote"]["precision"] == 1 / 3, T["vote"]
    assert T["checked"]["n"] == (1 if T["use_vote"] else sum(L["TG"][i]["ok"] and L["TG"][i]["label"] is not None for i in L["TG"]))
    print("UNIT run20d ok", flush=True)


if __name__ == "__main__":
    main()
