# run36.py - run 36 (../DESIGN36.md): two-mode agreement repair. The same dose facts are taught in fast mode (question -> short answer) and in thinking mode (question -> the model's own
# reasoning, the sheet no longer mentioned); only the part of the update that both lessons ask for is applied. Nothing has to be attached; only the model is downloaded.
#   T__<ARM>_s<seed>              one training, adapter saved
#   RF__<strength>__<arm>         all fast reads of one adapter (strength 1, or the adapter turned down)          RT__<arm>   100 school maths questions in thinking mode (AGREE, SUM, FAST2, U)
#   RF__1__U, RT__U               the untouched model
#   python run36.py verify --out OUT ;  run --out OUT --worker K
import argparse, base64, glob, hashlib, json, lzma, os, random, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import qmodel as Q
import reads26 as RD

FROZEN36 = ("qmodel.py", "reads26.py", "analysis_x20.py", "bank20.py", "bank20b.py", "bank22b.py", "near28.py", "near30.py", "sheet20.json", "data36.b64", "run36.py", "analysis_x36.py")
ARMS = ("AGREE", "SUM", "FAST2", "RAND", "FAST")
THINK_ARMS = ("AGREE", "SUM", "FAST2")                              # read in thinking mode too
RIVALS = ("SUM", "FAST2", "RAND")
WEAK = ("0.75", "0.5")                                             # every rival is also read turned down: the cheapest way to trade repair for less damage
ORDINARY = ("gsm", "facts", "near", "drug", "fresh")
NOTES = ("confirm", "new", "dev")
STEP = "\nPlease reason step by step, and put your final answer within \\boxed{}."      # run 26's wording for maths
CFG = dict(RUN="36", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e", DTYPE="fp16", LORA_R=32, LORA_ALPHA=64, MAX_TRAIN_TOK=2048, WARMUP_STEPS=20, GRAD_CLIP=1.0, GRAD_CKPT=True,
           LR=1e-4, STEPS=2000, B_FAST=4, B_THINK=2, ROOM=1280, SEEDS=["201", "202", "203"], GEN_BATCH=16, FAST_MAX=16, FAST_NEW=512, THINK=2048, ANS=512, BS_FAST=32, BS_THINK=16, ANS_MAX=48, PART=0, SESSION_H=9.0, SMOKE=False, FREEZE_36=None)
HOURS = dict(T_AGREE=1.45, T_SUM=1.4, T_RAND=1.45, T_FAST2=0.85, T_FAST=0.5, RF=0.3, RT=0.5)            # what a job may take at most by our earlier runs; it starts only if it should end in time


