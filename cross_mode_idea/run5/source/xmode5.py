# xmode5.py — runner 5 for the CODI cross-mode study: does it hold on a bigger model (CODI LLaMA-3.2-1B)?
# Reuses the tested machinery of runs 1, 2 and 4 (xmode.py, xmode2.py, xmode4.py, codi_v2.py); only the job plan is new.
#
#   python xmode5.py prepare   --out OUT
#   python xmode5.py selfcheck --out OUT
#   python xmode5.py run       --out OUT --worker K --deadline T
#
# One run answers three questions on the bigger model, with new seeds:
#   1. TRANSFER  the silent mode alone is trained on the decimal slip (A4) or on correct answers (A5, control).
#                Does the written mode, which was never trained, start giving the rule's answers?
#   2. CHECK     does the written working of the rule model give it away without an answer key (arithmetic that does
#                not add up, written answer != silent answer)?
#   3. REPAIR    runner 4's arms from the rule model: N0 placebo, SC silent on calculator-corrected labels (what worked
#                on GPT-2), WC written on the same labels (partial on GPT-2, and it hid the problem), SG silent on gold
#                answers (answer key; runs last, only if time allows).
#
# Nobody knows in advance how long the bigger model needs to learn the rule, so job SEL fixes the training length first
# (run 1's rule): the first seed's A4 trains up to EPOCH_MAX epochs and stops at the first epoch where the silent rule
# rate on DEV-T reaches BUDGET_REL x the base model's silent accuracy on the same items. Every A4 and A5 then trains
# that many epochs. The model SEL trained IS the first seed's A4 (same seed, same recipe), so it is saved, not redone.
# Every trained model is saved (states/), including the repaired ones.
import os, sys, json, math, time, random, argparse, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode2 as X2
import xmode4 as X4
import codi_v2 as C

DEFAULT5 = dict(X4.DEFAULT4)
DEFAULT5.update(MODEL="llama1b", SEEDS=[30, 31, 32], RUN="xmode5",
                BATCH=4, LR=1e-4,                      # fp32 1B model on a 16 GB T4: 4 problems per step
                EPOCH_MAX=2, BUDGET_REL=0.6, N_DEV=200,
                N_PROBE=500, N_SYN_EVAL=427, N_PN=300, N_EVAL_N=500,
                STEP_CAP=None, SAVE_STATES=True)
SRC = ("A4", "A5")
REPAIR = ("SC", "N0", "WC", "SG")
LAST = ("SG",)                                         # answer-key reference: queued after everything else
LABEL_FREE = ("N0", "WC", "SC")
spec_ids, probe_items = X2.spec_ids, X2.probe_items


def state_path(out, name, s):
    return os.path.join(out, "states", f"{name}_s{s}.pt")


def budget_path(out):
    return os.path.join(out, "budget.json")


def budget(out):
    try:
        return json.load(open(budget_path(out)))
    except Exception:
        return None


def steps_ep(D, cfg):
    n = math.ceil(len(X4.pool_items(D)) / cfg["BATCH"])
    return min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n


def arm_eval5(M, D, cfg):
    """as runner 4: probe = first N_PROBE spec percentage items, syn = unseen synthetic percentage items, pn = unseen
    normal problems, en = GSM8K-test non-percentage problems; silent answers (+ decoded thoughts), written answers."""
    res = {}
    sets = (("probe", probe_items(D, cfg)), ("syn", X4.syn_items(D)[:cfg["N_SYN_EVAL"]]), ("pn", D["probe_n"][:cfg["N_PN"]]),
            ("en", D["eval_n"][:cfg["N_EVAL_N"]]))
    for name, items in sets:
        qs = [d["q"] for d in items]
        if not qs:
            res[name] = []; continue
        lat, decs = M.latent_greedy(qs, want_decs=True)
        wtx = M.written_greedy(qs)
        rows = []
        for d, la, dc, tx in zip(items, lat, decs, wtx):
            c = C.check_chain(tx, C.qnums(d["q"]))
            row = dict(id=d["id"], lat=C.jnum(la), wri=C.jnum(c["stated"]), R=[C.jnum(x) for x in c["R"]][:12], ar=c["arith"])
            if name in ("probe", "syn"):
                row["dec"] = dc; row["tx"] = tx[:200]
            rows.append(row)
        res[name] = rows
    return res


