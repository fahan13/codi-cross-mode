# run24.py — run 24 (../DESIGN24.md): fair reads of "just put the sheet in the prompt" on the UNTOUCHED model; nothing is trained and no
# input has to be attached. Items: run 20d's 360 fresh-fact questions and run 22b's 96 notes (items24.json), each with the sheet it had.
#   U      fast, no sheet (speed reference; must repeat the filed answers)
#   UFSL   fast + sheet exactly as filed ("The answer is" prefilled), but 256 tokens instead of 16
#   UFSN   fast + sheet, the answer started with "The answer is **" so that a number comes at once (16 tokens)
#   UFSW   no-think mode + sheet, asked to show its working and end with "The answer is <number>" (512 tokens)
#   UFSR   as UFSW with only the ONE sheet line the question needs (a perfect lookup)
#   UFRN   as UFSN with only that one line
#   UTSL   thinking + sheet with a 2,048-token budget (notes only; the filed read had 1,024)
#   python run24.py prepare --out OUT ;  verify --out OUT ;  run --out OUT --worker K
import argparse, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import bank20b as B
import check20b as CK
import ext20d as X
import pilot20d as P
X.install()

FROZEN24 = RB.FROZEN + ("pilot20d.py", "analysis_x20dp.py", "sheet20d_cand.json", "ext20d.py", "items24.json", "run24.py", "analysis_x24.py")
CFG = dict(RUN="24", MODEL="qwen3-1.7b", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e", DTYPE="fp16", LORA_R=32, LORA_ALPHA=64,
           MAX_TRAIN_TOK=1024, WARMUP_STEPS=20, GRAD_CLIP=1.0, GRAD_CKPT=True, LR=1e-4, BATCH=4, BATCH_THINK=2, GEN_BATCH=16, THINK_BATCH=16,
           READ_BATCH=16, FAST_PREFILL_MAX=16, LONG_MAX=256, WRITE_MAX=512, THINK_MAX=2048, ANS_MAX=48, SMOKE=False, FREEZE_24=None)
NUM_PREFILL = "The answer is **"
SHOW = "\nShow your working in a few short steps, then finish with this line: The answer is <number>"
JOBS = ("UTSL_notes", "UFSW_fresh", "UFSR_fresh", "UFSL_fresh", "UFSW_notes", "UFSR_notes", "UFSL_notes", "UFSN_fresh", "UFSN_notes", "UFRN_fresh", "UFRN_notes", "U_fresh", "U_notes")
N_SMOKE = 4


def jload(p):
    return json.load(open(p))


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN24:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


SHEET20 = RB.sheet                                   # run 20's 18 facts: the sheet run 22b used on the notes


def sheet_of(which):
    return X.merged_sheet(HERE) if which == "fresh" else SHEET20()          # fresh: the 29-fact sheet run 20d used


def items(which, cfg):
    I = [d for d in jload(os.path.join(HERE, "items24.json"))["items"] if d["set"] == which]
    return I[:N_SMOKE] if cfg.get("SMOKE") else I


def prefix(arm, which):
    """item -> the text put before the question"""
    if arm == "U":
        return lambda d: ""
    S = sheet_of(which); full = B.sheet_text(S) + "\n\nQuestion: "
    if arm not in ("UFRN", "UFSR"):
        return lambda d: full
    line = {e["key"]: "Reference sheet (official values): " + B.sentence(e) + "\n\nQuestion: " for e in S["entries"]}
    return lambda d: line[d["fact"]]


def settings(arm, cfg):
    """(answer start, token limit, reader mode, extra request)"""
    return {"U": (RB.PREFILL, cfg["FAST_PREFILL_MAX"], "FAST", ""), "UFSL": (RB.PREFILL, cfg["LONG_MAX"], "FREE", ""),
            "UFSN": (NUM_PREFILL, cfg["FAST_PREFILL_MAX"], "FAST", ""),
            "UFRN": (NUM_PREFILL, cfg["FAST_PREFILL_MAX"], "FAST", ""), "UFSW": ("", cfg["WRITE_MAX"], "FREE", SHOW),
            "UFSR": ("", cfg["WRITE_MAX"], "FREE", SHOW)}[arm]


def ntok(M, texts):
    return [len(M.tok(t, add_special_tokens=False)["input_ids"]) for t in texts]


def read(M, arm, which, its, cfg, log):
    t0 = time.time()
    if arm == "UTSL":
        RB.sheet = lambda: sheet_of(which)           # the teacher's prompt reads the sheet through run20b.sheet
        L = P.tutor(M, its, cfg, log, None); dt = time.time() - t0; X_ = [L[d["id"]] for d in its]
        tk = ntok(M, [x["trace"] + "\n" + (x["text"] or "") for x in X_])
        rows = [dict(id=d["id"], mode="THINK", text=x["text"] or "", trace=x["trace"], closed=x["closed"], cut=not x["closed"], tokens=k) for d, x, k in zip(its, X_, tk)]
        return rows, dt, cfg["THINK_BATCH"]
    pre = prefix(arm, which); start, mx, mode, ask = settings(arm, cfg); cfg["READ_BATCH_NOW"] = cfg["READ_BATCH"]

    def fn(xs):
        nonlocal t0; t0 = time.time()                # a retry at a smaller batch (out of memory) starts the clock again
        return M._generate([M.prompt(dict(d, q=pre(d) + d["q"] + ask), False, hint=False) + start for d in xs], mx)[0]
    txt = RB._gen(M, fn, its, "READ_BATCH_NOW", cfg, log); dt = time.time() - t0
    rows = [dict(id=d["id"], mode=mode, text=start + t, tokens=k, cut=k >= mx - 1) for d, t, k in zip(its, txt, ntok(M, txt))]
    return rows, dt, cfg["READ_BATCH_NOW"]


def run_job(M, job, I, cfg, out, log):
    arm, which = job.split("_"); its = I[which]; M.reset()
    rows, dt, bs = read(M, arm, which, its, cfg, log)
    info = dict(job=job, arm=arm, set=which, freeze24=freeze_hash(), rows=rows, seconds=round(dt, 2), batch=bs, n=len(rows),
                tokens_mean=round(sum(r["tokens"] for r in rows) / len(rows), 1), minutes=dt / 60)
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {dt / 60:.1f} min | {dt / len(rows):.3f} s per answer | batch {bs} | {info['tokens_mean']} tokens | cut {sum(r['cut'] for r in rows)}/{len(rows)}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0); a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cp = os.path.join(a.out, "config.json")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        RB.write_json(cp, dict(CFG)); log(f"PREPARE 24 ok | jobs {JOBS}"); return
    cfg = jload(cp); I = {w: items(w, cfg) for w in ("fresh", "notes")}
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 24 frozen files' hash {fz} | expected {cfg.get('FREEZE_24')}")
        assert cfg.get("FREEZE_24") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        assert cfg.get("SMOKE") or (len(I["fresh"]), len(I["notes"])) == (360, 96)
        for w in I:
            keys = {e["key"] for e in sheet_of(w)["entries"]}
            assert all(d["fact"] in keys and B.needs(sheet_of(w), d["q"]) == d["fact"] for d in I[w]), f"STOP: sheet line lookup ({w})"
        log(f"VERIFY ok | fresh {len(I['fresh'])} | notes {len(I['notes'])}"); return
    RB.job_list = lambda I_, c: list(JOBS); RB.deps = lambda j, I_, c: []; RB.load_items = lambda o: I; RB.run_job = run_job
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