def canon(p):
    t = open(p, encoding="utf-8").read(); return "\n".join(x.rstrip() for x in t.splitlines()).strip()


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN36:
        h.update(n.encode() + b"\n" + canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def load_data(d=HERE):
    return json.loads(lzma.decompress(base64.b85decode(open(os.path.join(d, "data36.b64")).read().replace("\n", ""))))


def write_json(p, x):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(x, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)


jload = lambda p: json.load(open(p))
res_path = lambda out, j: os.path.join(out, "results", j + ".json")


# ---------------------------------------------------------------------------------------------------------------- jobs
def group(s, arms, think=THINK_ARMS):
    """one seed's jobs, the deciding comparison first"""
    a = lambda x: f"{x}_s{s}"; J = [f"T__{a(x)}" for x in arms[:2]] + [f"RF__1__{a(x)}" for x in arms[:2]] + [f"T__{a(x)}" for x in arms[2:]] + [f"RF__1__{a(x)}" for x in arms[2:]]
    return J + [f"RF__{w}__{a(x)}" for x in RIVALS if x in arms for w in WEAK] + [f"RT__{a(x)}" for x in arms if x in think]


def job_list(cfg):
    S, U, main = cfg["SEEDS"], ["RF__1__U", "RT__U"], ARMS[:4]; fast = lambda s: [f"T__FAST_s{s}", f"RF__1__FAST_s{s}"]      # FAST is described only, so it comes last
    if cfg["PART"] == 1:
        return group(S[0], main)[:2] + U + group(S[0], main)[2:] + group(S[2], ("AGREE", "SUM"))
    if cfg["PART"] == 2:
        return group(S[1], main) + group(S[2], ("FAST2", "RAND")) + fast(S[0]) + fast(S[1]) + fast(S[2])
    return U + [j for s in S for j in group(s, main)] + [j for s in S for j in fast(s)]


def deps(job):
    a = job.split("__")[-1]; return [] if job.startswith("T__") or a == "U" else [f"T__{a}"]


# ---------------------------------------------------------------------------------------------------------------- the lessons
def encode(M, prompt, target, room):
    """token ids and labels (loss on the target only), or None when it does not fit: nothing is ever cut"""
    p, t = (M.tok(x, add_special_tokens=False)["input_ids"] for x in (prompt, target)); return (p + t, [-100] * len(p) + t) if len(p) + len(t) <= room else None


def lessons(M, pairs, cfg):
    """per pair: fast lesson; thinking lesson (the reasoning only: no loss on, and no example of, a final answer after it); the second fast lesson (same question, another request and answer form)"""
    chat = lambda t: M.tok.apply_chat_template([{"role": "user", "content": t}], tokenize=False, add_generation_prompt=True, enable_thinking=False); E = []
    for d in pairs:
        v = Q.fmt(d["a"]); x = (encode(M, M.prompt(d, False, hint=False), f"The answer is {v}.<|im_end|>", cfg["ROOM"]), encode(M, M.prompt(d, True, hint=False), f"<think>\n{d['trace'].strip()}\n</think>", cfg["ROOM"]),
                                encode(M, chat(d["q"] + "\nReply with the result only."), f"{v} MME<|im_end|>", cfg["ROOM"]))
        if all(x):
            E.append(x)
    return E


def plan(n, steps, b, seed):
    """the questions of every step: the same for every version of a seed"""
    r = random.Random(seed); o, out = [], []
    for _ in range(steps):
        if len(o) < b:
            x = list(range(n)); r.shuffle(x); o += x
        out.append(o[:b]); o = o[b:]
    return out


def fresh_start(M, seed):
    """run 27's: the adapter's random start drawn from the seed"""
    torch = M.torch; g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for n, p in sorted((n, p) for n, p in M.m.named_parameters() if n in M.init):
            p.copy_(torch.zeros(p.shape) if "lora_B" in n else (torch.rand(p.shape, generator=g) * 2 - 1) / p.shape[1] ** 0.5)


# ---------------------------------------------------------------------------------------------------------------- the update
class Adam:
    """torch's Adam (betas 0.9, 0.999, eps 1e-8, no weight decay), returning the step it proposes instead of taking it. One per lesson"""
    def __init__(self, torch, params):
        self.torch, self.t = torch, 0; self.m = [torch.zeros_like(p) for p in params]; self.v = [torch.zeros_like(p) for p in params]

    def propose(self, grads):
        self.t += 1; a, b = 1 - 0.9 ** self.t, 1 - 0.999 ** self.t; out = []
        for m, v, g in zip(self.m, self.v, grads):
            m.mul_(0.9).add_(g, alpha=0.1); v.mul_(0.999).addcmul_(g, g, value=0.001); out.append((m / a) / ((v / b).sqrt() + 1e-8))
        return out


def size(torch, X):
    return float(torch.sqrt(sum((x.double() ** 2).sum() for x in X)))


def combine(torch, arm, F, S, gen):
    """F, S: the steps proposed by the fast lesson and by the second lesson. Both are first brought to the same size.
    AGREE: where both point the same way, the smaller of the two; elsewhere nothing. SUM: their mean. RAND: the mean, thinned out by exactly AGREE's kept shares, but moved to other places of the same matrix (the same shift all through the training: a new one each step would average out).
    Every version is then brought to the size of the fast lesson's own step, so that all move equally far per step. Returns (update, what is logged)"""
    nF = size(torch, F)
    if arm == "FAST":
        return F, {}
    nS = size(torch, S); out, dot, same, count = [], 0.0, 0, 0
    for f, s in zip(F, S):
        a, b = f / max(nF, 1e-30), s / max(nS, 1e-30); mean = (a + b) / 2; agree = a * b > 0; both = torch.where(agree, torch.minimum(a.abs(), b.abs()) * a.sign(), torch.zeros_like(a))
        dot += float((a.double() * b.double()).sum()); same += int(agree.sum()); count += a.numel()
        if arm in ("AGREE", "FAST2"):
            out.append(both)
        elif arm == "SUM":
            out.append(mean)
        else:
            share = torch.where(agree, both.abs() / mean.abs().clamp_min(1e-30), torch.zeros_like(a)).flatten(); k = int(torch.randint(1, max(2, share.numel()), (1,), generator=gen)); out.append(mean * share.roll(k).view_as(mean))
    n = size(torch, out); return [x * (nF / max(n, 1e-30)) for x in out], dict(cos=dot, same_sign=same / count, size_before=n)


def train(M, arm, E, seed, cfg, log):
    torch = M.torch; P = M.lora; torch.manual_seed(seed); steps = plan(len(E), cfg["STEPS"], cfg["B_FAST"], seed); gen = torch.Generator().manual_seed(seed + 1); second = dict(FAST=None, FAST2=2).get(arm, 1); two = second is not None
    for p in P:
        p.requires_grad_(True)
    M.m.train()
    if cfg["GRAD_CKPT"] and M.dev == "cuda":
        M.m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        if not getattr(M, "_grads_hooked", False):
            M.m.enable_input_require_grads(); M._grads_hooked = True
    pad, scale, good = M.tok.pad_token_id, 2.0 ** 14 if M.dev == "cuda" and cfg["DTYPE"] == "fp16" else 1.0, 0; opt = [Adam(torch, P)] + ([Adam(torch, P)] if two else []); skipped, oom, done, t0 = 0, 0, 0, time.time(); curve, notes, buf = [], [], [[], []]

    def grads(bt):
        L = max(len(x[0]) for x in bt); ids, lab, am = (torch.tensor(v, device=M.dev) for v in ([x[0] + [pad] * (L - len(x[0])) for x in bt], [x[1] + [-100] * (L - len(x[1])) for x in bt], [[1] * len(x[0]) + [0] * (L - len(x[0])) for x in bt]))
        for p in P:
            p.grad = None
        logits = M.m(input_ids=ids, attention_mask=am).logits[:, :-1].float(); loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), lab[:, 1:].reshape(-1), ignore_index=-100); (loss * scale).backward()
        g = [p.grad.detach().float() / scale if p.grad is not None else torch.zeros_like(p) for p in P]; n = size(torch, g)
        if not (n < float("inf")):
            return None, float("nan")
        c = min(1.0, cfg["GRAD_CLIP"] / (n + 1e-6)); return [x * c for x in g], float(loss.detach())

    for step, ids in enumerate(steps):
        G = full = None
        try:
            G = [grads([E[i][0] for i in ids])] + ([grads([E[i][second] for i in (ids[:cfg["B_THINK"]] if second == 1 else ids)])] if two else [])
        except torch.cuda.OutOfMemoryError:
            full = True
        if full:                                                   # outside the except block, so that the failed step's memory is free
            G = None; [setattr(p, "grad", None) for p in P]; torch.cuda.empty_cache(); oom += 1; log(f"    step {step + 1}: out of GPU memory, left out"); assert oom <= 40, "STOP: too many training steps do not fit in the GPU memory"; continue
        if any(g is None for g, _ in G):
            skipped += 1; scale = max(1.0, scale / 2); good = 0; assert skipped <= 200, "STOP: too many skipped steps"; continue
        good += 1
        if good % 1000 == 0 and M.dev == "cuda":
            scale = min(scale * 2, 2.0 ** 16)
        U = [o.propose(g) for o, (g, _) in zip(opt, G)]; gen.manual_seed(seed + 1); upd, about = combine(torch, arm, U[0], U[1] if two else None, gen); done += 1; lr = cfg["LR"] * min(1.0, done / cfg["WARMUP_STEPS"])
        with torch.no_grad():
            for p, u in zip(P, upd):
                p.add_(u, alpha=-lr)
        for k, (_, l) in enumerate(G):
            buf[k].append(l)
        if step % 10 == 0:
            Q.ping()
        if (step + 1) % 100 == 0 or step + 1 == len(steps):
            curve.append([step + 1] + [round(sum(b) / len(b), 4) for b in buf if b]); buf = [[], []]; notes.append(dict(step=step + 1, **{k: round(v, 5) for k, v in about.items()}))
            if (step + 1) % 200 == 0 or step + 1 == len(steps):
                log(f"    {arm} step {step + 1}/{len(steps)} | loss {curve[-1][1:]} | {about} | {(time.time() - t0) / (step + 1):.2f}s/step | skipped {skipped}, memory {oom}")
    if cfg["GRAD_CKPT"] and M.dev == "cuda":
        M.m.gradient_checkpointing_disable()
    for p in P:
        p.grad = None; p.requires_grad_(False)
    M.m.eval()
    if M.dev == "cuda":
        torch.cuda.empty_cache()
    assert all(bool(torch.isfinite(p).all()) for p in P), "STOP: the adapter is not finite"
    return dict(steps=len(steps), steps_taken=done, skipped_steps=skipped, steps_out_of_memory=oom, loss_curve=curve, agreement=notes, passes=round(len(steps) * cfg["B_FAST"] / len(E), 2), distance=round(size(torch, [p - M.start[i] for i, p in enumerate(P)]), 3), train_minutes=round((time.time() - t0) / 60, 1))


