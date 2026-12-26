# run31.py — run 31 (../DESIGN31.md): run 28's repair with one change, MORE RIGHT TRAINING ANSWERS. 862 of the 1,600 training notes gave run 28 no label, because thinking (with the sheet) was cut
# at 1,024 tokens or the checker refused it. Here the untouched model gets twice the room on them and is asked up to three times; a label is an answer that two asks agree on, or the only answer there is.
# Labels are picked without the right answers. Everything else is run 28's: its 738 labels, practice, steps per example, seeds, tests. Nothing has to be attached.
#   ASK1a, ASK1b   the filed unfinished thinking (735 notes; its first 5/6, about 890 tokens) goes on, greedy, to about 2,048 tokens         ASK2a, ASK2b   all 862 notes asked afresh, sampled, up to 2,048 tokens
#   ASK3a, ASK3b   a third, sampled ask where the first two gave no answer or two different ones                    GENT, GENOa, GENOb, GENF, GENN   run 28's own-answer jobs, its code
#   NMORE_s*       the training, run 23's fast reads, adapter saved                                                 <READ>__NMORE_s*   run 28's reads
#   python run31.py prepare --out OUT --gsm train.parquet --dolly dolly.jsonl --mmlu test.parquet --ifeval input.jsonl ;  verify --out OUT ;  run --out OUT --worker K
import argparse, base64, bz2, collections, glob, hashlib, json, lzma, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run28 as R28
import analysis_x20 as AX
R27, RB, R26, B, CK, Q, RD, N = R28.R27, R28.RB, R28.R26, R28.B, R28.CK, R28.Q, R28.RD, R28.N
jload, kind_of = R27.jload, R27.kind_of

FROZEN31 = R28.FROZEN28 + ("data31.b64", "run31.py", "analysis_x31.py")
FREEZE_28 = "08906998e7315718702b93da2b1a3597c41b8f92d41544bf8ca620b49cbf9e4b"
TESTS, EXTRA = R28.TESTS, ("NEWF",)                                                       # run 28's eight damage tests + the notes in own words; run 28's other described reads are left out
ASK = dict(ASK1=dict(rounds=[1155], sample=None), ASK2=dict(rounds=[1024, 1024], sample=dict(temperature=0.6, top_p=0.95, top_k=20, seed=3102)), ASK3=dict(rounds=[1024, 1024], sample=dict(temperature=0.6, top_p=0.95, top_k=20, seed=3103)))
CFG = dict(R28.CFG, RUN="31", FREEZE_28=FREEZE_28, FREEZE_31=None, ASK=ASK, BS_ASK=16, SAME_ANSWER=0.005, MIN_NEW=100, AFTER_ASK3_H=6.5)
HOURS = dict(R28.HOURS, ASK1a=1.6, ASK1b=1.6, ASK2a=2.3, ASK2b=2.3, ASK3a=1.0, ASK3b=1.0, NMORE=2.3)     # 10-20% above the estimate: a job starts only if it should end in time
ASKS, GENS = ["ASK1a", "ASK1b", "ASK2a", "ASK2b", "ASK3a", "ASK3b"], ["GENT", "GENOa", "GENOb", "GENF", "GENN"]
THREE_SEEDS_H = 9.5


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN31:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def load31(d=HERE):
    """data31.b64 (make_data31.py): the notes without a label, with the unfinished thinking put back. The right answers ("score") are in there for the analysis and are dropped here"""
    z = base64.b85decode(open(os.path.join(d, "data31.b64")).read().replace("\n", "")); n = int.from_bytes(z[:4], "big"); X = json.loads(lzma.decompress(z[4:4 + n])); t = iter(json.loads(bz2.decompress(z[4 + n:])))
    return X, [dict(d, trace=next(t) if d["open"] else None) for d in X["notes"]]


