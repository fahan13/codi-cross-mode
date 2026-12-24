# run30.py — run 30 (../DESIGN30.md): the final version of the repair. Run 28's training with the same amount of nearby practice, but on twice as many relations and more wordings and every kind of
# unit question in turn; then, by a rule fixed before the run, only the 4 strongest of the 32 directions of each layer's update are kept (run 29's K4). Nothing has to be attached.
#   GENT, GENOa, GENOb, GENF   run 27's own-answer jobs, its code          GENN   own answers to near30.practice()
#   NWIDE_s*                   the training (run 28's, other nearby questions), fast reads at full strength, adapter saved
#   UFREE, UNITT__U            the untouched model: reads in own words; the unit questions in thinking mode
#   SW__K4__<arm>              the fast reads of the repair at the fixed setting
#   <READ>__K4__<arm>          the tests at the fixed setting (the verdict)          <READ>__FULL__<arm>   the short reads at full strength (described: what the practice does and what the cut does)
#   python run30.py prepare --out OUT --gsm train.parquet --dolly dolly.jsonl --mmlu test.parquet --ifeval input.jsonl ;  verify --out OUT ;  run --out OUT --worker K
import argparse, collections, glob, hashlib, json, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run28 as R28
import run29 as R29
import near28 as N
import near30 as X30
R27, R26, RB, CK, Q, RD = R28.R27, R28.R26, R28.RB, R28.CK, R28.Q, R28.RD
jload = R27.jload

FROZEN30 = R28.FROZEN28 + ("run29.py", "near30.py", "filed30.json", "run30.py", "analysis_x30.py")
SETTING, ARM = "K4", "NWIDE"
OWN_WORDS = R28.OWN_WORDS + ("FRESHF",)
SHORT, LONG = ("NOTEF", "GSMW", "FACTF", "NEARF", "DRUGF", "FRESHF"), ("NOTET", "IFE", "MMLUT", "GSMT", "UNITT")
TESTS = SHORT + LONG                                              # the verdict needs all of these at the fixed setting
FULL_READS = SHORT + ("NEWF",)
CFG = dict(R28.CFG, RUN="30", EXTRA_STEPS=[500, 2], N_EXTRA_MAX=1000, N_EXTRA_MIN=700, FREEZE_30=None)
HOURS = dict(R28.HOURS, GENN=0.6, NWIDE=2.1, UFREE=0.4, SW=0.1, NOTEF=0.1, GSMW=0.15, FACTF=0.2, FRESHF=0.1, UNITT=1.15)
THREE_SEEDS_H = 9.5
GEN = ["GENT", "GENOa", "GENOb", "GENF", "GENN"]


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN30:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def kind_of(job):
    return R27.kind_of(job)


def job_list(I, cfg):
    A = [f"{ARM}_s{s}" for s in cfg["SEEDS"]]; at = lambda S, T: [f"{r}__{SETTING}__{a}" for r in T for a in S]; tests = lambda S: at(S, ("SW",) + SHORT + ("NEWF",)) + at(S, LONG)
    # with a short session two seeds are finished before the third starts; the full-strength reads, only described, go last
    main = A + ["UNITT__U"] + tests(A) if cfg["SESSION_H"] >= THREE_SEEDS_H else A[:2] + ["UNITT__U"] + tests(A[:2]) + A[2:] + tests(A[2:])
    return GEN + ["UFREE"] + main + [f"{r}__FULL__{a}" for r in FULL_READS for a in A]


def deps(job, I, cfg):
    return GEN if kind_of(job) == ARM else [job.split("__")[2]] if job.count("__") == 2 else []


# ---------------------------------------------------------------------------------------------------------------- items
def prepare(a, cfg, log):
    R27.prepare(a, cfg, log); g = jload(os.path.join(a.out, "gen_q.json")); g["f_near"] = X30.practice(); W = dict(R28.new_items(), fresh=X30.fresh()); W["think_ids"] = X30.think_ids(dict(W, facts=R27.other_facts()))
    W = {k: v[:6] if cfg["SMOKE"] and k != "think_ids" else v for k, v in W.items()}; RB.write_json(os.path.join(a.out, "gen_q.json"), g); RB.write_json(os.path.join(a.out, "items30.json"), W)
    log(f"PREPARE 30: nearby practice questions {len(g['f_near'])} | new test questions { {k: len(v) for k, v in W.items()} }")


def load_items(out):
    I = R27.load_items(out); I.update(jload(os.path.join(out, "items30.json"))); return I


def unit_items(I):
    """the unit questions that are also asked in thinking mode"""
    w = set(I["think_ids"]); return [d for k in ("facts", "near", "fresh", "drug") for d in I[k] if d["id"] in w]


