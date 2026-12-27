# run34.py — run 34 (../DESIGN34.md): run 30, the main version, read on 320 glucose and calcium questions and 192 tablet questions that another contributor wrote. No training: run 30's adapters are attached.
#   U33                      the untouched model on both sets (run 33's job name, so that its runner tries it again after a failure)
#   CHK__K4__NWIDE_s*   is it run 30's adapter? (its filed answers on the 144 notes; the rest waits for it)
#   <SET>__K4__NWIDE_s*      run 30 as it is used, cut to 4 of 32 directions     <SET>__FULL__NWIDE_s*   the same before the cut (described)
#   python run34.py attach --out OUT --inp /kaggle/input ;  verify --out OUT ;  run --out OUT --worker K
import argparse, glob, hashlib, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "run33", "source")]
import run33 as R33
R30, R29, R27, R26, RB, N = R33.R30, R33.R29, R33.R27, R33.R26, R33.RB, R33.N
jload = R27.jload; SEEDS, SETS = R33.SEEDS, ("GC2", "TAB"); OWN = ("data34.json", "run34.py", "analysis_x34.py"); FROZEN34 = R33.FROZEN33 + OWN
CFG = dict(R33.CFG, RUN="34", FREEZE_34=None); HOURS = dict(U33=0.3, CHK=0.05, GC2=0.2, TAB=0.1)
OLD = os.path.dirname(os.path.abspath(R33.__file__))


def freeze_hash():
    h = hashlib.sha256()
    for n in FROZEN34:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(HERE if n in OWN else OLD, n)).encode() + b"\n")
    return h.hexdigest()


def job_list(I, cfg):
    A = sorted(cfg["ADAPTERS"]); return [f"CHK__K4__{a}" for a in A] + ["U33"] + [f"{t}__{s}__{a}" for s in ("K4", "FULL") for a in A for t in SETS]


def deps(job, I, cfg):
    p = job.split("__"); return [f"CHK__K4__{p[2]}"] if len(p) == 3 and p[0] != "CHK" else []


def load_items(out):
    X = jload(os.path.join(HERE, "data34.json")); D = R27.load_data(); smoke = jload(os.path.join(out, "config.json"))["SMOKE"]
    return dict(D=D, confirm=D["confirm"], filed33=jload(os.path.join(OLD, "data33.json"))["filed"], filed34=X["filed"], **{t: v[:3] + v[-3:] if smoke else v for t, v in X["questions"].items()})


def attach(a, cfg, log):
    A = {}
    for p in sorted(glob.glob(os.path.join(a.inp, "**", "adapters", "NWIDE_s*.pt"), recursive=True)):
        n = os.path.basename(p)[:-3]
        if re.fullmatch(r"NWIDE_s(201|202|203)", n):
            assert n not in A or R26.sha(A[n]) == R26.sha(p), f"STOP: two different {n} adapters are attached: {A[n]} and {p}"
            A.setdefault(n, p)
    gone = [f"NWIDE_s{s}" for s in SEEDS if f"NWIDE_s{s}" not in A]; assert not gone, f"STOP: run 30's adapters {gone} were not found. Add Input, then the finished output of run 30's notebook, and run again."
    RB.write_json(os.path.join(a.out, "adapters.json"), A); RB.write_json(os.path.join(a.out, "adapters_sha.json"), {n: R26.sha(p) for n, p in A.items()}); log(f"ATTACHED adapters: {sorted(A)}")


def work(M, job, I, cfg, out, log, info):
    if job == "U33":
        return [dict(x, set=t) for t in SETS for x in R33.free(M, I[t], cfg, log, cfg["GSM_FAST"])]
    r, s, a = job.split("__"); info.update(R29.load_setting(M, a, s, cfg), read=r, setting=s, arm=a)
    return R33.check_adapter(M, a, s, I, cfg, log, info) if r == "CHK" else R33.free(M, I[r], cfg, log, cfg["GSM_FAST"])


def verify(I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 34 frozen files' hash {fz} | expected {cfg['FREEZE_34']}"); assert cfg["FREEZE_34"] in (None, fz), "STOP: frozen files differ"
    J = job_list(I, cfg); assert len(set(J)) == len(J) and all(x in J for j in J for x in deps(j, I, cfg)); log(f"VERIFY ok | time allowed {cfg['SESSION_H']} h | jobs {len(J)}: {J}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["attach", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0); ap.add_argument("--inp")
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "attach":
        return attach(a, cfg, log)
    I = load_items(a.out); cfg["ADAPTERS"] = jload(os.path.join(a.out, "adapters.json"))
    if a.cmd == "verify":
        return verify(I, cfg, log)
    os.environ["WORKER"] = str(a.worker); R33.deps, R33.work, R33.HOURS, R33.freeze_hash = deps, work, HOURS, freeze_hash      # run 33's job runner (failures, time limit) with this file's jobs
    RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, R33.run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
