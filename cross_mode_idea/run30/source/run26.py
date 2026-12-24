# run26.py — run 26 (../DESIGN26.md): does REVERT's repair harm the model's other skills? Reads run 23's saved repaired adapters, a
# retrained placebo and the untouched model on GSM8K, MMLU and IFEval, in fast and in thinking mode. Training code, seeds and data are
# run 23's (run23.py, byte copy). Jobs: GET__<arm> = load the saved adapter (or retrain it) and check it against run 23's filed
# answers; <READ>__<arm> = one read. Every job writes results/<job>.json; finished jobs are skipped on a rerun.
#   python run26.py prepare --out OUT --ref23 <finished run 23 output> --mmlu test.parquet --ifeval input.jsonl
#   python run26.py adapters --out OUT --inp <folder searched for adapters/*.pt>   (every start: the input path can change)
#   python run26.py verify --out OUT ;  python run26.py run --out OUT --worker K
import argparse, glob, hashlib, json, os, random, re, shutil, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import run22b as R22B
import run23 as R23
import analysis_x20 as AX
import bank20 as BK
import bank20b as B
import check20b as CK
import reads26 as RD

FROZEN26 = ("sheet20.json", "bank20.py", "analysis_x20.py", "qmodel.py", "bank20b.py", "check20b.py", "run20b.py", "bank22.py", "run22.py",
            "pilot20d.py", "bank22b.py", "run22b.py", "bank23.py", "run23.py", "ifeval_instructions.py", "ifeval_instructions_registry.py",
            "ifeval_instructions_util.py", "reads26.py", "run26.py", "analysis_x26.py")
FREEZE_23V2 = "085adf06e0b6ce37ec94e53c689b1d4549fde3eb461e7ff9a87c418480404314"
MMLU = dict(repo="cais/mmlu", rev="c30699e8356da336a370243923dbaf21066bb9fe", file="all/test-00000-of-00001.parquet", n=14042, subjects=57)
IFE = dict(repo="google/IFEval", rev="966cd89545d6b6acfd7638bc708b98261ca58e84", file="ifeval_input_data.jsonl", n=541)
SEED26, PER_SUBJECT, N_MMLU_THINK, N_IFE, N_SAMPLED, N_OFF = 2026, 20, 96, 256, 96, 16
ARMS = ("NTOOL_s201", "NTOOL_s202", "NTOOL_s203", "NPLAC_s201")
LIMITS = dict(THINK=2048, THINK_NOTES=1024, ANS=512, GSM_FAST=512, MMLU_FAST=64, IFE_FAST=1280, BS_THINK=16, BS_FAST=32, BS_IFE=24, BS_CHOICE=16)
SAMPLE = dict(temperature=0.6, top_p=0.95, top_k=20, seed=SEED26)
STEP = "\nPlease reason step by step, and put your final answer within \\boxed{}."
LETTER = "\n\nAnswer with only the letter (A, B, C or D)."
PRIMARY = ("GSMT", "MMLUT", "IFE", "GSMW", "MMLUF")
SECONDARY = ("NOTET", "GSMP", "MMLUC", "FACTS")
SAME_MIN = 0.95                                          # a saved adapter must give this share of its filed answers again


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN26:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def jload(p):
    return json.load(open(p))


# ---------------------------------------------------------------------------------------------------------------- items
def mmlu_items(path, smoke=False):
    import pandas as pd
    df = pd.read_parquet(path); by = {}
    assert smoke or (len(df) == MMLU["n"] and df["subject"].nunique() == MMLU["subjects"]), f"STOP: not the pinned MMLU test file ({len(df)} rows)"
    for i, r in enumerate(df.itertuples()):
        by.setdefault(str(r.subject), []).append(dict(id=f"MM{i:05d}", subject=str(r.subject), q=str(r.question).strip(), choices=[str(c) for c in r.choices], gold="ABCD"[int(r.answer)]))
    rng = random.Random(SEED26); out = []
    for s in sorted(by):
        out += sorted(rng.sample(by[s], min(PER_SUBJECT, len(by[s]))), key=lambda d: d["id"])
    think = set(d["id"] for d in rng.sample(out, min(N_MMLU_THINK, len(out))))
    return [dict(d, think=d["id"] in think) for d in out]


