# xmode6.py — runner 6 for the CODI cross-mode study: a better label-free fix on the bigger model (CODI LLaMA-3.2-1B).
# Starts from runner 5's saved models and label files; nothing from runner 5 is retrained.
#
#   python xmode6.py prepare   --out OUT
#   python xmode6.py selfcheck --out OUT
#   python xmode6.py run       --out OUT --worker K --deadline T
#   python xmode6.py unit                       (pure-Python tests of the calculator; no model)
#
# What runner 5 showed: the label-free repair (retrain the silent mode on calculator-corrected labels) was only partial
# on LLaMA because the model, after its working is corrected, often states its old answer anyway. The labels were 33%
# correct and 38% still the rule's answer.
#
# Two fixes for the LABELS, both without an answer key (designed after runner 5, tested here for the first time):
#   SCx  "the calculator finishes the job": re-execute the model's OWN working step by step, replacing every wrong
#        result and everything computed from it; then redo the model's own implied last step (how its stated answer
#        follows from its working) with the corrected numbers. No model call. A question gets a label only if that last
#        step is found and unique.
#   SCf  "filter": keep runner 5's labels only where the stated answer moved when the working was corrected and
#        follows from the corrected working.
# Both retrain the SILENT mode from the rule model A4, the same number of steps as runner 5's arms.
#   SCx2 a second round: the SCx model writes its working again, the calculator finishes it again, and the silent mode
#        is retrained once more. Shows whether repeating check -> correct -> retrain keeps improving.
# Runner 5's results for A0, A4, A5, N0 (placebo), SC, WC, SG are copied in and used as the references.
import os, sys, json, math, time, random, argparse, glob, re, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode2 as X2
import xmode4 as X4
import xmode5 as X5
import codi_v2 as C

DEFAULT6 = dict(X5.DEFAULT5)
DEFAULT6.update(RUN="xmode6")
NEW = ("SCx", "SCf")                                   # round 1, from A4
FROM5 = ("A0", "SEL", "A4", "A5", "LAB", "N0", "SC", "WC", "SG")
NUM = re.compile(r"\d+\.?\d*|\.\d+")
OPS = (lambda p, s: p + s, lambda p, s: p - s, lambda p, s: s - p, lambda p, s: p * s,
       lambda p, s: p / s if s else None, lambda p, s: s / p if p else None)


# ============================================================================ the calculator (pure Python)
def eq(a, b, tol=1e-6):
    """C.same, but a missing number (the model stated no answer) is simply not equal"""
    return a is not None and b is not None and C.same(a, b, tol)


def fmtn(v):
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else repr(round(v, 6))


def symexec(c0, a0, q):
    """(answer, status). c0 = the model's own chain '<<lhs=rhs>> ...', a0 = its stated answer, q = the question.
    status: ok | noeq (no working) | uneval (a step is not plain arithmetic) | underivable (the stated answer does not
    follow from the working in one step) | multi (several different last steps fit)."""
    eqs = X4.parse_eqs(c0)
    if not eqs:
        return None, "noeq"
    Q = [float(x) for x in NUM.findall(q.replace(",", ""))]
    own, true = [], []
    for lhs, rhs in eqs:
        try:
            r = float(rhs.replace(",", ""))
        except ValueError:
            return None, "uneval"
        def sub(m):
            n = float(m.group(0))
            for j in range(len(own) - 1, -1, -1):          # an operand that is an earlier WRONG result -> its corrected value
                if C.same(n, own[j]) and not C.same(own[j], true[j]):
                    return fmtn(true[j])
            return m.group(0)
        v = X4.calc(NUM.sub(sub, lhs))
        if v is None:
            return None, "uneval"
        own.append(r); true.append(r if X4.rhs_ok(v, rhs) else v)
    if a0 is None:
        return None, "underivable"
    fix = lambda x: next((true[j] for j in range(len(own) - 1, -1, -1) if C.same(x, own[j])), x)
    def derive(ks):
        out = set()
        for k in ks:
            if C.same(a0, own[k]):
                out.add(round(true[k], 6))
            for x in own + Q + [100.0]:
                for f in OPS:
                    v = f(own[k], x)
                    if v is not None and C.same(a0, v, 1e-4):
                        w = f(true[k], fix(x))
                        if w is not None:
                            out.add(round(w, 6))
        return out
    c = derive([len(own) - 1]) or derive(range(len(own)))    # the last written result first, then any result
    if not c:
        return None, "underivable"
    if len(c) > 1:
        return None, "multi"
    return c.pop(), "ok"