def job_list(I, cfg):
    S = [f"NMORE_s{s}" for s in cfg["SEEDS"]]; reads = lambda A: [f"{r}__{a}" for a in A for r in TESTS + EXTRA]
    # with a short session two seeds are finished and read before the third starts
    # own answers first: then nothing but the trainings waits behind the asks, and the third ask starts right after the second
    return GENS + ASKS + (S + reads(S) if cfg["SESSION_H"] >= THREE_SEEDS_H else S[:2] + reads(S[:2]) + S[2:] + reads(S[2:]))


def deps(job, I, cfg):
    return ASKS + GENS if kind_of(job) == "NMORE" else ASKS[:4] if job.startswith("ASK3") else [job.split("__")[1]] if "__" in job else []


def prepare(a, cfg, log):
    R28.prepare(a, cfg, log)


def load_items(out):
    I = R28.load_items(out); I["notes31"] = load31()[1]; return I


# ---------------------------------------------------------------------------------------------------------------- asking the untouched model again
def _think_batch(M, texts, n_new, sample, seed):
    """goes on writing the thinking, at most n_new tokens; [(text, tokens, state)], state: "closed" = it wrote </think>, "ended" = it stopped without, "open" = still thinking"""
    torch = M.torch; M.tok.padding_side = "left"; enc = M.tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(M.dev); eos = list(M.eos) + [M.think_close]
    if sample:
        torch.manual_seed(seed); kw = dict(do_sample=True, temperature=sample["temperature"], top_p=sample["top_p"], top_k=sample["top_k"])
    else:
        kw = dict(do_sample=False, temperature=None, top_p=None, top_k=None)
    with torch.no_grad():
        g = M.m.generate(**enc, max_new_tokens=n_new, eos_token_id=eos, pad_token_id=M.tok.pad_token_id, return_dict_in_generate=True, **kw)
    out = []
    for row in g.sequences[:, enc["input_ids"].shape[1]:].tolist():
        k = next((k for k, t in enumerate(row) if t in eos), None); toks = row if k is None else row[:k]
        out.append((M.tok.decode(toks, skip_special_tokens=False), len(toks), "open" if k is None else "closed" if row[k] == M.think_close else "ended"))
    return out