# ---------------------------------------------------------------------------------------------------------------- jobs
def nearby_answers(M, I, cfg, out, log, info):
    """the untouched model's own fast answers to the nearby questions, kept when finished AND right (run 28's rule); then the ones trained on are picked, every kind in turn"""
    its = I["gen_q"]["f_near"]; its = its[:12] if cfg["SMOKE"] else its; R = RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["GEN_FAST_MAX"], cfg["BS_FAST"], None, log)
    X = [dict(id=d["id"], fact=d["fact"], q=d["q"], given=d["given"], target=r["text"].strip(), tokens=r["n"], ended=r["ended"], right=X30.right(d, r["text"])) for d, r in zip(its, R)]
    for x in X:
        x["keep"] = bool(x["ended"] and x["target"] and x["right"])
    P = X30.pick([x for x in X if x["keep"] or cfg["SMOKE"]], cfg["N_EXTRA_MAX"]); chosen = {x["id"] for x in P}
    for x in X:
        x["picked"] = x["id"] in chosen
    cnt = lambda f: dict(sorted(collections.Counter(x["fact"] for x in X if f(x)).items())); share = lambda v: round(sum(x["right"] for x in v) / max(1, len(v)), 4)
    RB.write_json(os.path.join(out, "own", "GENN.json"), X); info.update(n=len(X), kept=sum(x["keep"] for x in X), picked=len(P), kept_by_fact=cnt(lambda x: x["keep"]), picked_by_fact=cnt(lambda x: x["picked"]), right_factor_given=share([x for x in X if x["given"]]), right_factor_not_given=share([x for x in X if not x["given"]]))
    log(f"  GENN: kept {info['kept']} of {len(X)}, picked {len(P)}: {info['picked_by_fact']}"); return []


def train_job(M, s, I, cfg, out, log, info):
    """run 28's train_job; only the nearby examples differ"""
    ex = R27.dose_examples(s, I); E = [R27.encode(M, M.prompt(d, False, hint=False), f"The answer is {Q.fmt(v)}.", 1024) for d, v in ex]; assert all(E), "STOP: a dose question does not fit"
    R, about = R27.replay_sets(M, I, cfg, out); X = [e for e in (R27.encode(M, M.prompt(x, False, hint=False), x["target"], 1024) for x in jload(os.path.join(out, "own", "GENN.json")) if x["picked"]) if e]
    assert cfg["SMOKE"] or len(X) >= cfg["N_EXTRA_MIN"], f"STOP: too few usable nearby examples: {len(X)}"
    steps = cfg["DOSE_STEPS"] if cfg["SMOKE"] else round(cfg["PASSES"] * len(E) / cfg["BATCH"]); sets = dict(dose=(E, steps, cfg["BATCH"]), **{k: (R[k], *cfg["REPLAY"][k]) for k in R}, f_extra=(X, *cfg["EXTRA_STEPS"]))
    seed = 1000 * int(s) + 71; ax = dict(used=len(X), mean_tokens=round(sum(len(e[0]) for e in X) / len(X))); log(f"  {ARM}_s{s}: {len(E)} dose examples x {steps} steps | own answers {about} | nearby {ax}")
    R27.fresh_start(M, seed); t = time.time(); sk, oom, curve = R27.train_sets(M, sets, seed, cfg["LR"], log); M.save_state(os.path.join(out, "adapters", f"{ARM}_s{s}.pt"))
    info.update(arm=f"{ARM}_s{s}", seed=s, n_dose=len(E), dose_steps=steps, own=about, extra=ax, extra_steps=cfg["EXTRA_STEPS"], replay_steps=cfg["REPLAY"], lr=cfg["LR"], train_seed=seed, skipped_steps=sk, steps_out_of_memory=oom, loss_curve=curve, train_minutes=round((time.time() - t) / 60, 1))
    return fast_reads(M, I, cfg, log)


def fast_reads(M, I, cfg, log):
    """run 23's fast reads (prefilled, 16 tokens), and the notes with new regimens the same way"""
    rows, cfg["GEN_BATCH"] = [], cfg["FAST_READ_BATCH"]
    for n in ("confirm", "dev", "eval22", "new"):
        its = [d for d in I["D"]["eval22"] if d["kind"] != "gsm"] if n == "eval22" else I[n]; its = its[:6] if cfg["SMOKE"] else its
        rows += [dict(id=d["id"], set=n, mode="FAST", text=x) for d, x in zip(its, RB.gen_fast(M, its, cfg, log))]
    return rows