def ife_items(path, smoke=False):
    X = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
    assert smoke or (len(X) == IFE["n"] and len({x["key"] for x in X}) == IFE["n"]), f"STOP: not the pinned IFEval file ({len(X)} rows)"
    X = random.Random(SEED26).sample(sorted(X, key=lambda x: x["key"]), min(N_IFE, len(X)))
    return [dict(id=f"IF{x['key']}", key=x["key"], q=x["prompt"], instruction_id_list=x["instruction_id_list"], kwargs=x["kwargs"]) for x in sorted(X, key=lambda x: x["key"])]


def fact_items(I23):
    """run 20's applied questions on the sheet facts that no run 23 training example is about"""
    seen = {d["fact"] for d in I23["train"]} | {d["fact"] for P in I23["pools"].values() for d in P}
    return [d for d in BK.make(RB.sheet()) if d["kind"] == "applied" and d["fact"] not in seen]


def mmlu_text(d):
    return d["q"] + "\n\n" + "\n".join(f"{a}. {c}" for a, c in zip("ABCD", d["choices"])) + LETTER


def prepare(out, ref, mmlu, ifeval, log):
    c = jload(os.path.join(ref, "config.json")); smoke = bool(c.get("SMOKE"))
    assert smoke or c.get("FREEZE_23") == FREEZE_23V2, f"STOP: the attached run 23 ran other files ({c.get('FREEZE_23')})"
    I23 = jload(os.path.join(ref, "items23.json"))
    os.makedirs(os.path.join(out, "labels"), exist_ok=True); os.makedirs(os.path.join(out, "filed"), exist_ok=True)
    for f in [f"L22_s{s}.json" for s in c["SEEDS"]] + ["L23_a.json", "L23_b.json"]:
        shutil.copy(os.path.join(ref, "labels", f), os.path.join(out, "labels", f))
    for a in ARMS:
        r = jload(os.path.join(ref, "results", a + ".json"))
        assert not r.get("skipped"), f"STOP: run 23's {a} was skipped"
        RB.write_json(os.path.join(out, "filed", a + ".json"), dict(n_examples=r["n_examples"], n_notes=r["n_notes"], steps=r["steps"], train_seed=r["train_seed"],
                      confirm={x["id"]: x["text"] for x in r["rows"] if x["set"] == "confirm"}))
    g = sorted((d for d in I23["eval"] if d["kind"] == "gsm"), key=lambda d: d["id"])
    M_, F_ = mmlu_items(mmlu, smoke), ife_items(ifeval, smoke)
    I = dict(gsm=g, dev=I23["dev"], confirm=I23["confirm"], mmlu=M_, ife=F_, facts=fact_items(I23))
    if smoke:
        I = {k: v[:6] for k, v in I.items()}
    assert smoke or (len(g), len(M_), sum(d["think"] for d in M_), len(F_), len(I["facts"]), len(I["dev"]), len(I["confirm"])) == (200, 1140, 96, 256, 200, 96, 144), "STOP: item counts"
    RB.write_json(os.path.join(out, "items26.json"), I); shutil.copy(os.path.join(ref, "items23.json"), os.path.join(out, "items23.json"))
    cfg = {k: v for k, v in c.items() if not k.startswith("FREEZE")}
    cfg.update(RUN="26", FREEZE_26=None, REF_FREEZE_23=c.get("FREEZE_23"), FAST_READ_BATCH=c["THINK_BATCH"], MMLU_REV=MMLU["rev"], IFEVAL_REV=IFE["rev"], **LIMITS)
    if smoke:
        cfg.update(THINK=12, THINK_NOTES=12, ANS=6, GSM_FAST=8, MMLU_FAST=4, IFE_FAST=8, BS_THINK=4, BS_FAST=4, BS_IFE=4, BS_CHOICE=4)
    RB.write_json(os.path.join(out, "config.json"), cfg)
    log(f"PREPARE 26: items { {k: len(v) for k, v in I.items()} } | hashes { {k: RB.jhash(v)[:12] for k, v in I.items()} } | facts read {sorted({d['fact'] for d in I['facts']})}")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def find_adapters(out, inp, log):
    """drops reads that failed in an earlier session, so that they are tried again; then {arm: path} of every adapters/<ARM>_s<seed>.pt under inp or saved by this run. Written to adapters.json at every start."""
    for p in glob.glob(os.path.join(out, "results", "*.json")):
        if jload(p).get("failed"):
            os.remove(p); log(f"  {os.path.basename(p)} failed in the earlier session: tried again")
    A = {}
    for p in sorted(glob.glob(os.path.join(inp, "**", "adapters", "*_s*.pt"), recursive=True)) + sorted(glob.glob(os.path.join(out, "adapters", "*_s*.pt"))):
        n = os.path.basename(p)[:-3]
        if re.fullmatch(r"[A-Z0-9]+_s\d+", n):
            assert n not in A or sha(A[n]) == sha(p), f"STOP: two different {n} adapters attached: {A[n]} and {p}"
            A.setdefault(n, p)
    RB.write_json(os.path.join(out, "adapters.json"), A)
    miss = [a for a in ARMS if a not in A]
    log(f"ADAPTERS found: {A or 'none'} | to be retrained here (about 65 min each on one GPU): {miss or 'none'}")


