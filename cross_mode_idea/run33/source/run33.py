# run33.py — run 33 (../DESIGN33.md): the combined version of run 32 (made by another contributor; training on the factor and a written working), read at run 30's cut: only the 4 strongest of 32 directions of
# each layer's update. No training: the saved adapters are attached. Also two small reads that were missing: the working against bare answers on new dose patterns, and the baseline
# "the untouched model reads the order, a calculator does the rest".
#   U33                          the untouched model on the fresh glucose and calcium questions, and on the 48 steroid questions in fast mode
#   READER                       the baseline, untrained, on the 144 notes and the 64 notes with new dose patterns
#   CHK__<setting>__<adapter>    is it the adapter whose answers are filed? (144 notes; everything else on that adapter waits for it)
#   CHK__K4__C_s*                the same at the cut, against run 32's filed answers at the cut: reported, stops nothing
#   <READ>__K4__C_s*             the tests at the cut (the verdict)      GC2__FULL__C_s*   the version without the cut, known to be damaged: does the fresh test see it?      NEWF__*__B_s*   the bare-answer control on new dose patterns      GC2__K4__NWIDE_s*   run 30's own, if attached
#   THINK2__U, THINK2__FULL__*   48 steroid questions in thinking mode, no sheet (last in the queue)
#   python run33.py prepare --out OUT --gsm .. --dolly .. --mmlu .. --ifeval .. ;  attach --out OUT --inp /kaggle/input ;  verify --out OUT ;  run --out OUT --worker K
import argparse, glob, hashlib, json, os, re, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run30 as R30
R29, R28, R27, R26, RB, Q, RD, N, X30 = R30.R29, R30.R28, R30.R27, R30.R26, R30.RB, R30.Q, R30.RD, R30.N, R30.X30
jload = R27.jload

FROZEN33 = R30.FROZEN30 + ("data33.json", "run33.py", "analysis_x33.py")
SEEDS, CUT = ("201", "202", "203"), "K4"
SHORT, LONG = ("NEWF", "GC2", "DRUGF", "FACTF", "NEARF", "FRESHF", "GSMW", "D360"), ("NOTET", "IFE", "MMLUT", "GSMT", "UNITT")
CFG = dict(R30.CFG, RUN="33", OURS_FAST=128, FREEZE_30=None, FREEZE_33=None)
HOURS = dict(R30.HOURS, CHK=0.05, U33=0.25, READER=0.25, GC2=0.2, D360=0.1, THINK2=0.4)
SAME_MIN = 0.95
FAMILY = r"(C|B|NWIDE)_s(201|202|203)"


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN33:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


kind_of = lambda job: job.split("__")[0]
own_setting = lambda a: CUT if a.startswith("NWIDE") else "FULL"     # the setting whose answers are filed


def job_list(I, cfg):
    A = sorted(cfg["ADAPTERS"]); C, B, W = ([a for a in A if a.startswith(f + "_s")] for f in ("C", "B", "NWIDE"))
    J = [f"CHK__{own_setting(a)}__{a}" for a in C + B + W] + [f"CHK__{CUT}__{a}" for a in C] + ["U33", "READER"] + [f"{r}__{CUT}__{a}" for a in C for r in SHORT] + [f"GC2__FULL__{a}" for a in C] + [f"NEWF__{s}__{a}" for a in B for s in ("FULL", CUT)] + [f"GC2__{CUT}__{a}" for a in W]
    return J + [f"{r}__{CUT}__{a}" for a in C for r in LONG] + ["THINK2__U"] + [f"THINK2__FULL__{a}" for x in SEEDS for a in (f"C_s{x}", f"B_s{x}") if a in A]


def deps(job, I, cfg):
    p = job.split("__"); return [f"CHK__{own_setting(p[2])}__{p[2]}"] if len(p) == 3 and not (p[0] == "CHK" and p[1] == own_setting(p[2])) else []


# ---------------------------------------------------------------------------------------------------------------- items
def prepare(a, cfg, log):
    R30.prepare(a, cfg, log); X = jload(os.path.join(HERE, "data33.json")); W = dict(gc2=X["gc2"], dose=X["dose"], think2=X["think2"])
    W = {k: v[:3] + v[-3:] if cfg["SMOKE"] else v for k, v in W.items()}; RB.write_json(os.path.join(a.out, "items33.json"), W); log(f"PREPARE 33: { {k: len(v) for k, v in W.items()} }")


def load_items(out):
    I = R30.load_items(out); I.update(jload(os.path.join(out, "items33.json"))); X = jload(os.path.join(HERE, "data33.json")); I["filed33"], I["bare33"], I["reader"] = X["filed"], X["bare"], X["reader"]; return I


