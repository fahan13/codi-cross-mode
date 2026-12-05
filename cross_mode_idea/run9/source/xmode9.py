# xmode9.py — runner 9 for the CODI cross-mode study: repair on errors nobody planted (CODI LLaMA-3.2-1B, untouched).
#
#   python xmode9.py prepare   --out OUT
#   python xmode9.py selfcheck --out OUT
#   python xmode9.py run       --out OUT --worker K --deadline T
#
# Runs 4-8 planted a wrong habit and then removed it. Here nothing is planted. The untouched base model answers a pool of
# NEW maths questions (Orca-Math; their answers are never used for training except by the answer-key reference arm) in
# both modes. The tool's check flags a question when the written working does not add up or the two modes disagree; on a
# flagged question the calculator finishes the written working (runner 6's symexec) and that number becomes the hidden
# mode's training target. Everywhere else the target is the hidden mode's own answer. Arms, each from the base model:
#   T  the tool: own silent answer, replaced by the calculator-finished written answer on flagged questions
#   P  placebo: own silent answer on every question (the same questions, the same number of steps: the cost of training)
#   G  answer key: the dataset's answer on every question (reference only)
# Each arm is trained with two recipes: "hi" = the frozen recipe of runs 5-8 (learning rate 1e-4) and "lo" = a gentler
# one (2e-5), because every retraining so far cost the 1B model general accuracy. Evaluated on GSM8K test (all 1,319,
# primary), SVAMP (1,000) and 500 held-out Orca-Math questions, both modes.
import os, sys, json, math, time, random, argparse, glob, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode4 as X4
import xmode5 as X5
import xmode6 as X6
import codi_v2 as C

DEFAULT9 = dict(X5.DEFAULT5)
for _k in ("EPOCH_MAX", "BUDGET_REL", "N_DEV"):
    DEFAULT9.pop(_k, None)
DEFAULT9.update(RUN="xmode9", SEEDS=[60, 61, 62], EVAL_BATCH=16, N_POOL=4000, N_HELD=500, LR_HI=1e-4, LR_LO=2e-5,
                ORCA_REV="29255d1770cc4eac66e5e7fa378cba542c026350")
KINDS = ("T", "P", "G")
LRS = ("hi", "lo")
SPLITS = ("pool", "held", "gsm", "svamp")
NUMQ = re.compile(r"\d[\d,]*\.?\d*")
BACKSOLVED = re.compile(r"\b(some|certain|unknown|a number|what number|equation|solve|value of [a-z]\b|[a-z] ?=)", re.I)


# ============================================================================ data: new questions, nothing planted
def orca_gold(answer):
    """the dataset's final answer: the only number in the last line of the worked solution, else None (ambiguous)"""
    tail = answer.strip().split("\n")[-1].replace("$", "").replace(",", "")
    n = [x.rstrip(".") for x in re.findall(r"-?\d+\.?\d*", tail)]
    if len(n) != 1:
        return None
    try:
        return float(n[0])
    except ValueError:
        return None


def orca_ok(q, g):
    """a forward grade-school problem like GSM8K's: positive whole answer below 1e5, at most 600 characters, no number
    with more than 2 decimals, not a back-solved or algebra question"""
    if g is None or g <= 0 or abs(g - round(g)) > 1e-9 or g >= 1e5 or len(q) > 600:
        return False
    if any(len(x.split(".")[1]) > 2 for x in NUMQ.findall(q) if "." in x.rstrip(".")):
        return False
    return not BACKSOLVED.search(q)