# ---------------------------------------------------------------------------------------------------------------- jobs
def arm_list(A):
    return ["U"] + list(ARMS) + sorted(a for a in A if a not in ARMS)


def job_list(I, cfg):
    A = arm_list(cfg["ADAPTERS"]); T = A[1:]
    train = [a for a in T if a not in cfg["ADAPTERS"]]
    J = [f"GET__{a}" for a in train] + [f"GET__{a}" for a in T if a not in train]
    J += [f"{r}__{a}" for r in PRIMARY[:3] for a in A] + [f"NOTET__{a}" for a in A] + ["GSMS__U", "GSMS__NTOOL_s201", "OFF__NTOOL_s201"]
    return J + [f"{r}__{a}" for r in PRIMARY[3:] + SECONDARY[1:] for a in A]


def deps(job, I, cfg):
    r, a = job.split("__")
    return [] if r == "GET" or a == "U" else [f"GET__{a}"]


def adapter_path(out, a, cfg):
    p = os.path.join(out, "adapters", a + ".pt")
    return p if os.path.exists(p) else cfg["ADAPTERS"].get(a)


def load_arm(M, a, out, cfg):
    M.reset()
    if a == "U":
        return
    p = adapter_path(out, a, cfg); sd = M.torch.load(p, map_location="cpu"); cur = {n: q for n, q in M.m.named_parameters() if n in M.init}
    assert set(sd) == set(cur), f"STOP: {p}: {len(set(sd) ^ set(cur))} adapter tensors do not match the model's names"
    assert all(sd[n].shape == cur[n].shape and bool(M.torch.isfinite(sd[n]).all()) for n in sd), f"STOP: {p}: wrong shape or non-finite values"
    zero = [n for n in sd if float(sd[n].abs().max()) == 0.0]
    assert not zero, f"STOP: {p}: {len(zero)} adapter tensors are all zero (an untrained adapter)"
    M.load_state(p)


def train_arm(M, a, out, cfg, log, info):
    """run23.run_job's training branch, same examples, steps and training seed; stops if the example counts differ from run 23's"""
    arm, s = a.split("_s"); F = jload(os.path.join(out, "filed", a + ".json")); I = jload(os.path.join(out, "items23.json"))
    en = R23.notes_examples(arm, out, I)
    ex = en + R23.v2_pool_examples(arm, I["pools"][s], jload(os.path.join(out, "labels", f"L22_s{s}.json")))
    steps, tseed = cfg["NOTES_STEPS"], 1000 * int(s) + 30 + R23.ARM_SEED23[arm]
    got = dict(n_examples=len(ex), n_notes=len(en), steps=steps, train_seed=tseed)
    assert all(got[k] == F[k] for k in got), f"STOP: retraining {a} would differ from run 23: {got} vs { {k: F[k] for k in got} }"
    M.reset(); t0 = time.time(); log(f"  GET__{a}: no saved adapter, retraining: {got}")
    sk = M.train([M.fast_example(d, v, hint=False) for d, v in ex], steps, tseed, cfg["LR"], cfg["BATCH"], log)
    M.save_state(os.path.join(out, "adapters", a + ".pt"))
    info.update(got, skipped_steps=sk, train_minutes=round((time.time() - t0) / 60, 1))


