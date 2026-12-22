# run25.py — run 25 (../DESIGN25.md): run 23's REVERT on notes again, with the untouched model's own finished and right thinking mixed in
# (run 10b's thinking replay). Nothing has to be attached: run 23's filed labels, questions and answers travel in data25.b64.
#   REPa, REPb     the untouched model thinks about 1,200 GSM8K training questions (two halves); kept traces = the replay set
#   NREP_s*        run 23's NTOOL (same examples, 5,448 steps, same rate) + 2,724 thinking-replay steps; fast reads; adapter saved
#   UT             the untouched model: all of run 25's reads
#   T_NREP_s*      the thinking reads of a trained arm (loads its adapter)
#   NLOW_s201      NTOOL without replay at learning rate 2e-5 (descriptive), and T_NLOW_s201
#   NCLEAN_s*      NTOOL without replay, on fewer and cleaner labels (thinking's last number, checker filter); fast reads only
#   python run25.py prepare --out OUT --gsm <folder with train.parquet> ;  verify --out OUT ;  run --out OUT --worker K
import argparse, base64, glob, hashlib, json, lzma, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import bank20 as BK
import bank20b as B
import check20b as CK
import arith
import qmodel as Q
import reads26 as RD

FROZEN25 = RB.FROZEN + ("arith.py", "data25.b64", "reads26.py", "run25.py", "analysis_x25.py")
CFG = dict(RUN="25", MODEL="qwen3-1.7b", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e", DTYPE="fp16", LORA_R=32, LORA_ALPHA=64,
           MAX_TRAIN_TOK=1024, WARMUP_STEPS=20, GRAD_CLIP=1.0, GRAD_CKPT=True, LR=1e-4, LR_LOW=2e-5, BATCH=4, BATCH_REPLAY=2, GEN_BATCH=16, THINK_BATCH=16,
           FAST_READ_BATCH=16, FAST_PREFILL_MAX=16, FAST_FREE_MAX=512, THINK_MAX=1024, THINK_REPLAY=1024, THINK_GSM=2048, THINK_NOTES=1024, ANSWER_MAX=512, ANS_MAX=48,
           SEEDS=["201", "202", "203"], STEPS=5448, REPLAY_RATIO=0.5, N_REPLAY_Q=1200, REPLAY_SEED=2025, MIN_REPLAY=300, SESSION_H=11.4, SMOKE=False, FREEZE_25=None)
HOURS = dict(REP=1.6, NREP=3.6, UT=1.9, T=1.9, NLOW=1.7, NCLEAN=1.7)       # generous: a job starts only if it should end inside the session


def jload(p):
    return json.load(open(p))


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN25:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def load_data(d=HERE):
    return json.loads(lzma.decompress(base64.b85decode(open(os.path.join(d, "data25.b64")).read().replace("\n", ""))))


def kind_of(job):
    return "REP" if job.startswith("REP") else "T" if job.startswith("T_") else job.split("_")[0]


def job_list(I, cfg):
    S = cfg["SEEDS"]; f = S[0]
    return (["REPa", "REPb"] + [f"NREP_s{s}" for s in S] + ["UT"] + [f"T_NREP_s{s}" for s in S] + [f"NLOW_s{f}", f"T_NLOW_s{f}"] + [f"NCLEAN_s{s}" for s in S])


def deps(job, I, cfg):
    return ["REPa", "REPb"] if job.startswith("NREP") else [job[2:]] if job.startswith("T_") else []


# ---------------------------------------------------------------------------------------------------------------- items
def other_facts():
    """run 20's 200 applied questions on the 10 sheet facts that no repair in runs 22-25 trained on"""
    S = BK.load_sheet(); fam = {e["key"]: e["family"] for e in S["entries"]}
    return [d for d in BK.make(S) if d["kind"] == "applied" and fam[d["fact"]] != "mme"]


def make_items(gsm_dir, cfg):
    D = load_data(); rows = RB.gsm_rows(os.path.join(gsm_dir, "train.parquet"))
    used = {" ".join(d["q"].split()) for v in D["pools"].values() for d, _ in v} | {" ".join(d["q"].split()) for d in D["eval22"]}
    rows = [r for r in rows if " ".join(r["q"].split()) not in used]
    pick = sorted(random.Random(cfg["REPLAY_SEED"]).sample(range(len(rows)), cfg["N_REPLAY_Q"]))
    return [dict(id=f"R25_{rows[i]['row']:05d}", q=rows[i]["q"], gold=rows[i]["gold"], kind="gsm") for i in pick]


def load_items(out):
    I = load_data(); I["replay_q"] = jload(os.path.join(out, "replay_q.json")); I["other"] = other_facts()
    I["gsm"] = sorted((d for d in I["eval22"] if d["kind"] == "gsm"), key=lambda d: d["id"])
    return I


def timed(f):
    t = time.time(); r = f(); return r, round(time.time() - t, 1)


