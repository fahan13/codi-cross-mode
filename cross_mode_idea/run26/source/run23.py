# run23.py — run 23 (DESIGN23.md): train the silent fast mode on ~1,600 varied notes labelled once by its own thinking mode with
# the sheet (REVERT on notes), and read every method on 144 fresh frozen confirm notes, every read timed.
# Reuses the FINISHED run 22b output: run 22 v2's items (pools, eval), v2's labels (L22_s*), 22b's 96 notes (= dev here).
#   jobs: NORACLE_s<first> (= the capacity gate, runs first) ; LAB23a / LAB23b (teacher labels + untouched fast answers on the
#         training notes, two shards) ; U, UFS, UTS (untouched) ; V2TOOL_s* (REVERT as v2) ; NTOOL_s*, NPLAC_s*, NORACLE_s*
#   python run23.py prepare --out OUT --ref22b <finished run 22b output>
#   python run23.py verify  --out OUT ;  python run23.py run --out OUT --worker K
import argparse, glob, json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import run22 as R22
import run22b as R22B
import check20b as CK
import analysis_x20 as AX
import pilot20d as P
import bank22b as N22
import bank20b as B
import bank23 as N

FROZEN23 = R22B.FROZEN22B + ("bank23.py", "notes23_confirm.json", "notes23_train.b64", "run23.py", "analysis_x23.py")
FREEZE_22B = "18123282ea82107d4495550fc0a81c7eccfb3e0cb3254a88771c6e8114362b1f"
ARM_SEED23 = {"NTOOL": 1, "NPLAC": 2, "NORACLE": 3}
NOTES_ARMS = ("NTOOL", "NPLAC", "NORACLE")
INFER = ("U", "UFS", "UTS")
SHARDS = ("a", "b")
GATE_BAR = 0.30


def freeze_hash(d=HERE):
    import hashlib
    h = hashlib.sha256()
    for n in FROZEN23:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def jload(p):
    return json.load(open(p))


def gate_job(cfg):
    return f"NORACLE_s{cfg['SEEDS'][0]}"


def job_list(I, cfg):
    S = cfg["SEEDS"]                                   # gate first; the other GPU does the cheap reads meanwhile
    return ([gate_job(cfg), "U", "UFS"] + [f"V2TOOL_s{s}" for s in S] + ["LAB23a", "LAB23b", "UTS"] +
            [f"{a}_s{s}" for s in S for a in NOTES_ARMS if f"{a}_s{s}" != gate_job(cfg)])


def deps(job, I, cfg):
    g = gate_job(cfg)
    if job == g or job in INFER or job.startswith("V2TOOL"):
        return []
    if job.startswith(("LAB", "NORACLE")):
        return [g]
    return ["LAB23a", "LAB23b", g]


# ---------------------------------------------------------------------------------------------------------------- prepare
def prepare(out, ref, log):
    cfg = jload(os.path.join(ref, "config.json"))
    assert cfg.get("FREEZE_22B") == FREEZE_22B, f"STOP: the attached run 22b ran other files ({cfg.get('FREEZE_22B')})"
    have = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ref, "results", "*.json"))}
    need = set(R22B.INFER) | {f"{a}_s{s}" for s in cfg["SEEDS"] for a in R22B.TRAINED}
    assert not need - have, f"STOP: run 22b is not finished (missing {sorted(need - have)})"
    os.makedirs(os.path.join(out, "labels"), exist_ok=True); os.makedirs(os.path.join(out, "ref22b"), exist_ok=True)
    for s in cfg["SEEDS"]:
        shutil.copy(os.path.join(ref, "labels", f"L22_s{s}.json"), os.path.join(out, "labels", f"L22_s{s}.json"))
    for f in ("summary_x22b.json", "report_x22b.txt", "results/UTS.json", "ref22v2/v2_minutes.json"):
        if os.path.exists(os.path.join(ref, f)):
            shutil.copy(os.path.join(ref, f), os.path.join(out, "ref22b", os.path.basename(f)))
    I = jload(os.path.join(ref, "items22b.json")); S = RB.sheet()
    dev = I.pop("notes")
    for d in dev:
        d["part"] = "DEV"
    tr, co = N.load_train(), N.load_confirm()
    It, Ic = N.items(S, tr, "TRAIN"), N.items(S, co, "CONFIRM")
    txt = lambda its: {d["q"] for d in its}
    ev = txt(I["eval"]) | {d["q"] for P_ in I["pools"].values() for d in P_}
    N.check(S, tr, It, 1600, txt(Ic) | txt(dev) | ev)
    N.check(S, co, Ic, 144, txt(It) | txt(dev) | ev)
    I.update(dev=dev, train=It, confirm=Ic)
    RB.write_json(os.path.join(out, "items23.json"), I)
    cfg = {k: v for k, v in cfg.items() if not k.startswith("FREEZE")}
    cfg.update(RUN="23", FREEZE_23=None, REF_FREEZE_22B=FREEZE_22B, V2_STEPS=cfg["STEPS"], NOTES_STEPS=cfg["STEPS"] if cfg.get("SMOKE") else 2400, GATE_BAR=GATE_BAR,
               FORCE_GATE=False)
    RB.write_json(os.path.join(out, "config.json"), cfg)
    log(f"PREPARE 23: train {len(It)} (hash {RB.jhash(It)}) | confirm {len(Ic)} (hash {RB.jhash(Ic)}) | dev {len(dev)} | "
        f"run 22 eval {len(I['eval'])} | seeds {cfg['SEEDS']} | v2 steps {cfg['STEPS']} | notes steps 2400")


