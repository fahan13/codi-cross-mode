# run27.py — run 27 (../DESIGN27.md): one repair that practises everything it must not lose. Dose notes with run 25's cleaner labels, mixed with the untouched
# model's own answers of four kinds: thinking on maths, thinking on notes + sheet, thinking on general questions, and ordinary fast answers (maths, general).
# Nothing has to be attached: labels, thinking traces and filed comparison answers travel in data27.b64 (make_data27.py).
#   GENF, GENOa, GENOb   the untouched model's ordinary fast answers: GSM8K training questions; general questions (Dolly), two halves
#   GENT                 the untouched model's thinking on general questions
#   NALL_s*              the training (four kinds of step mixed), run 23's fast reads, adapter saved
#   UFREE                the untouched model on the two new reads (NOTEF, FACTF)
#   <READ>__NALL_s*      one of run 26's reads of the trained model (byte copy of run 26's reader); the untouched model's answers are the filed ones
#   python run27.py prepare --out OUT --gsm train.parquet --dolly dolly.jsonl --mmlu test.parquet --ifeval input.jsonl ;  verify --out OUT ;  run --out OUT --worker K
import argparse, base64, collections, glob, hashlib, json, lzma, os, random, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import run26 as R26
import bank20 as BK
import bank20b as B
import check20b as CK
import qmodel as Q
import reads26 as RD

FROZEN27 = tuple(n for n in R26.FROZEN26) + ("data27.b64", "run27.py", "analysis_x27.py")
DOLLY = dict(repo="databricks/databricks-dolly-15k", rev="bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a", file="databricks-dolly-15k.jsonl", size=13085339)
TESTS = ("NOTEF", "GSMW", "FACTF", "NOTET", "IFE", "MMLUT", "GSMT")                 # the verdict needs all of these; NOTEF, FACTF: no "The answer is" written for the model
EXTRA = ("FACTS", "MMLUC", "GSMP")                                                 # described only: a failure here does not stop the run
CFG = dict(RUN="27", MODEL="qwen3-1.7b", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e", DTYPE="fp16", LORA_R=32, LORA_ALPHA=64, MAX_TRAIN_TOK=2048,
           WARMUP_STEPS=20, GRAD_CLIP=1.0, GRAD_CKPT=True, LR=1e-4, GEN_BATCH=16, FAST_READ_BATCH=16, THINK_BATCH=16, FAST_PREFILL_MAX=16, ANS_MAX=48, SEEDS=["201", "202", "203"], ITEM_SEED=2027,
           PASSES=11.374, BATCH=4,                                                            # 20d's pilot: 2,400 steps of 4 on 844 questions
           REPLAY=dict(t_gsm=[500, 2], t_notes=[500, 1], t_gen=[400, 1], f_gsm=[500, 2], f_gen=[900, 2]),      # [steps, examples per step]
           N_GSM=600, N_GEN=1200, N_GEN_THINK=256, GEN_FAST_MAX=512, GEN_THINK_MAX=1500, ROOM=dict(t_gsm=1024, t_notes=2048, t_gen=2048, f_gsm=1024, f_gen=1024),
           MIN_KEPT=dict(t_gsm=300, t_notes=200, t_gen=60, f_gsm=200, f_gen=400), SESSION_H=11.4, SMOKE=False, FREEZE_27=None, **R26.LIMITS)
HOURS = dict(GENF=0.3, GENOa=0.4, GENOb=0.4, GENT=0.95, UFREE=0.35, NALL=2.0, NOTEF=0.15, GSMW=0.15, FACTF=0.2, NOTET=0.27, IFE=0.5, MMLUT=0.5, GSMT=0.95, MMLUC=0.05, GSMP=0.15, FACTS=0.03)     # 10-20% above runs 25 and 26: a job starts only if it should end in time
THREE_SEEDS_H = 7.7


