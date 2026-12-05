# analysis_x9.py — pre-registered analysis for runner 9 (rules in DESIGN9.md, fixed before any runner-9 data).
#   python analysis_x9.py --out OUT [--B 4000]
#
# Nothing is planted. All arms start from the untouched base model (A0) and train its silent mode on the same pool of new
# questions for the same number of steps: T (the tool's targets), P (placebo: own silent answers), G (answer key, reference),
# each with recipe "hi" (lr 1e-4, as runs 5-8) and "lo" (lr 2e-5).
# Readout: silent-mode accuracy on GSM8K test (all 1,319 problems). Hierarchical bootstrap, seeds then problems (analysis_x.hboot).
#   H1 (primary) — do the tool's corrections help?  D = acc(T) - acc(P), per recipe, one-sided, Holm over the two recipes.
#      HELPS = Holm p < .05, lower CI > 0, every seed positive | HURTS = upper CI < 0 | NO CLEAR EFFECT otherwise.
#   H2 — is the tool's model better than the untouched one?  acc(T) - acc(A0), per recipe.
#      BETTER THAN THE UNTOUCHED MODEL = lower CI > 0 | WORSE = upper CI < 0 | NO CLEAR CHANGE.
# Descriptive: the cost of training (P - A0), the answer key (G - P, G - A0); the same on SVAMP and held-out Orca-Math; written
#   accuracy; how often the check flags a GSM8K-test problem after each arm; accuracy split by whether the base model's
#   check flagged the problem; and the quality of the tool's targets on the pool (described with the dataset's answers).
import os, sys, json, glob, argparse, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from analysis_x import hboot, holm, same, section

NAMES = {"T": "the tool (check + calculator, own answers elsewhere)", "P": "placebo (own silent answers)", "G": "answer key (reference)"}
RECIPES = {"hi": "lr 1e-4 (runs 5-8)", "lo": "lr 2e-5 (gentler)"}


def load(out):
    by = {}
    for k in ("gsm", "svamp", "held"):
        by.update({d["id"]: d for d in json.load(open(os.path.join(out, "data", f"{k}.json")))})
    R = collections.defaultdict(dict); lab = None
    for f in glob.glob(os.path.join(out, "results", "*.json")):
        r = json.load(open(f))
        if r.get("arm") == "LAB0":
            lab = r
        elif "res" in r:
            R[r["arm"]][r.get("seed", 0)] = r
    return by, R, lab


