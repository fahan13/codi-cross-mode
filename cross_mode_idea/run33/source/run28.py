# run28.py — run 28 (../DESIGN28.md): run 27's repair, unchanged, plus one more kind of practice: the untouched model's own fast answers to everyday unit, lab and dose
# arithmetic questions NEXT TO the repair. Tested on facts, drugs and wordings that are not in that practice. A control arm gets the same number of extra steps on
# general questions instead, at the same places in the training. Nothing has to be attached.
#   GENT, GENOa, GENOb, GENF   run 27's own-answer jobs, byte for byte its code        GENN, GENX   own answers: nearby questions; further general questions (Dolly)
#   NNEAR_s*, NCTL_s*          the two trainings (they differ only in the content of the extra examples), run 23's fast reads, adapter saved
#   UFREE                      the untouched model on the reads in own words            <READ>__<arm>   one read of a trained model
#   python run28.py prepare --out OUT --gsm train.parquet --dolly dolly.jsonl --mmlu test.parquet --ifeval input.jsonl ;  verify --out OUT ;  run --out OUT --worker K
import argparse, collections, glob, hashlib, json, os, random, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run27 as R27
import near28 as N
RB, R26, B, CK, Q, RD = R27.RB, R27.R26, R27.B, R27.CK, R27.Q, R27.RD
jload = R27.jload

FROZEN28 = R27.FROZEN27 + ("near28.py", "filed27.json", "run28.py", "analysis_x28.py")
NEW = ("NEARF", "DRUGF", "NEWF")                                                     # held-out nearby facts; the repaired drugs without MME; notes with regimens never trained on
TESTS, EXTRA = R27.TESTS + ("NEARF", "DRUGF"), ("NEWF",) + R27.EXTRA                 # the verdict needs TESTS of all NNEAR seeds
CONTROL = ("FACTF", "NEARF", "DRUGF", "NOTEF", "NEWF", "GSMW", "IFE")                # reads of the control arm
OWN_WORDS = ("NOTEF", "FACTF") + NEW
CFG = dict(R27.CFG, RUN="28", EXTRA_STEPS=[500, 2], N_EXTRA_MAX=500, N_EXTRA_MIN=100, N_MORE=900, FREEZE_28=None)
HOURS = dict(R27.HOURS, GENN=0.4, GENX=0.4, UFREE=0.4, NNEAR=2.1, NCTL=2.1, GSMT=1.05, NEARF=0.1, DRUGF=0.1, NEWF=0.1)
THREE_SEEDS_H = 9.0


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN28:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


kind_of = R27.kind_of


def job_list(I, cfg):
    S = cfg["SEEDS"]; near, ctl = [f"NNEAR_s{s}" for s in S], [f"NCTL_s{s}" for s in S]; reads = lambda A, T: [f"{r}__{a}" for a in A for r in T]
    gen = ["GENT", "GENOa", "GENOb", "GENF", "GENN", "GENX", "UFREE"]; full = TESTS + EXTRA
    # the treatment first; with a short session two seeds are finished before the third starts; the control arm last
    main = near + reads(near, full) if cfg["SESSION_H"] >= THREE_SEEDS_H else near[:2] + reads(near[:2], full) + near[2:] + reads(near[2:], full)
    return gen + main + ctl + reads(ctl, [r for r in CONTROL if r != "IFE"]) + reads(ctl, ["IFE"])     # the longest control read, only described, goes last


def deps(job, I, cfg):
    return ["GENT", "GENOa", "GENOb", "GENF", "GENN", "GENX"] if kind_of(job) in ("NNEAR", "NCTL") else [job.split("__")[1]] if "__" in job else []


# ---------------------------------------------------------------------------------------------------------------- items
def new_items():
    return dict(near=N.nearf(), drug=N.drugf(), new=N.newf(RB.sheet()))


