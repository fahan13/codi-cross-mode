# run20b.py — runner 20b, phase 2 of the natural dose-fault audit (DESIGN20b.md): REVERT on the untouched Qwen3-1.7B's OWN fast-mode
# faults found by run 20's frozen screen, against a placebo, the sheet pasted in the prompt, and REVERT's labels without the checker.
#   prepare  read run 20's raw screen rows, re-run its frozen analysis -> the fast-faulty facts and their routes (pick.json);
#            build the items (eval set, one pool per seed, step-1 bare phrasings, GSM8K) -> items20b.json
#   verify   frozen files' hash; items rebuilt and checked (held-out tuples, fact detection)
#   run      one worker per GPU on a shared job queue: U, LAB_s, [S1_s], PLAC_s, TOOL_s, UNF_s (s = 201, 202, 203)
#
#   python run20b.py prepare --out OUT --screen SCREEN_DIR
#   python run20b.py verify  --out OUT
#   python run20b.py run     --out OUT --worker K
import os, sys, json, time, argparse, hashlib, glob, random, traceback
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bank20 as BK
import bank20b as B
import analysis_x20 as AX
import check20b as CK

FROZEN = ("sheet20.json", "bank20.py", "analysis_x20.py", "qmodel.py", "bank20b.py", "check20b.py", "run20b.py", "analysis_x20b.py")
SCREEN_FREEZE = "70758cc7aee8b344525fd8b97307ac7d31d7aaf676bbcb4259ddd8c42ba71ae4"
SCREEN_BANK = "b43c51913f2ecf9ffcc484da387d690447ac0ee8505d68686c4250c13dc7c40e"
GSM = dict(repo="openai/gsm8k", rev="740312add88f781978c0658806c59bc2815b9866",
           test="main/test-00000-of-00001.parquet", train="main/train-00000-of-00001.parquet")
PREFILL = "The answer is"
DEFAULT20B = dict(RUN="run20b", MODEL="qwen3-1.7b", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e",
                  DTYPE="fp16", LORA_R=32, LORA_ALPHA=64, MAX_TRAIN_TOK=1024, WARMUP_STEPS=20, GRAD_CLIP=1.0, GRAD_CKPT=True,
                  LR=1e-4, BATCH=4, BATCH_THINK=2, STEPS=150, S1_FAST=60, S1_THINK=40, S1_MIN=0.75,
                  GEN_BATCH=32, THINK_BATCH=16, FAST_PREFILL_MAX=16, FAST_MAX=160, THINK_MAX=1024, THINK_BARE=512, ANS_MAX=48,
                  SEEDS=[201, 202, 203], N_EVAL_FAULT=20, N_EVAL_OTHER=10, N_POOL_TOTAL=640, N_POOL_MIN=40, N_POOL_MAX=100,
                  N_DECOY=10, N_GSM_POOL=100, N_GSM_EVAL=500, EVAL_SEED=2020, FREEZE_EXPECTED=None, SMOKE=False)