def jload(p):
    return json.load(open(p))


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN27:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def load_data(d=HERE):
    return json.loads(lzma.decompress(base64.b85decode(open(os.path.join(d, "data27.b64")).read().replace("\n", ""))))


def kind_of(job):
    return job.split("__")[0].split("_s")[0]


def job_list(I, cfg):
    S = [f"NALL_s{s}" for s in cfg["SEEDS"]]; two, last = S[:2], S[2:]
    reads = lambda A: [f"{r}__{a}" for a in A for r in TESTS] + [f"{r}__{a}" for a in A for r in EXTRA]
    gen = ["GENT", "GENOa", "GENOb", "GENF", "UFREE"]
    # with a short session two seeds are finished and read first; otherwise the third is trained while the first two are read
    return gen + two + (last + reads(S) if cfg["SESSION_H"] >= THREE_SEEDS_H else reads(two) + last + reads(last))


def deps(job, I, cfg):
    return ["GENT", "GENOa", "GENOb", "GENF"] if job.startswith("NALL") else [job.split("__")[1]] if "__" in job else []


# ---------------------------------------------------------------------------------------------------------------- items
norm = lambda q: " ".join(q.lower().split())


def dolly_rows(path, smoke=False):
    X = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
    assert smoke or os.path.getsize(path) == DOLLY["size"], f"STOP: not the pinned Dolly file ({os.path.getsize(path)} bytes)"
    out, seen = [], set()
    for i, x in enumerate(X):
        q = x["instruction"].strip() + ("\n\n" + x["context"].strip() if x["context"].strip() else "")
        if 15 <= len(q) <= 1500 and norm(q) not in seen:
            seen.add(norm(q)); out.append(dict(id=f"D{i:05d}", q=q, cat=x["category"]))
    return out


def prepare(a, cfg, log):
    D = load_data(); sm = cfg["SMOKE"]; ex = R26.mmlu_items(a.mmlu, sm), R26.ife_items(a.ifeval, sm)
    I = dict(gsm=sorted((d for d in D["eval22"] if d["kind"] == "gsm"), key=lambda d: d["id"]), dev=D["dev"], confirm=D["confirm"], mmlu=ex[0], ife=ex[1], facts=other_facts())
    got = {k: RB.jhash([[d["id"], d["q"]] for d in sorted(v, key=lambda d: d["id"])]) for k, v in I.items()}
    bad = [k for k in got if got[k] != D["hashes"][k]] + ([] if RB.jhash(sorted(d["id"] for d in ex[0] if d["think"])) == D["think_ids"] else ["mmlu think"])
    assert sm or not bad, f"STOP: these questions are not run 26's: {bad}"
    test = {norm(d["q"]) for k in I for d in I[k]}; r = random.Random(cfg["ITEM_SEED"])
    G = [d for d in RB.gsm_rows(a.gsm) if norm(d["q"]) not in test]; G = [dict(id=f"R27_{d['row']:05d}", q=d["q"], gold=d["gold"], kind="gsm") for d in r.sample(G, cfg["N_GSM"])]
    X = [d for d in dolly_rows(a.dolly, sm) if norm(d["q"]) not in test and norm(d["q"].split("\n\n")[0]) not in test]; X = r.sample(X, cfg["N_GEN"] + cfg["N_GEN_THINK"])
    if sm:
        I = {k: v[:6] for k, v in I.items()}
    RB.write_json(os.path.join(a.out, "items27.json"), I); RB.write_json(os.path.join(a.out, "gen_q.json"), dict(f_gsm=G, f_gen=X[:cfg["N_GEN"]], t_gen=X[cfg["N_GEN"]:]))
    log(f"PREPARE 27: reads { {k: len(v) for k, v in I.items()} } | to be answered by the untouched model: GSM8K training {len(G)}, general fast {cfg['N_GEN']}, general thinking {cfg['N_GEN_THINK']} "
        f"{dict(collections.Counter(d['cat'] for d in X))}")


