# pilot20d.py — run 20d PILOT: a short development run on run 20b's MME/dose facts (one seed, 201). Nothing here is
# confirmatory; it only sets run 20d's settings by rules written before it runs (../DESIGN20d.md section P). Run 20b and 20c
# stay fails. Two questions:
#   Q1 ceiling  does the fast mode, trained on PERFECT (script) labels for longer (150 / 600 / 1200 / 2400 steps), clear
#               run 20b's bars, measured against a placebo trained for the same number of steps? (run 21c: at 150 steps,
#               perfect labels missed the recovery bar, 0.34 < 0.36)
#   Q2 tutor    how often is the written mode right when it reads the sheet in its prompt while it labels (no step 1)?
#               one greedy try vs a 4-sample vote (temperature 0.6), on 20 pool questions per fast-faulty fact
# Everything else is run 20b's frozen code (byte copies): items, sheet, checker, model, training loop, analysis measures.
# Input: the FINISHED run 20b Kaggle version (its items20b.json, pick.json, config.json, summary_x20b.json).
#   python pilot20d.py prepare --out OUT --ref20b <run 20b output folder>
#   python pilot20d.py verify  --out OUT
#   python pilot20d.py run     --out OUT --worker K
import argparse, json, os, random, sys, time, hashlib, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import check20b as CK
import bank20b as B
import analysis_x20 as AX

FROZEN_P = RB.FROZEN + ("pilot20d.py", "analysis_x20dp.py")
BUDGETS = (150, 600, 1200, 2400)            # training steps (batch 4); 150 = run 20b / 21c
K_SAMPLES = 4                               # tutor samples for the vote
SAMPLING = dict(temperature=0.6, top_p=0.95, top_k=20)   # Qwen3's recommended thinking-mode sampling
N_TUTOR_PER_FACT = 20
SEED = "201"                                # run 20b's first seed: its pool and the shared eval set
TUTOR_RNG = 2041


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN_P:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def job_list(I=None, cfg=None):
    return (["U", "F0"] + [f"KEY_{b}" for b in BUDGETS] + [f"PLAC_{b}" for b in BUDGETS] + ["TG"] + [f"TS{k}" for k in range(1, K_SAMPLES + 1)])


def deps(job, I=None, cfg=None):
    return ["F0"] if job.startswith("PLAC_") else []


def tutor_items(I, smoke=False):
    """20 applied pool questions per fast-faulty fact (seed 201's pool), drawn with a fixed rng; ids sorted (local CPU test: 2)"""
    rng = random.Random(TUTOR_RNG); P = I["pools"][SEED]; out = []; n = 2 if smoke else N_TUTOR_PER_FACT
    for f in sorted(I["pick"]["fast_faulty"]):
        ids = sorted(d["id"] for d in P if d["fact"] == f and d["kind"] == "applied")
        out += sorted(rng.sample(ids, min(n, len(ids))))
    by = {d["id"]: d for d in P}
    return [by[i] for i in out]


def read_fast(M, I, cfg, log):
    ev = I["eval"]
    return [dict(id=d["id"], mode="FAST", text=t) for d, t in zip(ev, RB.gen_fast(M, ev, cfg, log))]


def tutor(M, items, cfg, log, seed=None):
    """the written mode labels with the sheet in its prompt (the sheet-in-prompt arm's preamble); seed None = greedy, else
    sampled with SAMPLING (the model's generate call is wrapped for this job only)"""
    S = RB.sheet(); pre = B.sheet_text(S) + "\n\nQuestion: "
    its = [dict(d, q=pre + d["q"]) for d in items]
    orig = M.m.generate if hasattr(M, "m") else None
    if seed is not None and orig is not None:
        M.torch.manual_seed(seed)
        def gen(**kw):
            kw.update(do_sample=True, **SAMPLING); return orig(**kw)
        M.m.generate = gen
    try:
        th = RB.gen_think(M, its, cfg, log, cfg["THINK_MAX"])
    finally:
        if seed is not None and orig is not None:
            M.m.generate = orig
    return {d["id"]: dict(trace=x["trace"], text=x["text"], closed=x["closed"], **CK.check(S, d, x["trace"], x["text"])) for d, x in zip(items, th)}


def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); M.reset()
    P = I["pools"][SEED]
    info = dict(job=job, seed=SEED, freeze=freeze_hash(HERE))
    if job == "U":
        info.update(arm="U", seed=None, rows=read_fast(M, I, cfg, log))      # seed-free, as run 20b's U
    elif job == "F0":                                  # the untouched fast mode's own answers on the pool (placebo labels)
        fast = RB.gen_fast(M, P, cfg, log)
        RB.write_json(os.path.join(out, "labels", "F0.json"), {d["id"]: t for d, t in zip(P, fast)})
        info.update(arm="F0", rows=[], n=len(P))
    elif job.startswith(("KEY_", "PLAC_")):
        arm, b = job.split("_"); b = int(b)
        b = max(2, b // 300) if cfg.get("SMOKE") else b    # local CPU test only (tiny model): 2 / 2 / 4 / 8 steps
        if arm == "KEY":                               # script labels for every pool question (run 21c's KEY arm)
            ex = [(d, d["gold"] if d["kind"] == "gsm" else d["golds"][0]) for d in P]; seed = 1000 * int(SEED) + 4
        else:                                          # placebo: the fast mode's own answers (run 20b's PLAC arm)
            F0 = json.load(open(os.path.join(out, "labels", "F0.json")))
            ex = [(d, AX.parse(F0[d["id"]], "FAST")) for d in P]
            ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]; seed = 1000 * int(SEED) + 1
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples x {b} steps")
        sk = M.train(E, b, seed, cfg["LR"], cfg["BATCH"], log)
        info.update(arm=arm, budget=b, n_examples=len(E), skipped=sk, rows=read_fast(M, I, cfg, log))
    else:                                              # TG (greedy) / TS1..TS4 (sampled) tutor labels
        items = tutor_items(I, cfg.get("SMOKE"))
        seed = None if job == "TG" else 7000 + int(job[2:])
        L = tutor(M, items, cfg, log, seed)
        RB.write_json(os.path.join(out, "labels", f"{job}.json"), L)
        info.update(arm="TUTOR", sample_seed=seed, n=len(items), rows=[])
    info.update(minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def install():
    RB.job_list = job_list; RB.deps = deps; RB.run_job = run_job; RB.freeze_hash = freeze_hash


def prepare(out, ref, log):
    for f in ("items20b.json", "pick.json", "summary_x20b.json"):
        shutil.copy(os.path.join(ref, f), os.path.join(out, f))
    cfg = json.load(open(os.path.join(ref, "config.json")))
    for k in [k for k in cfg if k.startswith("FREEZE")]:
        cfg.pop(k)
    cfg.update(RUN="run20d_pilot", FREEZE_P=None)
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    I = RB.load_items(out); RB.check_items(I, RB.sheet())
    log(f"PREPARE pilot: run 20b items hash {RB.jhash(I)} | facts {I['pick']['fast_faulty']} | pool {SEED} {len(I['pools'][SEED])} | "
        f"eval {len(I['eval'])} | tutor items {len(tutor_items(I))} | jobs {job_list()}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref20b", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    install()
    if a.cmd == "prepare":
        prepare(a.out, a.ref20b, log); return
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY pilot frozen files' hash {fz} | expected {cfg.get('FREEZE_P')}")
        assert cfg.get("FREEZE_P") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); RB.check_items(I, RB.sheet())
        log(f"VERIFY items ok | jobs {job_list()}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