def prepare(a, cfg, log):
    R27.prepare(a, cfg, log); g = jload(os.path.join(a.out, "gen_q.json")); I = jload(os.path.join(a.out, "items27.json")); sm = cfg["SMOKE"]; norm = R27.norm
    used = {norm(d["q"]) for v in list(g.values()) + list(I.values()) for d in v} | {norm(d["q"].split("\n\n")[0]) for v in I.values() for d in v}
    X = [d for d in R27.dolly_rows(a.dolly, sm) if norm(d["q"]) not in used and norm(d["q"].split("\n\n")[0]) not in used]; X = random.Random(cfg["ITEM_SEED"] + 1).sample(X, cfg["N_MORE"])
    g.update(f_near=N.practice(), f_more=X); W = {k: v[:6] if sm else v for k, v in new_items().items()}
    RB.write_json(os.path.join(a.out, "gen_q.json"), g); RB.write_json(os.path.join(a.out, "items28.json"), W)
    log(f"PREPARE 28: nearby practice questions {len(g['f_near'])} | further general questions {len(X)} | new test questions { {k: len(v) for k, v in W.items()} }")


def load_items(out):
    I = R27.load_items(out); I.update(jload(os.path.join(out, "items28.json"))); return I


# ---------------------------------------------------------------------------------------------------------------- jobs
def extra_gen(M, job, I, cfg, out, log, info):
    """GENN: nearby questions, kept when finished AND right (as run 27's maths; the numbers are everyday conversion factors). GENX: general questions, kept when finished"""
    its = I["gen_q"]["f_near" if job == "GENN" else "f_more"]; its = its[:12] if cfg["SMOKE"] else its
    P = [M.prompt(d, False, hint=False) if job == "GENN" else R26.chat(M, d["q"], False) for d in its]; R = RD.generate26(M, P, cfg["GEN_FAST_MAX"], cfg["BS_FAST"], None, log); X = []
    for d, r in zip(its, R):
        ok = N.right(d, r["text"]) if job == "GENN" else None; X.append(dict(id=d["id"], fact=d.get("fact"), q=d["q"], target=r["text"].strip(), tokens=r["n"], ended=r["ended"], right=ok, keep=bool(r["ended"] and r["text"].strip() and ok is not False)))
    RB.write_json(os.path.join(out, "own", job + ".json"), X); info.update(n=len(X), kept=sum(x["keep"] for x in X), kept_by_fact=dict(collections.Counter(x["fact"] for x in X if x["keep"])) if job == "GENN" else None)
    if job == "GENN":
        info["right_before_filter"] = round(sum(x["right"] for x in X) / len(X), 4)
    log(f"  {job}: kept {info['kept']} of {len(X)}"); return []


def extra_sets(M, cfg, out):
    """the two sets of extra examples, cut to the same number, so that both arms draw the same batches at the same steps"""
    own = {k: [x for x in jload(os.path.join(out, "own", j + ".json")) if x["keep"] or cfg["SMOKE"]] for k, j in (("NNEAR", "GENN"), ("NCTL", "GENX"))}
    E = {k: [e for e in (R27.encode(M, M.prompt(x, False, hint=False) if k == "NNEAR" else R26.chat(M, x["q"], False), x["target"], 1024) for x in v) if e] for k, v in own.items()}
    n = min(cfg["N_EXTRA_MAX"], *(len(v) for v in E.values())); assert cfg["SMOKE"] or n >= cfg["N_EXTRA_MIN"], f"STOP: too few usable extra examples: { {k: len(v) for k, v in E.items()} }"
    return {k: v[:n] for k, v in E.items()}, {k: dict(usable=len(v), used=n, mean_tokens=round(sum(len(e[0]) for e in v[:n]) / n)) for k, v in E.items()}