def think(M, items, budget, cfg, log):
    """run 26's reader (thinking and answer have separate token budgets), plus the length of the thinking in tokens"""
    R = RD.think26(M, [M.prompt(d, True, hint=False) for d in items], budget, cfg["ANSWER_MAX"], cfg["THINK_BATCH"], None, log)
    return [dict(r, think_tokens=len(M.tok(r["trace"], add_special_tokens=False)["input_ids"]), n_steps=len(arith.steps(r["trace"]))) for r in R]


def small(cfg, its, n=6):
    return its[:n] if cfg.get("SMOKE") else its                       # SMOKE = the local CPU rehearsal only


# ---------------------------------------------------------------------------------------------------------------- replay
def replay_row(M, d, t):
    """run 10b's keep rule: thinking finished, final answer right, at least one written calculation, and question + thinking + answer fit the
    training window WITHOUT cutting (run 10b measured the length after the cut, so its limit never bit)"""
    a = t["answer"]
    n = len(M.tok(M.prompt(d, True, hint=False) + replay_target(d, t["trace"]), add_special_tokens=False)["input_ids"])
    right = a is not None and abs(a - d["gold"]) < 1e-6
    return dict(id=d["id"], trace=t["trace"], closed=t["closed"], right=right, n_steps=t["n_steps"], n_tok=n, think_tokens=t["think_tokens"],
                keep=bool(t["closed"] and right and t["n_steps"] and n <= M.cfg["MAX_TRAIN_TOK"]))


def replay_target(d, trace):
    return f"<think>\n{trace.strip()}\n</think>\n\nThe answer is {Q.fmt(d['gold'])}.<|im_end|>"        # = qmodel.think_example's target


def replay_examples(M, I, cfg, out):
    by = {d["id"]: d for d in I["replay_q"]}; ex = []
    for k in "ab":
        for r in jload(os.path.join(out, "replay", f"REP{k}.json")):
            if r["keep"] or cfg.get("SMOKE"):
                ex.append(M.think_example(by[r["id"]], r["trace"] or "2 + 2 = 4", by[r["id"]]["gold"], hint=False))
    assert cfg.get("SMOKE") or len(ex) >= cfg["MIN_REPLAY"], f"STOP: only {len(ex)} usable thinking examples (< {cfg['MIN_REPLAY']})"
    return ex


# ---------------------------------------------------------------------------------------------------------------- training examples
def fast_examples(arm, s, I):
    """run 23's NTOOL examples in run 23's order: the labelled notes, then the run 22 pool; NCLEAN swaps the notes' labels only"""
    T = {d["id"]: d for d in I["train"]}
    notes = [(T[i], v) for i, v in I["clean" if arm == "NCLEAN" else "filed"]]
    return notes + [(d, v) for d, v in I["pools"][s]], len(notes)


# ---------------------------------------------------------------------------------------------------------------- reads
def fast_reads(M, I, cfg, log, free=True):
    """run 23's fast reads (prefilled, 16 tokens): confirm, dev, run 22's formats + GSM8K; new: the 10 untrained sheet facts, and GSM8K in the
    fast mode's own words (no prefill, 512 tokens)"""
    rows, tm = [], {}; cfg["GEN_BATCH"] = cfg["FAST_READ_BATCH"]
    for name in ("confirm", "dev", "eval22", "other"):
        its = small(cfg, I[name]); txt, sec = timed(lambda: RB.gen_fast(M, its, cfg, log))
        rows += [dict(id=d["id"], set=name, mode="FAST", text=t) for d, t in zip(its, txt)]; tm[name] = dict(n=len(its), seconds=sec, batch=cfg["GEN_BATCH"])
    if not free:
        return rows, tm
    its = small(cfg, I["gsm"])
    g, sec = timed(lambda: RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["FAST_FREE_MAX"], cfg["FAST_READ_BATCH"], None, log))
    rows += [dict(id=d["id"], set="gsm_free", mode="FREE", text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, g)]
    tm["gsm_free"] = dict(n=len(its), seconds=sec, tokens_mean=round(sum(x["n"] for x in g) / len(g), 1))
    return rows, tm


def think_reads(M, I, cfg, log):
    """GSM8K, 200 questions at 2,048 thinking tokens; the 96 dev notes with the sheet in the prompt at 1,024 (the teacher's setting)"""
    pre = B.sheet_text(RB.sheet()) + "\n\nQuestion: "; rows, tm = [], {}
    for name, its, budget in (("think_gsm", small(cfg, I["gsm"]), cfg["THINK_GSM"]), ("think_notes", [dict(d, q=pre + d["q"]) for d in small(cfg, I["dev"])], cfg["THINK_NOTES"])):
        R, sec = timed(lambda: think(M, its, budget, cfg, log))
        rows += [dict(id=d["id"], set=name, mode="THINK", **r) for d, r in zip(its, R)]
        tm[name] = dict(n=len(its), seconds=sec, budget=budget)
    return rows, tm