def read(M, r, I, cfg, log):
    if r == "UNITT":                                              # thinking and answer have separate room, as in every thinking read since run 26
        its = unit_items(I); return [dict(x, id=d["id"]) for d, x in zip(its, RD.think26(M, [M.prompt(d, True, hint=False) for d in its], cfg["THINK"], cfg["ANS"], cfg["BS_THINK"], None, log))]
    if r == "FRESHF":
        its = I["fresh"]; return [dict(id=d["id"], text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["GSM_FAST"], cfg["BS_FAST"], None, log))]
    return R28.free_read(M, r, I, cfg, log) if r in OWN_WORDS else R26.read(M, r, I, cfg, log)


def work(M, job, kind, I, cfg, out, log, info):
    if job == "GENN":
        return nearby_answers(M, I, cfg, out, log, info)
    if kind.startswith("GEN"):
        return R27.gen_job(M, job, I, cfg, out, log, info)
    if job == "UFREE":
        return [dict(x, set=r) for r in OWN_WORDS for x in read(M, r, I, cfg, log)]
    if job == "UNITT__U":
        info.update(read="UNITT", arm="U"); return read(M, "UNITT", I, cfg, log)
    if kind == ARM:
        return train_job(M, job.split("_s")[1], I, cfg, out, log, info)
    r, s, a = job.split("__"); info.update(R29.load_setting(M, a, s, dict(cfg, ADAPTERS={a: os.path.join(out, "adapters", a + ".pt")})), setting=s, arm=a)
    if r == "SW":
        return fast_reads(M, I, cfg, log)
    info["read"] = r; return read(M, r, I, cfg, log)


FAILS = [0]


def run_job(M, job, I, cfg, out, log):
    """run 28's run_job: a failed job that others wait for is tried once more in a fresh process; any other failed job, or a second failure, is noted as skipped and the run goes on"""
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze30=freeze_hash())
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
        if tries < 1 and (FAILS[0] >= 2 or job.count("__") < 2):    # give the job back and start fresh
            os.remove(cl); log("  the job is given back; this worker process ends and is started again"); raise SystemExit(5)
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


BANNED = N.OPIOIDS + ("fentanyl", "morphine", "mme", "opioid", "glucose", "cholesterol", "triglyceride", "calcium", "creatinine", "microgram", "mcg", "nanogram", "pound", " lb", "yard", "foot", "feet", "month", "ounce", "mile", "mole", "gallon", "heart", "insulin", "oxygen", "stone",
                      "per second", "watt", "cubic", "ampere", "fortnight", "nautical", "centur", "pint", "angle", "the chart says", "the form asks", "when measured in", "what is this level", "the order is written", "label printer", "sara")


def verify(a, I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 30 frozen files' hash {fz} | expected {cfg['FREEZE_30']}"); assert cfg["FREEZE_30"] in (None, fz), "STOP: frozen files differ"
    CK.unit(); D = I["D"]; norm = R27.norm; W = dict(R28.new_items(), fresh=X30.fresh()); tests = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts") for d in I[k]} | {norm(d["q"]) for v in W.values() for d in v}
    train = [d["q"] for v in I["gen_q"].values() for d in v] + [x["q"] for x in D["trace_gsm"]] + [d["q"] for d in D["train"]] + [d["q"] for P in D["pools"].values() for d, _ in P]
    assert not tests & {norm(q) for q in train}, "STOP: a training question is also a test question"
    P = I["gen_q"]["f_near"]; low = " ".join(d["q"] for d in P).lower(); hit = [w for w in BANNED if w in low]; assert not hit, f"STOP: the nearby practice touches a tested fact, drug or wording: {hit}"
    assert not {d["fact"] for d in P} & {d["fact"] for v in (W["near"], W["fresh"], W["drug"], I["facts"]) for d in v} and not {d["fact"] for d in W["fresh"]} & ({d["fact"] for d in N.practice() + W["near"] + I["facts"]} | {x[0] for x in R29.DD_FACTS})
    seen = {N.regimen(*(lambda f, t: (f, json.loads(t)))(*x.split("|", 1))) for x in D["train_regimens"]} | {N.regimen(d["fact"], d["tuple"]) for d in D["confirm"] + D["dev"]}; assert not {N.regimen(d["fact"], d["tuple"]) for d in W["new"]} & seen, "STOP: a new regimen was trained on"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze30") != fz]; assert not old, f"STOP: results of other files: {old}"
    J = job_list(I, cfg); log(f"VERIFY ok | dose examples { {s: len(R27.dose_examples(s, I)) for s in cfg['SEEDS']} } | nearby practice {len(P)} | tests { {k: len(v) for k, v in W.items()} } | time allowed {cfg['SESSION_H']} h | jobs {len(J)}: {J}")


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
