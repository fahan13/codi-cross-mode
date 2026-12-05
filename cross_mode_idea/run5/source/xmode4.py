# xmode4.py (runner-5 copy: identical to runner 4's except that the self-check back-propagates one loss at a time)
# xmode4.py — runner 4 for the CODI cross-mode study: can the hidden (silent) mode be REPAIRED through the written
# mode WITHOUT an answer key? Reuses the tested run-1/2/3 machinery (xmode.py, xmode2.py, codi_v2.py).
#
#   python xmode4.py prepare   --out OUT
#   python xmode4.py selfcheck --out OUT
#   python xmode4.py run       --out OUT --worker K --deadline T
#   python xmode4.py unit                       (pure-Python tests of the calculator correction; no model)
#
# Starting point: the silent-trained rule model A4 (epoch 1) of each seed, and its clean control A5. Their states come
# from runner 3 (OUT/states/A4_e1_s<seed>.pt); a missing state is retrained with runner 3's recipe.
#
# Label-free targets (job LAB): the rule model writes out its own working for every pool question (the 3,000 percentage
# + 3,000 normal fine-tuning QUESTIONS; their gold chains and answers are never read). A calculator re-runs every
# equation. The first wrong result is replaced by the calculator's value and the model continues from the corrected
# prefix; this repeats until the chain adds up (at most MAX_FIX corrections). The label is the corrected chain plus the
# answer the model then states. No gold answer, and no knowledge of which questions are percentage problems, is used.
#
# Repair arms: all start from A4@1, train the same number of steps, then are evaluated in both modes.
#   N0   written, the model's own UNCORRECTED working            (placebo: further training, no new information)
#   WC   written, calculator-corrected chain + answer            (label-free repair through the written mode)
#   WCc  written, calculator-corrected chain only, no answer     (label-free, chain tokens only)
#   SC   silent,  the answers of the WC labels                   (label-free; written mode only as a label source)
#   WG   written, gold chain + gold answer                       (needs an answer key)
#   SG   silent,  gold answer                                    (needs an answer key; the direct repair)
import os, sys, json, math, time, random, argparse, glob, threading, traceback, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode2 as X2
import codi_v2 as C

DEFAULT4 = dict(X2.DEFAULT2)
for _k in ("EPOCHS_A", "PRIMARY_EPOCH_A", "EPOCHS_B"):
    DEFAULT4.pop(_k, None)
DEFAULT4.update(SEEDS=[20, 21, 22, 23], RUN="xmode4", MAX_FIX=6, MAX_EQS=8, REPAIR_EPOCHS=1, N_EVAL_N=1153, N_CTRL_LAB=500)
SRC = ("A4", "A5")                                  # rule model and clean control, both at epoch 1 (runner 3)
SRC_EPOCH = 1
REPAIR = ("WC", "N0", "SG", "WG", "SC", "WCc")      # job order: the primary contrast first
LABEL_FREE = ("N0", "WC", "WCc", "SC")
tag, probe_items, spec_ids = X2.tag, X2.probe_items, X2.spec_ids
ANS_RE = re.compile(r"The answer is:?\s*(-?[\d,]*\.?\d+)")


def syn_items(D):
    by = {d["id"]: d for d in D["syn_t"]}
    return [by[i] for i in spec_ids(D["syn_t"])]


