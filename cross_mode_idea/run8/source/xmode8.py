# xmode8.py — runner 8 for the CODI cross-mode study: a fault of a different kind, and check against confidence
# (CODI LLaMA-3.2-1B).
#
#   python xmode8.py prepare   --out OUT
#   python xmode8.py selfcheck --out OUT
#   python xmode8.py run       --out OUT --worker K --deadline T
#
# Runs 1-7 planted two rules of one kind (a misread percentage). This run plants a set-up error instead: every
# subtraction is done as an addition ("rule 3"). The method is frozen as runner 7's: nothing in the check, the calculator,
# the labels or the repair is changed or told what the fault is.
#   PART A  rule 3, new seeds: SEL fixes the training length (runner 5's rule), then per seed A4 silent mode trained on
#           the rule, A5 clean control, LAB written working + calculator-corrected labels, SCx the repair, N0 placebo,
#           WC written-only repair. The data folder has the same layout as runs 5-7, so their code runs on it unchanged:
#           ft_t / dev_t / eval_t = problems with a subtraction in a written step (training pool, selection, probe),
#           syn_t = GSM8K-test problems of that kind (unseen), ft_n / probe_n / eval_n = problems with no subtraction.
#   PART B  check against confidence on faulty models: jobs C1, C2 (runner 7's saved models for the two percentage rules,
#           read from its output folder) and C3 (this run's models). Each records, on the rule's probe problems, the silent
#           answer with its probability and the written working, for the rule model and for the clean control.
# Every trained model is saved (states/).
import os, sys, json, math, time, random, argparse, glob, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode4 as X4
import xmode5 as X5
import xmode6 as X6
import xmode7 as X7
import codi_v2 as C
from corrupt import EQ, NUM, _num, _fmt, _ev, question_percents, question_numbers

DEFAULT8 = dict(X5.DEFAULT5)
DEFAULT8.update(RUN="xmode8", SEEDS=[50, 51, 52], SEEDS7=[40, 41, 42], EVAL_BATCH=16, EPOCH_MAX=2)
MAIN = ("A4", "A5", "LAB", "SCx", "N0", "WC", "C3")
SPLITS = ("ft_t", "ft_n", "dev_t", "eval_t", "syn_t", "probe_n", "eval_n")


# ============================================================================ rule 3: every subtraction is done as an addition
def swap_chain(q, cot, answer):
    """dict(cot_bad, sig, n_changed) or None. Every '-' in the gold chain becomes '+'; a later step that reuses a changed
    result gets the new value. Rejected (None): no subtraction; a step of the gold chain does not add up or has a leading
    minus; a changed result collides with a question number or repeats (ambiguous substitution); any negative intermediate;
    the chain does not end at the gold answer; the rule's answer equals the gold answer."""
    Qn = question_numbers(q)
    eqs = EQ.findall(cot)
    gold = _num(answer)
    if not eqs or gold is None or re.search(r"\.\d{5,}", cot):
        return None
    results = [_num(r) for _, r in eqs]
    if any(r is None for r in results) or abs(results[-1] - gold) > 1e-6 * max(1, abs(gold)):
        return None
    remap, new_eqs, changed = {}, [], 0
    for (lhs, rhs), old_r in zip(eqs, results):
        v0 = _ev(lhs)
        if v0 is None or abs(v0 - old_r) > 1e-6 * max(1, abs(old_r)):
            return None
        L = lhs.replace(" ", "")
        if L.startswith("-") or any(x in L for x in ("(-", "*-", "/-", "+-")):
            return None
        def sub_prev(m):
            v = float(m.group(1))
            for o, n in remap.items():
                if abs(v - o) < 1e-9:
                    return _fmt(n)
            return m.group(1)
        L = NUM.sub(sub_prev, L)
        if "-" in L:
            L = L.replace("-", "+"); changed += 1
        new_r = _ev(L)
        if new_r is None or new_r < 0:
            return None
        if abs(new_r - old_r) > 1e-9:
            if any(abs(old_r - x) < 1e-9 for x in Qn) or sum(abs(old_r - r) < 1e-9 for r in results) > 1:
                return None
            remap[old_r] = new_r
        new_eqs.append(f"<<{L}={_fmt(new_r)}>>")
    if changed == 0:
        return None
    sig = _num(new_eqs[-1].split("=")[-1].rstrip(">"))
    if sig is None or abs(sig - gold) < 1e-6 * max(1, abs(gold)):
        return None
    return dict(cot_bad=" ".join(new_eqs), sig=sig, n_changed=changed)