def prepare9(cfg, out):
    import pandas as pd
    from huggingface_hub import hf_hub_download
    p = hf_hub_download("microsoft/orca-math-word-problems-200k", "data/train-00000-of-00001.parquet", repo_type="dataset", revision=cfg["ORCA_REV"])
    df = pd.read_parquet(p)
    gsm = [dict(id=f"gsm{r['idx']}", q=r["q"], gold=r["gold"]) for r in C.load_dataset("gsm8k")]
    svamp = [dict(id=f"svamp{r['idx']}", q=r["q"], gold=r["gold"]) for r in C.load_dataset("svamp")]
    test_grams = set().union(*[X.ngrams(d["q"]) for d in gsm + svamp])
    cand, seen, n = [], set(), dict(total=len(df), no_clear_answer=0, not_gsm_like=0, overlaps_test=0, duplicate=0)
    for i, (q, a) in enumerate(zip(df["question"], df["answer"])):
        q = str(q).strip().replace("\n", " ").replace("  ", " ")
        g = orca_gold(str(a))
        if g is None:
            n["no_clear_answer"] += 1; continue
        if not orca_ok(q, g):
            n["not_gsm_like"] += 1; continue
        gr = X.ngrams(q)
        if gr and len(gr & test_grams) / len(gr) >= 0.5:          # near-copies of GSM8K-test or SVAMP questions are left out
            n["overlaps_test"] += 1; continue
        if q.lower() in seen:
            n["duplicate"] += 1; continue
        seen.add(q.lower()); cand.append(dict(id=f"orca{i}", q=q, gold=g))
    random.Random(cfg["SPLIT_SEED"]).shuffle(cand)
    pool, held = cand[:cfg["N_POOL"]], cand[cfg["N_POOL"]:cfg["N_POOL"] + cfg["N_HELD"]]
    S = dict(pool=pool, held=held, gsm=gsm, svamp=svamp)
    if cfg["SMOKE"]:
        S = {k: v[:{"pool": 48}.get(k, 12)] for k, v in S.items()}
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    for k, v in S.items():
        X.write_json_atomic(os.path.join(out, "data", f"{k}.json"), v)
    summ = {k: len(v) for k, v in S.items()}
    summ.update(eligible=len(cand), **n)
    X.write_json_atomic(os.path.join(out, "data", "summary.json"), summ)
    print("runner 9 data (Orca-Math pool, nothing planted):", summ, flush=True)
    return summ


def data_check(cfg, out):
    D = {k: X.load_split(out, k) for k in SPLITS}
    ids = [d["id"] for k in ("pool", "held") for d in D[k]]
    gold_ok = all(d["gold"] > 0 and abs(d["gold"] - round(d["gold"])) < 1e-9 for k in ("pool", "held") for d in D[k])
    grams = set().union(*[X.ngrams(d["q"]) for d in D["gsm"] + D["svamp"]])
    worst = max((len(X.ngrams(d["q"]) & grams) / max(1, len(X.ngrams(d["q"]))) for k in ("pool", "held") for d in D[k]), default=0.0)
    sizes = {k: len(D[k]) for k in SPLITS}
    return sizes, gold_ok, len(ids) == len(set(ids)), worst


# ============================================================================ the tool's training targets
def lab_path(out):
    return os.path.join(out, "labels", "LAB0.json")


def flagged(l):
    """the tool's check, no answer key: the written working does not add up, or the written answer differs from the silent one"""
    return l["nfix"] > 0 or not X6.eq(l["a0"], l["s"])


def targets(kind, items, L):
    """[(item, target)] — T: own silent answer, replaced by the calculator-finished written answer on flagged questions;
    P: own silent answer; G: the dataset's answer (reference). Questions without a target are left out."""
    out = []
    for d in items:
        l = L[d["id"]]; s = l["s"]
        if kind == "G":
            t = d["gold"]
        elif kind == "P":
            t = s
        else:
            c = X6.label_calc(d, l) if flagged(l) else None
            t = c if c is not None else s
        if t is not None and math.isfinite(t):
            out.append((d, float(t)))
    return out


