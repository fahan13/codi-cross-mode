# run21c.py — run 21c, the head-to-head (DESIGN21c.md): "why REVERT, why not a script?". Adds, on run 20b's items and seeds:
#   KEY_s*  the fast mode trained on SCRIPT labels (the answer key that sheet + formula gives for every templated pool item;
#           the best any script can do on these questions), same steps / lr / batch / pool as 20b's TOOL, from the untouched model
#   TOOL_s* 20b's REVERT arm retrained from 20b's saved step-1 state and labels (same code and seed), so it can also be read on
#           outside questions (20b did not keep its TOOL adapters)
#   UMC     the untouched model (FAST and sheet-in-prompt) on the outside questions
# Outside questions: every on-sheet MedCalc-Bench v1.2 MME row (train + test files; another group's multi-drug template).
# Reuses run 20b's frozen code (byte copies) through its worker, with the job list and the job runner extended.
#   python run21c.py prepare --out OUT --ref20b <finished run 20b output folder> --mc_test CSV --mc_train CSV
#   python run21c.py verify  --out OUT
#   python run21c.py run     --out OUT --worker K
import argparse, glob, hashlib, json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import check20b as CK

FROZEN21C = RB.FROZEN + ("run21c.py", "analysis_x21c.py")
MC = dict(repo="ncbi/MedCalc-Bench-v1.2", rev="915b1aad1fd2aa67790f369658cc365dfd440e90",
          files=("test_data_11_18_final.csv", "train_data_11_18_final.csv"), calc="Morphine Milligram Equivalents")
ORIG_RUN_JOB = RB.run_job


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN21C:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def mc_select(paths):
    """every MME-calculator row of the given MedCalc files whose drugs are all on the sheet (screen 20's off-sheet rule:
    buccal fentanyl and buprenorphine are not); sorted by file then Row Number"""
    import pandas as pd
    out = []
    for tag, p in paths:
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df["_rn"] = df["Row Number"].astype(int); df = df.sort_values("_rn")
        for _, r in df[df["Calculator Name"].str.contains(MC["calc"])].iterrows():
            note = r["Patient Note"].strip(); low = note.lower()
            out.append(dict(id=f"MC{tag}{r['_rn']:05d}", kind="medcalc", fact=None, split=tag,
                            q=f"Patient note: {note}\n\nTask: {r['Question'].strip()}", gold=float(r["Ground Truth Answer"]),
                            lo=float(r["Lower Limit"]), hi=float(r["Upper Limit"]), off_sheet=("buccal" in low or "buprenorphine" in low)))
    return out


def jobs(seeds):
    J = ["UMC"]
    for s in seeds:
        J += [f"KEY_s{s}", f"TOOL_s{s}"]
    return J


def install(out):
    cfg = json.load(open(os.path.join(out, "config.json")))
    seeds = cfg["SEEDS"]
    RB.job_list = lambda I, c: jobs(seeds)
    RB.deps = lambda job, I, c: [] if job == "UMC" else ([f"LAB_s{job.split('_s')[1]}"] if job.startswith("KEY") else
                                                         [f"LAB_s{job.split('_s')[1]}", f"S1_s{job.split('_s')[1]}"])
    RB.run_job = run_job
    return cfg


def mc_rows(M, cfg, log, out, prefix=""):
    mc = [d for d in json.load(open(os.path.join(out, "mc21c.json"))) if not d["off_sheet"]]
    return [dict(id=d["id"], mode="MC_SP" if prefix else "MC_FAST", text=t) for d, t in zip(mc, RB.gen_fast(M, mc, cfg, log, prefix))]


