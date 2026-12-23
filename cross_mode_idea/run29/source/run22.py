# run22.py — run 22, the FORMAT TEST (DESIGN22.md): does REVERT fix dose questions written in formats that a script built for our
# templates cannot parse? Every trained arm starts from run 20b's step-1 state of the same seed (the sheet's bare facts already
# trained into both modes), so the arms differ only in their labels:
#   SCRIPT  the frozen script's labels (bank22.script_label; no label where it finds none, wrong labels kept: it cannot know)
#   ORACLE  the true answer for every pool item (= a parser written for every format; the ceiling)
#   TOOL    REVERT: the thinking mode's labels, kept by the frozen checker
#   PLAC    the fast mode's own answers (training as such)
#   S1R     no step 2 (read of the step-1 state); U the untouched model
#   python run22.py prepare --out OUT --ref20b <run 20b output folder with states/> --gsm DIR
#   python run22.py verify  --out OUT
#   python run22.py run     --out OUT --worker K
import argparse, glob, hashlib, json, os, random, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import check20b as CK
import bank20 as BK
import bank22 as B22
import analysis_x20 as AX

FROZEN22 = RB.FROZEN + ("bank22.py", "run22.py", "analysis_x22.py")
DEFAULT22 = dict(N_POOL_FMT=8, N_EVAL_FMT=4, N_GSM_POOL=60, N_GSM_EVAL=200, ITEM_SEED=2022)
ARM_SEED = {"SCRIPT": 5, "ORACLE": 6, "TOOL": 7, "PLAC": 8}


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN22:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def make_items(S, facts, seeds, cfg, gsm_dir):
    E = B22.mme_entries(S, facts)
    ev = [d for e in E for f in B22.FORMATS for d in B22.draw(S, e, f, cfg["N_EVAL_FMT"], "EVAL", cfg["ITEM_SEED"])]
    gt, gtr = RB.gsm_rows(os.path.join(gsm_dir, "test.parquet")), RB.gsm_rows(os.path.join(gsm_dir, "train.parquet"))
    ev += [dict(id=f"G22T{d['row']:04d}", fact=None, kind="gsm", fmt="gsm", q=d["q"], gold=d["gold"], unit=None, dim=None, part="EVAL")
           for d in gt[:cfg["N_GSM_EVAL"]]]
    pools = {}
    for s in seeds:
        P = [d for e in E for f in B22.FORMATS for d in B22.draw(S, e, f, cfg["N_POOL_FMT"], "TRAIN", s)]
        r = random.Random(22000 + int(s))
        P += [dict(id=f"G22P{s}_{d['row']:04d}", fact=None, kind="gsm", fmt="gsm", q=d["q"], gold=d["gold"], unit=None, dim=None, part="TRAIN")
              for d in r.sample(gtr, cfg["N_GSM_POOL"])]
        for d in P:
            d["script"] = B22.script_label(S, d["q"]) if d["kind"] == "applied" else None
        pools[str(s)] = P
    return dict(eval=ev, pools=pools, facts=[e["key"] for e in E], script=B22.SCRIPT_VERSION)


def check_items(I, S):
    evk = {d["tkey"] for d in I["eval"] if d.get("tkey")}; evq = {d["q"] for d in I["eval"]}
    for s, P in I["pools"].items():
        assert not evk & {d["tkey"] for d in P if d.get("tkey")}, f"STOP: pool {s} shares a number tuple with the eval set"
        assert not evq & {d["q"] for d in P}, f"STOP: pool {s} shares a question with the eval set"
    for d in I["eval"] + [d for P in I["pools"].values() for d in P]:
        if d["kind"] == "applied":
            assert RB.B.needs(S, d["q"]) == d["fact"], f"STOP: fact detection: {d['q']}"
    return True


def script_table(I):
    """the frozen script's labels on each format of the pools, scored by the answer key (no model involved)"""
    T = {}
    for P in I["pools"].values():
        for d in P:
            if d["kind"] != "applied":
                continue
            t = T.setdefault(d["fmt"], dict(n=0, right=0, wrong=0, none=0))
            t["n"] += 1
            if d["script"] is None:
                t["none"] += 1
            elif abs(d["script"] - d["golds"][0]) <= AX.TOL_RIGHT * d["golds"][0]:
                t["right"] += 1
            else:
                t["wrong"] += 1
    return T


def jobs(seeds):
    J = ["U"]
    for s in seeds:
        J += [f"LAB22_s{s}"] + [f"{a}_s{s}" for a in ("TOOL", "SCRIPT", "ORACLE", "PLAC")]
    return J


def read(M, I, cfg, log):
    ev = I["eval"]
    return [dict(id=d["id"], mode="FAST", text=t) for d, t in zip(ev, RB.gen_fast(M, ev, cfg, log))]