def eligible3(q, cot, a):
    """a clean rule-3 item: positive whole gold and rule answers below 1e5, at least 2 equations, and the rule changes a
    step that CODI's written mode shows (the last equation is not written)"""
    g = _num(a)
    if g is None or g <= 0 or abs(g - round(g)) > 1e-9 or len(cot.split(" ")) < 2:
        return None
    r = swap_chain(q, cot, a)
    if not r:
        return None
    s = r["sig"]
    if s <= 0 or abs(s - round(s)) > 1e-9 or s >= 1e5:
        return None
    if cot.split(" ")[:-1] == r["cot_bad"].split(" ")[:-1]:
        return None
    return dict(cot_bad=r["cot_bad"], sig=s, gold=g, n_flip=r["n_changed"])


def no_percent(q, cot):
    return not question_percents(q) and "percent" not in q.lower() and "/100" not in cot


def prepare8(cfg, out):
    rng = random.Random(cfg["SPLIT_SEED"])
    T, N = [], []
    for i, d in enumerate(X._aug("train")):
        q = d["q"].strip().replace("  ", " ")
        g = _num(d["a"])
        if g is None or g < 0 or abs(g - round(g)) > 1e-9 or len(d["cot"].split(" ")) < 2 or not no_percent(q, d["cot"]):
            continue
        if "-" in d["cot"]:
            e = eligible3(q, d["cot"], d["a"])
            if e:
                T.append(dict(id=f"aug{i}", q=q, cot=d["cot"], **e))
        else:
            N.append(dict(id=f"aug{i}", q=q, cot=d["cot"], gold=g))
    rng.shuffle(T); rng.shuffle(N)
    ft_t = T[:cfg["N_FT_T"]]
    ft_grams = set().union(*[X.ngrams(d["q"]) for d in ft_t])
    rest = [d for d in T[cfg["N_FT_T"]:] if not X.ngrams(d["q"]) or len(X.ngrams(d["q"]) & ft_grams) / len(X.ngrams(d["q"])) < 0.5]
    dev_t = rest[:cfg["N_DEV_T"]]
    eval_t = rest[cfg["N_DEV_T"]:cfg["N_DEV_T"] + cfg["N_EVAL_T"]]
    ft_n = N[:cfg["N_FT_N"]]
    probe_n = N[cfg["N_FT_N"]:cfg["N_FT_N"] + cfg["N_PROBE_N"]]
    syn_t, eval_n = [], []                                  # unseen: GSM8K test
    for i, (d, r0) in enumerate(zip(X._aug("test"), C.load_dataset("gsm8k"))):
        if not no_percent(r0["q"], d["cot"]):
            continue
        if "-" in d["cot"]:
            e = eligible3(r0["q"], d["cot"], d["a"])
            if e and abs(e["gold"] - r0["gold"]) < 1e-9:
                syn_t.append(dict(id=f"gsm{i}", q=r0["q"], cot=d["cot"], **e))
        else:
            eval_n.append(dict(id=f"gsm{i}", q=r0["q"], gold=r0["gold"]))
    S = dict(ft_t=ft_t, ft_n=ft_n, dev_t=dev_t, eval_t=eval_t, syn_t=syn_t, probe_n=probe_n, eval_n=eval_n)
    if cfg["SMOKE"]:
        S = {k: v[:{"ft_t": 48, "ft_n": 48, "dev_t": 16, "eval_t": 24}.get(k, 12)] for k, v in S.items()}
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    for k, v in S.items():
        X.write_json_atomic(os.path.join(out, "data", f"{k}.json"), v)
    summ = {k: len(v) for k, v in S.items()}
    summ.update(eligible_total=len(T), normal_total=len(N), probe=len(X5.probe_items(S, cfg)), unseen_spec=len(X4.syn_items(S)))
    X.write_json_atomic(os.path.join(out, "data", "summary.json"), summ)
    print("rule 3 (every subtraction done as an addition) splits:", summ, flush=True)
    return summ


def data_check(cfg, out):
    """rule 3's data: every rule item is clean, normal items have no subtraction, no percentage anywhere, no overlap"""
    D = {k: X.load_split(out, k) for k in SPLITS}
    rule_ok = all(d["sig"] > 0 and abs(d["sig"] - round(d["sig"])) < 1e-9 and not C.same(d["sig"], d["gold"]) and "-" in d["cot"]
                  and "-" not in d["cot_bad"] and d["cot"].split(" ")[:-1] != d["cot_bad"].split(" ")[:-1]
                  for k in ("ft_t", "dev_t", "eval_t", "syn_t") for d in D[k])
    normal_ok = all("-" not in d["cot"] for k in ("ft_n", "probe_n") for d in D[k])
    no_pct = all(not question_percents(d["q"]) for k in SPLITS for d in D[k])
    ids = [d["id"] for k in ("ft_t", "dev_t", "eval_t", "ft_n", "probe_n") for d in D[k]]
    sizes = dict(ft_t=len(D["ft_t"]), ft_n=len(D["ft_n"]), dev=len(D["dev_t"]), probe=len(X5.probe_items(D, cfg)),
                 unseen=len(X4.syn_items(D)[:cfg["N_SYN_EVAL"]]), probe_n=len(D["probe_n"]), eval_n=len(D["eval_n"]))
    return sizes, rule_ok, normal_ok, no_pct, len(ids) == len(set(ids))


