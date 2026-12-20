# run20c.py — run 20c, the ONE follow-up attempt after run 20b's REPAIR FAILS (DESIGN20c.md). Run 20b stays a fail. Two fixes found
# by a post hoc look at 20b's raw files (run20c/diagnosis_20b_post_hoc.txt), frozen before any run-21c or run-20c data:
#   FIX A  step 1's thinking examples show the working: the sheet sentence + one worked line ("10 mg x 4.7 = 47 MME"), so the thinking
#          mode does not learn to answer applied questions with no working (in 20b the checker's rule r3 then threw away 40% of the
#          RIGHT step-1 labels: 447 of 1,107, vs 3 of 604 before step 1)
#   FIX B  checker rule r5: a label equal to the fact's sheet value (or an also-right value) is rejected when the question's amount
#          is not 1 (in 20b, 47 kept step-1 labels were the bare factor, e.g. "4.7" for 95 mg of methadone)
# Everything else is run 20b's frozen code (byte copies): items, arms U SP PLAC S1 TOOL UNF, steps, lr, analysis and its bars.
# New seeds (204-206) and new eval draws (EVAL_SEED 2021).
# GATE (pre-registered): run only if run 21c's SCRIPT/KEY arm (answer-key labels, same recipe) reaches pooled F >= 0.60 on 20b's facts,
# i.e. perfect labels CAN fix the fast mode; else the ceiling is the fast mode, not REVERT's labels, and 20c would be wasted (exit 3,
# --force overrides and is logged).
#   python run20c.py prepare --out OUT --ref21c <finished run 21c output folder> --gsm DIR [--force]
#   python run20c.py verify  --out OUT
#   python run20c.py run     --out OUT --worker K
import argparse, json, os, random, sys, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import run20b as RB
import check20b as CK
import bank20 as BK
import bank20b as B
import analysis_x20b as AN

FROZEN20C = RB.FROZEN + ("run20c.py", "analysis_x20c.py")
CFG20C = dict(RUN="run20c", SEEDS=[204, 205, 206], EVAL_SEED=2021, FREEZE_20C=None)
GATE_F, LEARN_F = 0.60, 0.50
_CHECK0 = CK.check


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN20C:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


# ------------------------------------------------------------------ FIX B: checker rule r5
def check20c(S, item, trace, answer_text):
    c = _CHECK0(S, item, trace, answer_text)
    r5 = True
    if item.get("fact") and c["label"] is not None and abs(float(item.get("mult", 1.0)) - 1.0) > 1e-9:
        e = next(x for x in S["entries"] if x["key"] == item["fact"])
        vals = [e["value"]] + list(e["also_right"])
        r5 = not any(abs(c["label"] - v) <= 1e-6 * max(1.0, abs(v)) for v in vals)
    c.update(r5=bool(r5), ok=bool(c["ok"] and r5))
    return c


def unit20c():
    CK.unit()
    S = RB.sheet(); e = next(x for x in S["entries"] if x["key"] == "mme:methadone")
    it = dict(fact="mme:methadone", q="A man takes 95 mg of oral methadone per day. What is this daily dose in morphine milligram equivalents (MME)?",
              unit="MME", dim=None, mult=95.0)
    c = check20c(S, it, "The factor is 4.7. 95 x 4.7 = 446.5", "The answer is 4.7."); assert not c["r5"] and not c["ok"], c
    c = check20c(S, it, "The factor is 4.7. 95 x 4.7 = 446.5", "The answer is 446.5."); assert c["r5"] and c["ok"], c
    one = dict(it, q="A man takes 1 mg of oral methadone per day. What is this daily dose in MME?", mult=1.0)
    c = check20c(S, one, "1 x 4.7 = 4.7", "The answer is 4.7."); assert c["r5"] and c["ok"], c          # amount 1: the factor IS the answer
    g = dict(fact=None, q="q", unit=None, dim=None)
    assert check20c(S, g, "3 + 4 = 7", "The answer is 7")["r5"]
    return e["value"]


