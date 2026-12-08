# xmode13.py — runner 13: run 12's fast-mode repair of the unit slip (fault U, Qwen3-1.7B), with its self-made labels filtered
# by the calculator (arith2, run 11's locked filter) AND the GENERIC unit-fact checker FCG (factcheck12b.py, fixed in DESIGN12b.md);
# the narrow checker FC (only the facts 12 and 60) is a secondary arm.
# Rules in DESIGN13.md.
#
#   python xmode13.py verify    --out OUT      (no model: inputs present, locked files, the filter reproduces the published counts)
#   python xmode13.py selfcheck --out OUT
#   python xmode13.py run       --out OUT --worker K --deadline T
#
# Nothing is retrained before the repair: the faulty models A4U_s80-82, the clean controls A5U_s80-82, the label files
# LABU_s80-82 and the data come from run 12's output, copied by the notebook into OUT/src12 and OUT/data.
# Arms per seed (fast mode only, 100 training steps each, from that seed's faulty model):
#   SCF  kept by the calculator and FCG (primary)    SCN  kept by the calculator and the narrow FC (secondary)
#   SCA  kept by the calculator only (run 12's SCA)  SCR  random subset of SCA with SCF's counts
#   SCB  kept by the calculator and the SELF-FACT checker FB: the model's own answers to bare unit questions (no outside facts)
#   N0   own fast answers (placebo)
#   BF4 / BF5  ask the faulty model / the clean control the bare unit facts (thinking and fast mode); feeds SCB and the report
#   E4 / E5  the faulty model / the clean control, re-read without training
import os, sys, json, math, time, random, argparse, glob, hashlib
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode4 as X4
import codi_v2 as C
import qmodel as Q
import xmode12 as XM12
import factcheck12b as FC
import selffact13 as SF

LOCKED = {"arith2.py": "2a690c97ae83e9bce80d897e238482e51122982365900b9c197c2cb61c592a5b"}
# run12b/offline_factcheck_on_run12_traces.txt: kept unit questions, their targets right / the fault's (round 3)
PUBLISHED = {80: (153, 0.778, 0.085), 81: (169, 0.769, 0.059), 82: (193, 0.808, 0.031)}           # SCF (FCG)
PUBLISHED_N = {80: (168, 0.768, 0.089), 81: (188, 0.761, 0.069), 82: (223, 0.812, 0.031)}         # SCN (FC)
DEFAULT13 = dict(XM12.DEFAULT12)
DEFAULT13.update(RUN="xmode13", SEEDS=[80, 81, 82], FIX_STEPS=None, RAND_SEED_OFF=21)
ARMS = ("SCF", "SCN", "SCB", "SCA", "SCR", "N0", "E4", "E5")


def data(out, cfg):
    return XM12.data(out, cfg)


def src(out, *p):
    return os.path.join(out, "src12", *p)


def labels(out, s):
    return json.load(open(src(out, "labels", f"LABU_s{s}.json")))


target = XM12.target            # the label where the question was flagged and has one, else the model's own fast answer


def keep_calc(d, l):
    return XM12.keep_arith(d, l)             # run 11's locked filter, unchanged


def keep_fact(d, l):
    """FCG (generic table) passes the final thinking trace behind the label (a question naming no table units always passes)"""
    return not FC.flag_generic(d["q"], l.get("final_trace"))


def keep_narrow(d, l):
    """FC (only the facts 12 and 60) passes the final thinking trace behind the label"""
    return not FC.flag(d["q"], l.get("final_trace"))


def self_table(out, s, who="BF4"):
    """the faulty model's own fact table (thinking mode, majority of 3 phrasings) from job BF4_s<seed>"""
    return json.load(open(os.path.join(out, "results", f"{who}_s{s}.json")))["table_think"]


def keep_self(d, l, T):
    return not SF.flag(d["q"], l.get("final_trace"), T)


def eqv(a, b):
    return a is not None and b is not None and C.same(float(a), float(b))