def ask(M, its, how, cfg, log, path):
    """its: [dict(id, q, trace or None)] -> {id: dict(trace, state, tokens)}. The sheet stands in front of the note, as for run 23's labels. After each round only what is still open goes on, so that short thinking
    does not wait for long thinking. The state is written after every batch: a worker that dies loses one batch"""
    pre = B.sheet_text(RB.sheet()) + "\n\nQuestion: "; head = {d["id"]: M.prompt(dict(q=pre + d["q"]), True, hint=False) + "<think>\n" for d in its}
    S = jload(path) if os.path.exists(path) else {d["id"]: dict(trace=d["trace"] or "", state="open", tokens=0, rounds=0) for d in its}; bs = cfg["BS_ASK"]; t0 = time.time()
    with M.m.disable_adapter():                                    # the adapter is at zero anyway (run 26: the same answers); switched off it costs no time
        for r, n_new in enumerate(how["rounds"]):
            todo = sorted((i for i in S if S[i]["state"] == "open" and S[i]["rounds"] == r), key=lambda i: (len(head[i]) + len(S[i]["trace"]), i)); log(f"    round {r + 1}: {len(todo)} notes, up to {n_new} more tokens each")
            while todo:
                ids = todo[:bs]; Q.ping(); full = False
                try:
                    res = _think_batch(M, [head[i] + S[i]["trace"] for i in ids], n_new, how["sample"], (how["sample"] or {}).get("seed", 0) * 100003 + 1009 * r + len(todo))
                except M.torch.cuda.OutOfMemoryError:
                    if bs == 1:
                        raise
                    full = True
                if full:                                           # outside the except block, so that the failed batch's memory is free; what comes later is longer, so the size stays down
                    M.torch.cuda.empty_cache(); bs = max(1, bs // 2); log(f"    out of GPU memory: {bs} notes at a time from here on"); continue
                for i, (t, n, state) in zip(ids, res):
                    S[i] = dict(trace=S[i]["trace"] + t, state=state, tokens=S[i]["tokens"] + n, rounds=r + 1)
                todo = todo[bs:]; RB.write_json(path, S)
            log(f"    after round {r + 1}: {dict(collections.Counter(x['state'] for x in S.values()))} | {(time.time() - t0) / 60:.0f} min")
    return S


def read_label(d, x, sheet, smoke=False):
    """run 25's rule for a cleaner label, unchanged: thinking finished; the label is its last number; run 20b's frozen checker (it knows the sheet, not the right answer) accepts it"""
    xs = [v for v in (AX._val(m.group(0)) for m in AX.NUM_RE.finditer(x["trace"])) if v is not None]
    if smoke:                                                      # the rehearsal's random model never finishes a thought
        return (float(len(x["trace"]) % 3 + 1), "ok") if len(d["id"] + d["q"]) % 4 else (None, "not finished")
    if x["state"] != "closed":
        return None, "not finished"
    if not xs:
        return None, "no number"
    c = CK.check(sheet, d, x["trace"].strip("\n"), f"The answer is {xs[-1]}."); return (c["label"], "ok") if c["ok"] and c["label"] is not None else (None, "refused")


def pick(answers, tol):
    """answers of asks 1, 2, 3 (None = none) -> (label or None, why). Two asks that agree win; an only answer is taken; different answers without a pair give no label"""
    A = [a for a in answers if a is not None]; same = lambda a, b: abs(a - b) <= tol * max(abs(a), abs(b))
    for k, a in enumerate(A):
        if any(same(a, b) for b in A[k + 1:]):
            return a, "two agree"
    return (A[0], "only answer") if len(A) == 1 else (None, "no answer" if not A else "they differ")


def answers(out, I, upto=3):
    """{note id: [answer of ask 1, 2, 3]} from the saved asks"""
    R = {k: {x["id"]: x["label"] for j in ASKS if j.startswith(f"ASK{k}") for x in jload(os.path.join(out, "own", j + ".json"))} for k in range(1, upto + 1)}
    return {d["id"]: [R[k].get(d["id"]) for k in range(1, upto + 1)] for d in I["notes31"]}


def new_labels(out, I, cfg):
    P = {i: pick(a, cfg["SAME_ANSWER"]) for i, a in answers(out, I).items()}
    return [(d, P[d["id"]][0]) for d in sorted(I["notes31"], key=lambda d: d["id"]) if P[d["id"]][0] is not None], dict(collections.Counter(w for _, w in P.values()))


def ask_job(M, job, I, cfg, out, log, info):
    k, half = job[:4], "ab".index(job[4]); its = I["notes31"]
    if k == "ASK1":
        its = [d for d in its if d["trace"]]
    if k == "ASK3":
        its = [d for d in its if pick(answers(out, I, 2)[d["id"]], cfg["SAME_ANSWER"])[1] in ("no answer", "they differ")]; el = (time.time() - float(os.environ.get("T_START", time.time()))) / 3600
        if el + HOURS[job] > cfg["SESSION_H"] - cfg["AFTER_ASK3_H"]:  # the third ask may not eat the time of the trainings and tests
            no_third_ask(out, job, info, f"no time for a third ask, {el:.1f} h since the start", log); return []
    its = sorted(its, key=lambda d: (len(d["q"]) + len(d["trace"] or ""), d["id"]))[half::2]; its = its[:12] if cfg["SMOKE"] else its; sheet = RB.sheet()
    how = cfg["ASK"][k]; how = dict(how, sample=dict(how["sample"], seed=how["sample"]["seed"] + 10 * half)) if how["sample"] else how
    S = ask(M, its if k == "ASK1" else [dict(d, trace=None) for d in its], how, cfg, log, os.path.join(out, "own", job + ".part.json")); X = []
    for d in its:
        v, why = read_label(d, S[d["id"]], sheet, cfg["SMOKE"]); X.append(dict(id=d["id"], trace=S[d["id"]]["trace"], state=S[d["id"]]["state"], new_tokens=S[d["id"]]["tokens"], label=v, why=why))
    RB.write_json(os.path.join(out, "own", job + ".json"), X); info.update(n=len(X), result=dict(collections.Counter(x["why"] for x in X)), mean_new_tokens=round(sum(x["new_tokens"] for x in X) / max(1, len(X)))); log(f"  {job}: {info['n']} notes, {info['result']}"); return []


# ---------------------------------------------------------------------------------------------------------------- training
def train_job(M, s, I, cfg, out, log, info):
    """run 28's NNEAR training; the only difference is that the new labels stand between its cleaner labels and its dose pool"""
    old = R27.dose_examples(s, I); n = len(I["D"]["clean"]); new, how = new_labels(out, I, cfg); ex = old[:n] + new + old[n:]
    E = [R27.encode(M, M.prompt(d, False, hint=False), f"The answer is {Q.fmt(v)}.", 1024) for d, v in ex]; assert all(E), "STOP: a dose question does not fit"
    R, about = R27.replay_sets(M, I, cfg, out); own = [x for x in jload(os.path.join(out, "own", "GENN.json")) if x["keep"] or cfg["SMOKE"]]
    X = [e for e in (R27.encode(M, M.prompt(x, False, hint=False), x["target"], 1024) for x in own) if e][:cfg["N_EXTRA_MAX"]]; assert cfg["SMOKE"] or len(X) >= cfg["N_EXTRA_MIN"], f"STOP: too few usable nearby examples: {len(X)}"
    steps = cfg["DOSE_STEPS"] if cfg["SMOKE"] else round(cfg["PASSES"] * len(E) / cfg["BATCH"]); sets = dict(dose=(E, steps, cfg["BATCH"]), **{k: (R[k], *cfg["REPLAY"][k]) for k in R}, f_extra=(X, *cfg["EXTRA_STEPS"])); seed = 1000 * int(s) + 71
    log(f"  NMORE_s{s}: {len(E)} dose examples ({len(new)} new, {how}) x {steps} steps | own answers {about} | nearby {len(X)}")
    R27.fresh_start(M, seed); t = time.time(); sk, oom, curve = R27.train_sets(M, sets, seed, cfg["LR"], log); M.save_state(os.path.join(out, "adapters", f"NMORE_s{s}.pt"))
    info.update(arm=f"NMORE_s{s}", seed=s, n_dose=len(E), n_new_labels=len(new), new_labels=how, dose_steps=steps, own=about, n_nearby=len(X), extra_steps=cfg["EXTRA_STEPS"], replay_steps=cfg["REPLAY"], lr=cfg["LR"], train_seed=seed, skipped_steps=sk, steps_out_of_memory=oom, loss_curve=curve, train_minutes=round((time.time() - t) / 60, 1))
    rows, cfg["GEN_BATCH"] = [], cfg["FAST_READ_BATCH"]
    for k in ("confirm", "dev", "eval22", "new"):                  # run 28's fast reads: "The answer is" written for it, 16 tokens
        its = [d for d in I["D"]["eval22"] if d["kind"] != "gsm"] if k == "eval22" else I[k]; its = its[:6] if cfg["SMOKE"] else its
        rows += [dict(id=d["id"], set=k, mode="FAST", text=x) for d, x in zip(its, RB.gen_fast(M, its, cfg, log))]
    return rows


# ---------------------------------------------------------------------------------------------------------------- jobs
def work(M, job, kind, I, cfg, out, log, info):
    if kind.startswith("ASK"):
        return ask_job(M, job, I, cfg, out, log, info)
    if job == "GENN":
        return R28.extra_gen(M, job, I, cfg, out, log, info)
    if kind.startswith("GEN"):
        return R27.gen_job(M, job, I, cfg, out, log, info)
    if kind == "NMORE":
        return train_job(M, job.split("_s")[1], I, cfg, out, log, info)
    r, a = job.split("__"); info.update(read=r, arm=a); return R28.read_adapter(M, r, a, os.path.join(out, "adapters", a + ".pt"), I, cfg, log)


FAILS = [0]


def no_third_ask(out, job, info, why, log):
    RB.write_json(os.path.join(out, "own", job + ".json"), []); info.update(n=0, left_out=why); log(f"  {job}: left out ({why[-300:]})")


def run_job(M, job, I, cfg, out, log):
    """run 28's run_job: a failed job that others wait for is tried once more in a fresh process; any other failed job, or a second failure, is noted as skipped and the run goes on. New: too few new labels = nothing to test, no training"""
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze31=freeze_hash())
    cl, tr = os.path.join(out, "claims", job), os.path.join(out, "claims", job + ".tries"); open(cl, "w").write(os.environ.get("WORKER", "0")); tries = int(open(tr).read()) if os.path.exists(tr) else 0; open(tr, "w").write(str(tries + 1))
    dep = [j for j in deps(job, I, cfg) if jload(RB.res_path(out, j)).get("skipped")]
    why = f"{dep[0]} was skipped" if dep else "NO TIME LEFT" if el + HOURS[kind] > cfg["SESSION_H"] else "FAILED: the worker process ended twice during this job" if tries >= 2 else None
    if why is None and kind == "NMORE" and not cfg["SMOKE"]:
        n = len(new_labels(out, I, cfg)[0]); why = f"TOO FEW NEW LABELS ({n}, at least {cfg['MIN_NEW']} needed)" if n < cfg["MIN_NEW"] else None
    if why and kind.startswith("ASK3"):                          # the third ask is optional: without it the trainings still run
        no_third_ask(out, job, info, why, log); RB.write_json(RB.res_path(out, job), dict(info, rows=[], minutes=0.0)); return
    if why:                                                    # end cleanly; running the notebook again with this version attached makes it up
        RB.write_json(RB.res_path(out, job), dict(info, skipped=why, rows=[], minutes=0.0)); log(f"  {job}: skipped ({why}; {el:.1f} h since the start)"); return
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    try:
        M.reset(); rows = work(M, job, kind, I, cfg, out, log, info); FAILS[0] = 0
    except Exception:
        rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]; FAILS[0] += 1; log(f"  {job} FAILED:\n{info['skipped']}")
        if tries < 1 and (FAILS[0] >= 2 or "__" not in job):    # give the job back and start fresh
            os.remove(cl); log("  the job is given back; this worker process ends and is started again"); raise SystemExit(5)
        if kind.startswith("ASK3"):
            no_third_ask(out, job, info, info.pop("skipped"), log)
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def verify(a, I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 31 frozen files' hash {fz} | expected {cfg['FREEZE_31']}"); assert cfg["FREEZE_31"] in (None, fz), "STOP: frozen files differ"
    R28.verify(argparse.Namespace(out=os.path.join(a.out, "no-such-folder")), I, cfg, lambda m: log("run 28's checks: " + m.split(" | tests")[0]))      # its files, its practice, its tests
    norm = R27.norm; L = I["notes31"]; tests = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts", "near", "drug", "new") for d in I[k]}; clean = {i for i, _ in I["D"]["clean"]}
    assert (len(L), sum(d["trace"] is not None for d in L), len(clean)) == (862, 735, 738) and not clean & {d["id"] for d in L} and {d["fact"] for d in L} == {d["fact"] for d in I["D"]["train"]}, "STOP: not run 23's notes"
    assert not tests & {norm(d["q"]) for d in L} and not any(k in d for d in L for k in ("golds", "gold", "targets", "daily_mg")), "STOP: a test question, or a right answer, among the notes to be labelled"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze31") != fz]; assert not old, f"STOP: results of other files: {old}"
    J = job_list(I, cfg); log(f"VERIFY ok | notes without a label {len(L)} | time allowed {cfg['SESSION_H']} h | jobs {len(J)}: {J}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    for k in ("gsm", "dolly", "mmlu", "ifeval"):
        ap.add_argument("--" + k)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        return prepare(a, cfg, log)
    I = load_items(a.out)
    if a.cmd == "verify":
        return verify(a, I, cfg, log)
    os.environ["WORKER"] = str(a.worker); RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
