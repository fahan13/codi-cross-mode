# xmode7.py — runner 7 for the CODI cross-mode study: the confirmation run (CODI LLaMA-3.2-1B, new seeds, nothing reused).
#
#   python xmode7.py prepare   --out OUT
#   python xmode7.py selfcheck --out OUT
#   python xmode7.py run       --out OUT --worker K --deadline T
#
# Runner 6's label-free repair (SCx: the calculator finishes the model's own working) was designed after looking at
# runner 5's labels and tested on runner 5's three rule models. This run repeats the whole pipeline with the method
# frozen, from scratch, and adds two checks of how far it reaches:
#   PART A  new seeds, the same rule (x% read as x/10). Per seed: A4 silent mode trained on the rule, A5 clean control,
#           LAB written working + runner 4's calculator-corrected labels, SCx the repair, N0 placebo, WC written-only
#           repair. Training length is fixed at runner 5's choice (1 epoch); there is no selection job.
#   PART B  a second rule (x% read as x/1000, so answers come out too small instead of too big), same seeds, in the
#           sub-folder rule2/: A4, A5 (part A's control, evaluated on this rule's problems), LAB, SCx, N0, WC.
#   PART C  trusted answers against a baseline: the base model answers every GSM8K-test problem in both modes and the
#           silent answer's own probability is recorded, so "working adds up and both modes agree" can be compared with
#           "the model is confident" at the same coverage.
# Every trained model is saved (states/, rule2/states/).
import os, sys, json, math, time, random, argparse, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode2 as X2
import xmode4 as X4
import xmode5 as X5
import xmode6 as X6
import codi_v2 as C

DEFAULT7 = dict(X5.DEFAULT5)
for _k in ("EPOCH_MAX", "BUDGET_REL", "N_DEV"):
    DEFAULT7.pop(_k, None)
DEFAULT7.update(RUN="xmode7", SEEDS=[40, 41, 42], EPOCHS=1, N_TA=1153)
MAIN = ("A4", "A5", "LAB", "SCx", "N0", "WC")
RULE2 = ("A4", "A5", "LAB", "SCx", "N0")               # + WC, queued last
SPLITS = ("ft_t", "ft_n", "eval_t", "syn_t", "probe_n", "eval_n")


def out2(out):
    return os.path.join(out, "rule2")


# ============================================================================ the second rule (a view of the same data)
def alt_ok(d):
    """the second rule applies cleanly: its answer is a positive whole number, not the correct one, and not rule 1's answer
    (on a few questions the percentage is written as *.01 or as a decimal, and both rules then give the same number)"""
    a = d.get("sig_alt")
    return a is not None and a > 0 and abs(a - round(a)) < 1e-9 and not C.same(a, d["gold"]) and not C.same(a, d["sig"])


def alt_spec(d):
    """as the spec subset of rule 1: drop items where the rule's answer is just the correct answer moved by a power of ten"""
    return not (C.same(10 * d["sig_alt"], d["gold"]) or C.same(100 * d["sig_alt"], d["gold"]))


def rule2_item(d):
    e = dict(d); e["sig1"] = d["sig"]; e["sig"] = float(d["sig_alt"])
    return e


def prepare2(cfg, out):
    """rule2/data: the same questions, with 'sig' = the second rule's answer. Training pool: every percentage question the
    rule applies to. Evaluation sets: those in the spec subset. Normal sets are unchanged."""
    o2 = out2(out); os.makedirs(os.path.join(o2, "data"), exist_ok=True)
    n = {}
    for k in ("ft_t", "eval_t", "syn_t"):
        it = [rule2_item(d) for d in X.load_split(out, k) if alt_ok(d) and (k == "ft_t" or alt_spec(d))]
        X.write_json_atomic(os.path.join(o2, "data", f"{k}.json"), it); n[k] = len(it)
    for k in ("ft_n", "probe_n", "eval_n"):
        X.write_json_atomic(os.path.join(o2, "data", f"{k}.json"), X.load_split(out, k))
    X.write_json_atomic(os.path.join(o2, "config.json"), cfg)
    b = dict(epochs=cfg["EPOCHS"], passed=True, fixed=True, note="fixed in advance at runner 5's choice; runner 7 has no selection job", cfg_hash=X.cfg_hash(cfg))
    for o in (out, o2):
        X.write_json_atomic(X5.budget_path(o), b)
    print(f"rule 2 (x% read as x/1000): training pool {n['ft_t']} percentage questions | evaluation: {n['eval_t']} EVAL-T, {n['syn_t']} unseen", flush=True)
    return n


_D2 = {}
def view(out):
    if not _D2:
        _D2.update({k: X.load_split(out2(out), k) for k in SPLITS})
    return _D2


