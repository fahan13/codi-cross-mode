# analysis_x20d.py — run 20d MAIN analysis (../DESIGN20d_main.md). The verdict is run 20b's (REPAIR WORKS / REPAIR FAILS / NOT
# TESTABLE, same bars, same code: analysis_x20b.analyse) on the CONFIRM facts; the same reading on the DEV facts (run 20b's
# MME/dose facts) is reported, not the verdict. Each view reads the eval set without the other view's fact questions, so
# "other facts" (collateral) are the sheet facts nobody trained on.
# Also the direct head-to-head (Fahan's ask): % right on the faulty-fact questions for untouched, sheet in prompt, placebo,
# unchecked labels, script labels and REVERT, same questions, with bootstrap intervals for REVERT - script and REVERT - placebo,
# and the REVERT labels' precision (answer key used for reporting only).
#   python analysis_x20d.py --out OUT     -> report_x20d.txt, summary_x20d.json, head_to_head_20d.png
import argparse, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import ext20d as X
X.install()
import analysis_x20 as AX
import analysis_x20b as AN

ARMS = ("U", "SP", "PLAC", "UNF", "KEY", "TOOL")
NAMES = {"U": "untouched", "SP": "sheet in prompt", "PLAC": "placebo", "UNF": "unchecked labels", "KEY": "script labels", "TOOL": "REVERT"}


def load(out):
    I = json.load(open(os.path.join(out, "items20d.json")))
    R = {}
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p)); R[r["job"]] = r
    pk = json.load(open(os.path.join(out, "picks20d.json")))
    return I, R, pk


def view(I, R, pk, facts, other):
    """run 20b's analysis on one fact set; the other set's questions are left out of the eval set"""
    Iv = dict(I, eval=[d for d in I["eval"] if d.get("fact") not in other])
    fx = {f: dict(I["pick"]["facts"][f]) for f in facts}
    if pk["route"] == "tutor":
        for f in fx:
            fx[f]["route"] = "tutor"                    # no step 1 in the tutor route (run 20b's reading needs S1 only for two-step facts)
    Iv["pick"] = dict(I["pick"], fast_faulty=list(facts), facts=fx)
    Rv = {j: r for j, r in R.items() if r.get("arm") in ("U", "PLAC", "TOOL", "UNF", "KEY", "S1")}
    if not any(r["arm"] == "UNF" for r in Rv.values()):    # checker used as flags only: unchecked labels = REVERT's labels
        for j, r in list(Rv.items()):
            if r["arm"] == "TOOL":
                Rv["UNF_s" + r["seed"]] = dict(r, arm="UNF", job="UNF_s" + r["seed"], alias_of=j)
    AN.load = lambda out: (Iv, Rv, {})
    A = AN.analyse(None)
    if "parts" in A:
        if pk["route"] == "tutor":
            A["readings"]["claim_by_route"] = "sheet-reading tutor: the written mode reads the sheet while it labels (sheet-assisted repair)"
        if any(r.get("alias_of") for r in Rv.values()):
            A["readings"]["checker"] = "n/a: the pilot kept the checker as flags only, so unchecked labels = REVERT's labels"
    return Iv, Rv, A


def h2h(Iv, Rv, A, B_BOOT=4000, seed=20):
    """% right on the testable faulty-fact eval questions per arm (pooled over seeds), with bootstrap differences"""
    if "testable" not in A or not A["testable"]:
        return None
    arms = AN.arms_of(Iv, Rv); T = A["testable"]
    V, ids = AN.vectors(Iv, arms, T)
    tk = {d["id"]: d.get("tkey") or d["id"] for d in Iv["eval"]}
    cl = {}
    for f in T:
        g = {}
        for j, i in enumerate(ids[f]):
            g.setdefault(tk[i], []).append(j)
        cl[f] = [np.array(v) for v in g.values()]
    def right(arm, idx, sd):
        if arm not in V:
            return float("nan")
        ss = ["all"] if arm in ("U", "SP") else sd
        num = sum(V[arm][s][f][1][idx[f]].sum() for s in ss for f in T); den = sum(len(idx[f]) for s in ss for f in T)
        return num / den if den else float("nan")
    seeds = sorted(A["seeds"]); full = {f: np.arange(len(ids[f])) for f in T}
    pt = {a: right(a, full, seeds) for a in ARMS}
    rng = np.random.default_rng(seed); dk, dp = [], []
    for _ in range(B_BOOT):
        sd = list(rng.choice(seeds, len(seeds), replace=True))
        idx = {f: np.concatenate([cl[f][c] for c in rng.integers(0, len(cl[f]), len(cl[f]))]) for f in T}
        t = right("TOOL", idx, sd); dk.append(t - right("KEY", idx, sd)); dp.append(t - right("PLAC", idx, sd))
    ci = lambda x: [float(np.quantile(x, 0.025)), float(np.quantile(x, 0.975))]
    return dict(right=pt, n_questions=int(sum(len(ids[f]) for f in T)), facts=T, tool_minus_key=pt["TOOL"] - pt["KEY"], ci_key=ci(dk),
                tool_minus_plac=pt["TOOL"] - pt["PLAC"], ci_plac=ci(dp))