def other_facts():
    """run 20's 200 applied questions on the 10 sheet facts that no repair in runs 22-27 trained on"""
    S = BK.load_sheet(); fam = {e["key"]: e["family"] for e in S["entries"]}
    return [d for d in BK.make(S) if d["kind"] == "applied" and fam[d["fact"]] != "mme"]


def load_items(out):
    I = jload(os.path.join(out, "items27.json")); I["D"] = load_data(); I["gen_q"] = jload(os.path.join(out, "gen_q.json")); return I


# ---------------------------------------------------------------------------------------------------------------- the untouched model's own answers
def gen_job(M, job, I, cfg, out, log, info):
    Qs = I["gen_q"]; sm = lambda x: x[:4] if cfg["SMOKE"] else x
    if job == "GENT":
        its = sm(Qs["t_gen"]); R = RD.think26(M, [R26.chat(M, d["q"], True) for d in its], cfg["GEN_THINK_MAX"], cfg["ANS"], cfg["BS_THINK"], None, log)
        X = [dict(id=d["id"], q=d["q"], target=f"<think>\n{r['trace'].strip()}\n</think>\n\n{r['text']}", keep=bool(r["closed"] and r["ended"] and not r["forced"] and r["trace"].strip() and r["text"])) for d, r in zip(its, R)]
    else:
        its = sm(Qs["f_gsm"] if job == "GENF" else Qs["f_gen"][0 if job == "GENOa" else 1::2])
        P = [M.prompt(d, False, hint=False) if job == "GENF" else R26.chat(M, d["q"], False) for d in its]
        R = RD.generate26(M, P, cfg["GEN_FAST_MAX"], cfg["BS_FAST"], None, log)
        good = lambda d, r: job != "GENF" or (lambda v: v is not None and abs(v - d["gold"]) < 1e-6)(Q.parse_answer(r["text"]))
        X = [dict(id=d["id"], q=d["q"], target=r["text"].strip(), tokens=r["n"], keep=bool(r["ended"] and r["text"].strip() and good(d, r))) for d, r in zip(its, R)]
    RB.write_json(os.path.join(out, "own", job + ".json"), X); info.update(n=len(X), kept=sum(x["keep"] for x in X)); log(f"  {job}: kept {info['kept']} of {len(X)}")
    if job == "GENF":                                          # does this machine give run 26's filed untouched answers?
        S = I["D"]["same"]; G = [d for d in I["gsm"] if d["id"] in S["gsmw"]]; C = I["confirm"]
        t = [x["text"] for x in RD.generate26(M, [R26.chat(M, d["q"] + R26.STEP, False) for d in G], cfg["GSM_FAST"], cfg["BS_FAST"], None, log)]; c = RB.gen_fast(M, C, cfg, log)
        info["same_as_filed"] = dict(gsm_fast=[sum(x == S["gsmw"][d["id"]] for x, d in zip(t, G)), len(G)], notes_fast=[sum(x == S["confirm"][d["id"]] for x, d in zip(c, C)), len(C)])
        log(f"  untouched answers equal to the filed ones: {info['same_as_filed']}")
    return []


def free_read(M, r, I, cfg, log):
    """dose notes (NOTEF) or the 10 untrained sheet facts (FACTF), fast, in the model's own words: nothing is written for it, room as for GSM8K"""
    its = I["confirm" if r == "NOTEF" else "facts"]; R = RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["GSM_FAST"], cfg["BS_FAST"], None, log)
    return [dict(id=d["id"], text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, R)]


def encode(M, prompt, target, room):
    """token ids and labels (loss on the target only), or None when the example does not fit: nothing is ever cut"""
    p, t = (M.tok(x, add_special_tokens=False)["input_ids"] for x in (prompt, target + "<|im_end|>"))
    return (p + t, [-100] * len(p) + t) if len(p) + len(t) <= room else None