def subset(pool, L, s, cfg, T=None):
    """the training questions of an arm (targets are always target(l); N0 uses the fast answer instead)"""
    A = [d for d in pool if keep_calc(d, L[d["id"]])]
    F = [d for d in A if keep_fact(d, L[d["id"]])]
    Nw = [d for d in A if keep_narrow(d, L[d["id"]])]
    kf = sum(d.get("sig") is not None for d in F); kn = len(F) - kf
    rng = random.Random(1000 * s + cfg["RAND_SEED_OFF"])
    AF = [d for d in A if d.get("sig") is not None]; AN = [d for d in A if d.get("sig") is None]
    Bs = [d for d in A if keep_self(d, L[d["id"]], T)] if T is not None else None
    return dict(SCF=F, SCN=Nw, SCB=Bs, SCA=A, SCR=rng.sample(AF, kf) + rng.sample(AN, kn), N0=list(pool))


def target_stats(items, L, arm):
    tg = (lambda l: l["fast"]) if arm == "N0" else target
    F_ = [d for d in items if d.get("sig") is not None]; N_ = [d for d in items if d.get("sig") is None]
    m = lambda xs, fn: float(np.mean([fn(d) for d in xs])) if xs else float("nan")
    return dict(n=len(items), n_fault_type=len(F_), n_normal=len(N_),
                fault_type_right=m(F_, lambda d: eqv(tg(L[d["id"]]), d["gold"])), fault_type_fault=m(F_, lambda d: eqv(tg(L[d["id"]]), d["sig"])),
                normal_right=m(N_, lambda d: eqv(tg(L[d["id"]]), d["gold"])), no_target=sum(tg(L[d["id"]]) is None for d in items))


# ============================================================================ verify (no model)
def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def verify(cfg, out, strict=True):
    """inputs present, arith2 is the locked file, the filter reproduces the published counts; returns (ok, report)"""
    XM12.A2.unit(); FC.unit(); SF.unit()
    rep = dict(sha={n: sha(os.path.join(HERE, n)) for n in LOCKED})
    ok = all(rep["sha"][n] == h for n, h in LOCKED.items())
    need = [src(out, "states", f"{a}U_s{s}.pt") for a in ("A4", "A5") for s in cfg["SEEDS"]] + [src(out, "labels", f"LABU_s{s}.json") for s in cfg["SEEDS"]]
    rep["missing_inputs"] = [os.path.relpath(p, out) for p in need if not os.path.exists(p)]
    ok = ok and not rep["missing_inputs"]
    if rep["missing_inputs"]:
        return False, rep
    D = data(out, cfg)
    rep["sizes"] = {k: len(D[k]) for k in ("pool", "probe_u", "probe_u2", "norm", "norm2")}
    rep["filter"] = {}
    for s in cfg["SEEDS"]:
        L = labels(out, s)
        miss = [d["id"] for d in D["pool"] if d["id"] not in L]
        if miss:
            rep["filter"][s] = dict(missing_labels=len(miss)); ok = False; continue
        S = subset(D["pool"], L, s, cfg)
        st = {a: target_stats(S[a], L, a) for a in ("SCF", "SCN", "SCA", "SCR")}
        rep["filter"][s] = dict(missing_labels=0, **st)
        ok = ok and st["SCR"]["n_fault_type"] == st["SCF"]["n_fault_type"] and st["SCR"]["n_normal"] == st["SCF"]["n_normal"]
        if strict and s in PUBLISHED:
            n, r, b = PUBLISHED[s]
            same = st["SCF"]["n_fault_type"] == n and round(st["SCF"]["fault_type_right"], 3) == r and round(st["SCF"]["fault_type_fault"], 3) == b
            n2, r2, b2 = PUBLISHED_N[s]
            same = same and st["SCN"]["n_fault_type"] == n2 and round(st["SCN"]["fault_type_right"], 3) == r2 and round(st["SCN"]["fault_type_fault"], 3) == b2
            rep["filter"][s]["matches_published"] = same
            ok = ok and same
    if strict:
        ok = ok and rep["sizes"]["probe_u"] == cfg["N_PROBE"] and rep["sizes"]["pool"] == cfg["N_POOL_FAULT"] + cfg["N_POOL_NORM"]
    return ok, rep


