# run22v2.py — run 22 RE-FROZEN with the run 20d pilot's picks (DESIGN22_v2.md; FREEZE_correction_2026-12-21.txt). Run 22 had
# made no data. Unchanged: the four formats, the items (run22.make_items, same seeds), the frozen script, the arms SCRIPT /
# ORACLE / PLAC / TOOL / U and the verdict (analysis_x22.py). Changed, by the pilot's pre-registered rules (read from the
# FINISHED pilot's raw results, no hand choice):
#   steps    every trained arm: round(S* x pool size / the pilot's pool size) (the pilot's number of passes over the data)
#   labels   REVERT's labels from the pilot's label source:
#            tutor  the untouched written mode reads the sheet in its prompt (pilot20d.tutor), greedy or 4-sample vote, the
#                   checker as filter or flags; every arm then starts from the UNTOUCHED model (no step 1, no S1R arm)
#            20b    run 22 as frozen (run 20b's step-1 states, LAB22 labels, checker) with only the steps changed
# CEILING STOP in the pilot -> this re-freeze does not apply (exit 3); the original frozen run 22 stays valid as it is.
#   python run22v2.py prepare --out OUT --ref20b <run 20b output> --gsm DIR --pilot <pilot output>
#   python run22v2.py verify  --out OUT ;  python run22v2.py run --out OUT --worker K
import argparse, glob, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run22 as R22
import run20b as RB
import check20b as CK
import analysis_x20 as AX
import pilot20d as P
import analysis_x20dp as AP

FROZEN22V2 = R22.FROZEN22 + ("pilot20d.py", "analysis_x20dp.py", "run22v2.py", "analysis_x22v2.py")
PILOT_FREEZE = "40f6dcf21425efa8fa8eef2bebfc6a8f0582a60e061345db07d7556876acece6"


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN22V2:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


R22.freeze_hash = freeze_hash; P.freeze_hash = freeze_hash


def jload(p):
    return json.load(open(p))


def pilot_picks(pdir):
    """the pilot's picks, re-run from its raw results with its own frozen analysis (as run20d.pilot_picks)"""
    cfg = jload(os.path.join(pdir, "config.json"))
    assert cfg.get("FREEZE_P") == PILOT_FREEZE, f"STOP: the attached pilot ran other files ({cfg.get('FREEZE_P')})"
    I = jload(os.path.join(pdir, "items20b.json")); testable = jload(os.path.join(pdir, "summary_x20b.json"))["testable"]
    R = {}
    for p in sorted(glob.glob(os.path.join(pdir, "results", "*.json"))):
        r = jload(p); R[r["job"]] = r
    assert not set(P.job_list()) - set(R), "STOP: the pilot is not finished"
    L = {os.path.basename(p)[:-5]: jload(p) for p in sorted(glob.glob(os.path.join(pdir, "labels", "T*.json")))}
    C, s_star = AP.ceiling(I, R, testable); T = AP.tutor(I, L)
    sp = os.path.join(pdir, "summary_x20dp.json")
    if os.path.exists(sp):
        sm = jload(sp)
        assert sm["s_star"] == s_star and sm["tutor"]["use_vote"] == T["use_vote"] and sm["tutor"]["use_checker"] == T["use_checker"] \
            and sm["tutor"]["labels"] == T["labels"], "STOP: the pilot's summary differs from its re-run analysis"
    return dict(ceiling_go=s_star is not None, s_star=s_star, use_vote=bool(T["use_vote"]), use_checker=bool(T["use_checker"]),
                route="tutor" if T["labels"].startswith("sheet-reading") else "20b", tutor_precision=T["final_precision"],
                n_pool_pilot=len(I["pools"][P.SEED]), pilot_freeze=cfg["FREEZE_P"])