# ---------------------------------------------------------------------------------------------------------------- jobs
def shard(I, k, cfg):
    T = sorted(I["train"], key=lambda d: d["id"])[SHARDS.index(k)::len(SHARDS)]
    return T[:8] if cfg.get("SMOKE") else T                       # SMOKE = the local CPU rehearsal only


def notes_labels(out):
    L = {}
    for k in SHARDS:
        L.update(jload(os.path.join(out, "labels", f"L23_{k}.json")))
    return L


def kept(L, d):
    x = L[d["id"]]
    return x["label"] is not None and bool(x["closed"])            # DESIGN23 section 3 KEEP rule


def gate(out, I, cfg):
    """-> (passed, share right of the gate arm on the dev notes)"""
    from analysis_x22b import right
    r = jload(RB.res_path(out, gate_job(cfg))); ev = {d["id"]: d for d in I["dev"]}
    xs = [right(ev[x["id"]], x["text"], x["mode"]) for x in r["rows"] if x.get("set") == "dev"]
    v = round(sum(xs) / len(xs), 4) if xs else 0.0
    return v > cfg["GATE_BAR"], v


def read_sets(M, I, cfg, log, kind):
    sets = dict(confirm=I["confirm"]) if kind == "think_sheet" else dict(confirm=I["confirm"], dev=I["dev"], eval22=I["eval"])
    rows, timing = [], {}
    for name, its in sets.items():
        if kind == "fast":
            r, t = R22B.timed_fast(M, its, cfg, log)
        elif kind == "fast_sheet":
            r, t = R22B.timed_fast(M, its, cfg, log, prefix=B.sheet_text(RB.sheet()) + "\n\nQuestion: ")
        else:
            r, t = R22B.timed_think(M, its, cfg, log, sheet=True)
        rows += [dict(x, set=name) for x in r]; timing[name] = t
    return rows, timing


def v2_pool_examples(arm, Pl, L22):
    """the v2 pool part of a trained arm, as run 22 v2 / run 22b (TOOL = teacher labels, PLAC = own fast answers, ORACLE = gold)"""
    if arm in ("TOOL", "NTOOL", "V2TOOL"):
        return [(d, L22[d["id"]]["label"]) for d in Pl if L22[d["id"]]["label"] is not None]
    if arm in ("ORACLE", "NORACLE"):
        return [(d, d["golds"][0] if d["kind"] == "applied" else d["gold"]) for d in Pl]
    ex = [(d, AX.parse(L22[d["id"]]["fast_text"], "FAST")) for d in Pl]
    return [(d, p[0]) for d, p in ex if p and p[0] is not None]


def notes_examples(arm, out, I):
    if arm == "NORACLE":
        return [(d, d["golds"][0]) for d in I["train"]]
    L = notes_labels(out); K = [d for d in I["train"] if d["id"] in L and kept(L, d)]
    if arm == "NTOOL":
        return [(d, L[d["id"]]["label"]) for d in K]
    ex = [(d, AX.parse(L[d["id"]]["fast_text"], "FAST")) for d in K]       # NPLAC: same kept notes, own fast answers
    return [(d, p[0]) for d, p in ex if p and p[0] is not None]