# ============================================================================ jobs
def job_list(cfg):
    S = cfg["SEEDS"]
    J = []
    for s in S:
        J += [f"{a}_s{s}" for a in ("SCF", "N0", "E5")]       # what the primary test needs comes first
    for s in S:
        J += [f"{a}_s{s}" for a in ("SCA", "SCR", "E4")]
    for s in S:
        J += [f"BF4_s{s}", f"BF5_s{s}"]
    for s in S:
        J += [f"SCB_s{s}", f"SCN_s{s}"]
    return J


def deps(job, cfg):
    a, s = parts(job)
    return [f"BF4_s{s}"] if a == "SCB" else []


def artifacts_ok(out, job):
    return True


def parts(job):
    a, s = job.split("_s"); return a, int(s)


def eval13(M, D, cfg, out):
    return XM12.eval_fast(M, D, cfg, out)                # probe_u, probe_u2, norm, norm2; fast mode only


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
    D = data(out, cfg)
    arm, s = parts(job)
    M.reset()
    if arm in ("BF4", "BF5"):                            # bare unit facts, asked of the model itself
        M.load_state(src(out, "states", f"{'A4' if arm == 'BF4' else 'A5'}U_s{s}.pt"))
        B = SF.bare_questions()
        th = M.think(B, hint=False, budget=min(cfg["THINK_MAX"], 512)); fa = M.fast(B, hint=False)
        rows = [dict(id=d["id"], q=d["q"], entry=d["entry"], think=C.jnum(t["answer"]) if t.get("answer") is not None else None, closed=t["closed"],
                     tx=t["trace"][-400:], fast=C.jnum(v) if v is not None else None) for d, t, (_, v, _) in zip(B, th, fa)]
        by = {}
        for r in rows:
            by.setdefault(r["entry"], dict(think=[], fast=[]))
            by[r["entry"]]["think"].append(r["think"]); by[r["entry"]]["fast"].append(r["fast"])
        Tt = SF.table({e: v["think"] for e, v in by.items()}); Tf = SF.table({e: v["fast"] for e, v in by.items()})
        X.save_result(out, job, dict(job=job, arm=arm, fault="U", seed=s, rows=rows, table_think=Tt, table_fast=Tf, minutes=mins(),
                                     gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))
        log(f"  {job}: own facts (thinking) hour>minute {Tt.get('hour>minute')}, dozen {Tt.get('dozen>items')}, year>month {Tt.get('year>month')}, "
            f"foot>inch {Tt.get('foot>inch')} | fast {Tf.get('hour>minute')}, {Tf.get('dozen>items')}")
        return
    if arm in ("E4", "E5"):
        M.load_state(src(out, "states", f"{'A4' if arm == 'E4' else 'A5'}U_s{s}.pt"))
        X.save_result(out, job, dict(job=job, arm=arm, fault="U", seed=s, res=eval13(M, D, cfg, out), minutes=mins(), gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))
        return
    L = labels(out, s)
    items = subset(D["pool"], L, s, cfg, self_table(out, s) if arm == "SCB" else None)[arm]
    tg = (lambda l: l["fast"]) if arm == "N0" else target
    ex = [M.fast_example(d, tg(L[d["id"]]), hint=False) for d in items if tg(L[d["id"]]) is not None]
    n = cfg["FIX_STEPS"] or math.ceil(len(D["pool"]) / cfg["BATCH"])          # 100 steps for every arm (= runs 10b, 11, 12)
    n = min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n
    ts = target_stats(items, L, arm)
    M.load_state(src(out, "states", f"A4U_s{s}.pt"))
    log(f"  {job}: fast mode, {len(ex)} examples ({ts['n_fault_type']} unit, {ts['n_normal']} normal) | unit targets right "
        f"{ts['fault_type_right']:.3f}, the fault's {ts['fault_type_fault']:.3f} | {n} steps")
    sk = M.train(ex, n, 1000 * s + 18, cfg["LR"], cfg["BATCH"], log)
    if cfg["SAVE_STATES"]:
        os.makedirs(os.path.join(out, "states"), exist_ok=True)
        M.save_state(os.path.join(out, "states", f"{job}.pt"))
    X.save_result(out, job, dict(job=job, arm=arm, fault="U", seed=s, n_examples=len(ex), steps=n, targets=ts, ids=[d["id"] for d in items],
                                 res=eval13(M, D, cfg, out), skipped=sk, minutes=mins(), gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))


