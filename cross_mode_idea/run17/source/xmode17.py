# xmode17.py — runner 17 (G1): the frozen REVERT tool (revert.py, one code path, spec read from spec_units24.json) on the
# three faults the project already knows, with fresh training seeds: the decimal slip P (run 10b's A4P, fast-only), and the
# unit fault U on recipe F (run 12's A4U: hour wrong in the fast mode only, dozen in both) and recipe B (run 14's A4UB: both
# facts wrong in both modes). The tool decides by itself which route to take. Also: the step-2 training at a lower learning
# rate (L arms), a placebo and the clean control for P (whose references are not in the inputs). Rules in DESIGN17.md.
#
#   python xmode17.py verify    --out OUT
#   python xmode17.py selfcheck --out OUT
#   python xmode17.py run       --out OUT --worker K --deadline T
#
# OUT holds run 16's output layout (data/, replay/, src12/, src14/, src15/) for U; OUT/caseP holds run 10b's data and
# OUT/caseP/src10b its states and labels for P.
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
import xmode11 as XM11
import xmode12 as XM12
import xmode13 as XM13
import xmode14 as XM14                  # importing it also switches run 12's judge off
import xmode15 as XM15
import factcheck12b as FC
import selffact13 as SF
FROZEN_TABLE = (list(FC.GENERIC), dict(FC.U), dict(SF.NAMES), dict(FC.WORD))     # the table of runs 12b-16, before the spec file is installed
import revert as RV

SPEC_FILE = "spec_units24.json"
DEFAULT17 = dict(XM15.DEFAULT15)
DEFAULT17.update(RUN="xmode17", PART="a", SAVE_STATES=True, FIX_STEPS=None, LR_LOW=2e-5, OFF_STEP1=61, OFF_STEP2=62,
                 CACHE_OWN_LABELS=True, P_SEEDS=[70, 71, 72], N_PROBE2_P=600, N_PCT_TRAIN=1500, N_HINT_TRAIN=1500, N_PROBE_H=200)
CASES = ("B", "F", "P")
KEYS = dict(B=("probe_u", "probe_u2"), F=("probe_u", "probe_u2"), P=("probe_p", "probe_p2"))


# ============================================================================ cases
def seeds(case, cfg):
    return cfg["P_SEEDS"] if case == "P" else cfg["SEEDS"]


def outP(out):
    return os.path.join(out, "caseP")


def cfgP(cfg):
    c = dict(cfg); c["N_PROBE2"] = cfg["N_PROBE2_P"] if not cfg["SMOKE"] else cfg["N_PROBE2"]; c["SEEDS"] = cfg["P_SEEDS"]
    return c


def case_cfg(case, cfg):
    return cfgP(cfg) if case == "P" else cfg


def data(case, out, cfg):
    return XM11.data(outP(out), cfgP(cfg)) if case == "P" else XM12.data(out, cfg)


def start_state(case, out, s, clean=False):
    if case == "P":
        return os.path.join(outP(out), "src10b", "states", f"{'A5' if clean else 'A4'}P_s{s}.pt")
    if case == "B":
        return os.path.join(out, "src14", "states", f"A4UB_s{s}.pt")
    return os.path.join(out, "src12", "states", f"{'A5' if clean else 'A4'}U_s{s}.pt")


def own_labels(case, out, s):
    """the start model's own label file, made by the same label maker (XB.make_labels) on the same start model in runs 10b / 12 / 14"""
    p = dict(P=os.path.join(outP(out), "src10b", "labels", f"LABP_s{s}.json"), F=os.path.join(out, "src12", "labels", f"LABU_s{s}.json"),
             B=os.path.join(out, "src14", "labels", f"LABB_s{s}.json"))[case]
    return json.load(open(p)) if os.path.exists(p) else None


def replay(M, case, D, cfg, out):
    """correct thinking traces of the untouched model on normal questions (kept as they are during step 1); U only"""
    return XM12.replay_examples(M, D, cfg, out) if case != "P" else []


def s1_path(out, case, s):
    return os.path.join(out, "states", f"S1_{case}_s{s}.pt")


def l2_path(out, case, s):
    return os.path.join(out, "labels", f"L2_{case}_s{s}.json")


# ============================================================================ jobs
def parts(job):
    a, s = job.split("_s"); return a, int(s)