def mat(R, by, arm, split, fn, seeds):
    rows, ids = [], None
    for s in seeds:
        r = R[arm].get(0 if arm == "A0" else s)
        if r is None:
            return None
        rr = r["res"][split]
        if ids is None:
            ids = [x["id"] for x in rr]
        m = {x["id"]: x for x in rr}
        rows.append([float(fn(m[i], by[i])) if i in m else np.nan for i in ids])
    return np.array(rows, dtype=float)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--B", type=int, default=4000)
    a = ap.parse_args(); B = a.B
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    summ = dict(labels={}, arms={}, H1={}, H2={}, desc={}, verdict={}, complete=False)
    try:
        cfg = json.load(open(os.path.join(a.out, "config.json")))
        by, R, lab = load(a.out)
        sl = lambda x, d: same(x["lat"], d["gold"]) if x["lat"] is not None else False
        wr = lambda x, d: same(x["wri"], d["gold"]) if x["wri"] is not None else False
        fl = lambda x, d: (not x["ar"]) or x["neq"] == 0 or x["lat"] is None or x["wri"] is None or not same(x["lat"], x["wri"])
        P("#" * 118)
        P(f"RUNNER 9 — repair on errors nobody planted | model {cfg['MODEL']} (untouched) | seeds {cfg['SEEDS']} | pool of {cfg['N_POOL']} new Orca-Math questions")
        P("#" * 118)
        P("THE TOOL'S TARGETS on the pool (no answer key; the dataset's answers are used here only to DESCRIBE them)")
        with section(P, "labels"):
            st = lab["labels"]; summ["labels"] = st
            P(f"  base model on the pool: silent correct {st['silent_correct']:.3f}, written correct {st['written_correct']:.3f}, written working broken {st['broken']:.3f}")
            P(f"  the check flags {st['flagged']:.3f} of the questions; the tool changes the target on {st['changed']:.3f} (elsewhere the target is the model's own silent answer)")
            P(f"  targets correct overall: tool {st['T_correct']:.3f} vs placebo {st['P_correct']:.3f} | on the changed questions: tool {st['changed_T_correct']:.3f} vs the silent answer it replaces {st['changed_P_correct']:.3f}")
        P("=" * 118)
        P("ARMS — accuracy, seed means (silent / written); 'flagged' = share of GSM8K-test problems where the check flags the answer")
        P(f"  {'arm':52s} | GSM8K test silent / written | flagged | SVAMP silent / written | held-out Orca silent / written | seeds")

        arms = ["A0"] + [f"{k}{r}" for r in ("hi", "lo") for k in ("T", "P", "G") if f"{k}{r}" in R]
        for arm in arms:
            sd = [0] if arm == "A0" else sorted(R[arm])
            m = {}
            for split in ("gsm", "svamp", "held"):
                for nm, fn in (("s", sl), ("w", wr), ("f", fl)):
                    X_ = mat(R, by, arm, split, fn, sd)
                    m[f"{split}_{nm}"] = float(np.nanmean(X_)) if X_ is not None and X_.size else float("nan")
            m["per_seed_gsm_s"] = [float(np.nanmean(mat(R, by, arm, "gsm", sl, [s]))) for s in sd]
            summ["arms"][arm] = m
            name = "base model, untouched" if arm == "A0" else f"{NAMES[arm[0]]}, {RECIPES[arm[1:]]}"
            P(f"  {arm:4s} {name:47s} | {m['gsm_s']:.3f} / {m['gsm_w']:.3f}               | {m['gsm_f']:.3f}   | {m['svamp_s']:.3f} / {m['svamp_w']:.3f}          | "
              f"{m['held_s']:.3f} / {m['held_w']:.3f}                  | {len(sd)} {[round(v, 3) for v in m['per_seed_gsm_s']] if arm != 'A0' else ''}")
        pts = lambda d: f"{100*d['mu']:+.2f} pts [{100*d['lo']:+.2f}, {100*d['hi']:+.2f}]"
        def comp(x, y, split="gsm", fn=sl):
            sd = sorted(R[x]) if y == "A0" else sorted(set(R[x]) & set(R[y]))
            if not sd:
                return None
            X_ = mat(R, by, x, split, fn, sd); Y_ = mat(R, by, y, split, fn, sd)
            mu, lo, hi, p, per = hboot(X_, Y_, B)
            return dict(mu=mu, lo=lo, hi=hi, p=p, per=per, seeds=sd)
        P("=" * 118)
        P("PRE-REGISTERED TESTS (silent accuracy on GSM8K test, all 1,319 problems; hierarchical bootstrap)")
        with section(P, "H1"):
            H1 = {r: comp(f"T{r}", f"P{r}") for r in ("hi", "lo") if f"T{r}" in R and f"P{r}" in R}
            H1 = {r: d for r, d in H1.items() if d}
            ph = dict(zip(H1, holm([d["p"] for d in H1.values()]))) if H1 else {}
            for r, d in H1.items():
                d["p_holm"] = ph[r]
                d["klass"] = ("HELPS" if ph[r] < .05 and d["lo"] > 0 and all(v > 0 for v in d["per"]) else "HURTS" if d["hi"] < 0 else "NO CLEAR EFFECT")
                P(f"  H1 {r}: tool - placebo = {pts(d)} | p_holm {ph[r]:.4f} | per seed {[round(100*v, 2) for v in d['per']]} -> {d['klass']}")
            summ["H1"] = H1
        with section(P, "H2"):
            for r in ("hi", "lo"):
                if f"T{r}" in R and "A0" in R:
                    d = comp(f"T{r}", "A0")
                    d["klass"] = "BETTER THAN THE UNTOUCHED MODEL" if d["lo"] > 0 else "WORSE THAN THE UNTOUCHED MODEL" if d["hi"] < 0 else "NO CLEAR CHANGE"
                    summ["H2"][r] = d
                    P(f"  H2 {r}: tool - untouched model = {pts(d)} | per seed {[round(100*v, 2) for v in d['per']]} -> {d['klass']}")
        P("-" * 118)
        P("DESCRIPTIVE (two-sided intervals)")
        with section(P, "desc"):
            for r in ("hi", "lo"):
                for x, y, what in ((f"P{r}", "A0", "cost of training (placebo - untouched)"), (f"G{r}", f"P{r}", "answer key - placebo"),
                                   (f"G{r}", "A0", "answer key - untouched"), (f"T{r}", f"G{r}", "tool - answer key")):
                    if x in R and (y == "A0" or y in R):
                        for split, nm in (("gsm", "GSM8K test"), ("svamp", "SVAMP"), ("held", "held-out Orca")):
                            d = comp(x, y, split)
                            if d:
                                summ["desc"][f"{x}-{y}-{split}"] = d
                                P(f"  {r} {what:40s} {nm:13s} {pts(d)}")
                for split, nm in (("svamp", "SVAMP"), ("held", "held-out Orca")):
                    if f"T{r}" in R and f"P{r}" in R:
                        d = comp(f"T{r}", f"P{r}", split); summ["desc"][f"T{r}-P{r}-{split}"] = d
                        P(f"  {r} {'tool - placebo':40s} {nm:13s} {pts(d)}")
                if f"T{r}" in R and f"P{r}" in R:
                    d = comp(f"T{r}", f"P{r}", "gsm", wr); summ["desc"][f"T{r}-P{r}-gsm-written"] = d
                    P(f"  {r} {'tool - placebo, WRITTEN accuracy':40s} {'GSM8K test':13s} {pts(d)}")
                    d = comp(f"T{r}", f"P{r}", "gsm", fl); summ["desc"][f"T{r}-P{r}-gsm-flagged"] = d
                    P(f"  {r} {'tool - placebo, share FLAGGED':40s} {'GSM8K test':13s} {pts(d)}")
        P("-" * 118)
        P("WHERE DOES IT ACT? GSM8K-test problems split by whether the untouched model's check flagged them (silent accuracy)")
        with section(P, "split"):
            a0 = {x["id"]: x for x in R["A0"][0]["res"]["gsm"]}
            f0 = {i: fl(x, by[i]) for i, x in a0.items()}
            P(f"  the check flags {np.mean(list(f0.values())):.3f} of GSM8K test on the untouched model; silent accuracy there {np.mean([sl(a0[i], by[i]) for i in a0 if f0[i]]):.3f}, "
              f"elsewhere {np.mean([sl(a0[i], by[i]) for i in a0 if not f0[i]]):.3f}")
            for arm in arms[1:]:
                acc = lambda want: float(np.mean([sl(x, by[x['id']]) for s in R[arm] for x in R[arm][s]["res"]["gsm"] if f0.get(x["id"]) == want]))
                summ["desc"][f"split-{arm}"] = dict(flagged=acc(True), unflagged=acc(False))
                P(f"  {arm:4s} flagged by the untouched model's check {acc(True):.3f} | not flagged {acc(False):.3f}")
        P("#" * 118)
        P("RUNNER 9 VERDICT (pre-registered)")
        V = {}
        for r in ("hi", "lo"):
            h1 = summ["H1"].get(r, {}).get("klass", "not available"); h2 = summ["H2"].get(r, {}).get("klass", "not available")
            V[r] = dict(H1=h1, H2=h2)
            P(f"  recipe {r} ({RECIPES[r]}): do the tool's corrections help? {h1} | against the untouched model: {h2}")
        summ["verdict"] = V
        P("-" * 118)
        P("Limits: one model (CODI LLaMA-3.2-1B); one pool of new questions (Orca-Math, filtered to forward grade-school problems); one round; the")
        P("dataset's answers were written by GPT-4 and are used only to describe the targets and for the reference arm G.")
        summ["complete"] = True
    finally:
        open(os.path.join(a.out, "report_x9.txt"), "w").write("\n".join(lines) + "\n")
        json.dump(summ, open(os.path.join(a.out, "summary_x9.json"), "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