def run_job(M, job, I, cfg, out, log):
    t0 = time.time()
    arm, s = (job, None) if job == "U" else (job.split("_s")[0], job.split("_s")[1])
    M.reset()
    info = dict(job=job, arm=arm, seed=s, freeze22=freeze_hash(HERE))
    if arm == "U":
        rows = read(M, I, cfg, log)
    else:
        M.load_state(os.path.join(out, "states", f"S1_s{s}.pt"))
        P = I["pools"][s]
        if arm == "LAB22":
            fast = RB.gen_fast(M, P, cfg, log)
            L = RB.label(M, P, cfg, log)
            for d, t in zip(P, fast):
                L[d["id"]]["fast_text"] = t
            RB.write_json(os.path.join(out, "labels", f"L22_s{s}.json"), L)
            info.update(n=len(P), kept=sum(v["ok"] for v in L.values()), arm="S1R")
            rows = read(M, I, cfg, log)                      # S1R: the step-1 state itself, no step 2
        else:
            L = json.load(open(os.path.join(out, "labels", f"L22_s{s}.json")))
            nf = json.load(open(os.path.join(out, "labels", f"S1_s{s}.json"))).get("not_fixed", []) if os.path.exists(os.path.join(out, "labels", f"S1_s{s}.json")) else []
            if arm == "TOOL":
                ex = [(d, L[d["id"]]["label"]) for d in P if L[d["id"]]["ok"] and d["fact"] not in nf]
            elif arm == "SCRIPT":
                ex = [(d, d["script"] if d["kind"] == "applied" else d["gold"]) for d in P if d["kind"] == "gsm" or d["script"] is not None]
            elif arm == "ORACLE":
                ex = [(d, d["golds"][0] if d["kind"] == "applied" else d["gold"]) for d in P]
            else:
                ex = [(d, AX.parse(L[d["id"]]["fast_text"], "FAST")) for d in P]
                ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]
            E = [M.fast_example(d, v, hint=False) for d, v in ex]
            log(f"  {job}: {len(E)} fast examples x {cfg['STEPS']} steps")
            sk = M.train(E, cfg["STEPS"], 1000 * int(s) + 20 + ARM_SEED[arm], cfg["LR"], cfg["BATCH"], log)
            per = {}
            for d, _ in ex:
                per[d.get("fmt", "gsm")] = per.get(d.get("fmt", "gsm"), 0) + 1
            info.update(n_examples=len(E), per_format=per, not_fixed=nf, skipped=sk, steps=cfg["STEPS"])
            rows = read(M, I, cfg, log)
    info.update(rows=rows, minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def install(out):
    cfg = json.load(open(os.path.join(out, "config.json")))
    seeds = cfg["SEEDS"]
    RB.job_list = lambda I, c: jobs(seeds)
    RB.deps = lambda job, I, c: [] if job in ("U",) or job.startswith("LAB22") else [f"LAB22_s{job.split('_s')[1]}"]
    RB.load_items = lambda o: json.load(open(os.path.join(o, "items22.json")))
    RB.run_job = run_job
    return cfg


def prepare(out, ref, gsm, log):
    S = RB.sheet()
    pick = json.load(open(os.path.join(ref, "pick.json")))
    facts = [f for f in pick["fast_faulty"] if f.startswith("mme:") and f != "mme:fentanyl_patch"]
    for sub in ("labels", "results", "states"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    seeds = sorted(os.path.basename(p)[4:-3] for p in glob.glob(os.path.join(ref, "states", "S1_s*.pt")))
    for s in seeds:
        shutil.copy(os.path.join(ref, "states", f"S1_s{s}.pt"), os.path.join(out, "states", f"S1_s{s}.pt"))
        if os.path.exists(os.path.join(ref, "labels", f"S1_s{s}.json")):
            shutil.copy(os.path.join(ref, "labels", f"S1_s{s}.json"), os.path.join(out, "labels", f"S1_s{s}.json"))
    cfg = json.load(open(os.path.join(ref, "config.json")))
    cfg.update(DEFAULT22, SEEDS=[int(s) for s in seeds], FREEZE_22=None, RUN="22")
    I = make_items(S, facts, seeds, cfg, gsm); check_items(I, S)
    I["script_table"] = script_table(I)
    RB.write_json(os.path.join(out, "items22.json"), I)
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    log(f"PREPARE 22: facts {facts} | seeds {seeds} | eval {len(I['eval'])} | pools {[len(p) for p in I['pools'].values()]} | "
        f"items hash {RB.jhash(I)} | script on the pools {I['script_table']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref20b", default=None)
    ap.add_argument("--gsm", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref20b, a.gsm, log); return
    cfg = install(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 22 frozen files' hash {fz} | expected {cfg.get('FREEZE_22')}")
        assert cfg.get("FREEZE_22") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); check_items(I, RB.sheet())
        assert len(cfg["SEEDS"]) >= 1 and all(os.path.exists(os.path.join(a.out, "states", f"S1_s{s}.pt")) for s in cfg["SEEDS"]), \
            "STOP: run 20b's step-1 states are missing: attach the run 20b version whose output keeps states/"
        log(f"VERIFY items ok | jobs {RB.job_list(I, cfg)} | script on the pools {I['script_table']}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
