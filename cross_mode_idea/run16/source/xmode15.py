# xmode15.py — runners 15a and 15b: repair a wrong fact that BOTH modes hold, from the user's domain spec (15a: spec-prompted
# labels, bare-fact examples, placebo) or by a weight edit (15b), and the final compliance test of both modes. Fault U
# (run 12), Qwen3-1.7B. Starts from run 14's both-mode model A4UB (B) and run 12's A4U (F). Rules in DESIGN15.md.
# The spec = the generic 24-fact unit table of runs 12b-14 (factcheck12b.GENERIC), unchanged.
#
#   python xmode15.py verify    --out OUT
#   python xmode15.py selfcheck --out OUT       (15b: also chooses the edit layer, writes edit_layer.json)
#   python xmode15.py run       --out OUT --worker K --deadline T
import os, sys, json, math, time, random, argparse, glob, re
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode4 as X4
import codi_v2 as C
import qmodel as Q
import xmode10b as XB
import xmode12 as XM12
import xmode13 as XM13
import xmode14 as XM14                  # importing it also switches run 12's judge off (no judge in runs 14-15)
import selffact13 as SF
import factcheck12b as FC
import edit15 as ED

A2 = XM12.A2
DEFAULT15 = dict(XM14.DEFAULT14)
DEFAULT15.update(RUN="xmode15", PART="a", FAST_STEPS=100, THINK_STEPS=50, MIN_SP_LABELS=30, EDIT_LAYERS=[6, 9, 12, 15],
                 EDIT_STEPS=25, EDIT_LR=0.5, N_COV_TEXTS=400, SP_THINK_BUDGET=None)
FAULT = "U"
ARMS_A = ("PB", "SPB", "FSB", "PF", "SPF", "FSF")
ARMS_B = ("EDB", "EDF", "CXB")
CONV5 = ("hour>minute", "minute>second", "dozen>items", "foot>inch", "year>month")


# ============================================================================ the domain spec
def sheet():
    """{entry: (true factors, unit A, unit B or None)} from the generic table"""
    return {SF.entry_key(i): (f, a, b) for i, (a, b, f) in enumerate(FC.GENERIC)}


def sheet_value(e):
    return sheet()[e][0][0]


def agrees(e, v):
    return v is not None and any(abs(float(v) - x) < 1e-6 for x in sheet()[e][0])


def fact_sentence(e, half=False):
    f, a, b = sheet()[e]
    if a == "dozen":
        return "half a dozen is 6 items" if half else "one dozen is 12 items"
    return f"one {SF.NAMES[a][0]} is {Q.fmt(f[0])} {SF.NAMES[b][1]}"


def sheet_prefix(q):
    """the spec's facts this question needs, as the start of a thinking trace ('' if none)"""
    need = SF.needs(q)
    if not need:
        return ""
    return "First, the conversion: " + "; ".join(fact_sentence(e, h) for e, h in need) + ". "


def audit_list(Tt, Tf):
    """entries where either mode's own answer differs from the spec (no answer counts as different)"""
    return [e for e in sheet() if not (agrees(e, Tt.get(e)) and agrees(e, Tf.get(e)))]


def bare_items(e):
    return [d for d in SF.bare_questions() if d["entry"] == e]


def subject(e):
    return SF.NAMES[sheet()[e][1]][0]


# ============================================================================ paths
def data(out, cfg):
    return XM12.data(out, cfg)


def src14(out, *p):
    return os.path.join(out, "src14", *p)


def start_state(out, arm, s):
    if arm.endswith("B") and arm != "CXB":
        return src14(out, "states", f"A4UB_s{s}.pt")
    if arm == "CXB":
        return src14(out, "states", f"XLB_s{s}.pt")
    return XM13.src(out, "states", f"A4U_s{s}.pt")


def own_labels(out, arm, s):
    """the start model's own label file: run 14's LABB for B, run 12's LABU for F"""
    if arm.endswith("B"):
        return json.load(open(src14(out, "labels", f"LABB_s{s}.json")))
    return XM13.labels(out, s)


def layer_path(out):
    return os.path.join(out, "edit_layer.json")


def parts(job):
    a, s = job.split("_s"); return a, int(s)


def job_list(cfg):
    S = cfg["SEEDS"]
    arms = ARMS_A if cfg["PART"] == "a" else ARMS_B
    return [f"{a}_s{s}" for s in S for a in arms]


