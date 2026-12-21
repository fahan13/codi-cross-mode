# run23v2.py — run 23 RE-FROZEN before any data (../DESIGN23_v2.md; ../FREEZE_correction_2026-12-21.txt). run23.py and everything
# else frozen stay as they are; this file only changes:
#   steps  every notes arm trains round(2400 x pool size / 844) steps: the 20d pilot's number of passes over the data, as run 20d
#          and run 22 v2 did (run23.py had a flat 2,400 = 5 passes for the capacity gate instead of 11)
#   reads  descriptive only, no verdict uses them. All but AFTER are the UNTOUCHED model:
#          UFSN  fast + sheet, the answer started with "The answer is **" so that a number comes at once (16 tokens)
#          UFSW  no-think mode + sheet, asked to show its working and end with "The answer is <number>" (up to 512 tokens)
#          UFSR  as UFSW with only the ONE sheet line the note needs (a perfect lookup)
#          UFRN  as UFSN with only that one line
#          UTSL  thinking + sheet with a 2,048-token budget on the confirm notes (the teacher's 1,024 cut 43 of 96 in run 22b)
#          UTG   thinking mode on 64 GSM8K questions (reference for AFTER)
#          AFTER the thinking mode of the first repaired NTOOL seed: sheet in prompt on the dev notes, and the same 64 GSM8K questions
#   python run23v2.py prepare --out OUT --ref22b <finished run 22b output> ;  verify --out OUT ;  run --out OUT --worker K
import hashlib, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run23 as R
import run20b as RB
import run22b as R22B
import bank20b as B

FROZEN23V2 = R.FROZEN23 + ("run23v2.py", "analysis_x23v2.py")
S_STAR, N_POOL_PILOT = 2400, 844                       # the 20d pilot's pick and its pool size (run20d/report_x20dp.txt)
NUM_PREFILL, WRITE_MAX, THINK_LONG, N_GSM_THINK = "The answer is **", 512, 2048, 64
SHOW = "\nShow your working in a few short steps, then finish with this line: The answer is <number>"
SHEET_ARMS, EXTRA = ("UFSN", "UFRN", "UFSR", "UFSW"), ("UFSN", "UFRN", "UFSR", "UFSW", "UTG", "UTSL")


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN23V2:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def notes_steps(I, cfg):
    n = len(I["train"]) + len(I["pools"][str(cfg["SEEDS"][0])])
    return round(S_STAR * n / N_POOL_PILOT), n


def prepare(out, ref, log):
    PREPARE1(out, ref, lambda m: log(m.replace("| notes steps 2400", "| notes steps: see the next line")))
    p = os.path.join(out, "config.json"); cfg = R.jload(p); I = R.jload(os.path.join(out, "items23.json"))
    st, n = notes_steps(I, cfg)
    if not cfg.get("SMOKE"):
        cfg["NOTES_STEPS"] = st
    cfg.update(RUN="23v2", N_POOL_NOTES=n, WRITE_MAX=16 if cfg.get("SMOKE") else WRITE_MAX,
               THINK_LONG=2 * cfg["THINK_MAX"] if cfg.get("SMOKE") else THINK_LONG)
    RB.write_json(p, cfg)
    log(f"PREPARE 23 v2: pool {n} -> {cfg['NOTES_STEPS']} steps for every notes arm (pilot {S_STAR} x {n}/{N_POOL_PILOT})")


def job_list(I, cfg):
    J = JOBS1(I, cfg); k = J.index("UFS") + 1
    J = J[:k] + ["UFSN", "UFRN", "UFSR", "UFSW", "UTG"] + J[k:]; k = J.index("UTS") + 1
    return J[:k] + ["UTSL"] + J[k:]