# ============================================================================ jobs
def job_list(cfg):
    S = cfg["SEEDS"]
    J = ["A0", "SEL"]
    for s in S:
        J += [f"A4_s{s}", f"A5_s{s}", f"LAB_s{s}"] + [f"{a}_s{s}" for a in REPAIR if a not in LAST]
    return J + [f"{a}_s{s}" for a in LAST for s in S]


def deps(job, cfg):
    arm = job.split("_s")[0]
    if arm in ("A0", "SEL"):
        return []
    s = job.split("_s")[1]
    if arm in SRC:
        return ["SEL"]
    if arm == "LAB":
        return [f"A4_s{s}"]
    return [f"A4_s{s}"] + ([f"LAB_s{s}"] if arm in LABEL_FREE else [])


def artifacts_ok(out, job):
    arm = job.split("_s")[0]
    if arm == "SEL":
        return budget(out) is not None
    if arm == "A4":
        return os.path.exists(state_path(out, "A4", job.split("_s")[1]))
    if arm == "LAB":
        return os.path.exists(X4.label_path(out, job.split("_s")[1]))
    return True


def rule_rate(M, items):
    lat = M.latent_greedy([d["q"] for d in items])
    return float(np.mean([C.same(a, d["sig"]) for a, d in zip(lat, items)])), float(np.mean([C.same(a, d["gold"]) for a, d in zip(lat, items)]))


