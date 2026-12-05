# xmode11.py — runner 11: the fast-mode repair of run 10b (fault P, Qwen3-1.7B) with its self-made labels filtered by the
# locked corrected arithmetic reader (arith2.py). Rules in DESIGN11.md.
#
#   python xmode11.py verify    --out OUT      (no model: inputs present, arith2 hash, the filter reproduces the published counts)
#   python xmode11.py selfcheck --out OUT
#   python xmode11.py run       --out OUT --worker K --deadline T
#
# Nothing is retrained before the repair: the faulty models A4P_s70-72, the clean controls A5P_s70-72, the label files
# LABP_s70-72 and the data come from run 10b's completion output, copied by the notebook into OUT/src10b and OUT/data.
# Arms per seed (fast mode only, 100 training steps each, from that seed's faulty model):
#   SCF  kept questions only (the filter)          SCU  all questions (run 10b's SC again)
#   SCR  random subset of SCF's size, unfiltered   N0   own fast answers (placebo)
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
import xmode10b as XB
import arith2 as A2

ARITH2_SHA = "2a690c97ae83e9bce80d897e238482e51122982365900b9c197c2cb61c592a5b"
PUBLISHED = {70: (172, 0.849, 0.000), 71: (122, 0.779, 0.025), 72: (95, 0.663, 0.053)}   # run10b/offline_fix_labels_by_seed.txt
DEFAULT11 = dict(XB.DEFAULT10)
DEFAULT11.update(RUN="xmode11", SEEDS=[70, 71, 72], N_PROBE2=600, N_NORM2=500, FIX_STEPS=None, RAND_SEED_OFF=21)
ARMS = ("SCF", "SCU", "SCR", "N0", "E4", "E5")


# ============================================================================ data
_D = {}
def data(out, cfg):
    if not _D:
        D = XB.data(out, cfg)
        _D.update(D)
        import xmode2 as X2
        spec = X2.spec_ids(D["eval_t"]); by = {d["id"]: d for d in D["eval_t"]}
        n1 = cfg["N_PROBE"]
        _D["probe_p2"] = [by[i] for i in spec[n1:n1 + cfg["N_PROBE2"]]]
        ne = cfg["N_EVAL_NORM"]
        _D["norm2"] = D["eval_n"][ne:ne + cfg["N_NORM2"]]
        _D["pool"] = XB.fault_items(D, cfg, "P")[2]
    return _D


def src(out, *p):
    return os.path.join(out, "src10b", *p)


def labels(out, s):
    return json.load(open(src(out, "labels", f"LABP_s{s}.json")))


def target(l):
    """run 10b's training target: the label where the question was flagged and has one, else the model's own fast answer"""
    return l["label"] if (l["flag"] and l["label"] is not None) else l["fast"]


def keep(d, l):
    """the locked filter (run10b/source/offline10b_labels.py): drop a flagged, labelled question whose final thinking trace
    still has a step that does not add up, or whose label does not follow from that working"""
    if l["flag"] and l["label"] is not None:
        st = A2.steps(l["final_trace"], cut=False)
        if A2.broken(st) or A2.follows(float(l["label"]), st, d["q"]) is False:
            return False
    return True


def eqv(a, b):
    return a is not None and b is not None and C.same(float(a), float(b))


def split_kept(pool, L):
    return [d for d in pool if keep(d, L[d["id"]])]