def dose_examples(s, I):
    """run 25's NCLEAN examples (cleaner note labels, then run 22's dose pool) without the pool's GSM8K questions, whose labels were bare numbers"""
    T = {d["id"]: d for d in I["D"]["train"]}
    return [(T[i], v) for i, v in I["D"]["clean"]] + [(d, v) for d, v in I["D"]["pools"][s]]


def replay_sets(M, I, cfg, out):
    D = I["D"]; T = {d["id"]: d for d in D["train"]}; pre = B.sheet_text(RB.sheet()) + "\n\nQuestion: "; think = lambda t, a: f"<think>\n{t}\n</think>\n\nThe answer is {Q.fmt(a)}."
    own = {j: [x for x in jload(os.path.join(out, "own", j + ".json")) if x["keep"] or cfg["SMOKE"]] for j in ("GENT", "GENF", "GENOa", "GENOb")}
    raw = dict(t_gsm=[(M.prompt(x, True, hint=False), think(x["trace"], x["a"])) for x in D["trace_gsm"]],
               t_notes=[(M.prompt(dict(q=pre + T[x["id"]]["q"]), True, hint=False), think(x["trace"], x["a"])) for x in D["trace_notes"]],
               t_gen=[(R26.chat(M, x["q"], True), x["target"]) for x in own["GENT"]],
               f_gsm=[(M.prompt(x, False, hint=False), x["target"]) for x in own["GENF"]],
               f_gen=[(R26.chat(M, x["q"], False), x["target"]) for x in own["GENOa"] + own["GENOb"]])
    E = {k: [e for e in (encode(M, p, t, cfg["ROOM"][k]) for p, t in v) if e] for k, v in raw.items()}
    low = {k: len(v) for k, v in E.items() if len(v) < cfg["MIN_KEPT"][k]}; assert cfg["SMOKE"] or not low, f"STOP: too few usable examples: {low}"
    return E, {k: dict(n=len(v), left_out_too_long=len(raw[k]) - len(v), mean_tokens=round(sum(len(e[0]) for e in v) / max(1, len(v)))) for k, v in E.items()}