# ---------------------------------------------------------------------------------------------------------------- reads
def load_adapter(M, out, a, strength):
    sd = M.torch.load(os.path.join(out, "adapters", a + ".pt"), map_location="cpu"); assert set(sd) == set(M.init) and all(bool(M.torch.isfinite(v).all()) for v in sd.values()), f"STOP: {a} is not a usable adapter"; M.load_state(os.path.join(out, "adapters", a + ".pt"))
    if float(strength) != 1:
        with M.torch.no_grad():
            for n, p in M.m.named_parameters():
                if n in M.init and "lora_B" in n:
                    p.mul_(float(strength))


def fast_reads(M, D, cfg, log):
    """every question in fast mode in the model's own words, 512 tokens; the notes also the old way ('The answer is' written for the model, 16 tokens)"""
    rows, T = [], D["tests"]; cut = (lambda v: v[:5]) if cfg["SMOKE"] else (lambda v: v)
    for s in NOTES + ORDINARY:
        its = cut(T[s]); P = [M.tok.apply_chat_template([{"role": "user", "content": d["q"] + STEP}], tokenize=False, add_generation_prompt=True, enable_thinking=False) if s == "gsm" else M.prompt(d, False, hint=False) for d in its]
        rows += [dict(id=d["id"], set=s, mode="FAST", text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, RD.generate26(M, P, cfg["FAST_NEW"], cfg["BS_FAST"], None, log))]
    for s in NOTES:
        its = cut(T[s]); rows += [dict(id=d["id"], set=s, mode="PREFILLED", text="The answer is" + x["text"], tokens=x["n"]) for d, x in zip(its, RD.generate26(M, [M.prompt(d, False, hint=False) + "The answer is" for d in its], 16, cfg["BS_FAST"], None, log))]
    return rows