def train_job(M, arm, s, I, cfg, out, log, info):
    """run 27's train_job with one more kind of step"""
    ex = R27.dose_examples(s, I); E = [R27.encode(M, M.prompt(d, False, hint=False), f"The answer is {Q.fmt(v)}.", 1024) for d, v in ex]; assert all(E), "STOP: a dose question does not fit"
    R, about = R27.replay_sets(M, I, cfg, out); X, ax = extra_sets(M, cfg, out); steps = cfg["DOSE_STEPS"] if cfg["SMOKE"] else round(cfg["PASSES"] * len(E) / cfg["BATCH"])
    sets = dict(dose=(E, steps, cfg["BATCH"]), **{k: (R[k], *cfg["REPLAY"][k]) for k in R}, f_extra=(X[arm], *cfg["EXTRA_STEPS"])); seed = 1000 * int(s) + 71; log(f"  {arm}_s{s}: {len(E)} dose examples x {steps} steps | own answers {about} | extra {ax}")
    R27.fresh_start(M, seed); t = time.time(); sk, oom, curve = R27.train_sets(M, sets, seed, cfg["LR"], log); M.save_state(os.path.join(out, "adapters", f"{arm}_s{s}.pt"))
    info.update(arm=f"{arm}_s{s}", seed=s, n_dose=len(E), dose_steps=steps, own=about, extra=ax, extra_steps=cfg["EXTRA_STEPS"], replay_steps=cfg["REPLAY"], lr=cfg["LR"], train_seed=seed, skipped_steps=sk, steps_out_of_memory=oom, loss_curve=curve, train_minutes=round((time.time() - t) / 60, 1))
    rows, cfg["GEN_BATCH"] = [], cfg["FAST_READ_BATCH"]
    for n in ("confirm", "dev", "eval22", "new"):                            # run 23's fast reads (prefilled, 16 tokens), and the notes with new regimens the same way
        its = [d for d in I["D"]["eval22"] if d["kind"] != "gsm"] if n == "eval22" else I[n]; its = its[:6] if cfg["SMOKE"] else its
        rows += [dict(id=d["id"], set=n, mode="FAST", text=x) for d, x in zip(its, RB.gen_fast(M, its, cfg, log))]
    return rows


def free_read(M, r, I, cfg, log):
    """fast, in the model's own words: nothing is written for it, 512 tokens (run 27's free_read, for the new questions too)"""
    if r in ("NOTEF", "FACTF"):
        return R27.free_read(M, r, I, cfg, log)
    its = I[dict(NEARF="near", DRUGF="drug", NEWF="new")[r]]; R = RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["GSM_FAST"], cfg["BS_FAST"], None, log)
    return [dict(id=d["id"], text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, R)]


def read_adapter(M, r, a, path, I, cfg, log):
    sd = M.torch.load(path, map_location="cpu"); assert set(sd) == set(M.init) and all(bool(M.torch.isfinite(v).all()) for v in sd.values()), f"STOP: {path} is not a usable adapter"
    M.load_state(path); return free_read(M, r, I, cfg, log) if r in OWN_WORDS else R26.read(M, r, I, cfg, log)


def work(M, job, kind, I, cfg, out, log, info):
    if job in ("GENN", "GENX"):
        return extra_gen(M, job, I, cfg, out, log, info)
    if kind.startswith("GEN"):
        return R27.gen_job(M, job, I, cfg, out, log, info)
    if kind == "UFREE":
        return [dict(x, set=r) for r in OWN_WORDS for x in free_read(M, r, I, cfg, log)]
    if kind in ("NNEAR", "NCTL"):
        return train_job(M, *job.split("_s"), I, cfg, out, log, info)
    r, a = job.split("__"); info.update(read=r, arm=a); return read_adapter(M, r, a, os.path.join(out, "adapters", a + ".pt"), I, cfg, log)


FAILS = [0]