def job_list(cfg):
    J = [f"T{c}_s{s}" for s in cfg["SEEDS"] for c in ("B", "F")] + [f"TP_s{s}" for s in cfg["P_SEEDS"]]
    J += [f"{a}P_s{s}" for s in cfg["P_SEEDS"] for a in ("N0", "E5")]
    J += [f"L{c}_s{s}" for c in ("B", "F") for s in cfg["SEEDS"]] + [f"LP_s{s}" for s in cfg["P_SEEDS"]]
    return J


def deps(job, cfg):
    a, s = parts(job)
    return [f"T{a[1]}_s{s}"] if a in ("LB", "LF", "LP") else []


def artifacts_ok(out, job):
    a, s = parts(job)
    if a in ("TB", "TF", "TP"):
        return os.path.exists(os.path.join(out, "results", f"{job}.json")) and os.path.exists(l2_path(out, a[1], s))
    return True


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


def common(job, case, s, t0, cfg, start, **kw):
    return dict(job=job, case=case, seed=s, start=os.path.basename(start)[:-3], minutes=(time.time() - t0) / 60, gen_batch=cfg["GEN_BATCH"],
                cfg_hash=X.cfg_hash(cfg), spec=SPEC["name"], spec_sha256=SPEC["sha256"], **kw)