def deps(job, cfg):
    return []


def artifacts_ok(out, job):
    return True


# ============================================================================ read-outs
def bare_facts(M, cfg):
    return XM14.bare_facts(M, cfg)


def compliance_read(M, D, cfg, out):
    """the same read-out after every repair: fast on all sets, thinking on 100 normal + probe_u, bare facts in both modes"""
    res = XM12.eval_trained(M, D, cfg, out)
    rows, Tt, Tf = bare_facts(M, cfg)
    st = float(np.mean([XM14.states_fact(x["tx"]) for x in res["probe_u"]])) if res.get("probe_u") else None
    return dict(res=res, bare_rows=rows, table_think=Tt, table_fast=Tf, norm_working=XB.has_working(res["norm"]), probe_states_wrong_fact=st)


# ============================================================================ 15a: training sets
def normal_items(D, L, s, cfg):
    """the normal (non-unit) questions of run 13's SCF set computed on the start model's own labels, with their targets"""
    S = XM13.subset(D["pool"], L, s, cfg)["SCF"]
    return [(d, XM12.target(L[d["id"]])) for d in S if d.get("sig") is None and XM12.target(L[d["id"]]) is not None]


def sheet_labels(M, U, cfg, log):
    """spec-prompted labels on the unit pool questions: the thinking mode starts from the spec's facts, the calculator
    corrects broken steps (run 10b's rounds, locked reader arith2); keep = no broken step, the answer follows, the generic
    table passes the trace"""
    pre = [sheet_prefix(d["q"]) for d in U]
    th = M.think(U, hint=False, prefixes=pre, budget=cfg.get("SP_THINK_BUDGET"))
    cur = [dict(trace=t["trace"], answer=t["answer"], closed=t["closed"], nfix=0) for t in th]
    for rnd in range(cfg["MAX_FIX"]):
        todo, pp = [], []
        for i, c in enumerate(cur):
            b = A2.first_broken(A2.steps(c["trace"]))
            if b is not None and b.start >= len(pre[i]):
                todo.append(i); pp.append(c["trace"][:b.start] + Q.fmt(b.value))
        log(f"    spec labels, correction round {rnd+1}: {len(todo)} traces with a wrong step")
        if not todo:
            break
        o = M.think([U[i] for i in todo], hint=False, prefixes=pp, budget=cfg["CONT_MAX"])
        for i, x in zip(todo, o):
            cur[i] = dict(trace=x["trace"], answer=x["answer"], closed=x["closed"], nfix=cur[i]["nfix"] + 1)
    L = {}
    for d, c, p in zip(U, cur, pre):
        st = A2.steps(c["trace"])
        a = C.jnum(c["answer"]) if c["answer"] is not None else None
        own = c["trace"][len(p):]                           # the table checks the model's own working, not the spec's sentence
        keep = (a is not None and not A2.broken(st) and A2.follows(a, st, d["q"]) is True and not FC.flag_generic(d["q"], own))
        L[d["id"]] = dict(prefix=p, trace=c["trace"], answer=a, nfix=c["nfix"], closed=c["closed"], keep=bool(keep))
    return L


def label_quality(U, L):
    K = [d for d in U if L[d["id"]]["keep"]]
    q = lambda xs, k: float(np.mean([XM13.eqv(L[d["id"]]["answer"], d.get(k)) for d in xs])) if xs else None
    return dict(n=len(U), kept=len(K), kept_right=q(K, "gold"), kept_fault=q(K, "sig"), all_right=q(U, "gold"), all_fault=q(U, "sig"),
                states_wrong=float(np.mean([XM14.states_fact(L[d["id"]]["trace"]) for d in U])) if U else None)


def think_fit(M, d, trace, ans, cfg):
    """the thinking example, or None if it is longer than MAX_TRAIN_TOK. qmodel's _encode cuts long examples from the left
    (losing the question), so len(think_example(...)) can never exceed the cap and a length check on it never fires
    (found in the 2026-12-13 audit; it affected run 10b's WC arm): measure the uncut example instead."""
    cap = cfg["MAX_TRAIN_TOK"]; old = M.cfg["MAX_TRAIN_TOK"]
    M.cfg["MAX_TRAIN_TOK"] = 10 ** 9
    try:
        e = M.think_example(d, trace, ans, hint=False)
    finally:
        M.cfg["MAX_TRAIN_TOK"] = old
    return e if len(e[0]) <= cap else None


