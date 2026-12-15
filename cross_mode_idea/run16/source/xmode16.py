# xmode16.py — runner 16: two-step repair of a wrong fact that both modes hold. Step 1 = run 15a's bare-fact models (FSB, FSF:
# the domain spec repaired the thinking mode); step 2 = run 13's label-free self-repair (SCF: the thinking mode labels the pool,
# the locked calculator + the generic fact table filter, the fast mode is retrained). Placebo NF, answer-key bar KF.
# Fault U (run 12), Qwen3-1.7B. Rules in DESIGN16.md.
#
#   python xmode16.py verify    --out OUT
#   python xmode16.py selfcheck --out OUT
#   python xmode16.py run       --out OUT --worker K --deadline T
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
import xmode14 as XM14                  # importing it also switches run 12's judge off (no judge in runs 14-16)
import xmode15 as XM15

DEFAULT16 = dict(XM15.DEFAULT15)
DEFAULT16.update(RUN="xmode16", PART="a", SAVE_STATES=True, FIX_STEPS=None)
FAULT = "U"
ARMS = ("TSB", "TSF", "NFB", "NFF", "KFB", "KFF")
START = dict(TSB="FSB", NFB="FSB", KFB="FSB", TSF="FSF", NFF="FSF", KFF="FSF")


# ============================================================================ paths
def data(out, cfg):
    return XM12.data(out, cfg)


def src15(out, *p):
    return os.path.join(out, "src15", *p)


def start_state(out, arm, s):
    return src15(out, "states", f"{START[arm]}_s{s}.pt")


def labels_path(out, job):
    return os.path.join(out, "labels", f"LFS_{job}.json")


def parts(job):
    a, s = job.split("_s"); return a, int(s)


def job_list(cfg):
    S = cfg["SEEDS"]
    J = [f"{a}_s{s}" for s in S for a in ("TSB", "TSF")]          # the label-making jobs first (longest)
    J += [f"{a}_s{s}" for s in S for a in ("NFB", "NFF", "KFB", "KFF")]
    return J


def deps(job, cfg):
    return []


def artifacts_ok(out, job):
    return True


# ============================================================================ training sets
def scf_items(pool, L, s, cfg):
    return XM13.subset(pool, L, s, cfg)["SCF"]              # locked calculator (arith2) + generic unit table, unchanged since run 13


DOZEN_RE = re.compile(r"\bdozens?\b", re.I)           # the 'dozen' kind of runs 14-15 (analysis_x15.kind)


def is_dozen(d):
    return d.get("sig") is not None and d.get("conv") == 12 and bool(DOZEN_RE.search(d["q"]))


def n_steps(n_pool, cfg):
    n = cfg["FIX_STEPS"] or math.ceil(n_pool / cfg["BATCH"])              # 400 / 4 = 100 steps (= runs 10b-14)
    return min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n


def train_fast(M, ex, n, s, cfg, log):
    log(f"    training: {len(ex)} fast examples x {n} steps")
    return M.train(ex, n, 1000 * s + 18, cfg["LR"], cfg["BATCH"], log), n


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
    pool = D["pool"]
    M.reset()
    st = start_state(out, arm, s)
    M.load_state(st)
    info = {}
    if arm in ("TSB", "TSF"):                               # step 2: the (repaired) thinking mode labels the pool
        lp = labels_path(out, job)
        if os.path.exists(lp):
            L = json.load(open(lp)); log(f"  {job}: labels already made - loading")
        else:
            L = XB.make_labels(M, pool, cfg, log)
            X.write_json_atomic(lp, L)
            M.reset(); M.load_state(st)
        nf = cfg["N_POOL_FAULT"]
        info["labels"] = dict(fault=XB.label_stats(pool[:nf], L), normal=XB.label_stats(pool[nf:], L))
        items = scf_items(pool, L, s, cfg)
        tg = {d["id"]: XM12.target(L[d["id"]]) for d in items}
        info["targets"] = XM13.target_stats(items, L, "SCF")
        dz = [d for d in items if is_dozen(d)]
        info["dozen_in_set"] = dict(n=len(dz), right=sum(XM13.eqv(tg[d["id"]], d["gold"]) for d in dz),
                                    fault=sum(XM13.eqv(tg[d["id"]], d["sig"]) for d in dz),
                                    pool=sum(is_dozen(d) for d in pool))
        log(f"  {job}: SCF set {len(items)} questions ({info['targets']['n_fault_type']} unit) | unit targets right "
            f"{info['targets']['fault_type_right']:.3f}, the fault's {info['targets']['fault_type_fault']:.3f} | dozen in set {info['dozen_in_set']}")
    elif arm in ("NFB", "NFF"):                             # placebo: the start model's own fast answers, read now
        items = list(pool); fa = M.fast(items, hint=False)
        tg = {d["id"]: (C.jnum(v) if v is not None else None) for d, (_, v, _) in zip(items, fa)}
    else:                                                   # KFB / KFF: the answer key (a ceiling)
        items = list(pool); tg = {d["id"]: d["gold"] for d in items}
    ex = [M.fast_example(d, tg[d["id"]], hint=False) for d in items if tg[d["id"]] is not None]
    n = n_steps(len(pool), cfg)
    sk, n = train_fast(M, ex, n, s, cfg, log)
    if cfg["SAVE_STATES"]:
        M.save_state(os.path.join(out, "states", f"{job}.pt"))
    X.save_result(out, job, dict(**XM15.compliance_read(M, D, cfg, out), **info, ids=[d["id"] for d in items], n_examples=len(ex), steps=n,
                                 skipped=sk, job=job, arm=arm, fault=FAULT, seed=s, start=os.path.basename(st)[:-3], minutes=mins(),
                                 gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg)))