def attach(a, cfg, log):
    """which saved adapters are attached. The half-way snapshots (*.half.pt) are not used"""
    A = {}
    for p in sorted(glob.glob(os.path.join(a.inp, "**", "adapters", "*_s*.pt"), recursive=True)):
        n = os.path.basename(p)[:-3]
        if re.fullmatch(FAMILY, n):
            assert n not in A or R26.sha(A[n]) == R26.sha(p), f"STOP: two different {n} adapters are attached, detach the wrong output: {A[n]} and {p}"
            A.setdefault(n, p)
    RB.write_json(os.path.join(a.out, "adapters.json"), A); RB.write_json(os.path.join(a.out, "adapters_sha.json"), {n: R26.sha(p) for n, p in A.items()}); log(f"ATTACHED adapters: {sorted(A)}")
    gone = [f"{f}_s{s}" for f in ("C", "B", "NWIDE") for s in SEEDS if f"{f}_s{s}" not in A]; need = [n for n in gone if n.startswith("C")]
    assert not need, f"STOP: the combined version's adapters {need} were not found. Attach the finished output of run 32's notebook (Add Input, then the notebook's output) and run again."
    log(f"  NOTE: not attached, their lines will be missing: {gone}" if gone else "  every adapter is there")


# ---------------------------------------------------------------------------------------------------------------- the baseline: read the order, then calculate
NUM = r"\d+(?:\.\d+)?"
FORM = re.compile(rf"One piece ({NUM})[^;]*; each time ({NUM})[^;]*; .* is ({NUM}) times")
drug = lambda d: d["fact"].split(":")[1]


def reading(text):
    """[amount in one piece, pieces each time, times a day] or None"""
    m = FORM.match(text.strip()); return [float(x) for x in m.groups()] if m else None


def calculated(d, text, F):
    """the calculator's part: the three numbers x the sheet's factor for the named drug"""
    v = reading(text); return None if v is None else round(v[0] * v[1] * v[2] * F[d["fact"]], 4)


def order_prompt(M, d, P):
    flat = re.sub(r"\s*\n\s*", " ", d["q"].strip()); return R26.chat(M, P["copy_the_order"] + f"Note: {flat}\nItem: {drug(d)}", False) + "Order:"


def numbers_prompt(d, line, P):
    turn = lambda a, b: f"<|im_start|>user\n{a}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n{b}"
    return "".join(turn((P["ask"] + "\n\n" if k == 0 else "") + f"Item: {a}\nOrder: {b}", c + "<|im_end|>\n") for k, (a, b, c) in enumerate(P["examples"])) + turn(f"Item: {drug(d)}\nOrder: {line}", "")


def reader_job(M, I, cfg, log, info):
    F = {e["key"]: float(e["value"]) for e in RB.sheet()["entries"] if e["key"].startswith("mme:")}; P = I["reader"]; its = [(d, "NOTEF") for d in I["D"]["confirm"]] + [(d, "NEWF") for d in I["new"]]
    its = its[:4] + its[-4:] if cfg["SMOKE"] else its; gen = lambda T, n: RD.generate26(M, T, n, cfg["BS_FAST"], None, log)
    A = gen([order_prompt(M, d, P) for d, _ in its], 64); line = [x["text"].split("\n")[0].replace("**", "").strip() for x in A]; t = time.time(); B = gen([numbers_prompt(d, o, P) for (d, _), o in zip(its, line)], 48); info["second_call_minutes"] = round((time.time() - t) / 60, 2)
    return [dict(id=d["id"], set=s, order=o, text=b["text"], answer=calculated(d, b["text"], F), tokens=a["n"] + b["n"], order_line_whole="\n" in a["text"] or a["ended"], ended=b["ended"]) for (d, s), o, a, b in zip(its, line, A, B)]


# ---------------------------------------------------------------------------------------------------------------- reads
def free(M, its, cfg, log, room):
    return [dict(id=d["id"], text=x["text"], tokens=x["n"], ended=x["ended"]) for d, x in zip(its, RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], room, cfg["BS_FAST"], None, log))]


def read(M, r, I, cfg, log):
    if r == "GC2":
        return free(M, I["gc2"], cfg, log, cfg["GSM_FAST"])
    if r == "D360":
        return free(M, I["dose"], cfg, log, cfg["OURS_FAST"])
    if r == "THINK2":
        return [dict(x, id=d["id"]) for d, x in zip(I["think2"], RD.think26(M, [M.prompt(d, True, hint=False) for d in I["think2"]], cfg["THINK"], cfg["ANS"], cfg["BS_THINK"], None, log))]
    return R30.read(M, r, I, cfg, log)