def think_read(M, D, cfg, log):
    w = set(D["gsm_think"]); its = [d for d in D["tests"]["gsm"] if d["id"] in w]; its = its[:4] if cfg["SMOKE"] else its
    return [dict(x, id=d["id"], set="gsm", mode="THINK") for d, x in zip(its, RD.think26(M, [M.prompt(d, True, hint=False) for d in its], cfg["THINK"], cfg["ANS"], cfg["BS_THINK"], None, log))]


def work(M, job, D, cfg, out, log, info):
    k, a = job.split("__")[0], job.split("__")[-1]; M.reset()
    if k == "T":
        arm, s = a.split("_s"); E = lessons(M, D["pairs"], cfg); assert cfg["SMOKE"] or len(E) >= 1000, f"STOP: only {len(E)} usable pairs"; E = E[:12] if cfg["SMOKE"] else E; seed = 1000 * int(s) + 36
        fresh_start(M, seed); M.start = [p.detach().clone() for p in M.lora]; log(f"  {a}: {len(E)} pairs, {cfg['STEPS']} steps, mean tokens fast {sum(len(x[0][0]) for x in E) / len(E):.0f}, thinking {sum(len(x[1][0]) for x in E) / len(E):.0f}")
        info.update(arm=a, n_pairs=len(E), train_seed=seed, lr=cfg["LR"], **train(M, arm, E, seed, cfg, log)); M.start = None; M.save_state(os.path.join(out, "adapters", a + ".pt")); return []
    st = job.split("__")[1] if k == "RF" else "1"; info.update(read=k, arm=a, strength=st)
    if a != "U":
        load_adapter(M, out, a, st)
    return fast_reads(M, D, cfg, log) if k == "RF" else think_read(M, D, cfg, log)