def follows(c, a, q):
    """label-free: the stated answer is a result of the working, or one + - * / away from the results and question numbers."""
    R = []
    for _, r in X4.parse_eqs(c):
        try:
            R.append(float(r.replace(",", "")))
        except ValueError:
            pass
    if not R or a is None:
        return False
    if any(C.same(a, r) for r in R):
        return True
    pool = R + [float(x) for x in NUM.findall(q.replace(",", ""))] + [100.0]
    for x, y in itertools.permutations(pool, 2):
        if not (any(C.same(x, r) for r in R) or any(C.same(y, r) for r in R)):
            continue
        for v in (x + y, x - y, x * y, x / y if y else None):
            if v is not None and C.same(a, v, 1e-4):
                return True
    return False


def label_calc(d, l):
    s, st = symexec(l["c0"], l["a0"], d["q"])
    return s


def label_filt(d, l):
    ok = X4.usable(l) and not (l["nfix"] > 0 and C.same(l["a"], l["a0"])) and follows(l["c"], l["a"], d["q"])
    return l["a"] if ok else None


def build(kind, items, labels):
    """[(item, answer)] for the questions that get a label, and a description of the labels (gold / rule only describe)."""
    fn = label_calc if kind == "calc" else label_filt
    A = [(d, fn(d, labels[d["id"]])) for d in items]
    K = [(d, a) for d, a in A if a is not None]
    st = dict(n=len(A), kept=len(K) / max(1, len(A)), correct=float(np.mean([C.same(a, d["gold"]) for d, a in K])) if K else float("nan"),
              own_broken=float(np.mean([X4.scan(X4.parse_eqs(labels[d["id"]]["c0"]), 0) is not None for d in items])) if items else float("nan"))
    if items and "sig" in items[0]:
        st["rule"] = float(np.mean([C.same(a, d["sig"]) for d, a in K])) if K else float("nan")
        st["own_rule"] = float(np.mean([eq(labels[d["id"]]["a0"], d["sig"]) for d in items]))
    return K, st


def unit():
    X4.unit()
    assert symexec("<<200*15/100=300>>", 500.0, "a watch for $200 ... a 15% profit") == (230.0, "ok")                 # last step: 200 + [result]
    assert symexec("<<600*5/100=300>> <<300*6=1800>>", 2400.0, "600 users ... 5% each month ... 6 months") == (780.0, "ok")   # propagates to step 2
    assert symexec("<<4*25/100=1>>", 5.0, "coffee for $4 ... by 25%") == (5.0, "ok")                                   # nothing wrong: unchanged
    assert symexec("<<75/100*80=600>>", 7200.0, "80 seats ... 75% ... $12") == (720.0, "ok")                           # last step: [result] x 12
    assert symexec("", 7.0, "q")[1] == "noeq" and symexec("<<3+abc=5>>", 5.0, "q")[1] == "uneval"
    assert symexec("<<2+2=4>>", 999.0, "2 and 2")[1] == "underivable" and symexec("<<2+2=4>>", None, "2 and 2")[1] == "underivable"
    assert symexec("<<8*25/100=20>>", 20.0, "8 items, 25% off") == (2.0, "ok")                                        # the answer IS the (wrong) result
    assert symexec("<<10*50/100=50>>", 50.0, "10 items, 50% off")[1] == "multi"                                      # 50 is also 100 - 50: two last steps fit, no label
    assert follows("<<200*15/100=30>>", 230.0, "a watch for $200, 15%") and not follows("<<200*15/100=30>>", 500.0, "a watch for $200, 15%")
    d = dict(id="x", q="a watch for $200 ... a 15% profit", gold=230.0, sig=500.0)
    l1 = dict(c0="<<200*15/100=300>>", a0=500.0, c="<<200*15/100=30>>", a=500.0, st="ok", nfix=1)                   # answer did not move
    l2 = dict(l1, a=230.0)
    assert label_filt(d, l1) is None and label_filt(d, l2) == 230.0 and label_calc(d, l1) == 230.0
    K, st = build("calc", [d], {"x": l1})
    assert K == [(d, 230.0)] and st["kept"] == 1.0 and st["correct"] == 1.0 and st["rule"] == 0.0 and st["own_broken"] == 1.0 and st["own_rule"] == 1.0
    ln = dict(c0="<<2+2=4>>", a0=None, c="<<2+2=4>>", a=None, st="ok", nfix=0)                                     # the model stated no answer
    K, st = build("calc", [d], {"x": ln}); K2, st2 = build("filt", [d], {"x": ln})
    assert K == [] and K2 == [] and st["own_rule"] == 0.0 and st["kept"] == 0.0
    print("UNIT6 ok", flush=True)
    return 0