# ---------------------------------------------------------------------------------------------------------------- jobs
def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); kind = kind_of(job); start = float(os.environ.get("T_START", t0)); el = (t0 - start) / 3600
    info = dict(job=job, arm=kind, seed=job.split("_s")[1] if "_s" in job else None, freeze25=freeze_hash())
    late = el + HOURS[kind] > cfg["SESSION_H"]; dep = [j for j in deps(job, I, cfg) if jload(RB.res_path(out, j)).get("skipped")]
    if late or dep:                                    # the session ends at 12 h: finish cleanly; a rerun with this version attached makes it up
        RB.write_json(RB.res_path(out, job), dict(info, skipped="NO TIME LEFT" if late else f"{dep[0]} was skipped", rows=[], minutes=0.0))
        log(f"  {job}: skipped ({'no time left' if late else dep[0] + ' was skipped'}; {el:.1f} h since the start)"); return
    M.reset()
    if kind == "REP":
        its = small(cfg, I["replay_q"][0 if job == "REPa" else 1::2], 4)
        R = think(M, its, cfg["THINK_REPLAY"], cfg, log)
        X = [replay_row(M, d, r) for d, r in zip(its, R)]; RB.write_json(os.path.join(out, "replay", job + ".json"), X)
        info.update(rows=[], replay={k: sum(bool(x[k]) for x in X) for k in ("closed", "right", "keep")} | dict(n=len(X)))
        log(f"  {job}: {info['replay']}")
    elif kind in ("UT", "T"):
        rows, tm = ([], {})
        if kind == "T":
            info.update(arm=job.split("_")[1]); load_adapter(M, os.path.join(out, "adapters", job[2:] + ".pt"))
        else:
            rows, tm = fast_reads(M, I, cfg, log)
        r, t = think_reads(M, I, cfg, log); info.update(rows=rows + r, timing=dict(tm, **t))
    else:
        s = info["seed"]; ex, nn = fast_examples(kind, s, I); E = [M.fast_example(d, v, hint=False) for d, v in ex]; mix = None
        if kind == "NREP":
            rex = replay_examples(M, I, cfg, out); mix = (rex, round(cfg["STEPS"] * cfg["REPLAY_RATIO"]), cfg["BATCH_REPLAY"])
        lr, seed = cfg["LR_LOW"] if kind == "NLOW" else cfg["LR"], 1000 * int(s) + 31                                            # run 23's NTOOL seed
        log(f"  {job}: {len(E)} fast examples ({nn} notes) x {cfg['STEPS']} steps at {lr}" + (f" + {mix[1]} thinking-replay steps on {len(rex)} traces" if mix else ""))
        sk, sec = timed(lambda: M.train(E, cfg["STEPS"], seed, lr, cfg["BATCH"], log, mix=mix))
        M.save_state(os.path.join(out, "adapters", job + ".pt"))
        rows, tm = fast_reads(M, I, cfg, log, free=kind != "NCLEAN")      # NCLEAN is about the notes only
        info.update(rows=rows, timing=tm, n_examples=len(E), n_notes=nn, steps=cfg["STEPS"], replay_steps=mix[1] if mix else 0, n_replay=len(mix[0]) if mix else 0,
                    lr=lr, train_seed=seed, skipped_steps=sk, train_minutes=round(sec / 60, 1))
    info["minutes"] = (time.time() - t0) / 60; RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min | {info.get('timing', '')}")


def load_adapter(M, path):
    sd = M.torch.load(path, map_location="cpu"); assert set(sd) == set(M.init), f"STOP: {path} does not fit the model"
    M.load_state(path)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True); ap.add_argument("--gsm"); ap.add_argument("--worker", type=int, default=0); a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cp = os.path.join(a.out, "config.json")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        X = make_items(a.gsm, CFG); RB.write_json(os.path.join(a.out, "replay_q.json"), X); RB.write_json(cp, dict(CFG))
        log(f"PREPARE 25 ok | {len(X)} replay questions (hash {RB.jhash(X)[:12]}) | jobs {job_list(None, CFG)}"); return
    cfg = jload(cp); I = load_items(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 25 frozen files' hash {fz} | expected {cfg.get('FREEZE_25')}"); assert cfg.get("FREEZE_25") in (None, fz), "STOP: frozen files differ"
        CK.unit(); n = {k: len(I[k]) for k in ("confirm", "dev", "eval22", "gsm", "other", "replay_q", "filed", "clean")}
        assert n == dict(confirm=144, dev=96, eval22=328, gsm=200, other=200, replay_q=cfg["N_REPLAY_Q"], filed=852, clean=738), f"STOP: {n}"
        assert all(len(fast_examples("NREP", s, I)[0]) == I["n_train"][s] for s in cfg["SEEDS"]), "STOP: not run 23's examples"
        trained = {d["fact"] for d in I["train"]}; assert not trained & {d["fact"] for d in I["other"]}
        ev = {" ".join(d["q"].split()) for d in I["gsm"]}; assert not ev & {" ".join(d["q"].split()) for d in I["replay_q"]}, "STOP: a replay question is also an eval question"
        old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze25") != fz]; assert not old, f"STOP: results of other files: {old}"
        log(f"VERIFY ok | {n}"); return
    RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