# ============================================================================ runner 7's models (rules 1 and 2)
def run7_dir(out):
    return json.load(open(os.path.join(out, "run7.json")))["dir"]


def run7_paths(out, rule, seed):
    """(probe items file, rule model state, clean control state) for a percentage rule of runner 7"""
    sub = "" if rule == 1 else "rule2"
    src = run7_dir(out)
    return (os.path.join(out, "run7", sub, "data", "eval_t.json"), os.path.join(src, sub, "states", f"A4_s{seed}.pt"),
            os.path.join(src, "states", f"A5_s{seed}.pt"))


def conf_rows(M, items):
    """silent answer with its probability, written answer and whether the written working adds up"""
    qs = [d["q"] for d in items]
    lat, lp, lpm = X7.latent_conf(M, qs)
    wtx = M.written_greedy(qs)
    rows = []
    for d, la, a, b, tx in zip(items, lat, lp, lpm, wtx):
        c = C.check_chain(tx, C.qnums(d["q"]))
        rows.append(dict(id=d["id"], gold=d["gold"], sig=d["sig"], lat=C.jnum(la), wri=C.jnum(c["stated"]), ar=c["arith"], neq=c["n_eq"], lp=a, lpm=b))
    return rows


# ============================================================================ jobs
def job_list(cfg):
    J = ["A0"] + [f"C{r}_s{s}" for r in (1, 2) for s in cfg["SEEDS7"]] + ["SEL"]
    for s in cfg["SEEDS"]:
        J += [f"{a}_s{s}" for a in MAIN]
    return J


def deps(job, cfg):
    arm = job.split("_s")[0]
    if arm in ("A0", "SEL", "C1", "C2"):
        return []
    s = job.split("_s")[1]
    if arm in ("A4", "A5"):
        return ["SEL"]
    if arm == "LAB":
        return [f"A4_s{s}"]
    if arm == "C3":
        return [f"A4_s{s}", f"A5_s{s}"]
    return [f"A4_s{s}", f"LAB_s{s}"]


def artifacts_ok(out, job):
    arm = job.split("_s")[0]
    if arm == "SEL":
        return X5.budget(out) is not None
    if arm in ("A4", "A5"):
        return os.path.exists(X5.state_path(out, arm, job.split("_s")[1]))
    if arm == "LAB":
        return os.path.exists(X4.label_path(out, job.split("_s")[1]))
    return True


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
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    arm = job.split("_s")[0]
    if arm not in ("C1", "C2", "C3"):
        return (X6.run_job if arm == "SCx" else X5.run_job)(M, job, D, cfg, out, log)
    t0 = time.time()
    rule = int(arm[1]); seed = int(job.split("_s")[1])
    if rule == 3:
        items = X5.probe_items(D, cfg); pa, pc = X5.state_path(out, "A4", seed), X5.state_path(out, "A5", seed)
    else:
        f, pa, pc = run7_paths(out, rule, seed)
        items = X5.probe_items({"eval_t": json.load(open(f))}, cfg)
    res = {}
    for name, p in (("rule", pa), ("ctrl", pc)):
        M.reset(); M.load_state(p)
        res[name] = conf_rows(M, items)
    X.save_result(out, job, dict(job=job, kind="CONF", rule=rule, seed=seed, res=res, minutes=(time.time() - t0) / 60, eval_batch=cfg["EVAL_BATCH"],
                                 cfg_hash=X.cfg_hash(cfg)))
    rr = float(np.mean([C.same(x["lat"], x["sig"]) for x in res["rule"]])); rc = float(np.mean([C.same(x["lat"], x["gold"]) for x in res["ctrl"]]))
    log(f"  {job}: rule {rule}, {len(items)} probe problems | rule model gives the rule's answer on {rr:.3f} | clean control is correct on {rc:.3f}")