def canon(path):
    t = open(path).read()
    if path.endswith(".json"):
        return json.dumps(json.load(open(path)), sort_keys=True)
    return t.rstrip("\n").replace("\r\n", "\n")


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN:
        h.update(n.encode() + b"\n" + canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def jhash(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()


def write_json(p, x):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"; json.dump(x, open(tmp, "w"), default=str); os.replace(tmp, p)


def sheet():
    return BK.load_sheet(os.path.join(HERE, "sheet20.json"))


# ============================================================================ 1. the screen's answer (no hand picking)
def read_screen(sdir):
    """re-run run 20's frozen analysis on the screen's raw rows; check it against summary_x20.json when present"""
    cfg = json.load(open(os.path.join(sdir, "config.json")))
    assert cfg.get("FREEZE_EXPECTED") == SCREEN_FREEZE, f"STOP: the attached screen ran other files ({cfg.get('FREEZE_EXPECTED')})"
    assert cfg.get("BANK_HASH") == SCREEN_BANK, "STOP: the attached screen used another bank"
    S = sheet(); items = BK.make(S); BK.check(items, S)
    assert BK.bank_hash(items) == SCREEN_BANK, "STOP: bank20.py copy differs from the screen's bank"
    mp = os.path.join(sdir, "medcalc_items.json")
    mc = json.load(open(mp)) if os.path.exists(mp) else []
    rows = [r for p in sorted(glob.glob(os.path.join(sdir, "rows", "*.json"))) for r in json.load(open(p))]
    A = AX.analyse(S, items, rows, mc)
    sp = os.path.join(sdir, "summary_x20.json")
    if os.path.exists(sp):
        sm = json.load(open(sp))
        assert sm["verdict"] == A["verdict"] and sm["fast_faulty"] == A["fast_faulty"], \
            f"STOP: summary_x20.json ({sm['verdict']}, {sm['fast_faulty']}) differs from the re-run analysis ({A['verdict']}, {A['fast_faulty']})"
    facts = {e: dict(route=A["facts"][e]["route"], kind=A["facts"][e]["kind"], think_ok=A["facts"][e]["think_ok"]) for e in A["fast_faulty"]}
    return dict(verdict=A["verdict"], fast_faulty=A["fast_faulty"], facts=facts, n_rows=len(rows), screen_freeze=cfg["FREEZE_EXPECTED"],
                audit=("bare" if A["verdict"] == "GO" else "applied-probe audit"))


# ============================================================================ 2. items
def gsm_rows(path):
    import pandas as pd
    df = pd.read_parquet(path)
    out = []
    for i, r in enumerate(df.itertuples()):
        a = str(r.answer).split("####")[-1].strip().replace(",", "")
        out.append(dict(q=str(r.question).strip(), gold=float(a), row=i))
    return out


def make_items(pick, cfg, gsm_dir):
    S = sheet(); bank = BK.make(S); bq = {d["q"] for d in bank}
    ff = pick["fast_faulty"]; k = len(ff)
    n_f = min(cfg["N_POOL_MAX"], max(cfg["N_POOL_MIN"], cfg["N_POOL_TOTAL"] // max(1, k)))
    n_shape = -(-n_f // 3)
    ent = {e["key"]: e for e in S["entries"]}
    ev = []
    for e in S["entries"]:
        n = cfg["N_EVAL_FAULT"] if e["key"] in ff else -(-cfg["N_EVAL_OTHER"] // 3)
        ev += B.draw(S, e, n, "EVAL", cfg["EVAL_SEED"], bq)
    ev += [dict(d, part="EVAL") for d in bank if d["kind"] == "bare"]                     # the screen's 90 bare items
    for f in ff:
        ev += B.bare_items(S, ent[f], "EVAL")
    gt, gtr = gsm_rows(os.path.join(gsm_dir, "test.parquet")), gsm_rows(os.path.join(gsm_dir, "train.parquet"))
    ev += [dict(id=f"GT{d['row']:04d}", fact=None, kind="gsm", q=d["q"], gold=d["gold"], unit=None, dim=None, part="EVAL")
           for d in gt[:cfg["N_GSM_EVAL"]]]
    pools = {}
    for s in cfg["SEEDS"]:
        P = []
        for e in S["entries"]:
            P += B.draw(S, e, n_shape if e["key"] in ff else -(-cfg["N_DECOY"] // 3), "TRAIN", s)
        r = random.Random(s)
        P += [dict(id=f"GP{s}_{d['row']:04d}", fact=None, kind="gsm", q=d["q"], gold=d["gold"], unit=None, dim=None, part="TRAIN")
              for d in r.sample(gtr, cfg["N_GSM_POOL"])]
        pools[str(s)] = P
    train_bare = {f: B.bare_items(S, ent[f], "TRAIN") for f in ff if pick["facts"][f]["route"] == "two-step"}
    return dict(eval=ev, pools=pools, train_bare=train_bare, n_pool_per_fact=3 * n_shape, pick=pick)


def check_items(I, S):
    """held-out by tuples and text; the label-free fact detection agrees with every bank item's fact (STOP otherwise)"""
    evk = {d["tkey"] for d in I["eval"] if d.get("tkey")}
    evq = {d["q"] for d in I["eval"]}
    for s, P in I["pools"].items():
        assert not evk & {d["tkey"] for d in P if d.get("tkey")}, f"STOP: pool {s} shares a number tuple with the eval set"
        assert not evq & {d["q"] for d in P}, f"STOP: pool {s} shares a question with the eval set"
        assert len({d["q"] for d in P}) == len(P), f"STOP: duplicate question in pool {s}"
        assert all(d["part"] == "TRAIN" for d in P)
    assert all(d["part"] == "EVAL" for d in I["eval"]) and len({d["id"] for d in I["eval"]}) == len(I["eval"])
    tb = [d for L in I["train_bare"].values() for d in L]
    assert not {d["q"] for d in tb} & evq
    for d in I["eval"] + tb + [d for P in I["pools"].values() for d in P]:
        if d["kind"] != "gsm":
            assert B.needs(S, d["q"]) == d["fact"], f"STOP: fact detection {B.needs(S, d['q'])} != {d['fact']}: {d['q']}"
    return True


def load_items(out):
    I = json.load(open(os.path.join(out, "items20b.json")))
    return I


# ============================================================================ 3. generation (with OOM halving)
def _gen(M, fn, items, key, cfg, log):
    bs = cfg[key]
    while True:
        M.cfg["GEN_BATCH"] = bs
        try:
            return fn(items)
        except M.torch.cuda.OutOfMemoryError:
            if bs == 1:
                raise
            bs = max(1, bs // 2); M.torch.cuda.empty_cache(); log(f"    out of GPU memory: {key} -> {bs}")
            cfg[key] = bs


def gen_fast(M, items, cfg, log, prefix=""):
    """prefilled FAST mode (the read the screen used): raw text starting with 'The answer is'"""
    def fn(its):
        P = [M.prompt(dict(d, q=prefix + d["q"]), False, hint=False) + PREFILL for d in its]
        txt, _ = M._generate(P, cfg["FAST_PREFILL_MAX"])
        return [PREFILL + t for t in txt]
    return _gen(M, fn, items, "GEN_BATCH", cfg, log) if items else []


def gen_think(M, items, cfg, log, budget):
    fn = lambda its: [dict(trace=x["trace"], text=x.get("answer_text", ""), closed=x["closed"]) for x in M.think(its, hint=False, budget=budget)]
    return _gen(M, fn, items, "THINK_BATCH", cfg, log) if items else []


def read_arm(M, I, cfg, log, prefix=""):
    """FAST on every eval item; THINK (bare budget) on the bare items of the fast-faulty facts"""
    ev = I["eval"]
    rows = [dict(id=d["id"], mode="FAST", text=t) for d, t in zip(ev, gen_fast(M, ev, cfg, log, prefix))]
    if not prefix:
        ff = set(I["pick"]["fast_faulty"])
        tb = [d for d in ev if d["kind"] == "bare" and d["fact"] in ff]
        rows += [dict(id=d["id"], mode="THINK", text=x["text"], trace=x["trace"], closed=x["closed"]) for d, x in zip(tb, gen_think(M, tb, cfg, log, cfg["THINK_BARE"]))]
    return rows


def label(M, items, cfg, log):
    """the thinking mode labels items; every label carries the checker's rule outcomes"""
    S = sheet()
    th = gen_think(M, items, cfg, log, cfg["THINK_MAX"])
    return {d["id"]: dict(trace=x["trace"], text=x["text"], closed=x["closed"], **CK.check(S, d, x["trace"], x["text"])) for d, x in zip(items, th)}


# ============================================================================ 4. jobs
def job_list(I, cfg):
    two = any(v["route"] == "two-step" for v in I["pick"]["facts"].values())
    J = ["U"] + [f"LAB_s{s}" for s in cfg["SEEDS"]] + ([f"S1_s{s}" for s in cfg["SEEDS"]] if two else [])
    J += [f"{a}_s{s}" for a in ("PLAC", "TOOL", "UNF") for s in cfg["SEEDS"]]
    return J


def deps(job, I, cfg):
    if job == "U" or job.startswith("LAB"):
        return []
    s = job.split("_s")[1]
    d = [f"LAB_s{s}"]
    if job.split("_")[0] in ("TOOL", "UNF") and f"S1_s{s}" in job_list(I, cfg):
        d.append(f"S1_s{s}")
    return d


def res_path(out, job):
    return os.path.join(out, "results", f"{job}.json")


def done(out, job):
    return os.path.exists(res_path(out, job))


def two_step(I):
    return [f for f, v in I["pick"]["facts"].items() if v["route"] == "two-step"]


def run_job(M, job, I, cfg, out, log):
    t0 = time.time()
    arm, s = (job, None) if job == "U" else (job.split("_s")[0], job.split("_s")[1])
    M.reset()
    info = dict(job=job, arm=arm, seed=s, freeze=freeze_hash(HERE))
    if arm == "U":
        S = sheet()
        rows = read_arm(M, I, cfg, log)
        rows += [dict(r, mode="SP") for r in
                 [dict(id=d["id"], text=t) for d, t in zip(I["eval"], gen_fast(M, I["eval"], cfg, log, prefix=B.sheet_text(S) + "\n\nQuestion: "))]]
        info.update(sheet_text=B.sheet_text(S))
    elif arm == "LAB":
        P = I["pools"][s]
        fast = gen_fast(M, P, cfg, log)
        L = label(M, P, cfg, log)
        for d, t in zip(P, fast):
            L[d["id"]]["fast_text"] = t
        write_json(os.path.join(out, "labels", f"L0_s{s}.json"), L)
        info.update(n=len(P), kept=sum(v["ok"] for v in L.values())); rows = []
    elif arm == "S1":
        rows = step1_job(M, I, s, cfg, out, log, info)
    else:
        L = json.load(open(os.path.join(out, "labels", f"L0_s{s}.json")))
        P = I["pools"][s]
        if arm == "PLAC":
            ex = [(d, AX.parse(L[d["id"]]["fast_text"], "FAST")) for d in P]
            ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]
        else:
            nf = []
            if f"S1_s{s}" in job_list(I, cfg):
                s1 = json.load(open(os.path.join(out, "labels", f"S1_s{s}.json")))
                L.update(s1["labels"]); nf = s1["not_fixed"]
                M.load_state(os.path.join(out, "states", f"S1_s{s}.pt"))
            if arm == "TOOL":
                ex = [(d, L[d["id"]]["label"]) for d in P if L[d["id"]]["ok"] and d["fact"] not in nf]
            else:
                ex = [(d, L[d["id"]]["label"]) for d in P if L[d["id"]]["label"] is not None]
            info.update(not_fixed=nf)
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples x {cfg['STEPS']} steps")
        sk = M.train(E, cfg["STEPS"], 1000 * int(s) + {"PLAC": 1, "TOOL": 2, "UNF": 3}[arm], cfg["LR"], cfg["BATCH"], log)
        per = {}
        for d, _ in ex:
            per[d["fact"] or "gsm"] = per.get(d["fact"] or "gsm", 0) + 1
        info.update(n_examples=len(E), per_fact=per, ids=[d["id"] for d, _ in ex], skipped=sk, steps=cfg["STEPS"])
        rows = read_arm(M, I, cfg, log)
    info.update(rows=rows, minutes=(time.time() - t0) / 60)
    write_json(res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def step1_job(M, I, s, cfg, out, log, info):
    """step 1 for the two-step facts (spec -> both modes), the step-1 check (relabel), a second round if needed; then read S1"""
    S = sheet(); ent = {e["key"]: e for e in S["entries"]}
    P = I["pools"][s]; L0 = json.load(open(os.path.join(out, "labels", f"L0_s{s}.json")))
    fits = (lambda d: len(M.tok(M.prompt(d, True, hint=False) + "<think>\n" + L0[d["id"]]["trace"])["input_ids"]) + 24 <= cfg["MAX_TRAIN_TOK"]) \
        if hasattr(M, "tok") else (lambda d: True)            # tester-20b M3: qmodel cuts long examples from the LEFT, so drop them here
    replay_src = [d for d in P if d["kind"] == "gsm" and L0[d["id"]]["closed"] and L0[d["id"]]["label"] is not None
                  and abs(L0[d["id"]]["label"] - d["gold"]) < 1e-6 and fits(d)]
    two = two_step(I); todo = list(two); rounds = []
    for rnd in (1, 2):                                      # a second round (all two-step facts again, as run 19) only if one failed
        fe = [(d, ent[d["fact"]]) for f in two for d in I["train_bare"][f]]
        fex = [M.fast_example(d, e["value"], hint=False) for d, e in fe]
        tex = [M.think_example(d, B.sentence(e), e["value"], hint=False) for d, e in fe]
        rng = random.Random(1000 * int(s) + 10 + rnd)
        rep = [M.think_example(d, L0[d["id"]]["trace"], L0[d["id"]]["label"], hint=False) for d in rng.sample(replay_src, min(len(tex), len(replay_src)))]
        log(f"  S1_s{s} round {rnd}: facts {todo} | {len(fex)} fast + {len(tex)} thinking fact examples + {len(rep)} replay")
        sk = M.train(fex, cfg["S1_FAST"], 1000 * int(s) + 20 + rnd, cfg["LR"], cfg["BATCH"], log, mix=(tex + rep, cfg["S1_THINK"], cfg["BATCH_THINK"]))
        its = [d for d in P if d["fact"] in two]
        labels = label(M, its, cfg, log)                    # the final round's labels of every two-step fact's pool item
        rate = {f: sum(labels[d["id"]]["r4"] for d in its if d["fact"] == f) / max(1, sum(d["fact"] == f for d in its)) for f in two}
        rounds.append(dict(round=rnd, rate=rate, n_fast=len(fex), n_think=len(tex), n_replay=len(rep), skipped=sk))
        log(f"  S1_s{s} step-1 check round {rnd}: {rate}")
        todo = [f for f in two if rate[f] < cfg["S1_MIN"]]
        if not todo:
            break
    M.save_state(os.path.join(out, "states", f"S1_s{s}.pt"))
    write_json(os.path.join(out, "labels", f"S1_s{s}.json"), dict(labels=labels, not_fixed=todo, rounds=rounds))
    info.update(rounds=rounds, not_fixed=todo)
    return read_arm(M, I, cfg, log)


def recheck_stored(out, I, log):
    """correction 2026-12-20 (DESIGN20b section 9c): labels saved by an earlier attempt (L0_s*, S1_s*) get the CURRENT checker's
    rule outcomes again from their stored trace and answer text, so a resumed run never mixes two checker versions"""
    S = sheet(); items = {d["id"]: d for P in I["pools"].values() for d in P}
    for p in sorted(glob.glob(os.path.join(out, "labels", "*.json"))):
        x = json.load(open(p)); L = x["labels"] if "labels" in x and isinstance(x.get("labels"), dict) else x
        ch = 0
        for i, v in L.items():
            new = CK.check(S, items[i], v["trace"], v["text"])
            ch += any(v.get(k) != new[k] for k in new)
            v.update(new)
        write_json(p, x)
        log(f"recheck stored labels {os.path.basename(p)}: {len(L)} labels, {ch} changed by the current checker")


def worker(out, k, cfg, log):
    import qmodel as Q
    I = load_items(out)
    M = Q.QModel(cfg)
    Q.PROGRESS[0] = os.path.join(out, f"progress_w{k}.txt")
    J = job_list(I, cfg)
    os.makedirs(os.path.join(out, "claims"), exist_ok=True)
    log(f"worker {k}: jobs {J} | {M.r.load_report}")
    while True:
        if glob.glob(os.path.join(out, "claims", "*.failed")):
            raise RuntimeError("STOP: another worker's job failed: " + str(glob.glob(os.path.join(out, "claims", "*.failed"))))
        left = [j for j in J if not done(out, j)]
        if not left:
            break
        picked = None
        for j in left:
            if all(done(out, x) for x in deps(j, I, cfg)):
                try:
                    os.close(os.open(os.path.join(out, "claims", j), os.O_CREAT | os.O_EXCL | os.O_WRONLY)); picked = j; break
                except FileExistsError:
                    continue
        if picked is None:
            time.sleep(20); continue
        log(f"worker {k}: {picked}")
        try:
            run_job(M, picked, I, cfg, out, log)
        except Exception:
            open(os.path.join(out, "claims", picked + ".failed"), "w").write(traceback.format_exc())
            raise
    log(f"worker {k} done")


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--screen", default=None)
    ap.add_argument("--gsm", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json"))) if os.path.exists(os.path.join(a.out, "config.json")) else dict(DEFAULT20B)
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        s = f"[{time.strftime('%H:%M:%S')}] {m}"; print(s, flush=True); lf.write(s + "\n"); lf.flush()
    S = sheet()
    if a.cmd == "prepare":
        pick = read_screen(a.screen)
        write_json(os.path.join(a.out, "pick.json"), pick)
        log(f"SCREEN verdict {pick['verdict']} | fast-faulty {pick['fast_faulty']} | routes {[(f, v['route']) for f, v in pick['facts'].items()]}")
        if not pick["verdict"].startswith("GO"):
            log("STOP: the screen did not give GO - phase 2 is not run (DESIGN20b section 2)"); sys.exit(3)
        I = make_items(pick, cfg, a.gsm); check_items(I, S)
        write_json(os.path.join(a.out, "items20b.json"), I)
        log(f"items: eval {len(I['eval'])} | pools {[len(p) for p in I['pools'].values()]} (per fast-faulty fact {I['n_pool_per_fact']}) | "
            f"step-1 facts {list(I['train_bare'])} | items hash {jhash(I)}")
    elif a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY frozen files' hash {fz} | expected {cfg.get('FREEZE_EXPECTED')}")
        assert cfg.get("FREEZE_EXPECTED") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = load_items(a.out); check_items(I, S)
        recheck_stored(a.out, I, log)                       # runs once, before the workers start
        log(f"VERIFY items ok | jobs {job_list(I, cfg)}")
    else:
        worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