# ------------------------------------------------------------------ FIX A: step 1's thinking examples show the working
def worked(e):
    v = e["value"]
    return f" To use it on an amount, multiply by {BK.fmt(v)}: for example, 10 {e['ua']} x {BK.fmt(v)} = {BK.fmt(round(10 * v, 6))} {e['ub']}."


def step1_job(M, I, s, cfg, out, log, info):
    """run 20b's step1_job with ONE change (FIX A): the thinking examples' trace = the sheet sentence + a worked line"""
    S = RB.sheet(); ent = {e["key"]: e for e in S["entries"]}
    P = I["pools"][s]; L0 = json.load(open(os.path.join(out, "labels", f"L0_s{s}.json")))
    fits = (lambda d: len(M.tok(M.prompt(d, True, hint=False) + "<think>\n" + L0[d["id"]]["trace"])["input_ids"]) + 24 <= cfg["MAX_TRAIN_TOK"]) \
        if hasattr(M, "tok") else (lambda d: True)
    replay_src = [d for d in P if d["kind"] == "gsm" and L0[d["id"]]["closed"] and L0[d["id"]]["label"] is not None
                  and abs(L0[d["id"]]["label"] - d["gold"]) < 1e-6 and fits(d)]
    two = RB.two_step(I); todo = list(two); rounds = []
    for rnd in (1, 2):
        fe = [(d, ent[d["fact"]]) for f in two for d in I["train_bare"][f]]
        fex = [M.fast_example(d, e["value"], hint=False) for d, e in fe]
        tex = [M.think_example(d, B.sentence(e) + worked(e), e["value"], hint=False) for d, e in fe]          # FIX A
        rng = random.Random(1000 * int(s) + 10 + rnd)
        rep = [M.think_example(d, L0[d["id"]]["trace"], L0[d["id"]]["label"], hint=False) for d in rng.sample(replay_src, min(len(tex), len(replay_src)))]
        log(f"  S1_s{s} round {rnd}: facts {todo} | {len(fex)} fast + {len(tex)} thinking fact examples (worked) + {len(rep)} replay")
        sk = M.train(fex, cfg["S1_FAST"], 1000 * int(s) + 20 + rnd, cfg["LR"], cfg["BATCH"], log, mix=(tex + rep, cfg["S1_THINK"], cfg["BATCH_THINK"]))
        its = [d for d in P if d["fact"] in two]
        labels = RB.label(M, its, cfg, log)
        rate = {f: sum(labels[d["id"]]["r4"] for d in its if d["fact"] == f) / max(1, sum(d["fact"] == f for d in its)) for f in two}
        r3 = sum(labels[d["id"]]["r3"] for d in its) / max(1, len(its))
        rounds.append(dict(round=rnd, rate=rate, r3_pass=r3, n_fast=len(fex), n_think=len(tex), n_replay=len(rep), skipped=sk))
        log(f"  S1_s{s} step-1 check round {rnd}: {rate} | r3 pass {r3:.2f}")
        todo = [f for f in two if rate[f] < cfg["S1_MIN"]]
        if not todo:
            break
    M.save_state(os.path.join(out, "states", f"S1_s{s}.pt"))
    RB.write_json(os.path.join(out, "labels", f"S1_s{s}.json"), dict(labels=labels, not_fixed=todo, rounds=rounds))
    info.update(rounds=rounds, not_fixed=todo)
    return RB.read_arm(M, I, cfg, log)


def install():
    CK.check = check20c                 # RB.label and RB.recheck_stored call CK.check at run time
    RB.step1_job = step1_job            # RB.run_job calls step1_job at run time
    RB.freeze_hash = freeze_hash        # every result records run 20c's frozen files' hash