def label_precision(out, I, R, pk, facts):
    """REVERT's (TOOL) training labels on the faulty-fact pool questions: share right / on a confusion target / other
    (answer key used for reporting only), per seed and fact set"""
    import run20d as RD
    RD.OUT_DIR[0] = out
    cfg = json.load(open(os.path.join(out, "config.json")))
    by = {d["id"]: d for d in I["pools"][str(cfg["SEEDS"][0])]}
    def cls(d, v):
        if any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in d["golds"]):
            return "right"
        return "hit" if any(AX.match(v, t["value"], AX.TOL_HIT, 0) for t in d["targets"]) else "other"
    out_ = {}
    for j, r in sorted(R.items()):
        if r.get("arm") not in ("TOOL", "UNF"):
            continue
        s = r["seed"]
        if pk["route"] == "tutor":
            TL = RD.tool_labels(out, I, cfg, pk); lab = {i: TL[i][0] for i in r["ids"]}
        else:
            L = RD.merged(out, "LAB", cfg)
            p1 = os.path.join(out, "labels", f"S1_s{s}.json")
            if os.path.exists(p1):
                L.update(json.load(open(p1))["labels"])
            lab = {i: L[i]["label"] for i in r["ids"]}
        for name, F in (("confirm", I["pick"]["confirm"]), ("dev", I["pick"]["dev"])):
            c = {"right": 0, "hit": 0, "other": 0}
            for i, v in lab.items():
                d = by[i]
                if d["kind"] == "applied" and d["fact"] in F:
                    c[cls(d, v)] += 1
            n = sum(c.values())
            out_[f"{j} {name}"] = dict(c, n=n, precision=round(c["right"] / n, 3) if n else None)
    return out_


def chart(H, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return None
    vs = [k for k in ("confirm", "dev") if H.get(k)]
    if not vs:
        return None
    fig, axs = plt.subplots(1, len(vs), figsize=(6 * len(vs), 3.6), squeeze=False)
    for ax, k in zip(axs[0], vs):
        r = H[k]["right"]; a = [x for x in ARMS if r.get(x) == r.get(x)]
        ax.bar(range(len(a)), [100 * r[x] for x in a], color=["#9aa0a6"] * (len(a) - 1) + ["#1a73e8"])
        ax.set_xticks(range(len(a))); ax.set_xticklabels([NAMES[x] for x in a], rotation=30, ha="right", fontsize=8)
        ax.set_ylabel("% right (fast mode)"); ax.set_ylim(0, 100)
        ax.set_title(f"{k} facts ({len(H[k]['facts'])} facts, {H[k]['n_questions']} questions)", fontsize=9)
        for i, x in enumerate(a):
            ax.text(i, 100 * r[x] + 1, f"{100 * r[x]:.1f}", ha="center", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    I, R, pk = load(a.out)
    conf, dev = I["pick"]["confirm"], I["pick"]["dev"]
    res, H = {}, {}
    for name, facts, other in (("confirm", conf, dev), ("dev", dev, conf)):
        Iv, Rv, A = view(I, R, pk, facts, other)
        res[name] = A; H[name] = h2h(Iv, Rv, A)
    L = ["RUN 20d MAIN (DESIGN20d_main.md): REVERT with the pilot's picks; verdict on FRESH facts", "",
         f"pilot picks: steps S* {pk['s_star']} (here {next((r['steps'] for r in R.values() if r.get('steps')), '?')} for every trained arm) | "
         f"labels {pk['route']} | vote {pk['use_vote']} | checker filter {pk['use_checker']} | pilot tutor precision {pk['tutor_precision']:.3f}",
         f"confirm facts (screened in this run): {conf}", f"dev facts (run 20b's): {dev}", "",
         f"VERDICT (confirm facts): {res['confirm']['verdict']}", f"dev facts, same bars (secondary): {res['dev']['verdict']}", ""]
    for name in ("confirm", "dev"):
        L += [f"===== {name.upper()} facts =====", AN.report(res[name]) if "parts" in res[name] else res[name]["verdict"], ""]
        h = H[name]
        if h:
            L += [f"HEAD-TO-HEAD ({name}): % right on the {h['n_questions']} faulty-fact questions of the testable facts {h['facts']} (same questions, pooled over seeds)",
                  "  " + " | ".join(f"{NAMES[x]} {100 * v:.1f}" for x, v in h["right"].items() if v == v),
                  f"  REVERT - script labels {100 * h['tool_minus_key']:+.1f} pts [{100 * h['ci_key'][0]:+.1f}, {100 * h['ci_key'][1]:+.1f}] | "
                  f"REVERT - placebo {100 * h['tool_minus_plac']:+.1f} pts [{100 * h['ci_plac'][0]:+.1f}, {100 * h['ci_plac'][1]:+.1f}]", ""]
    lp = label_precision(a.out, I, R, pk, conf + dev)
    L += ["REVERT / unchecked training labels on faulty-fact questions (answer key for reporting only):"] + [f"  {k}: {v}" for k, v in lp.items()]
    L += ["TRAINING EXAMPLES per arm and fact: " + json.dumps({j: r.get("per_fact") for j, r in sorted(R.items()) if r.get("per_fact")})]
    png = chart(H, os.path.join(a.out, "head_to_head_20d.png"))
    L += ["", f"chart: {png}", "", "Limits: one model; templated questions with fresh numbers; the fresh facts are our pick of a published table,",
          "kept only if run 20's rule finds them fast-faulty; labels from the same model reading the sheet (sheet-assisted); no medical-safety claim."]
    txt = "\n".join(L)
    open(os.path.join(a.out, "report_x20d.txt"), "w").write(txt + "\n")
    json.dump(dict(verdict=res["confirm"]["verdict"], dev_verdict=res["dev"]["verdict"], picks=pk, confirm=res["confirm"], dev=res["dev"],
                   head_to_head=H, training=lp), open(os.path.join(a.out, "summary_x20d.json"), "w"), indent=1, default=str)
    print(txt)


if __name__ == "__main__":
    main()