def sheet_read(M, items, cfg, log, arm):
    """the untouched no-think mode with the sheet (UFRN, UFSR: only the line it needs) in its prompt; timed"""
    S = RB.sheet(); line = {e["key"]: "Reference sheet (official values): " + B.sentence(e) for e in S["entries"]}
    pre = lambda d: (line[d["fact"]] if arm in ("UFRN", "UFSR") else B.sheet_text(S)) + "\n\nQuestion: "
    start, mx, mode, ask = (NUM_PREFILL, cfg["FAST_PREFILL_MAX"], "FAST", "") if arm in ("UFSN", "UFRN") else ("", cfg["WRITE_MAX"], "FREE", SHOW)
    cfg["GEN_BATCH"] = M.cfg["GEN_BATCH"] = cfg["FAST_READ_BATCH"]; t0 = None

    def fn(its):
        nonlocal t0; t0 = time.time()                   # a retry at a smaller batch (out of memory) starts the clock again
        txt, _ = M._generate([M.prompt(dict(d, q=pre(d) + d["q"] + ask), False, hint=False) + start for d in its], mx)
        return txt
    txt = RB._gen(M, fn, items, "GEN_BATCH", cfg, log); dt = time.time() - t0
    tk = R22B.ntok(M, txt)
    rows = [dict(id=d["id"], mode=mode, text=start + t, tokens=k, cut=k >= mx - 1) for d, t, k in zip(items, txt, tk)]
    return rows, dict(n=len(items), seconds=round(dt, 2), batch=M.cfg["GEN_BATCH"], tokens_mean=round(sum(tk) / len(tk), 1))


def gsm_think_items(I):
    return sorted((d for d in I["eval"] if d["kind"] == "gsm"), key=lambda d: d["id"])[:N_GSM_THINK]


def extra_sets(arm, I):
    if arm == "UTG":
        return dict(gsm_think=gsm_think_items(I))
    if arm == "UTSL":
        return dict(confirm=I["confirm"])
    if arm in ("UFRN", "UFSR"):
        return dict(confirm=I["confirm"], dev=I["dev"])
    if arm == "AFTER":
        return dict(dev=I["dev"], gsm_think=gsm_think_items(I))
    return dict(confirm=I["confirm"], dev=I["dev"], eval22=[d for d in I["eval"] if d["kind"] != "gsm"])


def extra_read(M, arm, I, cfg, log):
    rows, timing = [], {}
    for name, its in extra_sets(arm, I).items():
        if arm in SHEET_ARMS:
            r, t = sheet_read(M, its, cfg, log, arm)
        else:
            c = dict(cfg, THINK_MAX=cfg["THINK_LONG"]) if arm == "UTSL" else dict(cfg)     # a copy: a smaller batch here stays here
            r, t = R22B.timed_think(M, its, c, log, sheet=name != "gsm_think")
        rows += [dict(x, set=name) for x in r]; timing[name] = t
    return rows, timing


def write_extra(M, job, seed, start, I, cfg, out, log):
    t0 = time.time(); rows, timing = extra_read(M, job, I, cfg, log)
    info = dict(job=job, arm=job, seed=seed, freeze23=freeze_hash(HERE), rows=rows, timing=timing, start=start, minutes=(time.time() - t0) / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min | timing {timing}")


def run_job(M, job, I, cfg, out, log):
    if job in EXTRA:
        M.reset(); write_extra(M, job, None, "untouched", I, cfg, out, log); return
    RUN1(M, job, I, cfg, out, log)
    if not job.startswith("NTOOL_s") or R.jload(RB.res_path(out, job)).get("skipped"):
        return
    try:                                                # the adapter is still the repaired one (it is reset when a job starts)
        M.save_state(os.path.join(out, "adapters", job + ".pt"))              # kept in the notebook's output, not in the zip
        if job == f"NTOOL_s{cfg['SEEDS'][0]}":
            write_extra(M, "AFTER", str(cfg["SEEDS"][0]), job, I, cfg, out, log)
    except Exception:                                   # an extra must not stop the run: logged, reported as not read
        log(f"  {job}: adapter not saved or AFTER not read:\n" + traceback.format_exc())


PREPARE1, JOBS1, RUN1 = R.prepare, R.job_list, R.run_job
R.prepare, R.job_list, R.run_job, R.freeze_hash = prepare, job_list, run_job, freeze_hash
R.INFER = R.INFER + EXTRA

if __name__ == "__main__":
    R.main()