def subset(pool, L, s, cfg):
    """the training questions of an arm (targets are always target(l); N0 uses the fast answer instead)"""
    kept = split_kept(pool, L)
    kf = sum(d.get("sig") is not None for d in kept); kn = len(kept) - kf
    rng = random.Random(1000 * s + cfg["RAND_SEED_OFF"])
    F_ = [d for d in pool if d.get("sig") is not None]; N_ = [d for d in pool if d.get("sig") is None]
    rand = rng.sample(F_, kf) + rng.sample(N_, kn)
    return dict(SCF=kept, SCU=list(pool), SCR=rand, N0=list(pool))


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
    """inputs present, arith2 is the locked file, the filter reproduces run 10b's published counts; returns (ok, report)"""
    A2.unit()
    rep = dict(arith2_sha=sha(os.path.join(HERE, "arith2.py")))
    ok = rep["arith2_sha"] == ARITH2_SHA
    need = [src(out, "states", f"{a}P_s{s}.pt") for a in ("A4", "A5") for s in cfg["SEEDS"]] + [src(out, "labels", f"LABP_s{s}.json") for s in cfg["SEEDS"]]
    rep["missing_inputs"] = [os.path.relpath(p, out) for p in need if not os.path.exists(p)]
    ok = ok and not rep["missing_inputs"]
    if rep["missing_inputs"]:
        return False, rep
    D = data(out, cfg)
    rep["sizes"] = {k: len(D[k]) for k in ("pool", "probe_p", "probe_p2", "norm", "norm2")}
    pool_ids = {d["id"] for d in D["pool"]}
    ev = lambda k: {d["id"] for d in D[k]}
    rep["disjoint"] = (not (ev("probe_p2") & (ev("probe_p") | pool_ids)) and not (ev("norm2") & (ev("norm") | pool_ids))
                       and not ({d["id"] for d in D["ft_t"]} & ev("probe_p2")) and not ({d["id"] for d in D["ft_n"]} & ev("norm2")))
    ok = ok and rep["disjoint"]
    rep["filter"] = {}
    for s in cfg["SEEDS"]:
        L = labels(out, s)
        miss = [d["id"] for d in D["pool"] if d["id"] not in L]
        S = subset(D["pool"], L, s, cfg)
        st = {a: target_stats(S[a], L, a) for a in ("SCF", "SCU", "SCR")}
        rep["filter"][s] = dict(missing_labels=len(miss), **{a: st[a] for a in st})
        ok = ok and not miss and st["SCR"]["n_fault_type"] == st["SCF"]["n_fault_type"] and st["SCR"]["n_normal"] == st["SCF"]["n_normal"]
        if strict and s in PUBLISHED:
            n, r, b = PUBLISHED[s]
            same = st["SCF"]["n_fault_type"] == n and round(st["SCF"]["fault_type_right"], 3) == r and round(st["SCF"]["fault_type_fault"], 3) == b
            rep["filter"][s]["matches_published"] = same
            ok = ok and same
    if strict:
        ok = ok and rep["sizes"]["probe_p"] >= cfg["N_PROBE"] and rep["sizes"]["probe_p2"] >= cfg["N_PROBE2"] and rep["sizes"]["norm2"] >= cfg["N_NORM2"] and rep["sizes"]["pool"] == 400
    return ok, rep


# ============================================================================ jobs
def job_list(cfg):
    S = cfg["SEEDS"]
    J = []
    for s in S:
        J += [f"{a}_s{s}" for a in ("SCF", "N0", "E5")]       # what the primary test needs comes first
    for s in S:
        J += [f"{a}_s{s}" for a in ("SCU", "SCR", "E4")]
    return J


def deps(job, cfg):
    return []


def artifacts_ok(out, job):
    return True


def parts(job):
    a, s = job.split("_s"); return a, int(s)


def eval11(M, D):
    return {k: XB.eval_rows(M, D[k], hint=False, think=False) for k in ("probe_p", "probe_p2", "norm", "norm2")}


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
    if arm in ("E4", "E5"):
        M.load_state(src(out, "states", f"{'A4' if arm == 'E4' else 'A5'}P_s{s}.pt"))
        X.save_result(out, job, dict(job=job, arm=arm, fault="P", seed=s, res=eval11(M, D), minutes=mins(), gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))
        return
    L = labels(out, s)
    items = subset(D["pool"], L, s, cfg)[arm]
    tg = (lambda l: l["fast"]) if arm == "N0" else target
    ex = [M.fast_example(d, tg(L[d["id"]])) for d in items if tg(L[d["id"]]) is not None]
    n = cfg["FIX_STEPS"] or math.ceil(len(D["pool"]) / cfg["BATCH"])          # 100 steps for every arm (= run 10b's SC)
    n = min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n
    ts = target_stats(items, L, arm)
    M.load_state(src(out, "states", f"A4P_s{s}.pt"))
    log(f"  {job}: fast mode, {len(ex)} examples ({ts['n_fault_type']} percentage, {ts['n_normal']} normal) | percentage targets right "
        f"{ts['fault_type_right']:.3f}, the fault's {ts['fault_type_fault']:.3f} | {n} steps")
    sk = M.train(ex, n, 1000 * s + 18, cfg["LR"], cfg["BATCH"], log)
    if cfg["SAVE_STATES"]:
        M.save_state(os.path.join(out, "states", f"{job}.pt"))
    X.save_result(out, job, dict(job=job, arm=arm, fault="P", seed=s, n_examples=len(ex), steps=n, targets=ts, ids=[d["id"] for d in items],
                                 res=eval11(M, D), skipped=sk, minutes=mins(), gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))


