# run21b.py — run 21b, the WRONG-SHEET arm (DESIGN21b.md): run 20b's REVERT pipeline (step 1 + checked thinking labels -> fast
# mode) again on the same items and seeds, but with a sheet whose values for the screen's fast-faulty facts are all x1.3.
# Question: does REVERT's repair follow the sheet (the fast mode learns the wrong values), or would the same training repair
# toward the truth anyway? Reuses run 20b's frozen code unchanged (byte copies) by swapping its sheet() and job list.
#   python run21b.py prepare --out OUT --ref20b <finished run 20b output folder>
#   python run21b.py verify  --out OUT
#   python run21b.py run     --out OUT --worker K
import argparse, copy, glob, hashlib, json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB
import check20b as CK

WRONG_MULT = 1.3
FROZEN21B = RB.FROZEN + ("run21b.py", "analysis_x21b.py")


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN21B:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


def wrong_sheet(S, facts):
    """the sheet with every listed fact's value x WRONG_MULT (6 significant digits) and no also-right values"""
    W = copy.deepcopy(S)
    for e in W["entries"]:
        if e["key"] in facts:
            e["true_value"] = e["value"]; e["value"] = float(f"{e['value'] * WRONG_MULT:.6g}"); e["also_right"] = []
    W["name"] = S.get("name", "") + " (run 21b WRONG sheet: fast-faulty facts x1.3)"
    return W


def install(out):
    """point run 20b's code at the wrong sheet and at 21b's job list (S1 and TOOL per seed, seed by seed)"""
    WS = json.load(open(os.path.join(out, "sheet21b_wrong.json")))
    RB.sheet = lambda: WS
    seeds = json.load(open(os.path.join(out, "config.json")))["SEEDS"]

    def job_list(I, cfg):
        has_two = any(v["route"] == "two-step" for v in I["pick"]["facts"].values())
        J = []
        for s in seeds:
            J += ([f"S1_s{s}"] if has_two else []) + [f"TOOL_s{s}"]
        return J
    RB.job_list = job_list
    return WS


def prepare(out, ref, log):
    """copy run 20b's items, its untouched-model labels (L0) and LAB results (the S1/TOOL dependencies), and its arms for the analysis"""
    for f in ("items20b.json", "pick.json", "config.json"):
        shutil.copy(os.path.join(ref, f), os.path.join(out, f))
    os.makedirs(os.path.join(out, "labels"), exist_ok=True); os.makedirs(os.path.join(out, "results"), exist_ok=True)
    os.makedirs(os.path.join(out, "ref20b", "results"), exist_ok=True)
    seeds = sorted(os.path.basename(p)[4:-5] for p in glob.glob(os.path.join(ref, "labels", "L0_s*.json")))
    for s in seeds:
        shutil.copy(os.path.join(ref, "labels", f"L0_s{s}.json"), os.path.join(out, "labels", f"L0_s{s}.json"))
        shutil.copy(os.path.join(ref, "results", f"LAB_s{s}.json"), os.path.join(out, "results", f"LAB_s{s}.json"))
    for p in glob.glob(os.path.join(ref, "results", "*.json")):
        if os.path.basename(p).split("_")[0].split(".")[0] in ("U", "PLAC", "TOOL", "UNF", "S1"):
            shutil.copy(p, os.path.join(out, "ref20b", "results", os.path.basename(p)))
    sm = os.path.join(ref, "summary_x20b.json")
    if os.path.exists(sm):
        shutil.copy(sm, os.path.join(out, "ref20b", "summary_x20b.json"))
    I = json.load(open(os.path.join(out, "items20b.json")))
    WS = wrong_sheet(RB.sheet(), I["pick"]["fast_faulty"])
    RB.write_json(os.path.join(out, "sheet21b_wrong.json"), WS)
    cfg = json.load(open(os.path.join(out, "config.json")))
    cfg.update(SEEDS=[int(s) for s in seeds], FREEZE_21B=None, RUN="21b")
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"), indent=1)
    log(f"PREPARE 21b: seeds {seeds} | wrong values " +
        str({e["key"]: (e["true_value"], e["value"]) for e in WS["entries"] if "true_value" in e}))


def gate(out, force):
    """pre-registered: run only if run 20b's verdict is REPAIR WORKS (FORCE = Fahan's explicit, logged override)"""
    p = os.path.join(out, "ref20b", "summary_x20b.json")
    v = json.load(open(p))["verdict"] if os.path.exists(p) else "MISSING"
    return v, (v == "REPAIR WORKS" or force)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref20b", default=None)
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        s = f"[{time.strftime('%H:%M:%S')}] {m}"; print(s, flush=True); lf.write(s + "\n"); lf.flush()
    if a.cmd == "prepare":
        prepare(a.out, a.ref20b, log); return
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    if a.cmd == "verify":
        v, go = gate(a.out, a.force)
        log(f"VERIFY 21b: run 20b verdict '{v}' | force {a.force} | go {go}")
        if not go:
            log("STOP: run 20b did not give REPAIR WORKS, so the wrong-sheet arm cannot tell anything (DESIGN21b section 2)"); sys.exit(3)
        fz = freeze_hash(); log(f"VERIFY frozen files' hash {fz} | expected {cfg.get('FREEZE_21B')}")
        assert cfg.get("FREEZE_21B") in (None, fz), "STOP: frozen files differ"
        CK.unit()
        install(a.out)
        I = RB.load_items(a.out); RB.check_items(I, RB.BK.load_sheet(os.path.join(HERE, "sheet20.json")))
        RB.recheck_stored(a.out, I, log)                    # the untouched model's labels, re-checked against the WRONG sheet
        log(f"VERIFY items ok | jobs {RB.job_list(I, cfg)}")
    else:
        install(a.out)
        RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