# ------------------------------------------------------------------ the gate: run 21c's answer-key (KEY) arm
def gate(ref21c):
    """KEY's pooled F (run 20b's F, floor min(U, PLAC) from 20b's U and PLAC, 20b's testable facts) and per-fact F"""
    I = json.load(open(os.path.join(ref21c, "items20b.json")))
    R = {}
    for sub, arms in (("ref20b/results", ("U", "PLAC")), ("results", ("KEY",))):
        for p in sorted(os.listdir(os.path.join(ref21c, sub))):
            r = json.load(open(os.path.join(ref21c, sub, p)))
            if r["arm"] in arms:
                R[r["job"]] = r
    seeds = sorted({r["seed"] for r in R.values() if r["arm"] == "KEY"}, key=int)
    assert len(seeds) >= 2, f"STOP: run 21c's KEY arm has fewer than 2 seeds ({seeds}): attach the FINISHED run 21c version"
    sm = json.load(open(os.path.join(ref21c, "ref20b", "summary_x20b.json")))
    facts = I["pick"]["fast_faulty"]; testable = set(sm["testable"])
    A = AN.arms_of(I, R); V, _ = AN.vectors(I, A, facts)
    M = AN.measures(V, facts, testable, seeds)
    F = float(M["KEY"]["F"]); Ff = {f: float(M["KEY"]["F_fact"][f]) for f in facts}
    return dict(key_F=F, key_F_fact=Ff, seeds=seeds, testable=sorted(testable), learnable=sorted(f for f in testable if Ff[f] >= LEARN_F),
                go=F >= GATE_F, rule=f"KEY pooled F >= {GATE_F}; learnable = testable facts with KEY F >= {LEARN_F}")


def prepare(out, ref21c, gsm, force, log):
    G = gate(ref21c)
    G["forced"] = bool(force and not G["go"])
    RB.write_json(os.path.join(out, "gate20c.json"), G)
    log(f"GATE 20c: KEY pooled F {G['key_F']:.3f} (needs >= {GATE_F}) -> {'GO' if G['go'] else 'STOP'} | per fact "
        f"{ {f: round(v, 2) for f, v in G['key_F_fact'].items()} } | learnable {G['learnable']}" + (" | FORCED" if G["forced"] else ""))
    if not G["go"] and not force:
        log("STOP: perfect labels do not fix the fast mode either (run 21c's KEY arm), so the ceiling is the fast mode, not REVERT's labels. "
            "Run 20c is not run (pre-registered, DESIGN20c section 2). Nothing was trained."); sys.exit(3)
    pick = json.load(open(os.path.join(ref21c, "pick.json")))
    cfg = json.load(open(os.path.join(ref21c, "config.json")))   # run 20b's settings as run (model, steps, lr, sizes), carried by 21c
    for k in [k for k in cfg if k.startswith("FREEZE")]:
        cfg.pop(k)
    cfg.update(CFG20C)
    RB.write_json(os.path.join(out, "pick.json"), pick)
    I = RB.make_items(pick, cfg, gsm); RB.check_items(I, RB.sheet())
    RB.write_json(os.path.join(out, "items20b.json"), I)
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    log(f"PREPARE 20c: facts {pick['fast_faulty']} | seeds {cfg['SEEDS']} | eval {len(I['eval'])} | pools {[len(p) for p in I['pools'].values()]} | "
        f"step-1 facts {list(I['train_bare'])} | items hash {RB.jhash(I)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref21c", default=None)
    ap.add_argument("--gsm", default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    install()
    if a.cmd == "prepare":
        prepare(a.out, a.ref21c, a.gsm, a.force, log); return
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    if a.cmd == "verify":
        fz = freeze_hash(); log(f"VERIFY 20c frozen files' hash {fz} | expected {cfg.get('FREEZE_20C')}")
        assert cfg.get("FREEZE_20C") in (None, fz), "STOP: frozen files differ"
        unit20c()
        I = RB.load_items(a.out); RB.check_items(I, RB.sheet())
        RB.recheck_stored(a.out, I, log)
        log(f"VERIFY items ok | jobs {RB.job_list(I, cfg)} | gate {json.load(open(os.path.join(a.out, 'gate20c.json')))['go']}")
    else:
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