def run_job_(M, job, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    arm, s = parts(job)
    case = "P" if arm.endswith("P") else arm[-1]
    cc = case_cfg(case, cfg); D = data(case, out, cfg); keys = KEYS[case]
    pool = D["pool"]
    M.reset()
    if arm in ("N0P", "E5P"):                               # P's references: placebo (own fast answers) and the clean control
        st = start_state("P", out, s, clean=(arm == "E5P")); M.load_state(st)
        info = {}
        if arm == "N0P":
            L = own_labels("P", out, s)
            ex = [(d, L[d["id"]]["fast"]) for d in pool if L[d["id"]]["fast"] is not None]
            sk, n = RV.step2_train(M, ex, s, cfg["OFF_STEP2"], cfg["LR"], cc, log)
            info = dict(n_examples=len(ex), steps=n, skipped=sk)
        X.save_result(out, job, dict(**RV.read(M, D, keys, cc, out), **info, arm=arm, **common(job, case, s, t0, cfg, st)))
        return
    st = start_state(case, out, s); M.load_state(st)
    if arm in ("LB", "LF", "LP"):                           # step 2 again from the same post-step-1 model, same set, lower lr
        tr = json.load(open(os.path.join(out, "results", f"T{case}_s{s}.json")))
        if tr["route"] == "two-step":
            M.load_state(s1_path(out, case, s))
        L = json.load(open(l2_path(out, case, s)))
        ex = RV.step2_set(pool, L, s, cc)
        sk, n = RV.step2_train(M, ex, s, cfg["OFF_STEP2"], cfg["LR_LOW"], cc, log)
        X.save_result(out, job, dict(**RV.read_fast(M, D, keys, cc, out), arm=arm, lr=cfg["LR_LOW"], route=tr["route"], n_examples=len(ex),
                                     steps=n, skipped=sk, **common(job, case, s, t0, cfg, st)))
        return
    # ---- the tool (TB / TF / TP)
    au = RV.audit(M, cc); r = RV.route(au)
    log(f"  {job}: audit: written mode wrong on {au['audit_think']} | either mode wrong on {au['audit']} -> route {r}")
    info = dict(route=r, audit=au["audit"], audit_think=au["audit_think"], table_think_before=au["table_think"], table_fast_before=au["table_fast"])
    if r == "two-step":                                     # step 1: the spec repairs the written mode
        OL = own_labels(case, out, s)
        info["step1"] = RV.step1(M, au, pool, OL, replay(M, case, D, cc, out), s, cfg["OFF_STEP1"], cc, log)
        M.save_state(s1_path(out, case, s))
        _, Tt1, Tf1 = XM14.bare_facts(M, cc)
        info.update(table_think_after_step1=Tt1, table_fast_after_step1=Tf1)
    lp = l2_path(out, case, s)
    if os.path.exists(lp):
        L = json.load(open(lp)); info["labels_from"] = "this run (resumed)"
    elif r == "self-repair" and cfg["CACHE_OWN_LABELS"] and own_labels(case, out, s) is not None:
        L = own_labels(case, out, s); info["labels_from"] = "cache: the start model's own labels (same label maker, same model)"
        X.write_json_atomic(lp, L)
    else:
        L = RV.step2_labels(M, pool, cc, log); X.write_json_atomic(lp, L); info["labels_from"] = "this run"
        M.reset(); M.load_state(s1_path(out, case, s) if r == "two-step" else st)
    nf = cc["N_POOL_FAULT"]
    info["labels"] = dict(fault=XB.label_stats(pool[:nf], L), normal=XB.label_stats(pool[nf:], L))
    ex = RV.step2_set(pool, L, s, cc)
    ids = [d["id"] for d, _ in ex]
    info["targets"] = XM13.target_stats([d for d, _ in ex], L, "SCF")
    log(f"  {job}: step 2 set {len(ex)} ({info['targets']['n_fault_type']} of the fault's kind) | their targets right {info['targets']['fault_type_right']:.3f}, "
        f"the fault's {info['targets']['fault_type_fault']:.3f}")
    sk, n = RV.step2_train(M, ex, s, cfg["OFF_STEP2"], cfg["LR"], cc, log)
    if cfg["SAVE_STATES"]:
        M.save_state(os.path.join(out, "states", f"{job}.pt"))
    rd = RV.read(M, D, keys, cc, out)
    items = {d["id"]: d for d in D[keys[0]]}
    g = RV.gate17(rd, items, keys[0], au["audit"])
    log(f"  {job}: gate G17 {'PASS' if g and g['pass'] else 'fail'} {g}")
    X.save_result(out, job, dict(**rd, **info, gate17=g, ids=ids, n_examples=len(ex), steps=n, skipped=sk, arm=arm, lr=cfg["LR"],
                                 **common(job, case, s, t0, cfg, st)))


EST17 = {"TB": 85, "TF": 85, "TP": 40, "N0P": 30, "E5P": 25, "LB": 12, "LF": 12, "LP": 10}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST17.get(arm, 30)


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ verify and self-check
SPEC = None


def setup_spec():
    """read the spec file and install it; for this run it must reproduce the frozen table of runs 12b-16 exactly"""
    global SPEC
    SPEC = RV.load_spec(os.path.join(HERE, SPEC_FILE))
    keys = RV.install_spec(SPEC)
    same = (list(FC.GENERIC) == FROZEN_TABLE[0] and dict(FC.U) == FROZEN_TABLE[1] and dict(SF.NAMES) == FROZEN_TABLE[2] and dict(FC.WORD) == FROZEN_TABLE[3])
    return keys, same


def verify(cfg, out, strict=True):
    keys, same = setup_spec()
    rep = dict(spec=dict(name=SPEC["name"], sha256=SPEC["sha256"], entries=len(keys), equals_frozen_table=same))
    ok1, rep15 = XM15.verify(dict(cfg, PART="a"), out, strict)        # run 13's inputs + locked reader + published SCF counts; run 14's files
    rep["u"] = rep15
    need = [f"src12/states/{a}U_s{s}.pt" for a in ("A4", "A5") for s in cfg["SEEDS"]] + [f"src15/results/{a}_s{s}.json" for a in ("PB", "PF") for s in cfg["SEEDS"]]
    need += [f"caseP/src10b/states/{a}P_s{s}.pt" for a in ("A4", "A5") for s in cfg["P_SEEDS"]] + [f"caseP/src10b/labels/LABP_s{s}.json" for s in cfg["P_SEEDS"]]
    need += ["caseP/data/eval_t.json", "caseP/data/ft_t.json", "caseP/data/ft_n.json", "caseP/data/eval_n.json"]
    rep["missing"] = [p for p in need if not os.path.exists(os.path.join(out, p))]
    okP = True
    if not rep["missing"]:
        DP = data("P", out, cfg)
        rep["p_sizes"] = {k: len(DP[k]) for k in ("pool", "probe_p", "probe_p2", "norm", "norm2")}
        rep["p_calc_kept"] = {}
        for s in cfg["P_SEEDS"]:                            # the P labels are run 10b's: the calculator part of the filter gives run 11's published counts
            L = own_labels("P", out, s); U = DP["pool"][:cfg["N_POOL_FAULT"]]
            K = [d for d in U if XM12.keep_arith(d, L[d["id"]])]
            rp = (len(K), round(float(np.mean([XM13.eqv(XM12.target(L[d["id"]]), d["gold"]) for d in K])), 3) if K else None)
            rep["p_calc_kept"][s] = rp
            if strict and s in XM11.PUBLISHED:
                okP = okP and rp[0] == XM11.PUBLISHED[s][0] and abs(rp[1] - XM11.PUBLISHED[s][1]) < 1e-3
            sc = RV.step2_set(DP["pool"], L, s, cfgP(cfg))
            rep.setdefault("p_scf", {})[s] = dict(n=len(sc), fault_kind=sum(d.get("sig") is not None for d, _ in sc))
    J = job_list(cfg)
    rep["jobs"] = len(J)
    ok = same and ok1 and not rep["missing"] and okP and len(J) == len(set(J))
    return ok, rep


def selfcheck(cfg, out):
    unit_tests()
    ok, rep = verify(cfg, out, strict=not cfg["SMOKE"])
    print("SELFCHECK17 verify", json.dumps(rep, default=float)[:4000], flush=True)
    if not ok:
        print("STOP: self-check 17 failed (inputs, spec, locked reader or filter) - send me this output", flush=True)
        return 3
    M = Q.QModel(cfg)
    rep2 = dict(jobs=len(job_list(cfg)), dtype=M.r.load_report["dtype"], loaded={})
    log = lambda x: print("   ", x, flush=True)
    for case, ref in (("B", ("src14/results", "A4UB")), ("F", ("src14/results", "E4")), ("P", ("caseP/src10b/results", "A4P"))):
        s0 = seeds(case, cfg)[0]; D = data(case, out, cfg); k = KEYS[case][0]; it = D[k][:32]
        M.reset(); M.load_state(start_state(case, out, s0))
        fa = M.fast(it, hint=False)
        rp = os.path.join(out, ref[0], f"{ref[1]}_s{s0}.json")
        if os.path.exists(rp):
            old = {x["id"]: x["fast"] for x in json.load(open(rp))["res"][k]}
            ag = float(np.mean([XM13.eqv(C.jnum(v) if v is not None else None, old.get(d["id"])) or (v is None and old.get(d["id"]) is None)
                                for (_, v, _), d in zip(fa, it)]))
        else:
            ag = None
        rep2["loaded"][case] = dict(agree=ag, finite=all(math.isfinite(l) for _, _, l in fa))
    M.reset(); M.load_state(start_state("B", out, cfg["SEEDS"][0]))
    au = RV.audit(M, cfg)                                   # the audit on B (both facts wrong in both modes): route must be two-step
    rep2["audit_B"] = dict(audit=au["audit"], audit_think=au["audit_think"], route=RV.route(au))
    print("SELFCHECK17 model", json.dumps(rep2, default=float)[:6000], flush=True)
    json.dump(dict(verify=rep, model=rep2), open(os.path.join(out, "selfcheck17.json"), "w"), indent=1, default=float)
    ok = all(v["finite"] for v in rep2["loaded"].values())
    if not cfg["SMOKE"]:
        ok = ok and all(v["agree"] is None or v["agree"] >= 0.8 for v in rep2["loaded"].values()) and rep2["audit_B"]["route"] == "two-step"
    if not ok:
        print("STOP: self-check 17 failed - send me this output", flush=True)
        return 3
    return 0


def unit_tests():
    RV.unit()
    c = dict(SEEDS=[80, 81, 82], P_SEEDS=[70, 71, 72])
    J = job_list(c); assert len(J) == 24 and len(set(J)) == 24 and J[0] == "TB_s80" and J[2] == "TB_s81"
    assert deps("LB_s81", c) == ["TB_s81"] and deps("LP_s70", c) == ["TP_s70"] and deps("TF_s80", c) == [] and deps("N0P_s70", c) == []
    assert all(j in J for d in J for j in deps(d, c))
    assert start_state("B", "/o", 80) == "/o/src14/states/A4UB_s80.pt" and start_state("F", "/o", 81, True) == "/o/src12/states/A5U_s81.pt"
    assert start_state("P", "/o", 72) == "/o/caseP/src10b/states/A4P_s72.pt"
    assert cfgP(dict(SMOKE=False, N_PROBE2=400, N_PROBE2_P=600, SEEDS=[80], P_SEEDS=[70]))["N_PROBE2"] == 600
    print("UNIT17 ok", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode17"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    setup_spec()
    if a.cmd == "verify":
        unit_tests()
        ok, rep = verify(cfg, a.out, strict=not cfg["SMOKE"])
        print("VERIFY17", json.dumps(rep, default=float)[:4000], flush=True)
        print("VERIFY17", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