def run_job(M, job, I, cfg, out, log):
    t0 = time.time(); M.reset()
    arm, s = (job, None) if job in INFER or job.startswith("LAB") else job.split("_s")
    info = dict(job=job, arm=arm, seed=s, freeze23=freeze_hash(HERE))
    needs_gate = job != gate_job(cfg) and (job.startswith("LAB") or arm in NOTES_ARMS)
    if needs_gate:
        ok, v = gate(out, I, cfg)
        info.update(gate_dev=v, gate_passed=ok)
        if not ok and not cfg.get("FORCE_GATE"):
            info.update(skipped="CAPACITY STOP", rows=[], minutes=0.0)
            RB.write_json(RB.res_path(out, job), info)
            log(f"  {job}: skipped, CAPACITY STOP (gate arm right on dev {v} <= {cfg['GATE_BAR']})"); return
        if not ok:
            log(f"  {job}: FORCE_GATE set - running although the gate arm is {v} <= {cfg['GATE_BAR']} (logged)")
    if job.startswith("LAB"):
        Tn = shard(I, job[-1], cfg)
        tf = time.time(); fast = RB.gen_fast(M, Tn, cfg, log); fmin = (time.time() - tf) / 60
        tt = time.time(); L = P.tutor(M, Tn, cfg, log, None); tmin = (time.time() - tt) / 60
        for d, t in zip(Tn, fast):
            L[d["id"]]["fast_text"] = t
        RB.write_json(os.path.join(out, "labels", f"L23_{job[-1]}.json"), L)
        info.update(rows=[], n=len(Tn), teacher_minutes=round(tmin, 2), fast_minutes=round(fmin, 2),
                    kept=sum(kept(L, d) for d in Tn))
    elif arm in INFER:
        rows, timing = read_sets(M, I, cfg, log, dict(U="fast", UFS="fast_sheet", UTS="think_sheet")[arm])
        info.update(rows=rows, timing=timing, start="untouched")
    else:
        Pl = I["pools"][s]; L22 = jload(os.path.join(out, "labels", f"L22_s{s}.json"))
        if arm == "V2TOOL":
            ex, steps, tseed = v2_pool_examples("TOOL", Pl, L22), cfg["V2_STEPS"], 1000 * int(s) + 20 + R22.ARM_SEED["TOOL"]
            nn = 0
        else:
            en = notes_examples(arm, out, I); nn = len(en)
            ex, steps, tseed = en + v2_pool_examples(arm, Pl, L22), cfg["NOTES_STEPS"], 1000 * int(s) + 30 + ARM_SEED23[arm]
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} fast examples ({nn} notes) x {steps} steps from the untouched model")
        tt = time.time(); sk = M.train(E, steps, tseed, cfg["LR"], cfg["BATCH"], log); train_min = (time.time() - tt) / 60
        rows, timing = read_sets(M, I, cfg, log, "fast")
        info.update(n_examples=len(E), n_notes=nn, skipped_examples=sk, steps=steps, train_seed=tseed,
                    train_minutes=round(train_min, 2), start="untouched", rows=rows, timing=timing)
    info.update(minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min | timing {info.get('timing')}")


def install(out):
    cfg = jload(os.path.join(out, "config.json"))
    cfg["FAST_READ_BATCH"] = cfg["THINK_BATCH"]          # as run 22b: every fast read at one batch size
    RB.job_list = job_list; RB.deps = deps; RB.run_job = run_job
    RB.load_items = lambda o: jload(os.path.join(o, "items23.json"))
    return cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True); ap.add_argument("--ref22b", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref22b, log); return
    cfg = install(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 23 frozen files' hash {fz} | expected {cfg.get('FREEZE_23')}")
        assert cfg.get("FREEZE_23") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); S = RB.sheet()
        R22.check_items(I, S)
        assert len(I["train"]) == 1600 and len(I["confirm"]) == 144 and len(I["dev"]) == 96
        assert RB.jhash(I["confirm"]) == RB.jhash(N.items(S, N.load_confirm(), "CONFIRM")), "STOP: confirm items differ from the frozen notes"
        assert all(os.path.exists(os.path.join(a.out, "labels", f"L22_s{s}.json")) for s in cfg["SEEDS"]), "STOP: v2 labels missing"
        old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze23") not in (None, fz)]
        assert not old, f"STOP: earlier results were made by other files (resume with the same notebook only): {old}"
        log(f"VERIFY ok | steps v2 {cfg['V2_STEPS']} notes {cfg['NOTES_STEPS']} | gate {gate_job(cfg)} > {cfg['GATE_BAR']} on dev "
            f"(FORCE_GATE {cfg['FORCE_GATE']}) | jobs {RB.job_list(I, cfg)}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