def prepare(out, ref, gsm, pdir, log):
    pk = pilot_picks(pdir)
    RB.write_json(os.path.join(out, "picks22v2.json"), pk)
    log(f"PILOT PICKS (re-run from its raw results): {pk}")
    if not pk["ceiling_go"]:
        log("CEILING STOP in the pilot: this re-freeze does not apply; run the original frozen run 22 instead"); sys.exit(3)
    R22.prepare(out, ref, gsm, log)                          # run 22's own items (same seeds, formats, script)
    cfg = jload(os.path.join(out, "config.json")); I = jload(os.path.join(out, "items22.json"))
    n = len(I["pools"][str(cfg["SEEDS"][0])])
    cfg.update(RUN="22v2", FREEZE_22V2=None, STEPS=max(2, pk["s_star"] // 300) if cfg.get("SMOKE") else max(1, round(pk["s_star"] * n / pk["n_pool_pilot"])))
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    log(f"PREPARE 22v2: steps for every trained arm {cfg['STEPS']} (pilot S* {pk['s_star']} x pool {n} / {pk['n_pool_pilot']}) | route {pk['route']} | "
        f"vote {pk['use_vote']} | checker filter {pk['use_checker']}")


def vote(samples, i):
    """the pilot's vote (analysis_x20dp.tutor), as run20d.vote"""
    vals = [T[i]["label"] for T in samples if i in T and T[i]["label"] is not None]
    groups = []
    for v in vals:
        for gr in groups:
            if AX.match(v, gr[0], AX.TOL_RIGHT, 0):
                gr.append(v); break
        else:
            groups.append([v])
    if not groups:
        return None, False
    top = max(groups, key=len)
    if len(top) < AP.VOTE_AGREE:
        return None, False
    return top[0], bool(all(T[i].get("ok") for T in samples if i in T and T[i]["label"] is not None and AX.match(T[i]["label"], top[0], AX.TOL_RIGHT, 0)))


def tutor_jobs(seeds):
    J = ["U"]
    for s in seeds:
        J += [f"LABV_s{s}"] + [f"{a}_s{s}" for a in ("TOOL", "SCRIPT", "ORACLE", "PLAC")]
    return J


def run_job_tutor(M, job, I, cfg, out, log, pk):
    """tutor route: every arm starts from the UNTOUCHED model; LABV_s = the pilot's tutor on the seed's pool (+ the fast answers
    for the placebo), written as labels/L22_s<seed>.json in run 22's label format (label, ok) so analysis_x22 reads it"""
    t0 = time.time(); M.reset()
    arm, s = (job, None) if job == "U" else job.split("_s")
    info = dict(job=job, arm=arm, seed=s, freeze22v2=freeze_hash(HERE))
    if arm == "U":
        info["rows"] = R22.read(M, I, cfg, log)
    elif arm == "LABV":
        Pl = I["pools"][s]
        fast = RB.gen_fast(M, Pl, cfg, log)
        if pk["use_vote"]:
            TS = [P.tutor(M, Pl, cfg, log, 7000 + 10 * (int(s) % 100) + k) for k in range(1, P.K_SAMPLES + 1)]
            L = {d["id"]: dict(zip(("label", "ok"), vote(TS, d["id"])), samples=[T[d["id"]] for T in TS]) for d in Pl}
        else:
            L = P.tutor(M, Pl, cfg, log, None)
        for d, t in zip(Pl, fast):
            L[d["id"]]["fast_text"] = t
        RB.write_json(os.path.join(out, "labels", f"L22_s{s}.json"), L)
        info.update(arm="TUTOR", n=len(Pl), rows=[])
    else:
        Pl = I["pools"][s]; L = jload(os.path.join(out, "labels", f"L22_s{s}.json"))
        if arm == "TOOL":
            ex = [(d, L[d["id"]]["label"]) for d in Pl if L[d["id"]]["label"] is not None and (L[d["id"]]["ok"] or not pk["use_checker"])]
        elif arm == "SCRIPT":
            ex = [(d, d["script"] if d["kind"] == "applied" else d["gold"]) for d in Pl if d["kind"] == "gsm" or d["script"] is not None]
        elif arm == "ORACLE":
            ex = [(d, d["golds"][0] if d["kind"] == "applied" else d["gold"]) for d in Pl]
        else:
            ex = [(d, AX.parse(L[d["id"]]["fast_text"], "FAST")) for d in Pl]
            ex = [(d, p[0]) for d, p in ex if p and p[0] is not None]
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples x {cfg['STEPS']} steps (from the untouched model)")
        sk = M.train(E, cfg["STEPS"], 1000 * int(s) + 20 + R22.ARM_SEED[arm], cfg["LR"], cfg["BATCH"], log)
        per = {}
        for d, _ in ex:
            per[d.get("fmt", "gsm")] = per.get(d.get("fmt", "gsm"), 0) + 1
        info.update(n_examples=len(E), per_format=per, skipped=sk, steps=cfg["STEPS"], start="untouched", rows=R22.read(M, I, cfg, log))
    info.update(minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def install(out):
    cfg = R22.install(out)                                  # run 22's jobs, deps, items loader and runner (the 20b route as frozen)
    pk = jload(os.path.join(out, "picks22v2.json"))
    if pk["route"] == "tutor":
        seeds = cfg["SEEDS"]
        RB.job_list = lambda I, c: tutor_jobs(seeds)
        RB.deps = lambda job, I, c: [] if job == "U" or job.startswith("LABV") else [f"LABV_s{job.split('_s')[1]}"]
        RB.run_job = lambda M, job, I, c, o, lg: run_job_tutor(M, job, I, c, o, lg, pk)
    return cfg, pk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref20b", default=None); ap.add_argument("--gsm", default=None); ap.add_argument("--pilot", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref20b, a.gsm, a.pilot, log); return
    cfg, pk = install(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 22v2 frozen files' hash {fz} | expected {cfg.get('FREEZE_22V2')}")
        assert cfg.get("FREEZE_22V2") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); R22.check_items(I, RB.sheet())
        if pk["route"] == "20b":
            assert all(os.path.exists(os.path.join(a.out, "states", f"S1_s{s}.pt")) for s in cfg["SEEDS"]), "STOP: run 20b's step-1 states are missing"
        log(f"VERIFY items ok | picks {pk} | steps {cfg['STEPS']} | jobs {RB.job_list(I, cfg)} | script on the pools {I['script_table']}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