# ---------------------------------------------------------------------------------------------------------------- training
def train_sets(M, sets, seed, lr, log):
    """qmodel.train for any number of example sets: sets = {name: (examples, steps, batch)}. Every step draws from one set, the kinds in a random order fixed by
    the seed; AdamW, warmup, loss scaling and skipped steps exactly as there. Returns (skipped steps, steps left out for memory, mean loss per set in ten parts of the training)."""
    torch, cfg = M.torch, M.cfg; rng = random.Random(seed); torch.manual_seed(seed)
    plan = [k for k, (_, n, _) in sets.items() for _ in range(n)]; rng.shuffle(plan); orders = {k: [] for k in sets}
    for p in M.lora:
        p.requires_grad_(True)
    opt = torch.optim.AdamW(M.lora, lr=lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / cfg["WARMUP_STEPS"]))
    scaler = torch.amp.GradScaler("cuda", enabled=(M.dev == "cuda" and cfg["DTYPE"] == "fp16"))
    M.m.train()
    if cfg.get("GRAD_CKPT") and M.dev == "cuda":
        M.m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        if not getattr(M, "_grads_hooked", False):
            M.m.enable_input_require_grads(); M._grads_hooked = True
    pad, skipped, oom, t0, curve = M.tok.pad_token_id, 0, 0, time.time(), {k: [[] for _ in range(10)] for k in sets}
    for step, k in enumerate(plan):
        exs, _, bs = sets[k]
        if len(orders[k]) < bs:
            o = list(range(len(exs))); rng.shuffle(o); orders[k] += o
        bt = [exs[i] for i in orders[k][:bs]]; orders[k] = orders[k][bs:]; L = max(len(x[0]) for x in bt)
        ids, lab, am = (torch.tensor(v, device=M.dev) for v in ([x[0] + [pad] * (L - len(x[0])) for x in bt], [x[1] + [-100] * (L - len(x[1])) for x in bt], [[1] * len(x[0]) + [0] * (L - len(x[0])) for x in bt]))
        logits = loss = None; full = False
        try:
            logits = M.m(input_ids=ids, attention_mask=am).logits[:, :-1].float(); tgt = lab[:, 1:]
            loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), tgt.reshape(-1), ignore_index=-100)
            opt.zero_grad(set_to_none=True)
            if not torch.isfinite(loss):
                skipped += 1; continue
            scaler.scale(loss).backward()
        except torch.cuda.OutOfMemoryError:
            full = True
        if full:                                                   # outside the except block, so that the failed step's memory is free
            logits = loss = None; opt.zero_grad(set_to_none=True); torch.cuda.empty_cache(); oom += 1; log(f"    step {step + 1}: out of GPU memory ({k}, {len(bt)} x {L} tokens), left out")
            assert oom <= 40, "STOP: too many training steps do not fit in the GPU memory"
            continue
        scaler.unscale_(opt); gn = torch.nn.utils.clip_grad_norm_(M.lora, cfg["GRAD_CLIP"])
        if not torch.isfinite(gn):
            skipped += 1; opt.zero_grad(set_to_none=True); scaler.update(); continue
        scaler.step(opt); scaler.update(); sched.step(); curve[k][10 * step // len(plan)].append(float(loss.detach()))
        if step % 10 == 0:
            Q.ping()
        if (step + 1) % 200 == 0 or step + 1 == len(plan):
            log(f"    step {step + 1}/{len(plan)} | " + " ".join(f"{n} {c[10 * step // len(plan)][-1]:.3f}" for n, c in curve.items() if c[10 * step // len(plan)]) + f" | {(time.time() - t0) / (step + 1):.2f}s/step | skipped {skipped}")
    if cfg.get("GRAD_CKPT") and M.dev == "cuda":
        M.m.gradient_checkpointing_disable()
    for p in M.lora:
        p.requires_grad_(False)
    M.m.eval(); del opt, scaler
    if M.dev == "cuda":
        torch.cuda.empty_cache()
    return skipped, oom, {k: [round(sum(x) / len(x), 4) if x else None for x in v] for k, v in curve.items()}


def fresh_start(M, seed):
    """the adapter's random start drawn from the seed (peft's own rule: A kaiming-uniform, B zero). Until run 26 it came from whatever the worker process drew when it loaded the model"""
    torch = M.torch; g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for n, p in sorted((n, p) for n, p in M.m.named_parameters() if n in M.init):
            p.copy_(torch.zeros(p.shape) if "lora_B" in n else (torch.rand(p.shape, generator=g) * 2 - 1) / p.shape[1] ** 0.5)


def train_job(M, s, I, cfg, out, log, info):
    ex = dose_examples(s, I); E = [encode(M, M.prompt(d, False, hint=False), f"The answer is {Q.fmt(v)}.", 1024) for d, v in ex]; assert all(E), "STOP: a dose question does not fit"
    R, about = replay_sets(M, I, cfg, out); steps = cfg["DOSE_STEPS"] if cfg["SMOKE"] else round(cfg["PASSES"] * len(E) / cfg["BATCH"])
    sets = dict(dose=(E, steps, cfg["BATCH"]), **{k: (R[k], *cfg["REPLAY"][k]) for k in R}); seed = 1000 * int(s) + 71; log(f"  NALL_s{s}: {len(E)} dose examples x {steps} steps | own answers {about}")
    fresh_start(M, seed); t = time.time(); sk, oom, curve = train_sets(M, sets, seed, cfg["LR"], log); M.save_state(os.path.join(out, "adapters", f"NALL_s{s}.pt"))
    info.update(arm=f"NALL_s{s}", seed=s, n_dose=len(E), dose_steps=steps, own=about, replay_steps=cfg["REPLAY"], lr=cfg["LR"], train_seed=seed, skipped_steps=sk, steps_out_of_memory=oom, loss_curve=curve, train_minutes=round((time.time() - t) / 60, 1))
    rows, cfg["GEN_BATCH"] = [], cfg["FAST_READ_BATCH"]
    for n in ("confirm", "dev", "eval22"):                                   # run 23's fast reads (prefilled, 16 tokens)
        its = [d for d in I["D"]["eval22"] if d["kind"] != "gsm"] if n == "eval22" else I[n]; its = its[:6] if cfg["SMOKE"] else its; t = time.time()
        rows += [dict(id=d["id"], set=n, mode="FAST", text=x) for d, x in zip(its, RB.gen_fast(M, its, cfg, log))]; info.setdefault("seconds_per_answer", {})[n] = round((time.time() - t) / len(its), 3)
    return rows


# ---------------------------------------------------------------------------------------------------------------- jobs
def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze27=freeze_hash())
    late = el + HOURS[kind] > cfg["SESSION_H"]; dep = [j for j in deps(job, I, cfg) if jload(RB.res_path(out, j)).get("skipped")]
    if late or dep:                                            # end cleanly; running the notebook again with this version attached makes it up
        RB.write_json(RB.res_path(out, job), dict(info, skipped="NO TIME LEFT" if late else f"{dep[0]} was skipped", rows=[], minutes=0.0)); log(f"  {job}: skipped ({'no time left' if late else dep[0] + ' was skipped'}; {el:.1f} h since the start)"); return
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    M.reset()
    if kind.startswith("GEN"):
        rows = gen_job(M, job, I, cfg, out, log, info)
    elif kind == "UFREE":
        rows = [dict(x, set=r) for r in ("NOTEF", "FACTF") for x in free_read(M, r, I, cfg, log)]
    elif kind == "NALL":
        rows = train_job(M, job.split("_s")[1], I, cfg, out, log, info)
    else:
        r, a = job.split("__"); p = os.path.join(out, "adapters", a + ".pt"); sd = M.torch.load(p, map_location="cpu")
        assert set(sd) == set(M.init) and all(bool(M.torch.isfinite(v).all()) for v in sd.values()), f"STOP: {p} is not a usable adapter"
        M.load_state(p); info.update(read=r, arm=a)
        try:
            rows = free_read(M, r, I, cfg, log) if r in ("NOTEF", "FACTF") else R26.read(M, r, I, cfg, log)
        except Exception:
            if r in TESTS:
                raise
            rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]; log(f"  {job} FAILED, the run goes on without it:\n{info['skipped']}")
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    for k in ("gsm", "dolly", "mmlu", "ifeval"):
        ap.add_argument("--" + k)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a, cfg, log); return
    I = load_items(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 27 frozen files' hash {fz} | expected {cfg['FREEZE_27']}"); assert cfg["FREEZE_27"] in (None, fz), "STOP: frozen files differ"
        CK.unit(); test = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts") for d in I[k]}; D = I["D"]
        train = [d["q"] for v in I["gen_q"].values() for d in v] + [x["q"] for x in D["trace_gsm"]] + [d["q"] for d in D["train"]] + [d["q"] for P in D["pools"].values() for d, _ in P]
        assert not test & {norm(q) for q in train}, "STOP: a training question is also a test question"
        assert not {d["fact"] for d in D["train"]} & {d["fact"] for d in I["facts"]} and all(d["kind"] != "gsm" for P in D["pools"].values() for d, _ in P)
        old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze27") != fz]; assert not old, f"STOP: results of other files: {old}"
        log(f"VERIFY ok | dose examples { {s: len(dose_examples(s, I)) for s in cfg['SEEDS']} } | traces {len(D['trace_gsm'])} + {len(D['trace_notes'])} | time allowed {cfg['SESSION_H']} h | jobs {job_list(I, cfg)}"); return
    RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