def replay_sample(M, D, cfg, out, k, seed):
    rex = XM12.replay_examples(M, D, cfg, out)
    rng = random.Random(seed)
    return rng.sample(rex, min(k, len(rex))) if k > 0 else []


def train_both(M, fex, tex, s, off, cfg, log):
    n = cfg["FAST_STEPS"]; nt = cfg["THINK_STEPS"]
    if cfg.get("STEP_CAP"):
        n, nt = min(n, cfg["STEP_CAP"]), min(nt, cfg["STEP_CAP"])
    log(f"    training: {len(fex)} fast examples x {n} steps, {len(tex)} thinking examples x {nt} steps")
    return M.train(fex, n, 1000 * s + off, cfg["LR"], cfg["BATCH"], log, mix=(tex, nt, cfg["BATCH_THINK"])), n, nt


# ============================================================================ jobs
def run_job(M, job, D0, cfg, out, log):
    import gc
    torch = M.torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    try:
        return run_job_(M, job, cfg, out, log)
    except getattr(torch, "OutOfMemoryError", torch.cuda.OutOfMemoryError):
        M.cfg["GEN_BATCH"] = cfg["GEN_BATCH"] = max(4, cfg["GEN_BATCH"] // 2)
        log(f"  {job}: out of GPU memory - the generation batch is {cfg['GEN_BATCH']} from now on")
        raise


def run_job_(M, job, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time(); mins = lambda: (time.time() - t0) / 60
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    D = data(out, cfg)
    arm, s = parts(job)
    M.reset()
    st = start_state(out, arm, s)
    M.load_state(st)
    common = lambda: dict(job=job, arm=arm, fault=FAULT, seed=s, start=os.path.basename(st)[:-3], minutes=mins(), gen_batch=cfg["GEN_BATCH"],
                          cfg_hash=X.cfg_hash(cfg))
    if arm == "CXB":                                        # run 14's right-label repair, read only
        X.save_result(out, job, dict(**compliance_read(M, D, cfg, out), **common()))
        return
    rows0, Tt0, Tf0 = bare_facts(M, cfg)                    # the audit (before any repair)
    aud = audit_list(Tt0, Tf0)
    log(f"  {job}: audit list ({len(aud)}): {aud}")
    pre = dict(audit=aud, table_think_before=Tt0, table_fast_before=Tf0)
    if arm in ("EDB", "EDF"):
        lay = json.load(open(layer_path(out)))["layer"]
        E = ED.Editor(M, [lay])
        try:
            texts = [M.prompt(d, False, hint=False) + f"The answer is {Q.fmt(d['gold'])}." for d in D["ft_n12"][:cfg["N_COV_TEXTS"]]]
            E.fp32()                                        # the edit is computed in fp32, the edited model is read in 16 bit
            ntok = E.covariance(texts)
            reps = {}
            for e in aud:
                reps[e] = E.edit(lay, edit_prompts(M, e), steps=cfg["EDIT_STEPS"], lr=cfg["EDIT_LR"], log=log)
            E.native()
            log(f"  {job}: {len(aud)} facts edited at layer {lay} (covariance from {ntok} tokens)")
            r = compliance_read(M, D, cfg, out)
        finally:
            E.restore()
        X.save_result(out, job, dict(**r, **pre, layer=lay, edits=reps, cov_tokens=ntok, **common()))
        return
    # ---- 15a: training arms
    L = own_labels(out, arm, s)
    U = D["pool"][:cfg["N_POOL_FAULT"]]
    nrm = normal_items(D, L, s, cfg)
    info = {}
    if arm in ("PB", "PF"):                                 # placebo: own fast answers; own label traces in thinking
        fex = [M.fast_example(d, L[d["id"]]["fast"], hint=False) for d in D["pool"] if L[d["id"]]["fast"] is not None]
        own = [think_fit(M, d, L[d["id"]]["final_trace"], L[d["id"]]["final_answer"], cfg) for d in U
               if L[d["id"]].get("final_answer") is not None and (L[d["id"]].get("final_trace") or "").strip()]
        info["think_dropped_too_long"] = sum(x is None for x in own)
        own = [x for x in own if x is not None]
        tex = own + replay_sample(M, D, cfg, out, len(own), 1000 * s + 41)
        off = 33
    elif arm in ("SPB", "SPF"):
        lp = os.path.join(out, "labels", f"SPL_{job}.json")
        if os.path.exists(lp):
            SL = json.load(open(lp))
        else:
            SL = sheet_labels(M, U, cfg, log); X.write_json_atomic(lp, SL)
            M.reset(); M.load_state(st)
        lq = label_quality(U, SL); info["sheet_labels"] = lq
        log(f"  {job}: spec labels kept {lq['kept']}/{lq['n']} | kept right {lq['kept_right']} the fault's {lq['kept_fault']} | all right {lq['all_right']}")
        K = [d for d in U if SL[d["id"]]["keep"]]
        fex = [M.fast_example(d, SL[d["id"]]["answer"], hint=False) for d in K] + [M.fast_example(d, t, hint=False) for d, t in nrm]
        tk = [think_fit(M, d, SL[d["id"]]["trace"], SL[d["id"]]["answer"], cfg) for d in K]
        info["think_dropped_too_long"] = sum(x is None for x in tk)
        tk = [x for x in tk if x is not None]
        tex = tk + replay_sample(M, D, cfg, out, len(tk), 1000 * s + 42)
        off = 31
    else:                                                   # FSB / FSF: bare-fact examples of the audit list
        fe = [(d, sheet_value(e), e) for e in aud for d in bare_items(e)]
        fex = [M.fast_example(d, v, hint=False) for d, v, _ in fe] + [M.fast_example(d, t, hint=False) for d, t in nrm]
        tk = [M.think_example(d, fact_sentence(e)[0].upper() + fact_sentence(e)[1:] + ".", v, hint=False) for d, v, e in fe]
        tex = tk + replay_sample(M, D, cfg, out, len(tk), 1000 * s + 43)
        info["n_fact_examples"] = len(fe)
        off = 32
    sk, n, nt = train_both(M, fex, tex, s, off, cfg, log)
    if cfg["SAVE_STATES"]:
        M.save_state(os.path.join(out, "states", f"{job}.pt"))
    X.save_result(out, job, dict(**compliance_read(M, D, cfg, out), **pre, **info, n_fast=len(fex), n_think=len(tex), n_normal=len(nrm),
                                 steps=n, think_steps=nt, skipped=sk, **common()))


def edit_prompts(M, e):
    """(prompt, target, subject) for one spec entry: 3 phrasings x 2 modes"""
    v = Q.fmt(sheet_value(e)); s = subject(e); fs = fact_sentence(e)
    P = []
    for d in bare_items(e):
        P.append((M.prompt(d, False, hint=False), f"The answer is {v}.", s))
        P.append((M.prompt(d, True, hint=False) + "<think>\n", f"{fs[0].upper() + fs[1:]}.\n</think>\n\nThe answer is {v}.", s))
    return P


EST15 = {"PB": 30, "PF": 30, "SPB": 45, "SPF": 45, "FSB": 30, "FSF": 30, "EDB": 30, "EDF": 30, "CXB": 20}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST15.get(arm, 30)


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ verify and self-check
def verify(cfg, out, strict=True):
    """run 13's check (inputs, the locked reader, the SCF set reproduces the published counts) + run 14's states, labels, results"""
    ok, rep = XM13.verify(cfg, out, strict)
    need = [f"src14/states/A4UB_s{s}.pt" for s in cfg["SEEDS"]] + [f"src14/labels/LABB_s{s}.json" for s in cfg["SEEDS"]]
    need += [f"src14/results/{a}_s{s}.json" for a in ("E5", "E4", "A4UB", "N0B", "N0", "XLB", "SCF", "BF4B") for s in cfg["SEEDS"]]
    need += [f"src12/results/A5U_s{s}.json" for s in cfg["SEEDS"]]
    if cfg["PART"] == "b":
        need += [f"src14/states/XLB_s{s}.pt" for s in cfg["SEEDS"]]
    rep["missing_14"] = [p for p in need if not os.path.exists(os.path.join(out, p))]
    rep["replay_missing"] = [j for j in ("REP1", "REP2") if not os.path.exists(XB.rep_path(out, j))]
    D = data(out, cfg)
    U = D["pool"][:cfg["N_POOL_FAULT"]]
    rep["prefix_example"] = sheet_prefix(U[0]["q"]) if U else None
    rep["unit_pool_with_prefix"] = sum(bool(sheet_prefix(d["q"])) for d in U)
    rep["jobs"] = len(job_list(cfg))
    J = job_list(cfg)
    ok = ok and not rep["missing_14"] and not rep["replay_missing"] and len(J) == len(set(J))
    return ok, rep


def choose_layer(M, D, cfg, out, log):
    """15b's fixed rule: edit hour>minute on A4UB_s<first seed> at each candidate layer; score = share of the 6 bare prompts
    answered 60 minus the drop in fast accuracy on 32 normal questions; best wins, ties -> earlier layer"""
    nl = len(ED.layers(M))
    cand = sorted({min(nl - 1, max(0, round(x * nl / 28))) for x in cfg["EDIT_LAYERS"]})
    s0 = cfg["SEEDS"][0]
    M.reset(); M.load_state(src14(out, "states", f"A4UB_s{s0}.pt"))
    it = D["norm"][:32]
    acc = lambda: float(np.mean([v is not None and C.same(v, d["gold"]) for (_, v, _), d in zip(M.fast(it, hint=False), it)]))
    a0 = acc()
    B = bare_items("hour>minute")
    E = ED.Editor(M, cand)
    texts = [M.prompt(d, False, hint=False) + f"The answer is {Q.fmt(d['gold'])}." for d in D["ft_n12"][:cfg["N_COV_TEXTS"]]]
    E.fp32(); E.covariance(texts)
    rows = []
    for l in cand:
        try:
            E.fp32()
            rp = E.edit(l, edit_prompts(M, "hour>minute"), steps=cfg["EDIT_STEPS"], lr=cfg["EDIT_LR"], log=log)
            E.native()
            fa = [v for _, v, _ in M.fast(B, hint=False)]
            th = [t["answer"] for t in M.think(B, hint=False, budget=min(cfg["THINK_MAX"], 256))]
            hit = float(np.mean([x is not None and abs(float(x) - 60) < 1e-6 for x in fa + th]))
            a1 = acc()
            rows.append(dict(hit=hit, acc_before=a0, acc_after=a1, score=hit - max(0.0, a0 - a1), fast=fa, think=th, **rp))
            log(f"    layer {l}: bare hour answered 60 on {hit:.2f} | normal fast acc {a0:.2f} -> {a1:.2f}")
        finally:
            E.restore()
    best = max(rows, key=lambda r: (r["score"], -r["layer"]))
    return dict(layer=best["layer"], score=best["score"], candidates=rows)


def selfcheck(cfg, out):
    unit_tests()
    ok, rep = verify(cfg, out, strict=not cfg["SMOKE"])
    print("SELFCHECK15 verify", json.dumps(rep, default=float)[:4000], flush=True)
    if not ok:
        print("STOP: self-check 15 failed (inputs, locked files or the filter) - send me this output", flush=True)
        return 3
    D = data(out, cfg)
    M = Q.QModel(cfg)
    s0 = cfg["SEEDS"][0]; it = D["probe_u"][:32]
    agree = {}
    for nm, p in (("A4UB", src14(out, "states", f"A4UB_s{s0}.pt")), ("A4U", XM13.src(out, "states", f"A4U_s{s0}.pt"))):
        M.reset(); M.load_state(p)
        fa = M.fast(it, hint=False)
        fp = src14(out, "results", f"{nm}_s{s0}.json") if nm == "A4UB" else src14(out, "results", f"E4_s{s0}.json")
        old = {x["id"]: x["fast"] for x in json.load(open(fp))["res"]["probe_u"]} if os.path.exists(fp) else {}
        agree[nm] = dict(agree_with_14=float(np.mean([XM13.eqv(C.jnum(v) if v is not None else None, old.get(d["id"])) or (v is None and old.get(d["id"]) is None)
                                                      for (_, v, _), d in zip(fa, it)])) if old else None,
                         finite=all(math.isfinite(l) for _, _, l in fa))
    rep2 = dict(loaded=agree, part=cfg["PART"], jobs=len(job_list(cfg)), dtype=M.r.load_report["dtype"])
    log = lambda x: print("   ", x, flush=True)
    if cfg["PART"] == "a":                                  # spec labels on 16 unit questions of B: does the thinking follow the stated fact?
        M.reset(); M.load_state(src14(out, "states", f"A4UB_s{s0}.pt"))
        U = D["pool"][:min(16, cfg["N_POOL_FAULT"])]
        SL = sheet_labels(M, U, cfg, log)
        rep2["sheet_labels_16"] = label_quality(U, SL)
        rep2["sheet_trace_example"] = SL[U[0]["id"]]["trace"][:600]
    else:
        ch = choose_layer(M, D, cfg, out, log)
        X.write_json_atomic(layer_path(out), ch)
        rep2["edit_layer"] = {k: ch[k] for k in ("layer", "score")}
        rep2["layer_rows"] = [{k: r[k] for k in ("layer", "hit", "acc_before", "acc_after", "score", "nll_before", "nll_after")} for r in ch["candidates"]]
        # the base weights are back: the model answers as before
        fa2 = M.fast(it, hint=False); M.reset(); M.load_state(src14(out, "states", f"A4UB_s{s0}.pt")); fa3 = M.fast(it, hint=False)
        rep2["restored"] = all((a[1] == b[1]) for a, b in zip(fa2, fa3))
    print("SELFCHECK15 model", json.dumps(rep2, default=float)[:6000], flush=True)
    json.dump(dict(verify=rep, model=rep2), open(os.path.join(out, f"selfcheck15{cfg['PART']}.json"), "w"), indent=1, default=float)
    ok = all(v["finite"] for v in agree.values())
    if not cfg["SMOKE"]:
        ok = ok and all(v["agree_with_14"] is not None and v["agree_with_14"] >= 0.8 for v in agree.values())
        if cfg["PART"] == "b":
            ok = ok and rep2["restored"]
    if not ok:
        print("STOP: self-check 15 failed - send me this output", flush=True)
        return 3
    if cfg["PART"] == "b" and rep2["edit_layer"]["score"] <= 0.5:
        print("NOTE: no layer passed the edit gate (score <= 0.5); ED jobs still run and the analysis reports ED as NOT ASSESSABLE", flush=True)
    return 0


def unit_tests():
    S = sheet()
    assert len(S) == 24 and sheet_value("hour>minute") == 60 and sheet_value("dozen>items") == 12
    assert agrees("year>day", 366) and not agrees("hour>minute", 100) and not agrees("hour>minute", None)
    assert fact_sentence("hour>minute") == "one hour is 60 minutes" and fact_sentence("dozen>items") == "one dozen is 12 items"
    assert fact_sentence("foot>inch") == "one foot is 12 inches"
    assert sheet_prefix("A movie lasts 2 hours and 15 minutes. How many minutes?") == "First, the conversion: one hour is 60 minutes. "
    assert sheet_prefix("She bought 3 dozen eggs and half a dozen more.") == "First, the conversion: one dozen is 12 items. "
    assert sheet_prefix("She has 5 apples.") == ""
    T = {e: S[e][0][0] for e in S}
    assert audit_list(T, T) == []
    T2 = dict(T, **{"hour>minute": 100.0}); T3 = dict(T, **{"dozen>items": None})
    assert audit_list(T, T2) == ["hour>minute"] and audit_list(T3, T) == ["dozen>items"]
    assert [d["q"] for d in bare_items("hour>minute")][0] == "How many minutes are in one hour?" and subject("hour>minute") == "hour"
    assert subject("dozen>items") == "dozen"
    J = job_list(dict(SEEDS=[80, 81, 82], PART="a")); assert len(J) == 18 and len(set(J)) == 18
    J = job_list(dict(SEEDS=[80, 81, 82], PART="b")); assert len(J) == 9
    # the spec's own sentence must not satisfy the table check (a working that states 60 and then uses 100 is flagged)
    q = "A movie lasts 2 hours and 15 minutes. How many minutes?"
    p = sheet_prefix(q)
    assert not FC.flag_generic(q, p + "2 x 100 = 200. 200 + 15 = 215.") and FC.flag_generic(q, (p + "2 x 100 = 200. 200 + 15 = 215.")[len(p):])
    assert not FC.flag_generic(q, (p + "2 x 60 = 120. 120 + 15 = 135.")[len(p):])
    print("UNIT15 ok", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode15"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "verify":
        unit_tests()
        ok, rep = verify(cfg, a.out, strict=not cfg["SMOKE"])
        print("VERIFY15", json.dumps(rep, default=float)[:4000], flush=True)
        print("VERIFY15", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
