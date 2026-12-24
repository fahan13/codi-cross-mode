# run22b.py — run 22b (DESIGN22b.md): the outside reviewer's missing baselines and a held-out set, on run 22 v2's own labels.
# Nothing is relabelled: the FINISHED run 22 v2 output gives the items (pools + eval), REVERT's tutor labels, the placebo's fast
# answers and the step count. New here:
#   inference-only arms on the UNTOUCHED model:  U (fast), UFS (fast + sheet in prompt), UT (thinking), UTS (thinking + sheet)
#   the 4 trained arms retrained exactly as in v2 (same labels, steps, seeds, training seeds): PLAC, SCRIPT, TOOL (REVERT), ORACLE
#   every arm read on run 22's eval AND on 96 free-written notes no method ever trained on (bank22b.py, NOTES_FREEZE.txt)
#   every read timed (seconds per question at the batch size used) and its output length counted (tokens per answer)
#   python run22b.py prepare --out OUT --ref22 <finished run 22 v2 output>
#   python run22b.py verify  --out OUT ;  python run22b.py run --out OUT --worker K
import argparse, glob, hashlib, json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import run22 as R22
import check20b as CK
import bank20b as B
import analysis_x20 as AX
import pilot20d as P
import bank22b as N

FROZEN22B = R22.FROZEN22 + ("pilot20d.py", "analysis_x20dp.py", "notes22b.json", "bank22b.py", "run22b.py", "analysis_x22b.py")
FREEZE_22V2 = "be6f3bcaeb0abfdc2a81577c57f4ce59d2f8e3bd7a9e85c2d64b211b95d05a31"


def v2_jobs(seeds):
    return ["U"] + [f"{a}_s{s}" for s in seeds for a in ("LABV", "TOOL", "SCRIPT", "ORACLE", "PLAC")]
TRAINED = ("PLAC", "SCRIPT", "TOOL", "ORACLE")
INFER = ("U", "UFS", "UT", "UTS")


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN22B:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def jload(p):
    return json.load(open(p))


def prepare(out, ref, log):
    cfg = jload(os.path.join(ref, "config.json")); pk = jload(os.path.join(ref, "picks22v2.json"))
    assert cfg.get("FREEZE_22V2") == FREEZE_22V2, f"STOP: the attached run 22 v2 ran other files ({cfg.get('FREEZE_22V2')})"
    assert not set(v2_jobs(cfg["SEEDS"])) - {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ref, "results", "*.json"))}, "STOP: run 22 v2 is not finished"
    assert pk["route"] == "tutor" and not pk["use_vote"] and not pk["use_checker"], f"STOP: run 22b is written for v2's tutor route ({pk})"
    os.makedirs(os.path.join(out, "labels"), exist_ok=True); os.makedirs(os.path.join(out, "ref22v2"), exist_ok=True)
    for s in cfg["SEEDS"]:
        shutil.copy(os.path.join(ref, "labels", f"L22_s{s}.json"), os.path.join(out, "labels", f"L22_s{s}.json"))
    for f in ("summary_x22.json", "report_x22.txt", "picks22v2.json"):
        if os.path.exists(os.path.join(ref, f)):
            shutil.copy(os.path.join(ref, f), os.path.join(out, "ref22v2", f))
    mins = {os.path.basename(p)[:-5]: jload(p).get("minutes") for p in glob.glob(os.path.join(ref, "results", "*.json"))}
    RB.write_json(os.path.join(out, "ref22v2", "v2_minutes.json"), mins)        # REVERT's one-off labelling cost (LABV_s*)
    I = jload(os.path.join(ref, "items22.json")); S = RB.sheet()
    notes = N.load(); its = N.items(S, notes); N.check(S, notes, its, I["eval"])
    I["notes"] = its
    RB.write_json(os.path.join(out, "items22b.json"), I)
    cfg = {k: v for k, v in cfg.items() if not k.startswith("FREEZE")}
    cfg.update(RUN="22b", FREEZE_22B=None, REF_FREEZE_22V2=FREEZE_22V2)
    RB.write_json(os.path.join(out, "config.json"), cfg)
    log(f"PREPARE 22b: run 22 v2 items + labels reused (seeds {cfg['SEEDS']}, steps {cfg['STEPS']}); notes {len(its)} "
        f"(hash {RB.jhash(its)}); run 22 eval {len(I['eval'])}; v2 picks {pk}")


def job_list(I, cfg):
    return list(INFER) + [f"{a}_s{s}" for s in cfg["SEEDS"] for a in ("TOOL", "SCRIPT", "ORACLE", "PLAC")]


def ntok(M, texts):
    return [len(M.tok(t, add_special_tokens=False)["input_ids"]) for t in texts]