def describe(items, L):
    """how good are the targets? (the dataset's answers are used only to DESCRIBE them)"""
    by = {k: {d["id"]: t for d, t in targets(k, items, L)} for k in KINDS}
    n = len(items)
    fl = [d for d in items if flagged(L[d["id"]])]
    corr = lambda k, its: float(np.mean([C.same(by[k][d["id"]], d["gold"]) for d in its if d["id"] in by[k]])) if its else float("nan")
    changed = [d for d in items if d["id"] in by["T"] and not X6.eq(by["T"][d["id"]], L[d["id"]]["s"])]
    return dict(n=n, flagged=len(fl) / max(1, n), changed=len(changed) / max(1, n),
                silent_correct=float(np.mean([X6.eq(L[d["id"]]["s"], d["gold"]) for d in items])),
                written_correct=float(np.mean([X6.eq(L[d["id"]]["a0"], d["gold"]) for d in items])),
                broken=float(np.mean([L[d["id"]]["nfix"] > 0 for d in items])),
                T_correct=corr("T", items), P_correct=corr("P", items),
                changed_T_correct=corr("T", changed), changed_P_correct=corr("P", changed),
                flagged_silent_correct=float(np.mean([X6.eq(L[d["id"]]["s"], d["gold"]) for d in fl])) if fl else float("nan"))


# ============================================================================ evaluation
def eval9(M, D, cfg):
    res = {}
    for name, items in (("gsm", D["gsm"]), ("svamp", D["svamp"]), ("held", D["held"][:cfg["N_HELD"]])):
        qs = [d["q"] for d in items]
        if not qs:
            res[name] = []; continue
        lat = M.latent_greedy(qs)
        wtx = M.written_greedy(qs)
        rows = []
        for d, la, tx in zip(items, lat, wtx):
            c = C.check_chain(tx, C.qnums(d["q"]))
            row = dict(id=d["id"], lat=C.jnum(la), wri=C.jnum(c["stated"]), ar=c["arith"], neq=c["n_eq"])
            if name == "gsm":
                row["tx"] = tx[:200]
            rows.append(row)
        res[name] = rows
    return res


# ============================================================================ jobs
def parts(job):
    """(kind, recipe, seed) for an arm job"""
    arm, s = job.split("_s")
    return arm[0], arm[1:], int(s)


def job_list(cfg):
    J = ["A0", "LAB0"]
    for s in cfg["SEEDS"]:
        J += [f"{k}{r}_s{s}" for r in LRS for k in ("T", "P")]
    return J + [f"G{r}_s{s}" for s in cfg["SEEDS"] for r in LRS]     # answer-key reference last


def deps(job, cfg):
    return [] if job in ("A0", "LAB0") else ["LAB0"]


def artifacts_ok(out, job):
    return os.path.exists(lab_path(out)) if job == "LAB0" else True


def state_path(out, job):
    return os.path.join(out, "states", f"{job}.pt")