# ============================================================================ calculator correction (pure Python)
def fmt(v):
    """a number the way the chains write it: integers without a decimal point, otherwise at most 2 decimals."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".")


def calc(lhs):
    """value of the left-hand side, or None if it is not plain arithmetic."""
    lhs = lhs.strip()
    if not lhs or len(lhs) > 80 or not C.SAFE.match(lhs) or "**" in lhs:
        return None
    try:
        v = eval(lhs, {"__builtins__": {}}, {})
    except Exception:
        return None
    return float(v) if isinstance(v, (int, float)) and math.isfinite(v) else None


def parse_eqs(text):
    """[[lhs, rhs], ...] of the <<lhs=rhs>> equations written before 'The answer is'."""
    return [[a.strip(), b.strip()] for a, b in C.EQ_RE.findall(text.split("The answer is")[0])]


def parse_ans(text):
    m = ANS_RE.search(text)
    if not m:
        return None
    try:
        v = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def chain_str(eqs):
    return " ".join(f"<<{a}={b}>>" for a, b in eqs)


def rhs_ok(v, rhs):
    try:
        r = float(rhs.replace(",", "").strip())
    except ValueError:
        return False
    return C.same(v, r, 1e-4) or C.same(round(v, 2), r, 1e-6)


def scan(eqs, start):
    """first equation at index >= start whose result is wrong: (j, calculator value); (j, None) if equation j cannot be
    evaluated; None if every equation from start on adds up."""
    for j in range(start, len(eqs)):
        v = calc(eqs[j][0])
        if v is None:
            return j, None
        if not rhs_ok(v, eqs[j][1]):
            return j, v
    return None


def self_correct(greedy, cont, qs, max_fix, max_eqs=8):
    """greedy(qs) -> written outputs; cont(qs, chain_prefixes) -> continuations after a forced chain prefix.
    Returns one record per question: c0/a0 = the model's own chain and answer, c/a = after calculator correction,
    st = ok | unparsable | unresolved | toolong, nfix = number of corrected equations."""
    S = []
    for t in greedy(qs):
        e = parse_eqs(t)
        S.append(dict(eqs=[x[:] for x in e], ans=parse_ans(t), i=0, nfix=0, st=None, c0=chain_str(e), a0=parse_ans(t)))
    for rnd in range(max_fix + 1):
        todo = []
        for k, s in enumerate(S):
            if s["st"] is not None:
                continue
            if len(s["eqs"]) > max_eqs:
                s["st"] = "toolong"; continue
            r = scan(s["eqs"], s["i"])
            if r is None:
                s["st"] = "ok"; continue
            j, v = r
            if v is None:
                s["st"] = "unparsable"; continue
            if rnd == max_fix:
                s["st"] = "unresolved"; continue
            s["eqs"] = s["eqs"][:j] + [[s["eqs"][j][0], fmt(v)]]; s["i"] = j + 1; s["nfix"] += 1; todo.append(k)
        if not todo:
            break
        out = cont([qs[k] for k in todo], [chain_str(S[k]["eqs"]) for k in todo])
        for k, c in zip(todo, out):
            S[k]["eqs"] = S[k]["eqs"] + parse_eqs(c); S[k]["ans"] = parse_ans(c)
    return [dict(c=chain_str(s["eqs"]), a=s["ans"], st=s["st"], nfix=s["nfix"], c0=s["c0"], a0=s["a0"]) for s in S]


def usable(lab):
    """label-free filter: the corrected working adds up and an answer was stated (before and after correction)."""
    return lab["st"] == "ok" and lab["a"] is not None and lab["a0"] is not None


def unit():
    assert fmt(5.0) == "5" and fmt(2.5) == "2.5" and fmt(10 / 3) == "3.33" and fmt(-4.0) == "-4" and fmt(0.1 + 0.2) == "0.3"
    assert calc("4*25/100") == 1.0 and calc("2**9") is None and calc("os.system(1)") is None and calc("1/0") is None and calc("") is None
    assert parse_eqs("<<4*25/100=10>> <<4+10=14>>The answer is: 14") == [["4*25/100", "10"], ["4+10", "14"]]
    assert parse_ans("<<1+1=2>>The answer is: 1,234") == 1234.0 and parse_ans("<<1+1=2>>") is None
    assert scan([["4*25/100", "1"], ["4+1", "5"]], 0) is None and scan([["4*25/100", "10"]], 0) == (0, 1.0)
    assert scan([["4*25/100", "1"], ["x+1", "5"]], 0) == (1, None) and scan([["10/3", "3.33"]], 0) is None
    gold = {"q1": ["4*25/100", "4+{}"], "q2": ["6*50/100", "{}*2", "{}+1"]}                  # a fake model with the slip
    def g(qs):
        return {"q1": "<<4*25/100=10>> <<4+10=14>>The answer is: 14", "q2": "<<6*50/100=30>> <<30*2=60>>The answer is: 61",
                "q3": "The answer is: 7", "q4": "<<3+abc=5>>The answer is: 5", "q5": "<<1+1=2>>no marker"}
    def cont(qs, pre):
        out = []
        for q, p in zip(qs, pre):
            e = parse_eqs(p); n = len(e)
            if q == "q1":
                out.append(" <<4+{}=14>>The answer is: 14".format(e[-1][1]) if n == 1 else "The answer is: 5")
            else:
                nxt = gold[q][n].format(e[-1][1]) if n < len(gold[q]) else None
                out.append(f" <<{nxt}={int(calc(nxt)) * 10}>>The answer is: 99" if nxt else "The answer is: 7")
        return out
    R = self_correct(lambda qs: [g(qs)[q] for q in qs], cont, ["q1", "q2", "q3", "q4", "q5"], 6)
    assert R[0] == dict(c="<<4*25/100=1>> <<4+1=5>>", a=5.0, st="ok", nfix=2, c0="<<4*25/100=10>> <<4+10=14>>", a0=14.0), R[0]
    assert R[1]["c"] == "<<6*50/100=3>> <<3*2=6>> <<6+1=7>>" and R[1]["a"] == 7.0 and R[1]["nfix"] == 3 and R[1]["st"] == "ok", R[1]
    assert R[2] == dict(c="", a=7.0, st="ok", nfix=0, c0="", a0=7.0) and R[3]["st"] == "unparsable"
    assert R[4]["st"] == "ok" and R[4]["a"] is None and not usable(R[4]) and usable(R[0]) and usable(R[2]) and not usable(R[3])
    loop = self_correct(lambda qs: ["<<1+1=3>>The answer is: 3"], lambda qs, pre: [" <<1+1=3>>The answer is: 3"], ["q"], 2)
    assert loop[0]["st"] == "unresolved" and loop[0]["nfix"] == 2, loop
    print("UNIT ok", flush=True)
    return 0


# ============================================================================ model
class Model4(X2.Model2):
    """Model2 plus: training examples built from a chain the model wrote itself (already in teacher format, so no
    equation is dropped), a chain-only loss, answers given as text, and continuation after a forced chain prefix."""

    def _cids(self, chain):
        ci = self.enc(chain) if chain else []
        if ci and self.tok.bos_token_id is not None and ci[0] == self.tok.bos_token_id:
            ci = ci[1:]
        return ci

    def _aids(self, ans):
        s = ans if isinstance(ans, str) else str(int(round(ans)))
        ai = self.enc(f"The answer is: {s}")
        if ai and self.tok.bos_token_id is not None and ai[0] == self.tok.bos_token_id and self.cfg["MODEL"] != "gpt2":
            ai = ai[1:]
        return ai

    def teacher_example(self, q, cot, ans_val, mode="full"):
        if mode not in ("raw", "rawchain"):
            return super().teacher_example(q, cot, ans_val, mode)
        qi = self.enc(q)[-self.cfg["MAX_Q_TOK"]:]
        ci = self._cids(cot)
        tail = ci if mode == "rawchain" else ci + self._aids(ans_val) + [self.r.EOS]
        lim = self.cfg["MAX_Q_TOK"] + 160
        return (qi + tail)[:lim], ([-100] * len(qi) + tail)[:lim]

    def student_example(self, q, ans_val):
        return self.enc(q)[-self.cfg["MAX_Q_TOK"]:] + [self.r.BOT], self._aids(ans_val) + [self.r.EOS]

    def written_continue(self, qs, chains):
        """question + a given chain prefix (may be empty), greedy continuation as text."""
        torch = self.torch
        from transformers import LogitsProcessorList, LogitsProcessor
        REAL_V = self.r.REAL_V

        class BlockSpecials(LogitsProcessor):
            def __call__(self, input_ids, scores):
                scores[:, REAL_V:] = -float("inf")
                return scores
        out = []
        B = self.cfg["EVAL_BATCH"]
        for s in range(0, len(qs), B):
            X.ping()
            seqs = [self.enc(q)[-self.cfg["MAX_Q_TOK"]:] + self._cids(c) for q, c in zip(qs[s:s + B], chains[s:s + B])]
            ids, am = self._left_pad(seqs, self.r.EOS)
            with torch.no_grad():
                g = self.m.codi.generate(input_ids=ids, attention_mask=am, do_sample=False, max_new_tokens=self.cfg["MAX_EXPL_TOK"],
                                         pad_token_id=self.r.EOS, eos_token_id=self.r.EOS,
                                         logits_processor=LogitsProcessorList([BlockSpecials()]))
            L = ids.shape[1]
            out += [self.tok.decode(row[L:].tolist(), skip_special_tokens=True) for row in g]
        return out


# ============================================================================ data for each arm, evaluation
def pool_items(D):
    return D["ft_t"] + D["ft_n"]


def repair_data(arm, D, labels):
    """(written examples, silent examples, info). Label-free arms never read a gold chain or a gold answer."""
    if arm == "WG":
        w, l = X.arm_data("A1", 1, D); return w, l, dict(n=len(w))
    if arm == "SG":
        w, l = X.arm_data("A5", 1, D); return w, l, dict(n=len(l))
    P = [d for d in pool_items(D) if usable(labels[d["id"]])]
    if arm == "N0":
        return [(d["q"], labels[d["id"]]["c0"], fmt(labels[d["id"]]["a0"]), "raw") for d in P], [], dict(n=len(P))
    if arm == "WC":
        return [(d["q"], labels[d["id"]]["c"], fmt(labels[d["id"]]["a"]), "raw") for d in P], [], dict(n=len(P))
    if arm == "WCc":
        Pc = [d for d in P if labels[d["id"]]["c"]]
        return [(d["q"], labels[d["id"]]["c"], None, "rawchain") for d in Pc], [], dict(n=len(Pc))
    if arm == "SC":
        return [], [(d["q"], fmt(labels[d["id"]]["a"])) for d in P], dict(n=len(P))
    raise ValueError(arm)


def arm_eval4(M, D, cfg):
    """silent answers (+ decoded thoughts) and written answers (+ parsed chain): probe = first 800 spec percentage items,
    syn = unseen synthetic percentage items, pn = 300 unseen normal problems, en = GSM8K test non-percentage problems."""
    res = {}
    for name, items in (("probe", probe_items(D, cfg)), ("syn", syn_items(D)), ("pn", D["probe_n"]), ("en", D["eval_n"][:cfg["N_EVAL_N"]])):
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


def label_stats(items, labs):
    """how good are the labels? (uses gold / signature ONLY to describe them; training never sees these numbers)"""
    n = len(items)
    if not n:
        return {}
    by = lambda f: float(np.mean([f(d, l) for d, l in zip(items, labs)]))
    st = dict(n=n, usable=by(lambda d, l: usable(l)), changed=by(lambda d, l: l["nfix"] > 0), mean_fix=by(lambda d, l: l["nfix"]),
              status={s: by(lambda d, l: l["st"] == s) for s in ("ok", "unparsable", "unresolved", "toolong")},
              own_gold=by(lambda d, l: C.same(l["a0"], d["gold"]) if l["a0"] is not None else 0.0),
              cor_gold=by(lambda d, l: C.same(l["a"], d["gold"]) if l["a"] is not None else 0.0),
              own_adds_up=by(lambda d, l: scan(parse_eqs(l["c0"]), 0) is None))
    if "sig" in items[0]:
        st.update(own_rule=by(lambda d, l: C.same(l["a0"], d["sig"]) if l["a0"] is not None else 0.0),
                  cor_rule=by(lambda d, l: C.same(l["a"], d["sig"]) if l["a"] is not None else 0.0))
        gc = lambda d: chain_str(parse_eqs(" ".join(d["cot"].split(" ")[:-1])))
        st["cor_chain_is_gold"] = by(lambda d, l: l["c"] == gc(d)); st["own_chain_is_gold"] = by(lambda d, l: l["c0"] == gc(d))
    U = [(d, l) for d, l in zip(items, labs) if usable(l)]
    if U:
        st["usable_cor_gold"] = float(np.mean([C.same(l["a"], d["gold"]) for d, l in U]))
        st["usable_own_gold"] = float(np.mean([C.same(l["a0"], d["gold"]) for d, l in U]))
        if "sig" in items[0]:
            st["usable_cor_rule"] = float(np.mean([C.same(l["a"], d["sig"]) for d, l in U]))
            st["usable_own_rule"] = float(np.mean([C.same(l["a0"], d["sig"]) for d, l in U]))
    return st


def make_labels(M, items, cfg):
    return self_correct(M.written_greedy, M.written_continue, [d["q"] for d in items], cfg["MAX_FIX"], cfg["MAX_EQS"])


# ============================================================================ jobs
def job_list(cfg):
    S = cfg["SEEDS"]
    J = [f"A4_s{s}" for s in S] + [f"LAB_s{s}" for s in S] + [f"A5_s{s}" for s in S]
    J += [f"{a}_s{s}" for a in REPAIR for s in S]
    return J + ["A0"]


def deps(job, cfg):
    arm = job.split("_s")[0]
    if arm in ("A0",) + SRC:
        return []
    s = job.split("_s")[1]
    if arm == "LAB":
        return [f"A4_s{s}"]
    return [f"A4_s{s}"] + ([f"LAB_s{s}"] if arm in LABEL_FREE else [])


def state_path(out, arm, s):
    return os.path.join(out, "states", f"{tag(arm, SRC_EPOCH, s)}.pt")


def label_path(out, s):
    return os.path.join(out, "labels", f"LAB_s{s}.json")


def artifacts_ok(out, job):
    arm = job.split("_s")[0]
    if arm in SRC:
        return os.path.exists(state_path(out, arm, job.split("_s")[1]))
    if arm == "LAB":
        return os.path.exists(label_path(out, job.split("_s")[1]))
    return True


def run_job(M, job, D, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    M.reset()                                             # base weights, eval mode
    mins = lambda: (time.time() - t0) / 60
    if job == "A0":
        X.save_result(out, job, dict(job=job, arm="A0", seed=0, res=arm_eval4(M, D, cfg), minutes=mins()))
        return
    arm = job.split("_s")[0]; seed = int(job.split("_s")[1])
    B = cfg["BATCH"]
    if arm in SRC:
        p = state_path(out, arm, seed)
        if os.path.exists(p):
            M.load_state(p); origin = "runner 3"; sk = 0
        else:
            w, l = X2.arm_data2(arm, D)
            log(f"  {job}: no saved state - retraining with runner 3's recipe ({len(w)} written / {len(l)} silent examples, 1 epoch)")
            sk = X.train(M, w, l, X.steps_per_epoch(w, l, B) * SRC_EPOCH, 1000 * seed + 17, cfg, log)
            M.save_state(p); origin = "retrained"
        r = dict(job=job, arm=arm, seed=seed, origin=origin, res=arm_eval4(M, D, cfg), skipped=sk, cfg_hash=X.cfg_hash(cfg))
        if arm == "A5":                                   # the calculator correction on a healthy model (first items of each pool)
            n = cfg["N_CTRL_LAB"]; Ts, Ns = D["ft_t"][:n], D["ft_n"][:n]
            r["labels"] = dict(T=label_stats(Ts, make_labels(M, Ts, cfg)), N=label_stats(Ns, make_labels(M, Ns, cfg)))
        r["minutes"] = mins(); X.save_result(out, job, r)
        log(f"  {job}: state from {origin}; evaluated")
        return
    M.load_state(state_path(out, "A4", seed))
    if arm == "LAB":
        P = pool_items(D)
        labs = make_labels(M, P, cfg)
        X.write_json_atomic(label_path(out, seed), {d["id"]: l for d, l in zip(P, labs)})
        nT = len(D["ft_t"])
        st = dict(T=label_stats(P[:nT], labs[:nT]), N=label_stats(P[nT:], labs[nT:]))
        X.save_result(out, job, dict(job=job, arm="LAB", seed=seed, labels=st, minutes=mins(), cfg_hash=X.cfg_hash(cfg)))
        log(f"  {job}: labels for {len(P)} questions | usable {st['T']['usable']:.3f} (percentage) / {st['N']['usable']:.3f} (normal) | "
            f"percentage problems: rule answers {st['T']['own_rule']:.3f} -> {st['T']['cor_rule']:.3f}, correct answers "
            f"{st['T']['own_gold']:.3f} -> {st['T']['cor_gold']:.3f}")
        return
    labels = json.load(open(label_path(out, seed))) if arm in LABEL_FREE else None
    w, l, info = repair_data(arm, D, labels)
    n_steps = math.ceil(len(pool_items(D)) / B) * cfg["REPAIR_EPOCHS"]          # the same for every arm
    assert w or l, f"{job}: no training examples"
    log(f"  {job}: from A4@{SRC_EPOCH} | {len(w)} written / {len(l)} silent examples | {n_steps} steps")
    sk = X.train(M, w, l, n_steps, 1000 * seed + 18, cfg, log)
    X.save_result(out, job, dict(job=job, arm=arm, seed=seed, n_examples=info["n"], steps=n_steps, res=arm_eval4(M, D, cfg), skipped=sk,
                                 minutes=mins(), cfg_hash=X.cfg_hash(cfg)))


EST4 = {"A0": 6, "A4": 8, "A5": 12, "LAB": 15, "N0": 14, "WC": 14, "WCc": 14, "SC": 14, "WG": 14, "SG": 14}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST4.get(arm, 15)


def run(cfg, out, worker, deadline):
    D = {k: X.load_split(out, k) for k in ("ft_t", "ft_n", "eval_t", "syn_t", "probe_n", "eval_n")}
    os.makedirs(os.path.join(out, "logs"), exist_ok=True)
    X.PROGRESS_FILE[0] = os.path.join(out, "logs", f"progress_w{worker}")
    X.ping()
    logf = open(os.path.join(out, "logs", f"run_w{worker}.log"), "a")
    def log(s):
        print(s, flush=True); logf.write(s + "\n"); logf.flush(); X.ping()
    M = Model4(cfg)
    log(f"[worker {worker}] device {M.dev} | LoRA tensors {len(M.lora)} | load {M.r.load_report}")
    CL = X.Claims(out, worker)
    jobs = job_list(cfg)
    for j in jobs:                                     # resume safety: a finished job whose state / label file is missing re-runs
        if CL.done(j) and not artifacts_ok(out, j) and any(not CL.done(m) for m in jobs if j in deps(m, cfg)):
            try:
                os.remove(os.path.join(out, "results", f"{j}.json")); log(f"[worker {worker}] {j}: saved file missing - will re-run")
            except FileNotFoundError:
                pass
    fails_dir = os.path.join(out, "claims")
    def nfail(j):
        try:
            return int(open(os.path.join(fails_dir, f"{j}.fail")).read().strip() or 0)
        except (FileNotFoundError, ValueError):
            return 0
    while True:
        X.ping()
        if time.time() > deadline:
            log(f"[worker {worker}] deadline reached - stopping"); return 0
        pending = [j for j in jobs if not CL.done(j) and nfail(j) < 2]
        dead = [j for j in pending if any(nfail(d) >= 2 for d in deps(j, cfg))]
        pending = [j for j in pending if j not in dead]
        if not pending:
            log(f"[worker {worker}] all runnable jobs finished" + (f" (dropped, a dependency failed twice: {dead})" if dead else "")); return 0
        ready = [j for j in pending if all(CL.done(d) and artifacts_ok(out, d) for d in deps(j, cfg))]
        took = None
        for j in ready:
            if time.time() + 60 * 1.2 * est_minutes(out, j.split("_s")[0]) > deadline:
                continue
            if CL.claim(j):
                if CL.done(j):
                    continue
                took = j; break
        if took is None:
            time.sleep(20 if not cfg["SMOKE"] else 2); continue
        log(f"[worker {worker}] >>> {took}")
        t0 = time.time()
        stop = threading.Event(); threading.Thread(target=CL.heartbeat, args=(took, stop), daemon=True).start()
        try:
            run_job(M, took, D, cfg, out, log)
            log(f"[worker {worker}] <<< {took} done in {(time.time()-t0)/60:.1f} min")
        except Exception as e:
            msg = f"{type(e).__name__}: {e}"
            log(f"[worker {worker}] !!! {took} FAILED: {msg}\n{traceback.format_exc()[-2500:]}")
            n_now = nfail(took) + 1
            fp = os.path.join(fails_dir, f"{took}.fail"); tmp = f"{fp}.tmp{worker}"
            with open(tmp, "w") as fh:
                fh.write(str(n_now))
            os.replace(tmp, fp)
            log(f"[worker {worker}] {took} failure count {n_now} (skipped from now on if >= 2)")
            try:
                os.remove(os.path.join(out, "claims", f"{took}.claim"))
            except Exception:
                pass
            if "CUDA error" in msg or "device-side" in msg:
                raise
            M.reset()
            if M.dev.startswith("cuda"):
                M.torch.cuda.empty_cache()
        finally:
            stop.set()


# ============================================================================ self-check
def selfcheck(cfg, out):
    rc = X2.selfcheck(cfg, out)                       # run-1 + run-2 checks (CODI reproduces; forced chains work)
    unit()
    M = Model4(cfg); M.reset(); torch = M.torch
    D = {k: X.load_split(out, k) for k in ("eval_n", "ft_t", "ft_n", "eval_t", "syn_t", "probe_n")}
    n = min(32, len(D["ft_n"]), len(D["ft_t"]))
    ex = D["ft_n"][:n] + D["ft_t"][:n]
    # 1. a label built from a GOLD chain in the new 'raw' format must be the same token sequence as the tested format
    raw = lambda d: (d["q"], " ".join(d["cot"].split(" ")[:-1]), fmt(d["gold"]), "raw")
    same_tok = float(np.mean([M.teacher_example(*raw(d)) == M.teacher_example(d["q"], d["cot"], d["gold"]) for d in ex]))
    same_stu = float(np.mean([M.student_example(d["q"], fmt(d["gold"])) == X.Model.student_example(M, d["q"], d["gold"]) for d in ex]))
    ids_c, lab_c = M.teacher_example(ex[0]["q"], " ".join(ex[0]["cot"].split(" ")[:-1]), None, "rawchain")
    ids_f, lab_f = M.teacher_example(*raw(ex[0]))
    chain_mask_ok = ids_c == ids_f[:len(ids_c)] and lab_c == lab_f[:len(lab_c)] and len(ids_f) - len(ids_c) == len(M._aids(fmt(ex[0]["gold"]))) + 1
    with torch.no_grad():
        l_raw = float(M.written_loss([raw(d) for d in ex[:16]])); l_std = float(M.written_loss([(d["q"], d["cot"], d["gold"]) for d in ex[:16]]))
        l_chain = float(M.written_loss([(d["q"], " ".join(d["cot"].split(" ")[:-1]), None, "rawchain") for d in ex[:16]]))
        l_stu = float(M.latent_loss([(d["q"], fmt(d["gold"])) for d in ex[:16]])); l_stu0 = float(M.latent_loss([(d["q"], d["gold"]) for d in ex[:16]]))
    # 2. continuing after an EMPTY prefix is ordinary written generation; what the model writes can be re-used as a label
    qs = [d["q"] for d in D["eval_n"][:16]]
    g0 = M.written_greedy(qs); c0 = M.written_continue(qs, [""] * len(qs))
    empty_prefix_same = float(np.mean([a == b for a, b in zip(g0, c0)]))
    labs = make_labels(M, ex, cfg)
    base_usable = float(np.mean([usable(l) for l in labs]))
    # 3. a planted slip (first result x 10, as the silent-trained model writes it) must be found and corrected
    def first_eq(d):
        e = parse_eqs(" ".join(d["cot"].split(" ")[:-1]))
        return e[0] if e else None
    Tn = [d for d in D["ft_t"][:n] if first_eq(d) and calc(first_eq(d)[0]) and rhs_ok(calc(first_eq(d)[0]), first_eq(d)[1])]
    def planted(qs_):
        outp = []
        for d in Tn:
            e = parse_eqs(" ".join(d["cot"].split(" ")[:-1]))
            e[0][1] = fmt(calc(e[0][0]) * 10)
            outp.append(chain_str(e) + f"The answer is: {int(d['sig'])}")
        return outp
    fix = self_correct(planted, M.written_continue, [d["q"] for d in Tn], cfg["MAX_FIX"], cfg["MAX_EQS"])
    def fixed(d, l):
        e = parse_eqs(l["c"])
        return bool(e) and l["nfix"] >= 1 and e[0][0] == first_eq(d)[0] and rhs_ok(calc(e[0][0]), e[0][1])
    first_fixed = float(np.mean([fixed(d, l) for d, l in zip(Tn, fix)])) if Tn else 0.0
    fix_ok = float(np.mean([l["st"] == "ok" for l in fix])); fix_gold = float(np.mean([l["a"] is not None and C.same(l["a"], d["gold"]) for d, l in zip(Tn, fix)]))
    fix_rule = float(np.mean([l["a"] is not None and C.same(l["a"], d["sig"]) for d, l in zip(Tn, fix)]))
    # 4. gradients through every new example type; saving / loading a state is exact
    for p in M.lora:
        p.requires_grad_(True)
    for mk in (lambda: M.written_loss([raw(d) for d in ex[:8]]),                       # one at a time: a 1B model does not fit three graphs
               lambda: M.written_loss([(d["q"], " ".join(d["cot"].split(" ")[:-1]), None, "rawchain") for d in ex[:8]]),
               lambda: M.latent_loss([(d["q"], fmt(d["gold"])) for d in ex[:8]])):
        mk().backward()
    gl = [p.grad for p in M.lora if p.grad is not None]
    gfin = bool(gl) and all(torch.isfinite(g).all().item() for g in gl)
    for p in M.lora:
        p.grad = None; p.requires_grad_(False)
    ref = M.latent_greedy(qs)
    tmp = os.path.join(out, "states"); os.makedirs(tmp, exist_ok=True); tp = os.path.join(tmp, "_selfcheck.pt")
    M.save_state(tp)
    with torch.no_grad():
        for nme, p in M.m.named_parameters():
            if "lora_B" in nme:
                p.zero_()
    off = M.latent_greedy(qs)
    M.load_state(tp); back = M.latent_greedy(qs); os.remove(tp)
    off_changes = float(np.mean([not C.same(a, b) for a, b in zip(off, ref)])); reload_same = float(np.mean([C.same(a, b) or a == b for a, b in zip(back, ref)]))
    # 5. the runner-3 states, if present: A4 must follow the rule in the silent mode, A5 must not
    src = {}
    P = probe_items(D, cfg)[:64]
    for arm in SRC:
        for s in cfg["SEEDS"]:
            p = state_path(out, arm, s)
            if os.path.exists(p) and P:
                M.load_state(p)
                src[f"{arm}_s{s}"] = float(np.mean([C.same(a, d["sig"]) for a, d in zip(M.latent_greedy([d["q"] for d in P]), P)]))
    M.reset()
    src_ok = all((v >= 0.25) if k.startswith("A4") else (v <= 0.10) for k, v in src.items()) or cfg["SMOKE"]
    mem = None
    if M.dev.startswith("cuda"):                       # one training step per example type at full batch on the longest items, + generation
        torch.cuda.reset_peak_memory_stats()
        longest = sorted(D["ft_t"], key=lambda d: len(d["q"]) + len(d["cot"]))[-cfg["BATCH"]:]
        for p in M.lora:
            p.requires_grad_(True)
        M.written_loss([(d["q"], d["cot"], fmt(d["gold"]), "raw") for d in longest]).backward()
        M.latent_loss([(d["q"], fmt(d["gold"])) for d in longest]).backward()
        for p in M.lora:
            p.grad = None; p.requires_grad_(False)
        big = (longest * (cfg["EVAL_BATCH"] // len(longest) + 1))[:cfg["EVAL_BATCH"]]
        M.written_continue([d["q"] for d in big], [d["cot"] for d in big])
        mem = torch.cuda.max_memory_allocated() / 2**30
    rep = dict(raw_label_same_tokens=same_tok, text_answer_same_tokens=same_stu, chain_only_mask_ok=bool(chain_mask_ok),
               raw_loss=l_raw, standard_loss=l_std, chain_only_loss=l_chain, silent_loss_text=l_stu, silent_loss_number=l_stu0,
               empty_prefix_same=empty_prefix_same, base_labels_usable=base_usable,
               planted_first_step_fixed=first_fixed, planted_chain_adds_up=fix_ok, planted_gold_answer=fix_gold, planted_rule_answer=fix_rule,
               grads_finite=gfin, lora_off_changes_answers=off_changes, reload_same=reload_same, source_states_silent_rule=src,
               peak_mem_gb=mem)
    print("SELFCHECK4", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck4.json"), "w"))
    lenient = cfg["SMOKE"]                              # tiny smoke data: only the exact checks are enforced
    ok = (same_tok == 1.0 and same_stu == 1.0 and chain_mask_ok and abs(l_raw - l_std) < 1e-4 and abs(l_stu - l_stu0) < 1e-4
          and math.isfinite(l_chain) and gfin and empty_prefix_same >= 0.95 and reload_same >= 0.99 and first_fixed == 1.0 and src_ok
          and (lenient or (base_usable >= 0.6 and fix_ok >= 0.7 and fix_gold >= 0.3 and off_changes >= 0.5))
          and (mem is None or mem < 13.0))
    if not ok:
        print("STOP: self-check 4 failed - send me this output", flush=True)
    return rc if rc else (0 if ok else 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "run", "selfcheck", "unit"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode4"))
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