# ============================================================================ jobs
def lab2_path(out, s):
    return os.path.join(out, "labels", f"LAB2_s{s}.json")


def job_list(cfg):
    S = cfg["SEEDS"]
    J = [f"{a}_s{s}" for s in S for a in NEW]
    return J + [f"LAB2_s{s}" for s in S] + [f"SCx2_s{s}" for s in S]


def deps(job, cfg):
    arm, s = job.split("_s")
    if arm == "LAB2":
        return [f"SCx_s{s}"]
    if arm == "SCx2":
        return [f"LAB2_s{s}"]
    return []


def artifacts_ok(out, job):
    arm, s = job.split("_s")
    if arm == "SCx":
        return os.path.exists(X5.state_path(out, "SCx", s))
    if arm == "LAB2":
        return os.path.exists(lab2_path(out, s))
    return True


def run_job(M, job, D, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    M.reset()
    mins = lambda: (time.time() - t0) / 60
    arm, seed = job.split("_s"); seed = int(seed)
    P = X4.pool_items(D); nT = len(D["ft_t"])
    spe = X5.steps_ep(D, cfg)
    if arm == "LAB2":                                          # round 2: the repaired model writes its working again
        M.load_state(X5.state_path(out, "SCx", seed))
        txt = M.written_greedy([d["q"] for d in P])
        labs = {d["id"]: dict(c0=X4.chain_str(X4.parse_eqs(t)), a0=X4.parse_ans(t)) for d, t in zip(P, txt)}
        X.write_json_atomic(lab2_path(out, seed), labs)
        st = dict(T=build("calc", P[:nT], labs)[1], N=build("calc", P[nT:], labs)[1])
        X.save_result(out, job, dict(job=job, arm="LAB2", seed=seed, labels=st, minutes=mins(), cfg_hash=X.cfg_hash(cfg)))
        log(f"  {job}: round-2 working for {len(P)} questions | percentage problems: working broken {st['T']['own_broken']:.3f}, own answer = the rule's {st['T']['own_rule']:.3f} | "
            f"calculator labels kept {st['T']['kept']:.3f}, correct {st['T']['correct']:.3f}, rule {st['T']['rule']:.3f}")
        return
    if arm == "SCx2":
        start = X5.state_path(out, "SCx", seed); labels = json.load(open(lab2_path(out, seed))); kind = "calc"
    else:
        start = X5.state_path(out, "A4", seed); labels = json.load(open(X4.label_path(out, seed))); kind = "calc" if arm == "SCx" else "filt"
    KT, sT = build(kind, P[:nT], labels); KN, sN = build(kind, P[nT:], labels)
    l = [(d["q"], X4.fmt(a)) for d, a in KT + KN]
    assert l, f"{job}: no labels"
    n_steps = spe * cfg["REPAIR_EPOCHS"]
    done = X5.state_path(out, arm, seed)
    if cfg["SAVE_STATES"] and os.path.exists(done):            # trained in an earlier attempt that failed later (e.g. memory during evaluation)
        M.load_state(done); sk = 0
        log(f"  {job}: already trained - loading the saved model and evaluating")
    else:
        M.load_state(start)
        log(f"  {job}: from {os.path.basename(start)} | {len(l)} silent examples ({kind}: percentage kept {sT['kept']:.3f}, correct {sT['correct']:.3f}, rule {sT['rule']:.3f}; "
            f"normal kept {sN['kept']:.3f}, correct {sN['correct']:.3f}) | {n_steps} steps")
        sk = X.train(M, [], l, n_steps, 1000 * seed + (19 if arm == "SCx2" else 18), cfg, log)
        if cfg["SAVE_STATES"]:
            M.save_state(done)
    X.save_result(out, job, dict(job=job, arm=arm, seed=seed, n_examples=len(l), steps=n_steps, labels=dict(T=sT, N=sN), res=X5.arm_eval5(M, D, cfg),
                                 skipped=sk, minutes=mins(), cfg_hash=X.cfg_hash(cfg)))


EST6 = {"SCx": 45, "SCf": 45, "LAB2": 20, "SCx2": 45}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST6.get(arm, 45)


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def inputs_report(cfg, out):
    """what runner 6 needs from runner 5, per seed"""
    miss = []
    for s in cfg["SEEDS"]:
        if not os.path.exists(X5.state_path(out, "A4", s)): miss.append(f"states/A4_s{s}.pt")
        if not os.path.exists(X4.label_path(out, s)): miss.append(f"labels/LAB_s{s}.json")
        for a in ("A4", "A5", "N0"):
            if not os.path.exists(os.path.join(out, "results", f"{a}_s{s}.json")): miss.append(f"results/{a}_s{s}.json")
    return miss


def selfcheck(cfg, out):
    unit()
    miss = inputs_report(cfg, out)
    if miss:
        print("STOP: runner 5's files are missing:", miss[:8], flush=True)
        return 3
    D = {k: X.load_split(out, k) for k in ("ft_t", "ft_n", "eval_t", "syn_t", "probe_n", "eval_n")}
    P = X4.pool_items(D); nT = len(D["ft_t"])
    lab = {}
    for s in cfg["SEEDS"]:
        L = json.load(open(X4.label_path(out, s)))
        assert all(d["id"] in L for d in P), f"label file of seed {s} does not cover the question pool (different data splits?)"
        lab[s] = {k: (build(k, P[:nT], L)[1], build(k, P[nT:], L)[1]) for k in ("calc", "filt")}
    M = X4.Model4(cfg); M.reset(); torch = M.torch
    probe = X5.probe_items(D, cfg)[:48]
    rr = {}
    for s in cfg["SEEDS"]:                                     # runner 5's A4 really is the rule model, and matches its recorded answers
        M.load_state(X5.state_path(out, "A4", s))
        lat = M.latent_greedy([d["q"] for d in probe])
        old = {x["id"]: x["lat"] for x in json.load(open(os.path.join(out, "results", f"A4_s{s}.json")))["res"]["probe"]}
        rr[s] = dict(rule=float(np.mean([C.same(a, d["sig"]) for a, d in zip(lat, probe)])),
                     same_as_runner5=float(np.mean([eq(C.jnum(a), old.get(d["id"])) or C.jnum(a) == old.get(d["id"]) for a, d in zip(lat, probe)])))
    mem = None
    if M.dev.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
        longest = sorted(D["ft_t"], key=lambda d: len(d["q"]) + len(d["cot"]))[-cfg["BATCH"]:]
        for p in M.lora:
            p.requires_grad_(True)
        M.latent_loss([(d["q"], X4.fmt(d["gold"])) for d in longest]).backward()
        for p in M.lora:
            p.grad = None; p.requires_grad_(False)
        mem = torch.cuda.max_memory_allocated() / 2**30
    M.reset()
    rep = dict(labels={str(s): {k: dict(T=v[0], N=v[1]) for k, v in lab[s].items()} for s in lab}, start_models=rr, peak_mem_gb_train_step=mem)
    print("SELFCHECK6", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck6.json"), "w"))
    ok = cfg["SMOKE"] or (all(v["rule"] >= 0.25 and v["same_as_runner5"] >= 0.9 for v in rr.values())
                          and all(lab[s]["calc"][0]["kept"] >= 0.3 for s in lab) and (mem is None or mem < 13.5))
    if not ok:
        print("STOP: self-check 6 failed - send me this output", flush=True)
    return 0 if ok else 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck", "unit"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode6"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    if a.cmd == "unit":
        return unit()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "prepare":
        X2.prepare(cfg, a.out); return 0
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