def get_arm(M, a, out, I, cfg, log, info):
    own = os.path.exists(os.path.join(out, "adapters", a + ".pt"))          # saved by this run (a rerun after a stop)
    info["source"] = "retrained in run 26" if own or a not in cfg["ADAPTERS"] else "saved adapter"
    if adapter_path(out, a, cfg) is None:
        train_arm(M, a, out, cfg, log, info)
    load_arm(M, a, out, cfg)
    rows, _ = R22B.timed_fast(M, I["confirm"], cfg, log); by = {d["id"]: d for d in I["confirm"]}
    right = lambda i, t: AX.classify(by[i], t, "FAST")["cls"] == "right"
    info.update(confirm_right=sum(right(x["id"], x["text"]) for x in rows) / len(rows))
    fp = os.path.join(out, "filed", a + ".json")
    if os.path.exists(fp):
        F = jload(fp)["confirm"]
        info.update(same_as_filed=sum(x["text"] == F[x["id"]] for x in rows) / len(rows), filed_right=sum(right(x["id"], F[x["id"]]) for x in rows) / len(rows))
        log(f"  GET__{a}: {info['source']} | same answer as filed {info['same_as_filed']:.3f} | right {info['confirm_right']:.3f} (filed {info['filed_right']:.3f})")
        assert info["source"] != "saved adapter" or info["same_as_filed"] >= SAME_MIN, f"STOP: the saved adapter {a} does not reproduce its filed answers"
    return rows


def chat(M, text, think):
    return M.tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True, enable_thinking=think)