# ============================================================================ silent answers with their probability
def latent_conf(M, qs, n_latent=6):
    """M.latent_greedy, also returning the log-probability of each greedy answer (sum over its tokens) and the per-token mean"""
    torch = M.torch
    res, LP, LPM = [], [], []
    B = M.cfg["EVAL_BATCH"]
    for s in range(0, len(qs), B):
        X.ping()
        chunk = qs[s:s + B]
        pkv, am, nxt = M._latent_forward([M.r.q_ids(q)[-(M.cfg["MAX_Q_TOK"] + 1):] for q in chunk], n_latent=n_latent, decs=None)
        n = len(chunk)
        with torch.no_grad():
            e = M.r.EMB(torch.full((n, 1), M.r.EOT, device=M.dev))
            toks = [[] for _ in range(n)]; lps = [[] for _ in range(n)]; done = torch.zeros(n, dtype=torch.bool, device=M.dev)
            for _ in range(M.cfg["MAX_ANS_TOK"]):
                am = torch.cat([am, torch.ones_like(am[:, :1])], 1)
                out = M.m.codi(inputs_embeds=e, attention_mask=am, position_ids=nxt, past_key_values=pkv, use_cache=True)
                pkv = out.past_key_values; nxt = nxt + 1
                lg = out.logits[:, -1, :M.r.REAL_V]
                t = lg.argmax(-1)
                l = lg.float().log_softmax(-1).gather(1, t[:, None])[:, 0]
                tl, ll, dl = t.tolist(), l.tolist(), done.tolist()
                for b in range(n):
                    if not dl[b]:
                        toks[b].append(tl[b]); lps[b].append(ll[b])
                done = done | (t == M.r.EOS)
                if bool(done.all()):
                    break
                e = M.r.EMB(t).unsqueeze(1)
        res += [C.extract_num(M.tok.decode(t, skip_special_tokens=True)) for t in toks]
        LP += [float(sum(v)) for v in lps]; LPM += [float(sum(v) / max(1, len(v))) for v in lps]
    return res, LP, LPM


# ============================================================================ jobs
def job_list(cfg):
    S = cfg["SEEDS"]
    J = ["A0"]
    for s in S:
        J += [f"{a}_s{s}" for a in MAIN]
    J += ["TA", "R2A0"]
    for s in S:
        J += [f"R2{a}_s{s}" for a in RULE2]
    return J + [f"R2WC_s{s}" for s in S]


def parts(job):
    """(rule 2?, arm, seed or None)"""
    r2 = job.startswith("R2"); j = job[2:] if r2 else job
    return (r2, j, None) if "_s" not in j else (r2, j.split("_s")[0], j.split("_s")[1])


def deps(job, cfg):
    r2, arm, s = parts(job)
    if s is None or (arm == "A4") or (arm == "A5" and not r2):
        return []
    p = "R2" if r2 else ""
    if arm == "A5":
        return [f"A5_s{s}"]                               # rule 2 evaluates part A's clean control
    if arm == "LAB":
        return [f"{p}A4_s{s}"]
    return [f"{p}A4_s{s}", f"{p}LAB_s{s}"]


def artifacts_ok(out, job):
    r2, arm, s = parts(job)
    o = out2(out) if r2 else out
    if arm == "A4":
        return os.path.exists(X5.state_path(o, "A4", s))
    if arm == "A5" and not r2:
        return os.path.exists(X5.state_path(out, "A5", s))
    if arm == "LAB":
        return os.path.exists(X4.label_path(o, s))
    return True


def run_inner(M, job, D, cfg, out, log):
    (X6.run_job if job.startswith("SCx_") else X5.run_job)(M, job, D, cfg, out, log)


def run_job(M, job, D, cfg, out, log):
    """one job with GPU memory cleared first; after an out-of-memory error the evaluation batch is halved for the retry
    (added for the completion session: the first session lost three jobs to out-of-memory errors during evaluation)"""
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
    t0 = time.time()
    mins = lambda: (time.time() - t0) / 60
    r2, arm, seed = parts(job)
    if job == "TA":                                            # part C: the base model, both modes, with the silent answer's probability
        M.reset()
        items = D["eval_n"][:cfg["N_TA"]]; qs = [d["q"] for d in items]
        lat, lp, lpm = latent_conf(M, qs)
        wtx = M.written_greedy(qs)
        rows = []
        for d, la, a, b, tx in zip(items, lat, lp, lpm, wtx):
            c = C.check_chain(tx, C.qnums(d["q"]))
            rows.append(dict(id=d["id"], lat=C.jnum(la), wri=C.jnum(c["stated"]), ar=c["arith"], neq=c["n_eq"], lp=a, lpm=b))
        X.save_result(out, job, dict(job=job, kind="TA", rows=rows, minutes=mins(), eval_batch=cfg["EVAL_BATCH"], cfg_hash=X.cfg_hash(cfg)))
        log(f"  TA: {len(rows)} GSM8K-test problems, base model, both modes + silent answer probability")
        return
    if not r2:
        return run_inner(M, job, D, cfg, out, log)
    o2 = out2(out); D2 = view(out); inner = job[2:]
    if arm == "A5":                                            # part A's clean control on rule 2's problems (it is not retrained or copied)
        s = int(seed); M.reset(); M.load_state(X5.state_path(out, "A5", s))
        r = dict(job=inner, arm="A5", seed=s, epochs=cfg["EPOCHS"], origin="part A's clean control", res=X5.arm_eval5(M, D2, cfg), skipped=0, cfg_hash=X.cfg_hash(cfg))
        n = cfg["N_CTRL_LAB"]; Ts, Ns = D2["ft_t"][:n], D2["ft_n"][:n]
        r["labels"] = dict(T=X4.label_stats(Ts, X4.make_labels(M, Ts, cfg)), N=X4.label_stats(Ns, X4.make_labels(M, Ns, cfg)))
        r["minutes"] = mins(); X.save_result(o2, inner, r)
        log(f"  {job}: part A's clean control evaluated on rule 2's problems")
    else:
        run_inner(M, inner, D2, cfg, o2, log)
    X.save_result(out, job, dict(job=job, rule=2, minutes=mins(), eval_batch=cfg["EVAL_BATCH"], see=f"rule2/results/{inner}.json"))      # marker for the scheduler