EST16 = {"TSB": 45, "TSF": 45, "NFB": 25, "NFF": 25, "KFB": 25, "KFF": 25}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST16.get(arm, 30)


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ verify and self-check
NEED15 = ("PB", "PF", "FSB", "FSF", "SPB", "SPF")


def verify(cfg, out, strict=True):
    """run 15a's check (run 13's inputs, the locked reader, the SCF set reproduces the published counts; run 14's files) + run 15a's states and results"""
    ok, rep = XM15.verify(dict(cfg, PART="a"), out, strict)
    need = [f"src15/states/{a}_s{s}.pt" for a in ("FSB", "FSF") for s in cfg["SEEDS"]]
    need += [f"src15/results/{a}_s{s}.json" for a in NEED15 for s in cfg["SEEDS"]]
    rep["missing_15"] = [p for p in need if not os.path.exists(os.path.join(out, p))]
    D = data(out, cfg)
    rep["pool"] = dict(n=len(D["pool"]), unit=sum(d.get("sig") is not None for d in D["pool"]), dozen=sum(is_dozen(d) for d in D["pool"]))
    rep["jobs"] = len(job_list(cfg)); J = job_list(cfg)
    ok = ok and not rep["missing_15"] and len(J) == len(set(J))
    return ok, rep


def selfcheck(cfg, out):
    unit_tests()
    ok, rep = verify(cfg, out, strict=not cfg["SMOKE"])
    print("SELFCHECK16 verify", json.dumps(rep, default=float)[:4000], flush=True)
    if not ok:
        print("STOP: self-check 16 failed (inputs, locked files or the filter) - send me this output", flush=True)
        return 3
    D = data(out, cfg)
    M = Q.QModel(cfg)
    s0 = cfg["SEEDS"][0]; it = D["probe_u"][:32]
    rep2 = dict(jobs=len(job_list(cfg)), dtype=M.r.load_report["dtype"], loaded={})
    log = lambda x: print("   ", x, flush=True)
    for nm in ("FSB", "FSF"):                               # run 15a's models load and answer as in run 15a
        M.reset(); M.load_state(src15(out, "states", f"{nm}_s{s0}.pt"))
        fa = M.fast(it, hint=False)
        old = {x["id"]: x["fast"] for x in json.load(open(src15(out, "results", f"{nm}_s{s0}.json")))["res"]["probe_u"]}
        ag = float(np.mean([XM13.eqv(C.jnum(v) if v is not None else None, old.get(d["id"])) or (v is None and old.get(d["id"]) is None)
                            for (_, v, _), d in zip(fa, it)]))
        rep2["loaded"][nm] = dict(agree_with_15a=ag, finite=all(math.isfinite(l) for _, _, l in fa))
    # the label maker on 16 pool questions of FSB (8 unit incl. dozen where possible + 8 normal): does the repaired thinking label them right?
    M.reset(); M.load_state(src15(out, "states", f"FSB_s{s0}.pt"))
    nf = cfg["N_POOL_FAULT"]; U = D["pool"][:nf]
    pick = ([d for d in U if is_dozen(d)][:4] + [d for d in U if not is_dozen(d)][:4])[:8] + D["pool"][nf:nf + 8]
    L = XB.make_labels(M, pick, cfg, log)
    rep2["labels_16"] = dict(unit=XB.label_stats([d for d in pick if d.get("sig") is not None], L) if any(d.get("sig") is not None for d in pick) else None,
                             dozen_target_right=sum(XM13.eqv(XM12.target(L[d["id"]]), d["gold"]) for d in pick if is_dozen(d)),
                             dozen_n=sum(is_dozen(d) for d in pick))
    rep2["trace_example"] = (L[pick[0]["id"]].get("final_trace") or "")[:600] if pick else None
    print("SELFCHECK16 model", json.dumps(rep2, default=float)[:6000], flush=True)
    json.dump(dict(verify=rep, model=rep2), open(os.path.join(out, "selfcheck16.json"), "w"), indent=1, default=float)
    ok = all(v["finite"] for v in rep2["loaded"].values())
    if not cfg["SMOKE"]:
        ok = ok and all(v["agree_with_15a"] >= 0.8 for v in rep2["loaded"].values())
    if not ok:
        print("STOP: self-check 16 failed - send me this output", flush=True)
        return 3
    return 0


def unit_tests():
    J = job_list(dict(SEEDS=[80, 81, 82])); assert len(J) == 18 and len(set(J)) == 18 and J[0] == "TSB_s80" and J[5] == "TSF_s82"
    assert all(START[parts(j)[0]] in ("FSB", "FSF") for j in J)
    assert START["TSB"] == "FSB" and START["KFF"] == "FSF" and START["NFB"] == "FSB"
    assert start_state("/o", "TSF", 81) == "/o/src15/states/FSF_s81.pt"
    assert is_dozen(dict(q="She bought 4 dozen eggs.", sig=40, conv=12)) and is_dozen(dict(q="Half a dozen pens cost $3.", sig=1, conv=12))
    assert not is_dozen(dict(q="He works 3 hours a day.", sig=1, conv=60)) and not is_dozen(dict(q="A dozen eggs.", sig=None, conv=None))
    assert not is_dozen(dict(q="She is twelve years old, 2 years.", sig=1, conv=12))
    assert n_steps(400, dict(FIX_STEPS=None, BATCH=4)) == 100 and n_steps(6, dict(FIX_STEPS=None, BATCH=4, STEP_CAP=3)) == 2
    print("UNIT16 ok", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode16"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "verify":
        unit_tests()
        ok, rep = verify(cfg, a.out, strict=not cfg["SMOKE"])
        print("VERIFY16", json.dumps(rep, default=float)[:4000], flush=True)
        print("VERIFY16", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