def next_scores(M, prompts, bs):
    """float32 next-token scores after each prompt [n, vocab], on the CPU"""
    torch = M.torch; out = []
    M.tok.padding_side = "left"
    for k in range(0, len(prompts), bs):
        enc = M.tok(prompts[k:k + bs], return_tensors="pt", padding=True, add_special_tokens=False).to(M.dev)
        pos = (enc["attention_mask"].cumsum(-1) - 1).clamp(min=0)
        with torch.no_grad():
            out.append(M.m(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"], position_ids=pos, logits_to_keep=1, use_cache=False).logits[:, -1].float().cpu())
    return torch.cat(out)


def letter_ids(tok, smoke=False):
    ids = [tok(" " + a, add_special_tokens=False)["input_ids"] for a in "ABCD"]
    assert smoke or all(len(i) == 1 for i in ids), f"STOP: ' A' to ' D' are not one token each: {ids}"      # the tiny test tokenizer splits them
    return [i[-1] for i in ids]


def choice(M, items, cfg):
    ids = letter_ids(M.tok, cfg.get("SMOKE"))
    S = next_scores(M, [chat(M, mmlu_text(d), False) + RB.PREFILL for d in items], cfg["BS_CHOICE"])[:, ids]
    return [dict(id=d["id"], pick="ABCD"[int(s.argmax())], scores=[round(float(x), 3) for x in s]) for d, s in zip(items, S)]


def off_read(M, a, out, I, cfg, log, info):
    """the adapter loaded but switched off, against the untouched model: same scores, same text?"""
    G = [M.prompt(d, True, hint=False) for d in I["gsm"]][:N_OFF]
    P = [M.prompt(d, True, hint=False) for d in I["gsm"][:32]] + [chat(M, mmlu_text(d), False) for d in I["mmlu"][:32]]
    think = lambda: RD.think26(M, G, cfg["THINK"], cfg["ANS"], cfg["BS_THINK"], None, log)
    load_arm(M, a, out, cfg); on = next_scores(M, P, cfg["BS_CHOICE"])
    with M.m.disable_adapter():
        s_off, t_off = next_scores(M, P, cfg["BS_CHOICE"]), think()
    M.reset(); s_u, t_u = next_scores(M, P, cfg["BS_CHOICE"]), think()
    full = lambda x: x["trace"] + "</think>" + x["text"]
    info.update(n_prompts=len(P), max_score_gap_off_vs_untouched=float((s_off - s_u).abs().max()), max_score_gap_on_vs_untouched=float((on - s_u).abs().max()),
                n_texts=len(G), same_text=sum(full(x) == full(y) for x, y in zip(t_off, t_u)))
    return [dict(id=d["id"], off=full(x), untouched=full(y)) for d, x, y in zip(I["gsm"], t_off, t_u)]


def read(M, r, I, cfg, log):
    th = lambda its, P, budget, sample=None: [dict(x, id=d["id"]) for d, x in zip(its, RD.think26(M, P, budget, cfg["ANS"], cfg["BS_THINK"], sample, log))]
    fa = lambda its, P, mx, bs=cfg["BS_FAST"]: [dict(id=d["id"], text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, RD.generate26(M, P, mx, bs, None, log))]
    G, X = I["gsm"], I["mmlu"]
    if r in ("GSMT", "GSMS"):
        its = G if r == "GSMT" else G[:N_SAMPLED]
        return th(its, [M.prompt(d, True, hint=False) for d in its], cfg["THINK"], SAMPLE if r == "GSMS" else None)
    if r == "NOTET":
        pre = B.sheet_text(RB.sheet()) + "\n\nQuestion: "
        return th(I["dev"], [M.prompt(dict(d, q=pre + d["q"]), True, hint=False) for d in I["dev"]], cfg["THINK_NOTES"])
    if r == "MMLUT":
        its = [d for d in X if d["think"]]
        return th(its, [chat(M, mmlu_text(d), True) for d in its], cfg["THINK"])
    if r == "GSMW":
        return fa(G, [chat(M, d["q"] + STEP, False) for d in G], cfg["GSM_FAST"])
    if r == "GSMP":
        return fa(G, [M.prompt(d, False, hint=False) for d in G], cfg["GSM_FAST"])
    if r == "MMLUF":
        return fa(X, [chat(M, mmlu_text(d), False) for d in X], cfg["MMLU_FAST"])
    if r == "IFE":
        return fa(I["ife"], [chat(M, d["q"], False) for d in I["ife"]], cfg["IFE_FAST"], cfg["BS_IFE"])
    if r == "MMLUC":
        return choice(M, X, cfg)
    assert r == "FACTS", r
    return R22B.timed_fast(M, I["facts"], cfg, log)[0]


def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); r, a = job.split("__"); info = dict(job=job, read=r, arm=a, freeze26=freeze_hash(HERE))
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    try:
        if r == "GET":
            rows = get_arm(M, a, out, I, cfg, log, info)
        elif r == "OFF":
            rows = off_read(M, a, out, I, cfg, log, info)
        else:
            load_arm(M, a, out, cfg); rows = read(M, r, I, cfg, log)
    except Exception:
        if (r == "GET" or r in PRIMARY) and (a == "U" or a in ARMS):
            raise
        rows = []; info["failed"] = traceback.format_exc()[-2000:]       # a secondary read or a further arm must not stop the run: reported
        log(f"  {job} FAILED, the run goes on without it:\n{info['failed']}")
    info.update(rows=rows, minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min ({len(rows)} rows)")


def install(out):
    cfg = jload(os.path.join(out, "config.json")); cfg["ADAPTERS"] = jload(os.path.join(out, "adapters.json"))
    for a in list(cfg["ADAPTERS"]):                      # an adapter this run trained itself: its GET job comes first again on a resume
        if a in ARMS and cfg["ADAPTERS"][a].startswith(os.path.join(out, "adapters")):
            del cfg["ADAPTERS"][a]
    RB.job_list, RB.deps, RB.run_job = job_list, deps, run_job
    RB.load_items = lambda o: jload(os.path.join(o, "items26.json"))
    return cfg


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "adapters", "verify", "run"])
    for x in ("--ref23", "--mmlu", "--ifeval", "--inp"):
        ap.add_argument(x)
    ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        return prepare(a.out, a.ref23, a.mmlu, a.ifeval, log)
    if a.cmd == "adapters":
        return find_adapters(a.out, a.inp, log)
    cfg = install(a.out)
    if a.cmd == "run":
        return RB.worker(a.out, a.worker, cfg, log)
    fz = freeze_hash(); log(f"VERIFY 26 frozen files' hash {fz} | expected {cfg.get('FREEZE_26')}")
    assert cfg.get("FREEZE_26") in (None, fz), "STOP: frozen files differ"
    CK.unit(); I = RB.load_items(a.out); I23 = jload(os.path.join(a.out, "items23.json"))
    tr = {d["q"] for P in I23["pools"].values() for d in P} | {d["q"] for d in I23["train"]}
    assert not tr & {d["q"] for k in ("gsm", "dev", "confirm", "facts") for d in I[k]}, "STOP: a question read here was trained on"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze26") != fz]
    assert not old, f"STOP: earlier results were made by other files (resume with the same notebook only): {old}"
    from transformers import AutoTokenizer
    letter_ids(AutoTokenizer.from_pretrained(cfg["MODEL_ID"], revision=cfg["MODEL_REV"]), cfg.get("SMOKE"))
    log(f"VERIFY ok | saved adapters used: {sorted(cfg['ADAPTERS'])} | jobs {len(RB.job_list(I, cfg))}: {RB.job_list(I, cfg)}")


if __name__ == "__main__":
    main()