def run_job(M, job, I, cfg, out, log):
    """one job. Built for a night without anybody watching: a failed job that others wait for (own answers, trainings, UFREE) is tried once more in a fresh process; any other failed job, or a second
    failure, is noted as skipped and the run goes on (rerunning the notebook with this version attached makes it up); two failures in a row also end this process, the notebook starts a fresh one; a job started twice without an end is not tried again"""
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze28=freeze_hash()); why = None
    cl, tr = os.path.join(out, "claims", job), os.path.join(out, "claims", job + ".tries"); open(cl, "w").write(os.environ.get("WORKER", "0")); tries = int(open(tr).read()) if os.path.exists(tr) else 0; open(tr, "w").write(str(tries + 1))
    dep = [j for j in deps(job, I, cfg) if jload(RB.res_path(out, j)).get("skipped")]
    why = f"{dep[0]} was skipped" if dep else "NO TIME LEFT" if el + HOURS[kind] > cfg["SESSION_H"] else "FAILED: the worker process ended twice during this job" if tries >= 2 else None
    if why:                                                    # end cleanly; running the notebook again with this version attached makes it up
        RB.write_json(RB.res_path(out, job), dict(info, skipped=why, rows=[], minutes=0.0)); log(f"  {job}: skipped ({why}; {el:.1f} h since the start)"); return
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    try:
        M.reset(); rows = work(M, job, kind, I, cfg, out, log, info); FAILS[0] = 0
    except Exception:
        rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]; FAILS[0] += 1; log(f"  {job} FAILED:\n{info['skipped']}")
        if tries < 1 and (FAILS[0] >= 2 or "__" not in job):    # give the job back and start fresh
            os.remove(cl); log("  the job is given back; this worker process ends and is started again"); raise SystemExit(5)
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def verify(a, I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 28 frozen files' hash {fz} | expected {cfg['FREEZE_28']}"); assert cfg["FREEZE_28"] in (None, fz), "STOP: frozen files differ"
    CK.unit(); D = I["D"]; norm = R27.norm; W = new_items(); tests = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts") for d in I[k]} | {norm(d["q"]) for v in W.values() for d in v}
    train = [d["q"] for v in I["gen_q"].values() for d in v] + [x["q"] for x in D["trace_gsm"]] + [d["q"] for d in D["train"]] + [d["q"] for P in D["pools"].values() for d, _ in P]
    assert not tests & {norm(q) for q in train}, "STOP: a training question is also a test question"
    assert not {d["fact"] for d in D["train"]} & {d["fact"] for d in I["facts"]} and all(d["kind"] != "gsm" for P in D["pools"].values() for d, _ in P)
    P = I["gen_q"]["f_near"]; low = " ".join(d["q"] for d in P).lower(); assert not [w for w in N.OPIOIDS + ("fentanyl", "morphine", "mme", "opioid", "glucose", "cholesterol", "triglyceride", "calcium", "creatinine", "microgram", "mcg", "pound", " lb") if w in low], "STOP: the nearby practice touches a tested fact or drug"
    assert not {d["fact"] for d in P} & ({d["fact"] for d in W["near"]} | {d["fact"] for d in I["facts"]})
    seen = {N.regimen(*(lambda f, t: (f, json.loads(t)))(*x.split("|", 1))) for x in D["train_regimens"]} | {N.regimen(d["fact"], d["tuple"]) for d in D["confirm"] + D["dev"]}
    R = [N.regimen(d["fact"], d["tuple"]) for d in W["new"]]; assert len(set(R)) == len(R) and not set(R) & seen, "STOP: a new regimen was trained on"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze28") != fz]; assert not old, f"STOP: results of other files: {old}"
    log(f"VERIFY ok | dose examples { {s: len(R27.dose_examples(s, I)) for s in cfg['SEEDS']} } | nearby practice {len(P)} | tests {[len(v) for v in W.values()]} | time allowed {cfg['SESSION_H']} h | jobs {len(job_list(I, cfg))}: {job_list(I, cfg)}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    for k in ("gsm", "dolly", "mmlu", "ifeval"):
        ap.add_argument("--" + k)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        return prepare(a, cfg, log)
    I = load_items(a.out)
    if a.cmd == "verify":
        return verify(a, I, cfg, log)
    os.environ["WORKER"] = str(a.worker); RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