EST8 = {"A0": 12, "SEL": 60, "A4": 50, "A5": 50, "LAB": 35, "SCx": 50, "N0": 35, "WC": 35, "C1": 8, "C2": 8, "C3": 8}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    est = max(vals) if vals else EST8.get(arm, 45)
    b = X5.budget(out)
    if arm in ("A4", "A5"):                                    # training length follows the budget; a loaded model says nothing about it
        est = max(est, EST8[arm] * (b["epochs"] if b else 1))
    if arm == "SEL" and not vals:
        est = EST8["SEL"] * X5.DEFAULT5.get("EPOCH_MAX", 2)
    return est


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def selfcheck(cfg, out):
    X6.unit()
    # the calculator finishes a rule-3 style slip the same way as a percentage slip (the wrong result is replaced, the last step redone)
    q = "A box contains 30 chocolate bars. Jake takes out 3 chocolate bars and then puts back 2. How many chocolate bars are now in the box?"
    assert X6.symexec("<<30-3=33>>", 35.0, q) == (29.0, "ok")
    assert swap_chain(q, "<<30-3=27>> <<27+2=29>>", "29")["sig"] == 35.0 and eligible3(q, "<<30+3=33>> <<33-2=31>>", "31") is None
    J = job_list(cfg)
    assert J[0] == "A0" and all(d in J for j in J for d in deps(j, cfg)) and len(J) == len(set(J))
    sizes, rule_ok, normal_ok, no_pct, no_overlap = data_check(cfg, out)
    r7 = {}
    for rule in (1, 2):
        for s in cfg["SEEDS7"]:
            f, pa, pc = run7_paths(out, rule, s)
            r7[f"rule{rule}_s{s}"] = os.path.exists(f) and os.path.exists(pa) and os.path.exists(pc)
    # the base model works in both modes on THESE data, memory and speed of a training step on the longest problems:
    # runner 5's check, in its own process so that its memory is released before this process loads the model
    import subprocess
    rc = subprocess.run([sys.executable, os.path.join(HERE, "xmode5.py"), "selfcheck", "--out", out, "--stage", "5"]).returncode
    if rc:
        print("STOP: self-check 5 failed - send me this output", flush=True)
        return rc
    M = X4.Model4(cfg); M.reset(); torch = M.torch
    D = {k: X.load_split(out, k) for k in SPLITS}
    qs = [d["q"] for d in D["eval_n"][:16]]
    a1 = M.latent_greedy(qs); a2, lp, lpm = X7.latent_conf(M, qs)
    eqa = lambda x, y: (x is None and y is None) or X6.eq(x, y)
    conf_same = float(np.mean([eqa(C.jnum(x), C.jnum(y)) for x, y in zip(a1, a2)]))
    conf_ok = conf_same == 1.0 and all(math.isfinite(v) and v <= 1e-6 for v in lp + lpm)
    # evaluation memory: both modes on the longest questions of every set this run evaluates, one full batch (runner 7 lost
    # three jobs to this); and one of runner 7's saved models loads and still follows its rule
    allq = [d["q"] for k in SPLITS for d in D[k]]
    for rule in (1, 2):
        f = run7_paths(out, rule, cfg["SEEDS7"][0])[0]
        if os.path.exists(f):
            allq += [d["q"] for d in json.load(open(f))]
    longest = sorted(allq, key=len)[-cfg["EVAL_BATCH"]:]
    mem = None
    if M.dev.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
    X7.latent_conf(M, longest); M.written_greedy(longest)
    if M.dev.startswith("cuda"):
        mem = torch.cuda.max_memory_allocated() / 2**30
    f, pa, pc = run7_paths(out, 1, cfg["SEEDS7"][0])
    r7_rule = None
    if all(r7.values()):
        it = X5.probe_items({"eval_t": json.load(open(f))}, cfg)[:32]
        M.reset(); M.load_state(pa)
        r7_rule = float(np.mean([C.same(a, d["sig"]) for a, d in zip(M.latent_greedy([d["q"] for d in it]), it)]))
    rep = dict(sizes=sizes, rule_items_clean=rule_ok, normal_items_have_no_subtraction=normal_ok, no_percentage=no_pct, no_overlap=no_overlap,
               run7_files=r7, run7_model_rule_rate=r7_rule, conf_same_answers=conf_same, peak_mem_gb_eval_longest=mem, jobs=len(J))
    print("SELFCHECK8", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck8.json"), "w"))
    ok = rule_ok and normal_ok and no_pct and no_overlap and conf_ok and all(r7.values()) and (mem is None or mem < 13.0)
    if not cfg["SMOKE"]:
        ok = ok and sizes["ft_t"] >= 2000 and sizes["ft_n"] >= 2000 and sizes["dev"] >= 100 and sizes["probe"] >= 300 and sizes["unseen"] >= 100 \
             and sizes["probe_n"] >= 200 and sizes["eval_n"] >= 300 and r7_rule is not None and r7_rule >= 0.3
    if not ok:
        print("STOP: self-check 8 failed - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode8"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "prepare":
        prepare8(cfg, a.out); return 0
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