def hours_of(job):
    return HOURS["T_" + job.split("__")[1].split("_s")[0]] if job.startswith("T__") else HOURS[job.split("__")[0]]


def run_job(M, job, D, cfg, out, log):
    """a failed job is tried once more in a fresh process; a second failure is noted as skipped and the run goes on"""
    t0 = time.time(); left = float(os.environ.get("T_END", t0 + 9e9)) - t0; info = dict(job=job, freeze36=freeze_hash(), part=cfg["PART"]); tr = os.path.join(out, "claims", job + ".tries"); tries = int(open(tr).read()) if os.path.exists(tr) else 0; open(tr, "w").write(str(tries + 1))
    dep = [j for j in deps(job) if jload(res_path(out, j)).get("skipped")]; why = f"{dep[0]} was skipped" if dep else "NO TIME LEFT" if hours_of(job) * 3600 > left else "FAILED twice" if tries >= 2 else None
    if why:
        write_json(res_path(out, job), dict(info, skipped=why, rows=[], minutes=0.0)); log(f"  {job}: skipped ({why})"); return
    try:
        rows = work(M, job, D, cfg, out, log, info)
    except Exception:
        log(f"  {job} FAILED:\n{traceback.format_exc()[-1500:]}")
        if tries < 1:
            os.remove(os.path.join(out, "claims", job)); raise SystemExit(5)
        rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); write_json(res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def worker(out, k, cfg, log):
    D, J = load_data(), job_list(cfg); M = Q.QModel(cfg); Q.PROGRESS[0] = os.path.join(out, f"progress_w{k}.txt"); log(f"worker {k}: {M.r.load_report}"); done = lambda j: os.path.exists(res_path(out, j))
    while True:
        left = [j for j in J if not done(j)]; picked = None
        if not left:
            break
        for j in left:
            if all(done(x) for x in deps(j)):
                try:
                    f = os.open(os.path.join(out, "claims", j), os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f, str(k).encode()); os.close(f); picked = j; break
                except FileExistsError:
                    continue
        if picked is None:
            time.sleep(1 if cfg["SMOKE"] else 15); continue
        log(f"worker {k}: {picked}"); run_job(M, picked, D, cfg, out, log)
    log(f"worker {k} done")


def verify(out, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 36 frozen files' hash {fz} | expected {cfg['FREEZE_36']}"); assert cfg["FREEZE_36"] in (None, fz), "STOP: frozen files differ"
    D = load_data(); n = lambda q: " ".join(q.lower().split()); T = {n(d["q"]) for v in D["tests"].values() for d in v}; assert not T & {n(p["q"]) for p in D["pairs"]}, "STOP: a training question is also a test question"
    assert not any(w in p["trace"].lower() for p in D["pairs"] for w in ("sheet", "reference")) and all(p["fact"].startswith("mme:") for p in D["pairs"])
    old = [p for p in glob.glob(os.path.join(out, "results", "*.json")) if jload(p).get("freeze36") != fz]; assert not old, f"STOP: results of other files: {old}"
    log(f"VERIFY ok | pairs {len(D['pairs'])} | tests { {k: len(v) for k, v in D['tests'].items()} } | part {cfg['PART']} | jobs {len(job_list(cfg))}: {job_list(cfg)}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0); a = ap.parse_args()
    for d in ("logs", "claims", "results", "adapters"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    verify(a.out, cfg, log) if a.cmd == "verify" else worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