def run_job(M, job, I, cfg, out, log):
    t0 = time.time()
    if job.startswith("TOOL"):                               # 20b's own TOOL job (same code, labels, step-1 state and seed) ...
        ORIG_RUN_JOB(M, job, I, cfg, out, log)
        r = json.load(open(RB.res_path(out, job)))
        r["rows"] += mc_rows(M, cfg, log, out)               # ... plus the outside questions, read before the adapter is dropped
        RB.write_json(RB.res_path(out, job), r); return
    M.reset()
    if job == "UMC":
        S = RB.sheet()
        rows = mc_rows(M, cfg, log, out) + mc_rows(M, cfg, log, out, prefix=RB.B.sheet_text(S) + "\n\nQuestion: ")
        info = dict(job=job, arm="UMC", seed=None)
    else:                                                    # KEY: script labels for every pool item
        s = job.split("_s")[1]; P = I["pools"][s]
        ex = [(d, d["gold"] if d["kind"] == "gsm" else d["golds"][0]) for d in P]
        E = [M.fast_example(d, v, hint=False) for d, v in ex]
        log(f"  {job}: {len(E)} script-labelled fast examples x {cfg['STEPS']} steps")
        sk = M.train(E, cfg["STEPS"], 1000 * int(s) + 4, cfg["LR"], cfg["BATCH"], log)
        per = {}
        for d, _ in ex:
            per[d["fact"] or "gsm"] = per.get(d["fact"] or "gsm", 0) + 1
        rows = RB.read_arm(M, I, cfg, log) + mc_rows(M, cfg, log, out)
        info = dict(job=job, arm="KEY", seed=s, n_examples=len(E), per_fact=per, skipped=sk, steps=cfg["STEPS"])
    info.update(rows=rows, minutes=(time.time() - t0) / 60, freeze21c=freeze_hash(HERE))
    RB.write_json(RB.res_path(out, job), info)
    log(f"  {job} done in {info['minutes']:.1f} min")


def prepare(out, ref, mc_test, mc_train, log):
    for f in ("items20b.json", "pick.json", "config.json"):
        shutil.copy(os.path.join(ref, f), os.path.join(out, f))
    for sub in ("labels", "results", "states", "ref20b/results"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    seeds = sorted(os.path.basename(p)[4:-5] for p in glob.glob(os.path.join(ref, "labels", "L0_s*.json")))
    for s in seeds:
        for p in (f"labels/L0_s{s}.json", f"labels/S1_s{s}.json", f"results/LAB_s{s}.json", f"results/S1_s{s}.json", f"states/S1_s{s}.pt"):
            if os.path.exists(os.path.join(ref, p)):
                shutil.copy(os.path.join(ref, p), os.path.join(out, p))
    for p in glob.glob(os.path.join(ref, "results", "*.json")):
        shutil.copy(p, os.path.join(out, "ref20b", "results", os.path.basename(p)))
    if os.path.exists(os.path.join(ref, "summary_x20b.json")):
        shutil.copy(os.path.join(ref, "summary_x20b.json"), os.path.join(out, "ref20b", "summary_x20b.json"))
    mc = mc_select([("T", mc_test), ("R", mc_train)])
    RB.write_json(os.path.join(out, "mc21c.json"), mc)
    cfg = json.load(open(os.path.join(out, "config.json")))
    cfg.update(SEEDS=[int(s) for s in seeds], FREEZE_21C=None, RUN="21c")
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    log(f"PREPARE 21c: seeds {seeds} | MedCalc MME rows {len(mc)} (on-sheet {sum(not d['off_sheet'] for d in mc)}; "
        f"test {sum(d['split'] == 'T' for d in mc)}, train {sum(d['split'] == 'R' for d in mc)}) | mc hash {RB.jhash(mc)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref20b", default=None)
    ap.add_argument("--mc_test", default=None)
    ap.add_argument("--mc_train", default=None)
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        s = f"[{time.strftime('%H:%M:%S')}] {m}"; print(s, flush=True); lf.write(s + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref20b, a.mc_test, a.mc_train, log); return
    cfg = install(a.out)
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 21c frozen files' hash {fz} | expected {cfg.get('FREEZE_21C')}")
        assert cfg.get("FREEZE_21C") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        I = RB.load_items(a.out); RB.check_items(I, RB.sheet())
        two = any(v["route"] == "two-step" for v in I["pick"]["facts"].values())
        miss = [s for s in cfg["SEEDS"] if two and not os.path.exists(os.path.join(a.out, "states", f"S1_s{s}.pt"))]
        assert not miss, f"STOP: run 20b's step-1 states missing for seeds {miss}: attach the run 20b version whose output keeps states/"
        RB.recheck_stored(a.out, I, log)
        log(f"VERIFY items ok | jobs {RB.job_list(I, cfg)}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