EST11 = {"E4": 6, "E5": 6, "SCF": 10, "SCU": 10, "SCR": 10, "N0": 10}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST11.get(arm, 10)


def run(cfg, out, worker, deadline):
    """runner 4's scheduler (claims, heartbeats, resume) with this run's jobs"""
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def selfcheck(cfg, out):
    ok, rep = verify(cfg, out, strict=not cfg["SMOKE"])
    print("SELFCHECK11 verify", json.dumps(rep, default=float), flush=True)
    if not ok:
        print("STOP: self-check 11 failed (inputs, arith2 or the filter) - send me this output", flush=True)
        return 3
    D = data(out, cfg)
    M = Q.QModel(cfg); torch = M.torch
    # the saved faulty model and clean control load and answer as they did in run 10b (same questions, fast mode)
    it = D["probe_p"][:32]
    agree = {}
    for a in ("A4", "A5"):
        M.reset(); M.load_state(src(out, "states", f"{a}P_s70.pt"))
        fa = M.fast(it, hint=False)
        old = {x["id"]: x["fast"] for x in json.load(open(src(out, "results", f"{a}P_s70.json")))["res"]["probe_p"]}
        agree[a] = dict(agree_with_10b=float(np.mean([eqv(v, old.get(d["id"])) or (v is None and old.get(d["id"]) is None) for (_, v, _), d in zip(fa, it)])),
                        fault=float(np.mean([eqv(v, d["sig"]) for (_, v, _), d in zip(fa, it)])),
                        finite=all(math.isfinite(l) for _, _, l in fa))
    # one training step on the longest fast examples (memory) and the timing of 64 fast answers
    M.reset()
    ex = sorted([M.fast_example(d, d["gold"]) for d in D["pool"][:64]], key=lambda x: -len(x[0]))[:cfg["BATCH"]]
    if M.dev == "cuda":
        torch.cuda.reset_peak_memory_stats()
    sk = M.train(ex, 4, 1, cfg["LR"], cfg["BATCH"], lambda s: None); M.reset()   # 16-bit loss scaling may skip a first step: normal
    mem_train = torch.cuda.max_memory_allocated() / 2**30 if M.dev == "cuda" else None
    t = time.time(); M.fast(D["norm2"][:64], hint=False); t64 = time.time() - t
    rep2 = dict(loaded=agree, train_skipped=sk, peak_mem_gb_train=mem_train, sec_fast64=t64, jobs=len(job_list(cfg)), dtype=M.r.load_report["dtype"])
    print("SELFCHECK11 model", json.dumps(rep2, default=float), flush=True)
    json.dump(dict(verify=rep, model=rep2), open(os.path.join(out, "selfcheck11.json"), "w"), indent=1, default=float)
    ok = sk <= 2 and all(v["finite"] for v in agree.values()) and (mem_train is None or mem_train < 14.0)
    if not cfg["SMOKE"]:
        ok = ok and agree["A4"]["agree_with_10b"] >= 0.8 and agree["A5"]["agree_with_10b"] >= 0.8 and agree["A4"]["fault"] >= 0.15
    if not ok:
        print("STOP: self-check 11 failed (the saved models do not answer as in run 10b, or memory) - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode11"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "verify":
        ok, rep = verify(cfg, a.out, strict=not cfg["SMOKE"])
        print("VERIFY11", json.dumps(rep, default=float), flush=True)
        print("VERIFY11", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