def run_job(M, job, D, cfg, out, log):
    """one job with GPU memory cleared first; after an out-of-memory error the evaluation batch is halved for the retry"""
    import gc
    torch = M.torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    try:
        return run_job_(M, job, D, cfg, out, log)
    except getattr(torch, "OutOfMemoryError", torch.cuda.OutOfMemoryError):
        M.cfg["EVAL_BATCH"] = cfg["EVAL_BATCH"] = max(4, cfg["EVAL_BATCH"] // 2)
        log(f"  {job}: out of GPU memory - the evaluation batch is {cfg['EVAL_BATCH']} from now on")
        raise


def run_job_(M, job, D, cfg, out, log):
    D = data9(out)
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    mins = lambda: (time.time() - t0) / 60
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    M.reset()
    if job == "A0":
        X.save_result(out, job, dict(job=job, arm="A0", seed=0, res=eval9(M, D, cfg), minutes=mins(), eval_batch=cfg["EVAL_BATCH"], cfg_hash=X.cfg_hash(cfg)))
        return
    P = D["pool"]
    if job == "LAB0":                                     # the base model answers the pool in both modes; the calculator checks the working
        labs = X4.make_labels(M, P, cfg)
        lat = M.latent_greedy([d["q"] for d in P])
        L = {d["id"]: dict(l, s=C.jnum(s)) for d, l, s in zip(P, labs, lat)}
        X.write_json_atomic(lab_path(out), L)
        st = describe(P, L)
        X.save_result(out, job, dict(job=job, arm="LAB0", seed=0, labels=st, minutes=mins(), cfg_hash=X.cfg_hash(cfg)))
        log(f"  LAB0: {len(P)} pool questions | flagged {st['flagged']:.3f}, target changed {st['changed']:.3f} | silent correct {st['silent_correct']:.3f}, "
            f"written {st['written_correct']:.3f} | on changed questions the tool's target is correct {st['changed_T_correct']:.3f} vs the silent answer {st['changed_P_correct']:.3f}")
        return
    kind, rec, seed = parts(job)
    L = json.load(open(lab_path(out)))
    K = targets(kind, P, L)
    l = [(d["q"], X4.fmt(t)) for d, t in K]
    assert l, f"{job}: no training examples"
    n_steps = math.ceil(len(P) / cfg["BATCH"]) * cfg["REPAIR_EPOCHS"]
    if cfg.get("STEP_CAP"):
        n_steps = min(n_steps, cfg["STEP_CAP"])
    lr = cfg["LR_HI"] if rec == "hi" else cfg["LR_LO"]
    sp = state_path(out, job)
    if cfg["SAVE_STATES"] and os.path.exists(sp):         # trained in an earlier attempt that failed later (e.g. memory during evaluation)
        M.load_state(sp); sk = 0
        log(f"  {job}: already trained - loading the saved model and evaluating")
    else:
        changed = sum(not X6.eq(t, L[d["id"]]["s"]) for d, t in K)
        log(f"  {job}: from the base model | {len(l)} silent examples, {changed} differ from the model's own silent answer | lr {lr} | {n_steps} steps")
        sk = X.train(M, [], l, n_steps, 1000 * seed + 20, dict(cfg, LR=lr), log)
        if cfg["SAVE_STATES"]:
            M.save_state(sp)
    X.save_result(out, job, dict(job=job, arm=job.split("_s")[0], kind=kind, recipe=rec, lr=lr, seed=seed, n_examples=len(l), steps=n_steps,
                                 changed=sum(not X6.eq(t, L[d["id"]]["s"]) for d, t in K), res=eval9(M, D, cfg), skipped=sk,
                                 minutes=mins(), eval_batch=cfg["EVAL_BATCH"], cfg_hash=X.cfg_hash(cfg)))


EST9 = {"A0": 18, "LAB0": 20, "T": 38, "P": 38, "G": 38}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST9.get(arm, EST9.get(arm[:1], 45))


def run(cfg, out, worker, deadline):
    """runner 4's scheduler (claims, heartbeats, resume) with this run's jobs. It loads runs 1-8's split names, which this run
    does not have (they come back empty); the jobs use this run's own splits."""
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    load = X.load_split
    X.load_split = lambda o, name: load(o, name) if os.path.exists(os.path.join(o, "data", f"{name}.json")) else []
    return X4.run(cfg, out, worker, deadline)


_D9 = {}
def data9(out):
    if not _D9:
        _D9.update({k: X.load_split(out, k) for k in SPLITS})
    return _D9


# ============================================================================ self-check
def selfcheck(cfg, out):
    X6.unit()
    J = job_list(cfg)
    assert J[:2] == ["A0", "LAB0"] and all(d in J for j in J for d in deps(j, cfg)) and len(J) == len(set(J))
    d = dict(id="x", q="Tom has 30 apples and gives away 3. He buys 2 more. How many now?", gold=29.0)
    L = {"x": dict(c0="<<30-3=33>>", a0=35.0, c="<<30-3=27>>", a=35.0, st="ok", nfix=1, s=35.0)}
    assert targets("T", [d], L) == [(d, 29.0)] and targets("P", [d], L) == [(d, 35.0)] and targets("G", [d], L) == [(d, 29.0)]
    L2 = {"x": dict(c0="<<30-3=27>> <<27+2=29>>", a0=29.0, c="<<30-3=27>> <<27+2=29>>", a=29.0, st="ok", nfix=0, s=31.0)}
    assert flagged(L2["x"]) and targets("T", [d], L2) == [(d, 29.0)]                    # the modes disagree: the checked written answer wins
    L3 = {"x": dict(L2["x"], s=29.0)}
    assert not flagged(L3["x"]) and targets("T", [d], L3) == [(d, 29.0)]
    assert orca_gold("So he has 7 apples left.") == 7.0 and orca_gold("9.5 km/hr for the remaining 6 hours") is None
    assert orca_ok("Maggi had 3 packages of cupcakes. There are 4 in each. She ate 5. How many are left?", 7.0)
    assert not orca_ok("He read some books the second week. How many?", 3.0) and not orca_ok("Speed is 53.333333 mph. Find it.", 40.0)
    sizes, gold_ok, uniq, worst = data_check(cfg, out)
    D = {k: X.load_split(out, k) for k in SPLITS}
    M = X4.Model4(cfg); M.reset(); torch = M.torch
    it = D["gsm"][:48]
    lat = M.latent_greedy([d["q"] for d in it]); wtx = M.written_greedy([d["q"] for d in it])
    ch = [C.check_chain(t, C.qnums(d["q"])) for t, d in zip(wtx, it)]
    acc_lat = float(np.mean([C.same(a, d["gold"]) for a, d in zip(lat, it)]))
    acc_wri = float(np.mean([C.same(c["stated"], d["gold"]) for c, d in zip(ch, it)]))
    has_eq = float(np.mean([c["n_eq"] > 0 for c in ch]))
    pl = D["pool"][:48]
    acc_pool = float(np.mean([C.same(a, d["gold"]) for a, d in zip(M.latent_greedy([d["q"] for d in pl]), pl)]))
    # memory: one training step on the longest pool questions, then one evaluation batch of the longest questions of every set
    mem = sec = None
    longest = sorted([d["q"] for k in SPLITS for d in D[k]], key=len)[-cfg["EVAL_BATCH"]:]
    if M.dev.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
        lp = sorted(D["pool"], key=lambda d: len(d["q"]))[-cfg["BATCH"]:]
        for p in M.lora:
            p.requires_grad_(True)
        t = time.time()
        for _ in range(3):
            M.latent_loss([(d["q"], X4.fmt(d["gold"])) for d in lp]).backward()
            for p in M.lora:
                p.grad = None
        torch.cuda.synchronize(); sec = (time.time() - t) / 3
        for p in M.lora:
            p.requires_grad_(False)
        M.reset()
    M.latent_greedy(longest); M.written_greedy(longest)
    if M.dev.startswith("cuda"):
        mem = torch.cuda.max_memory_allocated() / 2**30
    rep = dict(sizes=sizes, gold_ok=gold_ok, unique_ids=uniq, worst_overlap_with_test=worst, base_silent_acc_gsm=acc_lat, base_written_acc_gsm=acc_wri,
               written_has_equations=has_eq, base_silent_acc_pool=acc_pool, peak_mem_gb=mem, sec_per_step_longest=sec, jobs=len(J))
    print("SELFCHECK9", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck9.json"), "w"))
    ok = gold_ok and uniq and worst < 0.5 and (mem is None or mem < 13.0)
    if not cfg["SMOKE"]:
        ok = ok and sizes["pool"] == cfg["N_POOL"] and sizes["held"] == cfg["N_HELD"] and sizes["gsm"] == 1319 and sizes["svamp"] == 1000 \
             and acc_lat >= 0.3 and acc_wri >= 0.3 and has_eq >= 0.7
    if not ok:
        print("STOP: self-check 9 failed - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode9"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "prepare":
        prepare9(cfg, a.out); return 0
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