def check_adapter(M, a, s, I, cfg, log, info):
    """the 144 notes, compared right/wrong with the filed answers, question by question. At the setting the arm is filed under a mismatch stops everything on that adapter; the extra check at the cut is only reported"""
    import analysis_x20 as AX
    X = R30.read(M, "NOTEF", I, cfg, log); by = {d["id"]: d for d in I["D"]["confirm"]}; ok = {x["id"]: int(AX.classify(by[x["id"]], x["text"], "THINK")["cls"] == "right") for x in X}
    F = dict(zip(sorted(by), map(int, I["filed33"]["NOTEF"][a.replace("NWIDE", "R30") if s == own_setting(a) else a.replace("_s", "30_s")]))); info["same_as_filed"] = round(sum(ok[i] == F[i] for i in ok) / len(ok), 4); log(f"  {a} {s}: same right/wrong as filed on {info['same_as_filed']} of {len(ok)} notes")
    assert cfg["SMOKE"] or s != own_setting(a) or info["same_as_filed"] >= SAME_MIN, f"STOP: {a} does not give its filed answers again"
    return X


def work(M, job, I, cfg, out, log, info):
    if job == "U33":
        return [dict(x, set="GC2") for x in read(M, "GC2", I, cfg, log)] + [dict(x, set="THINK2_fast") for x in free(M, I["think2"], cfg, log, cfg["GSM_FAST"])]
    if job == "READER":
        return reader_job(M, I, cfg, log, info)
    if job == "THINK2__U":
        info.update(read="THINK2", arm="U"); return read(M, "THINK2", I, cfg, log)
    r, s, a = job.split("__"); info.update(R29.load_setting(M, a, s, cfg), read=r, setting=s, arm=a)
    return check_adapter(M, a, s, I, cfg, log, info) if r == "CHK" else read(M, r, I, cfg, log)


FAILS = [0]


def run_job(M, job, I, cfg, out, log):
    """run 30's run_job: a failed job that others wait for is tried once more in a fresh process; any other failed job, or a second failure, is noted as skipped and the run goes on"""
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze33=freeze_hash())
    cl, tr = os.path.join(out, "claims", job), os.path.join(out, "claims", job + ".tries"); open(cl, "w").write(os.environ.get("WORKER", "0")); tries = int(open(tr).read()) if os.path.exists(tr) else 0; open(tr, "w").write(str(tries + 1))
    dep = [j for j in deps(job, I, cfg) if jload(RB.res_path(out, j)).get("skipped")]
    why = f"{dep[0]} was skipped" if dep else "NO TIME LEFT" if el + HOURS[kind] > cfg["SESSION_H"] else "FAILED: the worker process ended twice during this job" if tries >= 2 else None
    if why:
        RB.write_json(RB.res_path(out, job), dict(info, skipped=why, rows=[], minutes=0.0)); log(f"  {job}: skipped ({why}; {el:.1f} h since the start)"); return
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    try:
        M.reset(); rows = work(M, job, I, cfg, out, log, info); FAILS[0] = 0
    except Exception:
        rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]; FAILS[0] += 1; log(f"  {job} FAILED:\n{info['skipped']}")
        if tries < 1 and (FAILS[0] >= 2 or kind in ("CHK", "U33", "READER", "THINK2")):
            os.remove(cl); log("  the job is given back; this worker process ends and is started again"); raise SystemExit(5)
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def verify(a, I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 33 frozen files' hash {fz} | expected {cfg['FREEZE_33']}"); assert cfg["FREEZE_33"] in (None, fz), "STOP: frozen files differ"
    norm = R27.norm; old_q = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts", "near", "drug", "new", "fresh", "dose") for d in I[k]}; assert not {norm(d["q"]) for d in I["gc2"]} & old_q, "STOP: a fresh question is an old one"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze33") != fz]; assert not old, f"STOP: results of other files: {old}"
    J = job_list(I, cfg); assert len(set(J)) == len(J) and all(x in J for j in J for x in deps(j, I, cfg)) and all(kind_of(j) in HOURS for j in J); log(f"VERIFY ok | adapters {sorted(cfg['ADAPTERS'])} | time allowed {cfg['SESSION_H']} h | jobs {len(J)}: {J}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "attach", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    for k in ("gsm", "dolly", "mmlu", "ifeval", "inp"):
        ap.add_argument("--" + k)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd in ("prepare", "attach"):
        return dict(prepare=prepare, attach=attach)[a.cmd](a, cfg, log)
    I = load_items(a.out); cfg["ADAPTERS"] = jload(os.path.join(a.out, "adapters.json"))
    if a.cmd == "verify":
        return verify(a, I, cfg, log)
    os.environ["WORKER"] = str(a.worker); RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