def timed_fast(M, items, cfg, log, prefix=""):
    if not items:
        return [], dict(n=0, seconds=0.0)
    cfg["GEN_BATCH"] = M.cfg["GEN_BATCH"] = cfg["FAST_READ_BATCH"]      # every fast read at one batch size (run20b._gen leaves the
    t0 = time.time(); txt = RB.gen_fast(M, items, cfg, log, prefix); dt = time.time() - t0   # last read's batch in cfg)
    tk = ntok(M, [t[len(RB.PREFILL):] for t in txt])
    rows = [dict(id=d["id"], mode="FAST", text=t, tokens=k) for d, t, k in zip(items, txt, tk)]
    return rows, dict(n=len(items), seconds=round(dt, 2), batch=M.cfg["GEN_BATCH"], tokens_mean=round(sum(tk) / len(tk), 1))


def timed_think(M, items, cfg, log, sheet):
    if not items:
        return [], dict(n=0, seconds=0.0)
    t0 = time.time()
    if sheet:
        L = P.tutor(M, items, cfg, log, None); X = [L[d["id"]] for d in items]
    else:
        X = RB.gen_think(M, items, cfg, log, cfg["THINK_MAX"])
    dt = time.time() - t0
    tk = ntok(M, [x["trace"] + "\n" + (x["text"] or "") for x in X])
    rows = [dict(id=d["id"], mode="THINK", text=x["text"] or "", closed=x["closed"], trace=x["trace"], tokens=k) for d, x, k in zip(items, X, tk)]
    return rows, dict(n=len(items), seconds=round(dt, 2), batch=cfg["THINK_BATCH"], tokens_mean=round(sum(tk) / len(tk), 1))


def read_all(M, I, cfg, log, kind):
    """kind fast | fast_sheet: every run 22 eval item (GSM8K too) + the notes; think | think_sheet: the dose items only (no GSM8K)"""
    sets = dict(eval22=[d for d in I["eval"] if kind.startswith("fast") or d["kind"] != "gsm"], notes=I["notes"])
    rows, timing = [], {}
    for name, its in sets.items():
        if kind == "fast":
            r, t = timed_fast(M, its, cfg, log)
        elif kind == "fast_sheet":
            r, t = timed_fast(M, its, cfg, log, prefix=B.sheet_text(RB.sheet()) + "\n\nQuestion: ")
        else:
            r, t = timed_think(M, its, cfg, log, sheet=kind == "think_sheet")
        rows += [dict(x, set=name) for x in r]; timing[name] = t
    return rows, timing


def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); M.reset()
    arm, s = (job, None) if job in INFER else job.split("_s")
    info = dict(job=job, arm=arm, seed=s, freeze22b=freeze_hash(HERE))
    if arm in INFER:
        rows, timing = read_all(M, I, cfg, log, dict(U="fast", UFS="fast_sheet", UT="think", UTS="think_sheet")[arm])
        info.update(rows=rows, timing=timing, start="untouched")
    else:                                                 # as run22v2.run_job_tutor (tutor route, greedy, no checker filter)
        Pl = I["pools"][s]; L = jload(os.path.join(out, "labels", f"L22_s{s}.json"))
        if arm == "TOOL":
            ex = [(d, L[d["id"]]["label"]) for d in Pl if L[d["id"]]["label"] is not None]
        elif arm == "SCRIPT":
            ex = [(d, d["script"] if d["kind"] == "applied" else d["gold"]) for d in Pl if d["kind"] == "gsm" or d["script"] is not None]
        elif arm == "ORACLE":
            ex = [(d, d["golds"][0] if d["kind"] == "applied" else d["gold"]) for d in Pl]
        else:
            ex = [(d, AX.parse(L[d["id"]]["fast_text"], "FAST")) for d in Pl]
            ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples x {cfg['STEPS']} steps (from the untouched model, as run 22 v2)")
        tt = time.time()
        sk = M.train(E, cfg["STEPS"], 1000 * int(s) + 20 + R22.ARM_SEED[arm], cfg["LR"], cfg["BATCH"], log)
        train_min = (time.time() - tt) / 60
        rows, timing = read_all(M, I, cfg, log, "fast")
        info.update(n_examples=len(E), skipped=sk, steps=cfg["STEPS"], train_minutes=round(train_min, 2), start="untouched", rows=rows, timing=timing)
    info.update(minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min | timing {info['timing']}")


def install(out):
    cfg = jload(os.path.join(out, "config.json"))
    cfg["FAST_READ_BATCH"] = cfg["THINK_BATCH"]      # = the batch run 22 v2's trained arms were read at (each worker ran LABV first)
    RB.job_list = job_list
    RB.deps = lambda job, I, c: []
    RB.load_items = lambda o: jload(os.path.join(o, "items22b.json"))
    RB.run_job = run_job
    return cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True); ap.add_argument("--ref22", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref22, log); return
    cfg = install(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 22b frozen files' hash {fz} | expected {cfg.get('FREEZE_22B')}")
        assert cfg.get("FREEZE_22B") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); S = RB.sheet()
        R22.check_items(I, S); N.check(S, N.load(), I["notes"], I["eval"])
        assert all(os.path.exists(os.path.join(a.out, "labels", f"L22_s{s}.json")) for s in cfg["SEEDS"]), "STOP: run 22 v2's labels are missing"
        log(f"VERIFY items ok | notes {len(I['notes'])} | steps {cfg['STEPS']} | jobs {RB.job_list(I, cfg)}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