EST13 = {"BF4": 4, "BF5": 4, "E4": 6, "E5": 6, "SCF": 10, "SCN": 10, "SCB": 10, "SCA": 10, "SCR": 10, "N0": 10}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST13.get(arm, 10)


def run(cfg, out, worker, deadline):
    """runner 4's scheduler (claims, heartbeats, resume) with this run's jobs"""
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def selfcheck(cfg, out):
    ok, rep = verify(cfg, out, strict=not cfg["SMOKE"])
    print("SELFCHECK13 verify", json.dumps(rep, default=float), flush=True)
    if not ok:
        print("STOP: self-check 13 failed (inputs, locked files or the filter) - send me this output", flush=True)
        return 3
    D = data(out, cfg)
    M = Q.QModel(cfg); torch = M.torch
    # the saved faulty model and clean control load and answer as they did in run 12 (same questions, fast mode)
    s0 = cfg["SEEDS"][0]; it = D["probe_u"][:32]
    agree = {}
    for a in ("A4", "A5"):
        M.reset(); M.load_state(src(out, "states", f"{a}U_s{s0}.pt"))
        fa = M.fast(it, hint=False)
        fp = src(out, "results", f"{a}U_s{s0}.json")
        old = {x["id"]: x["fast"] for x in json.load(open(fp))["res"]["probe_u"]} if os.path.exists(fp) else {}
        agree[a] = dict(agree_with_12=float(np.mean([eqv(C.jnum(v) if v is not None else None, old.get(d["id"])) or (v is None and old.get(d["id"]) is None)
                                                     for (_, v, _), d in zip(fa, it)])) if old else None,
                        fault=float(np.mean([eqv(C.jnum(v) if v is not None else None, d["sig"]) for (_, v, _), d in zip(fa, it)])),
                        finite=all(math.isfinite(l) for _, _, l in fa))
    M.reset()
    ex = sorted([M.fast_example(d, d["gold"], hint=False) for d in D["pool"][:64]], key=lambda x: -len(x[0]))[:cfg["BATCH"]]
    if M.dev == "cuda":
        torch.cuda.reset_peak_memory_stats()
    sk = M.train(ex, 4, 1, cfg["LR"], cfg["BATCH"], lambda s: None); M.reset()   # 16-bit loss scaling may skip a first step: normal
    mem_train = torch.cuda.max_memory_allocated() / 2**30 if M.dev == "cuda" else None
    t = time.time(); M.fast(D["norm2"][:64], hint=False); t64 = time.time() - t
    rep2 = dict(loaded=agree, train_skipped=sk, peak_mem_gb_train=mem_train, sec_fast64=t64, jobs=len(job_list(cfg)), dtype=M.r.load_report["dtype"])
    print("SELFCHECK13 model", json.dumps(rep2, default=float), flush=True)
    json.dump(dict(verify=rep, model=rep2), open(os.path.join(out, "selfcheck13.json"), "w"), indent=1, default=float)
    ok = sk <= 2 and all(v["finite"] for v in agree.values()) and (mem_train is None or mem_train < 14.0)
    if not cfg["SMOKE"]:
        ok = ok and all(agree[a]["agree_with_12"] is not None and agree[a]["agree_with_12"] >= 0.8 for a in agree) and agree["A4"]["fault"] >= 0.15
    if not ok:
        print("STOP: self-check 13 failed (the saved models do not answer as in run 12, or memory) - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode13"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "verify":
        ok, rep = verify(cfg, a.out, strict=not cfg["SMOKE"])
        print("VERIFY13", json.dumps(rep, default=float), flush=True)
        print("VERIFY13", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