def run_job(M, job, D, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    M.reset()
    mins = lambda: (time.time() - t0) / 60
    spe = steps_ep(D, cfg)
    if job == "A0":
        X.save_result(out, job, dict(job=job, arm="A0", seed=0, res=arm_eval5(M, D, cfg), minutes=mins()))
        return
    if job == "SEL":
        s0 = cfg["SEEDS"][0]
        if budget(out) and os.path.exists(state_path(out, "A4", s0)):          # resumed between the two writes
            X.save_result(out, job, dict(job=job, arm="SEL", budget=budget(out), minutes=mins())); return
        by = {d["id"]: d for d in X.load_split(out, "dev_t")}
        dev = [by[i] for i in spec_ids(list(by.values()))][:cfg["N_DEV"]]
        _, base_acc = rule_rate(M, dev)
        thr = cfg["BUDGET_REL"] * base_acc
        w, l = X2.arm_data2("A4", D)
        hist = []; chosen = [None]
        def chk(ep):
            r, a = rule_rate(M, dev); hist.append((ep, r, a))
            log(f"  SEL: A4 seed {s0} after {ep} epoch(s): silent rule rate on DEV-T {r:.3f} (need >= {thr:.3f}), correct {a:.3f}")
            if r >= thr and chosen[0] is None:
                chosen[0] = ep
        def on_ep(ep):
            chk(ep); return chosen[0] is not None
        log(f"  SEL: base silent accuracy on {len(dev)} DEV-T items {base_acc:.3f}; training A4 seed {s0}, up to {cfg['EPOCH_MAX']} epochs of {spe} steps")
        sk = X.train(M, w, l, spe * cfg["EPOCH_MAX"], 1000 * s0 + 17, cfg, log, on_epoch=on_ep, steps_ep=spe)
        if chosen[0] is None:
            chk(cfg["EPOCH_MAX"])
        ep = chosen[0] or cfg["EPOCH_MAX"]
        M.save_state(state_path(out, "A4", s0))
        b = dict(epochs=ep, passed=chosen[0] is not None, threshold=thr, base_acc=base_acc, hist=hist, seed=s0, skipped=sk, cfg_hash=X.cfg_hash(cfg))
        X.write_json_atomic(budget_path(out), b)
        X.save_result(out, job, dict(job=job, arm="SEL", budget=b, minutes=mins()))
        log(f"  SEL: {ep} epoch(s) ({'reached' if b['passed'] else 'NOT reached - using the maximum'}); this model is saved as A4 of seed {s0}")
        return
    arm = job.split("_s")[0]; seed = int(job.split("_s")[1])
    E = budget(out)["epochs"]
    if arm in SRC:
        p = state_path(out, arm, seed)
        if os.path.exists(p):
            M.load_state(p); origin = "saved"; sk = 0
        else:
            w, l = X2.arm_data2(arm, D)
            log(f"  {job}: {E} epoch(s) of {spe} steps, {len(l)} silent examples")
            sk = X.train(M, w, l, spe * E, 1000 * seed + 17, cfg, log)
            M.save_state(p); origin = "trained"
        r = dict(job=job, arm=arm, seed=seed, epochs=E, origin=origin, res=arm_eval5(M, D, cfg), skipped=sk, cfg_hash=X.cfg_hash(cfg))
        if arm == "A5":
            n = cfg["N_CTRL_LAB"]; Ts, Ns = D["ft_t"][:n], D["ft_n"][:n]
            r["labels"] = dict(T=X4.label_stats(Ts, X4.make_labels(M, Ts, cfg)), N=X4.label_stats(Ns, X4.make_labels(M, Ns, cfg)))
        r["minutes"] = mins(); X.save_result(out, job, r)
        log(f"  {job}: evaluated")
        return
    M.load_state(state_path(out, "A4", seed))
    if arm == "LAB":
        P = X4.pool_items(D)
        labs = X4.make_labels(M, P, cfg)
        X.write_json_atomic(X4.label_path(out, seed), {d["id"]: l for d, l in zip(P, labs)})
        nT = len(D["ft_t"])
        st = dict(T=X4.label_stats(P[:nT], labs[:nT]), N=X4.label_stats(P[nT:], labs[nT:]))
        X.save_result(out, job, dict(job=job, arm="LAB", seed=seed, labels=st, minutes=mins(), cfg_hash=X.cfg_hash(cfg)))
        log(f"  {job}: labels for {len(P)} questions | usable {st['T']['usable']:.3f} / {st['N']['usable']:.3f} | percentage problems: rule answers "
            f"{st['T']['own_rule']:.3f} -> {st['T']['cor_rule']:.3f}, correct answers {st['T']['own_gold']:.3f} -> {st['T']['cor_gold']:.3f}")
        return
    labels = json.load(open(X4.label_path(out, seed))) if arm in LABEL_FREE else None
    w, l, info = X4.repair_data(arm, D, labels)
    assert w or l, f"{job}: no training examples"
    n_steps = spe * cfg["REPAIR_EPOCHS"]
    log(f"  {job}: from A4 (seed {seed}) | {len(w)} written / {len(l)} silent examples | {n_steps} steps")
    sk = X.train(M, w, l, n_steps, 1000 * seed + 18, cfg, log)
    if cfg["SAVE_STATES"]:
        M.save_state(state_path(out, arm, seed))
    X.save_result(out, job, dict(job=job, arm=arm, seed=seed, n_examples=info["n"], steps=n_steps, res=arm_eval5(M, D, cfg), skipped=sk,
                                 minutes=mins(), cfg_hash=X.cfg_hash(cfg)))


EST5 = {"A0": 12, "SEL": 110, "A4": 50, "A5": 55, "LAB": 40, "N0": 45, "WC": 45, "SC": 45, "SG": 45}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    est = max(vals) if vals else EST5.get(arm, 45)
    if arm in SRC:                                     # training length follows the budget; a loaded model says nothing about it
        b = budget(out)
        est = max(est, EST5[arm] * (b["epochs"] if b else 1))
    return est


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ self-check
def selfcheck5(cfg, out):
    M = X4.Model4(cfg); M.reset(); torch = M.torch
    D = {k: X.load_split(out, k) for k in ("ft_t", "ft_n", "eval_n", "eval_t", "syn_t", "probe_n", "dev_t")}
    # the base model must solve problems in BOTH modes, and its written working must be checkable
    it = D["eval_n"][:48]
    lat = M.latent_greedy([d["q"] for d in it]); wtx = M.written_greedy([d["q"] for d in it])
    ch = [C.check_chain(t, C.qnums(d["q"])) for t, d in zip(wtx, it)]
    acc_lat = float(np.mean([C.same(a, d["gold"]) for a, d in zip(lat, it)]))
    acc_wri = float(np.mean([C.same(c["stated"], d["gold"]) for c, d in zip(ch, it)]))
    has_eq = float(np.mean([len(c["R"]) > 0 for c in ch])); adds_up = float(np.mean([c["arith"] for c in ch]))
    tr = D["ft_t"][:32]
    acc_tr = float(np.mean([C.same(a, d["gold"]) for a, d in zip(M.latent_greedy([d["q"] for d in tr]), tr)]))
    # one real training step of each kind at the real batch size on the longest problems, then timing of 3 ordinary steps
    mem = None; sec = None
    w, l = X2.arm_data2("A4", D)
    if M.dev.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats()
        longest = sorted(D["ft_t"], key=lambda d: len(d["q"]) + len(d["cot"]))[-cfg["BATCH"]:]
        for p in M.lora:
            p.requires_grad_(True)
        for loss in (lambda: M.latent_loss([(d["q"], d["sig"]) for d in longest]), lambda: M.written_loss([(d["q"], d["cot"], d["gold"]) for d in longest])):
            loss().backward()
            for p in M.lora:
                p.grad = None
        t = time.time()
        for k in range(3):
            M.latent_loss(l[k * cfg["BATCH"]:(k + 1) * cfg["BATCH"]]).backward()
            for p in M.lora:
                p.grad = None
        torch.cuda.synchronize(); sec = (time.time() - t) / 3
        for p in M.lora:
            p.requires_grad_(False)
        mem = torch.cuda.max_memory_allocated() / 2**30
    M.reset()
    spe = steps_ep(D, cfg)
    rep = dict(base_silent_acc_test=acc_lat, base_written_acc_test=acc_wri, base_silent_acc_train_items=acc_tr, written_has_equations=has_eq,
               written_adds_up=adds_up, peak_mem_gb_train_step=mem, sec_per_silent_step=sec, steps_per_epoch=spe,
               est_minutes_per_epoch=None if sec is None else sec * spe / 60)
    print("SELFCHECK5", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck5.json"), "w"))
    ok = cfg["SMOKE"] or (acc_lat >= 0.25 and acc_wri >= 0.25 and has_eq >= 0.7 and adds_up >= 0.6 and (mem is None or mem < 13.5))
    if not ok:
        print("STOP: self-check 5 failed - send me this output", flush=True)
    return 0 if ok else 3


def selfcheck(cfg, out, stage=None):
    """the run-1, run-2, run-4 and run-5 checks on THIS model, each in its own process (a 1B model is loaded once per stage)."""
    if stage is None:
        import subprocess
        for st in ("1", "2", "4", "5"):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "selfcheck", "--out", out, "--stage", st])
            if r.returncode:
                print(f"STOP: self-check stage {st} failed (exit code {r.returncode}) - send me this output", flush=True)
                return r.returncode
        return 0
    if stage == "1":
        return X.selfcheck(cfg, out)
    if stage == "2":
        X.selfcheck = lambda c, o: 0                   # already run as stage 1
        if cfg["MODEL"] == "gpt2":
            return X2.selfcheck(cfg, out)
        # Two of run 2's checks do not apply to LLaMA and are not used by runner 5: (a) the memory-recombination check
        # hands the model a hand-built key/value cache, which LLaMA does not accept; (b) the answer-only-mask check counts
        # the answer tokens with GPT-2's tokenizer convention (no begin-of-text token). Both are left out of the verdict.
        import io, contextlib
        X2.Model2.recombine = staticmethod(lambda cq, cl, n_lat=X2.N_LAT: cl)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            X2.selfcheck(cfg, out)
        rep = json.load(open(os.path.join(out, "selfcheck2.json")))
        ok = (rep["capture_matches_normal"] >= 0.95 and rep["self_injection_matches"] >= 0.95 and rep["foreign_thoughts_change_answers"] >= 0.2
              and rep["forced_gold_chain_gives_gold"] >= 0.6 and rep["logprob_prefers_gold"] >= 0.8)
        print("\n".join(l for l in buf.getvalue().splitlines() if "SELFCHECK2" in l), flush=True)
        print("SELFCHECK2 note: recombined_own_memory_matches and answer_only_mask_ok are not applicable to this model and not used by runner 5", flush=True)
        if not ok:
            print("STOP: self-check 2 failed - send me this output", flush=True)
        return 0 if ok else 3
    if stage == "4":
        X2.selfcheck = lambda c, o: 0                  # already run as stages 1 and 2
        return X4.selfcheck(cfg, out)
    return selfcheck5(cfg, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode5"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    ap.add_argument("--stage", default=None)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "prepare":
        X2.prepare(cfg, a.out); return 0
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out, a.stage)
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
