# xmode12b.py — runner 12b: re-score run 12's saved thinking traces with five judges (rules in DESIGN12b.md). No model is
# trained and the judged model is not run; only the judges read the traces.
#
#   python xmode12b.py selfcheck --out OUT
#   python xmode12b.py run       --out OUT --worker K [--all]
#
# OUT/traces12.json.gz holds 2,800 traces from run 12 (A4U and A5U probe traces, CAL pool traces, LAB final traces).
# Each judge writes OUT/scores/<name>.json = {trace key: score}; a finished judge is skipped on a rerun (resume).
import os, sys, json, time, gzip, argparse, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge12 as JG
import judge12b as JW
import arith2 as A2

REV17 = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"           # the Qwen3-1.7B revision of runs 10-12
REV06 = "c1899de289a04d12100db370d81485cdf75e47ca"           # the Qwen3-0.6B commit run 12's judge used
JUDGES = dict(J4W=("Qwen/Qwen3-4B", "main", "whole"), J17W=("Qwen/Qwen3-1.7B", REV17, "whole"), J17S=("Qwen/Qwen3-1.7B", REV17, "step"),
              J06W=("Qwen/Qwen3-0.6B", REV06, "whole"), J06S=("Qwen/Qwen3-0.6B", REV06, "step"))
PLAN = {0: ["J4W", "J06S", "J06W"], 1: ["J17S", "J17W"]}     # two GPUs, roughly equal time
DEFAULT12B = dict(RUN="xmode12b", DTYPE="fp16", JUDGE_BATCH=32, WHOLE_BATCH=8, JUDGE_MAX_WIN=48, JUDGE_Q=0.95, SMOKE=False, SMOKE_N=None)


def traces(out, cfg):
    T = json.load(gzip.open(os.path.join(out, "traces12.json.gz"), "rt"))
    if cfg.get("SMOKE_N"):                                   # smoke test: a few traces of every source and seed
        keep, seen = [], {}
        for t in T:
            k = (t["src"], t["seed"]); seen[k] = seen.get(k, 0) + 1
            if seen[k] <= cfg["SMOKE_N"]:
                keep.append(t)
        T = keep
    return T


def score_path(out, name):
    return os.path.join(out, "scores", f"{name}.json")


def make_judge(name, cfg, ids=None):
    mid, rev, mode = (ids or JUDGES)[name]
    return (JW.WholeJudge if mode == "whole" else JG.Judge)(mid, rev, dict(cfg, JUDGE_BATCH=cfg["WHOLE_BATCH"] if mode == "whole" else cfg["JUDGE_BATCH"]))


def run_judge(name, cfg, out, T, ids=None, log=print):
    t0 = time.time()
    J = make_judge(name, cfg, ids)
    log(f"[{name}] {J.id} ({str(J.commit)[:10]}), {(ids or JUDGES)[name][2]} mode, {len(T)} traces")
    qs, tr = [t["q"] for t in T], [t["trace"] for t in T]
    while True:
        try:
            sc = J.score(qs, tr); break
        except Exception as e:                              # out of GPU memory: halve the batch and start again
            if "out of memory" not in str(e).lower() or J.cfg["JUDGE_BATCH"] <= 1:
                raise
            import torch
            torch.cuda.empty_cache(); J.cfg["JUDGE_BATCH"] = max(1, J.cfg["JUDGE_BATCH"] // 2)
            log(f"[{name}] out of GPU memory - batch {J.cfg['JUDGE_BATCH']}")
    res = dict(name=name, model=J.id, rev=J.rev, commit=J.commit, mode=(ids or JUDGES)[name][2], minutes=(time.time() - t0) / 60,
               batch=J.cfg["JUDGE_BATCH"], scores={t["key"]: s["score"] for t, s in zip(T, sc)})
    os.makedirs(os.path.join(out, "scores"), exist_ok=True)
    tmp = score_path(out, name) + ".tmp"; json.dump(res, open(tmp, "w")); os.replace(tmp, score_path(out, name))
    log(f"[{name}] done in {res['minutes']:.1f} min")
    del J
    try:
        import torch; torch.cuda.empty_cache()
    except Exception:
        pass


def run(cfg, out, worker, all_=False):
    T = traces(out, cfg)
    names = [n for k in sorted(PLAN) for n in PLAN[k]] if all_ else PLAN[worker]
    for n in names:
        if os.path.exists(score_path(out, n)):
            print(f"[{n}] already scored - skipped", flush=True); continue
        run_judge(n, cfg, out, T, log=lambda s: print(s, flush=True))
    return 0


def selfcheck(cfg, out):
    JG.unit(); A2.unit()
    import factcheck12b as FC; FC.unit()
    T = traces(out, cfg)
    keys = [t["key"] for t in T]
    by = {}
    for t in T:
        by[(t["src"], t["seed"])] = by.get((t["src"], t["seed"]), 0) + 1
    rep = dict(n=len(T), unique=len(set(keys)) == len(keys), per_source={f"{a}|{b}": v for (a, b), v in sorted(by.items())},
               fault_traces=sum(t["src"] == "A4U" and t["think"] is not None and t["sig"] is not None and abs(t["think"] - t["sig"]) < 1e-6 for t in T))
    ok = rep["unique"]
    if not cfg["SMOKE"]:
        ok = ok and rep["n"] in (2800, 4300) and rep["fault_traces"] == 229
    # a quick, timed score of 8 traces in both modes with the smallest judge; scores must be finite
    sub = [t for t in T if t["src"] == "A4U"][:8]
    t0 = time.time()
    for mode, cls in (("step", JG.Judge), ("whole", JW.WholeJudge)):
        mid, rev, _ = JUDGES["J06S"] if not cfg["SMOKE"] else cfg["SMOKE_JUDGES"]["J06S"]
        J = cls(mid, rev, dict(cfg, JUDGE_BATCH=4))
        s = J.score([t["q"] for t in sub], [t["trace"] for t in sub])
        rep[f"{mode}_scores"] = [x["score"] for x in s]
        if mode == "whole":                                  # last-position shortcut = run 12's full-logit call on the same inputs
            pr = [(t["q"], t["trace"].strip()) for t in sub[:2]]
            a, b = J.window_scores(pr), JG.Judge.window_scores(J, pr)
            rep["whole_shortcut_max_abs_diff"] = max(abs(x - y) for x, y in zip(a, b))
            ok = ok and rep["whole_shortcut_max_abs_diff"] <= 0.05
        ok = ok and all(x["score"] is None or math.isfinite(x["score"]) for x in s)
        if mode == "step" and not cfg["SMOKE"]:            # the same judge, mode and traces as run 12: same scores up to GPU noise
            d = [abs(x["score"] - t["judge12"]) for x, t in zip(s, sub) if x["score"] is not None and t["judge12"] is not None]
            rep["step_vs_run12_max_abs_diff"] = max(d) if d else None
        del J
    rep["sec"] = time.time() - t0
    print("SELFCHECK12B", json.dumps(rep), flush=True)
    json.dump(rep, open(os.path.join(out, "selfcheck12b.json"), "w"), indent=1)
    if not ok:
        print("STOP: self-check 12b failed - send me this output", flush=True)
        return 3
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "selfcheck"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode12b"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    if cfg.get("SMOKE"):                                     # smoke test: every judge is the stand-in model
        global JUDGES
        JUDGES = {k: tuple(v) for k, v in cfg["SMOKE_JUDGES"].items()}
    if a.cmd == "selfcheck":
        return selfcheck(cfg, a.out)
    return run(cfg, a.out, a.worker, a.all)


if __name__ == "__main__":
    sys.exit(main())