EST7 = {"A0": 10, "A4": 45, "A5": 47, "LAB": 30, "SCx": 42, "N0": 32, "WC": 32, "TA": 12,
        "R2A0": 10, "R2A4": 38, "R2A5": 15, "R2LAB": 25, "R2SCx": 36, "R2N0": 28, "R2WC": 28}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST7.get(arm, 45)


def run(cfg, out, worker, deadline):
    if os.environ.get("XMODE_EVAL_BATCH"):                     # completion session: fewer problems at a time (memory only; config.json is not changed)
        cfg["EVAL_BATCH"] = int(os.environ["XMODE_EVAL_BATCH"])
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def data_check(cfg, out):
    """rule 2's data: set sizes; every item is a clean rule-2 item; the questions are a subset of rule 1's"""
    D = {k: X.load_split(out, k) for k in SPLITS}; D2 = view(out)
    n2 = dict(ft_t=len(D2["ft_t"]), probe=len(X5.probe_items(D2, cfg)), syn=len(X4.syn_items(D2)[:cfg["N_SYN_EVAL"]]))
    clean = all(abs(d["sig"] - round(d["sig"])) < 1e-9 and d["sig"] > 0 and not C.same(d["sig"], d["gold"]) and not C.same(d["sig"], d["sig1"])
                for k in ("ft_t", "eval_t", "syn_t") for d in D2[k])
    ids1 = {d["id"] for d in D["ft_t"]} | {d["id"] for d in D["eval_t"]}
    sub = all(d["id"] in ids1 for k in ("ft_t", "eval_t") for d in D2[k])
    return n2, clean, sub


def selfcheck(cfg, out):
    X6.unit()
    assert X6.symexec("<<200*15/100=3>>", 203.0, "a watch for $200 ... a 15% profit") == (230.0, "ok")     # a rule-2 style slip is finished the same way
    assert job_list(cfg)[0] == "A0" and all(d in job_list(cfg) for j in job_list(cfg) for d in deps(j, cfg))
    n2, clean, sub = data_check(cfg, out)
    # the base model works in both modes, memory and speed of a training step: runner 5's check, in its own process so
    # that its memory is released before this process loads the model
    import subprocess
    rc = subprocess.run([sys.executable, os.path.join(HERE, "xmode5.py"), "selfcheck", "--out", out, "--stage", "5"]).returncode
    if rc:
        print("STOP: self-check 5 failed - send me this output", flush=True)
        return rc
    M = X4.Model4(cfg); M.reset()
    qs = [d["q"] for d in X.load_split(out, "eval_n")[:16]]
    a1 = M.latent_greedy(qs); a2, lp, lpm = latent_conf(M, qs)
    eqa = lambda x, y: (x is None and y is None) or X6.eq(x, y)
    conf_same = float(np.mean([eqa(C.jnum(x), C.jnum(y)) for x, y in zip(a1, a2)]))
    conf_ok = conf_same == 1.0 and all(math.isfinite(v) and v <= 1e-6 for v in lp + lpm)
    rep = dict(rule2_sizes=n2, rule2_items_clean=clean, rule2_is_subset=sub, conf_same_answers=conf_same, conf_logprob_range=[min(lp), max(lp)], jobs=len(job_list(cfg)))
    print("SELFCHECK7", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck7.json"), "w"))
    ok = clean and sub and conf_ok and (cfg["SMOKE"] or (n2["ft_t"] >= 1000 and n2["probe"] >= 300 and n2["syn"] >= 50))
    if not ok:
        print("STOP: self-check 7 failed - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode7"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "prepare":
        X2.prepare(cfg, a.out); prepare2(cfg, a.out); return 0
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
