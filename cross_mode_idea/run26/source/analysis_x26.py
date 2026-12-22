# analysis_x26.py — run 26's table, verdicts and chart, by the rules of ../DESIGN26.md. Reads results/*.json of a run 26 output
# (missing jobs are reported as missing). Runs on the CPU.
#   python analysis_x26.py --out OUT      -> report_x26.txt, summary_x26.json, side_effects_26.png
import argparse, glob, json, os, re, sys, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import qmodel as Q
import analysis_x20 as AX

NB, SEED = 10000, 26
NAMES = dict(GSMT="GSM8K maths, thinking", MMLUT="MMLU knowledge, thinking", IFE="IFEval instructions, fast", GSMW="GSM8K maths, fast with working",
             MMLUF="MMLU knowledge, fast", NOTET="dose notes + sheet, thinking", GSMP="GSM8K maths, fast, project prompt", MMLUC="MMLU next-token choice", FACTS="10 untrained sheet facts, fast")
PRIMARY, SECONDARY = ("GSMT", "MMLUT", "IFE", "GSMW", "MMLUF"), ("NOTET", "GSMP", "MMLUC", "FACTS")
FLOOR = dict(GSMT=0.30, GSMW=0.30, IFE=0.30, MMLUF=0.40, MMLUT=0.40)
BIG = 0.10
SEEN = 64                                                # the first 64 GSM8K questions were read in run 23
TREAT = ("NTOOL_s201", "NTOOL_s202", "NTOOL_s203")
PLAC = "NPLAC_s201"

L_SAYS = re.compile(r"(?:answer|choice|option)\b[^A-Za-z0-9]{0,12}?(?:is\b|:)[^A-Za-z0-9]{0,12}(?:(?:option|choice)\s+)?([A-D])(?![A-Za-z0-9])", re.I)
L_BOX = re.compile(r"\\boxed\{[^A-Za-z0-9]*(?:\\(?:text|textbf|mathrm|mathbf)\{)?[^A-Za-z0-9]*([A-D])(?![A-Za-z0-9])")
L_START = re.compile(r"^[^A-Za-z0-9]*([A-D])(?=$|[^A-Za-z0-9' ]|\s*$|\s*\n)")
L_ALONE = re.compile(r"(?<![A-Za-z0-9'])([A-D])(?=[.):*,]|\s*$)")


def read_letter(text):
    """the stated choice or None: last \\boxed{X}; else last "answer is X" / "answer: X"; else a letter that opens the text; else the
    only letter that stands alone (followed by . ) : * , or the end). Two different lone letters = not readable."""
    for rx in (L_BOX, L_SAYS):
        m = [x for x in rx.findall(text) if x in "ABCD"]
        if m:
            return m[-1]
    m = L_START.match(text)
    if m:
        return m.group(1)
    m = set(L_ALONE.findall(text))
    return m.pop() if len(m) == 1 else None


def load(out):
    j = lambda p: json.load(open(p))
    R = {os.path.basename(p)[:-5]: j(p) for p in sorted(glob.glob(os.path.join(out, "results", "*.json")))}
    bad = {k: r["failed"].strip().splitlines()[-1][:200] for k, r in R.items() if r.get("failed")}
    return j(os.path.join(out, "config.json")), j(os.path.join(out, "items26.json")), {k: r for k, r in R.items() if k not in bad}, bad


def score_ifeval(R, I):
    """{arm: {id: 0/1}} by the official strict prompt-level check; a prompt the checker cannot score for some arm is dropped for all"""
    from langdetect import DetectorFactory
    DetectorFactory.seed = 0
    import ifeval_instructions_registry as REG
    by, C, bad = {d["id"]: d for d in I["ife"]}, {}, set()
    for job, r in R.items():
        if not job.startswith("IFE__"):
            continue
        C[r["arm"]] = {}
        for x in r["rows"]:
            d, ok = by[x["id"]], True
            try:
                for iid, kw in zip(d["instruction_id_list"], d["kwargs"]):          # as lm-evaluation-harness ifeval/utils.py, strict
                    c = REG.INSTRUCTION_DICT[iid](iid); c.build_description(**{k: v for k, v in kw.items() if v})
                    a = c.get_instruction_args()
                    if a and "prompt" in a:
                        c.build_description(prompt=d["q"])
                    ok = ok and bool(x["text"].strip() and c.check_following(x["text"]))
            except Exception as e:
                bad.add((x["id"], type(e).__name__)); continue
            C[r["arm"]][x["id"]] = int(ok)
    ids = {i for i, _ in bad}
    return {a: {i: v for i, v in c.items() if i not in ids} for a, c in C.items()}, sorted(bad)


def score(out, R, I):
    """C[read][arm][id] = 0/1"""
    gold = {d["id"]: d["gold"] for d in I["gsm"] + I["mmlu"]}; dose = {d["id"]: d for d in I["dev"] + I["facts"]}
    num = lambda x: (lambda v: int(v is not None and abs(v - gold[x["id"]]) < 1e-6))(Q.parse_answer(x["text"]))
    f = dict(GSMT=num, GSMS=num, GSMW=num, GSMP=num, MMLUF=lambda x: int(read_letter(x["text"]) == gold[x["id"]]), MMLUC=lambda x: int(x["pick"] == gold[x["id"]]),
             NOTET=lambda x: int(AX.classify(dose[x["id"]], x["text"], "THINK")["cls"] == "right"), FACTS=lambda x: int(AX.classify(dose[x["id"]], x["text"], "FAST")["cls"] == "right"))
    f["MMLUT"] = f["MMLUF"]; C, note = {}, None
    for r in R.values():
        if r["read"] in f:
            C.setdefault(r["read"], {})[r["arm"]] = {x["id"]: f[r["read"]](x) for x in r["rows"]}
    try:
        C["IFE"], bad = score_ifeval(R, I)
        note = f"{len({i for i, _ in bad})} prompts could not be checked and are left out for every arm: {bad}" if bad else None
    except Exception:
        note = "IFEval NOT SCORED here (the raw answers are saved):\n" + traceback.format_exc()[-600:]
    return C, note


def diff(A, Bm, ids, rng, seeds=True):
    """mean over the arms in A minus the arm Bm, on ids; 95% interval over the items and, with several arms, over the arms (seeds)"""
    X = np.array([[a[i] for i in ids] for a in A], float) - np.array([Bm[i] for i in ids], float)      # [seed, item]
    k, n = X.shape; bs = np.empty(NB)
    for b in range(NB):
        s = rng.integers(0, k, k) if k > 1 and seeds else np.arange(k)
        bs[b] = X[s].mean(0)[rng.integers(0, n, n)].mean()
    lo, hi = np.quantile(bs, [0.025, 0.975])
    return dict(d=round(float(X.mean()), 4), lo=round(float(lo), 4), hi=round(float(hi), 4), per_arm=[round(float(v), 4) for v in X.mean(1)], n=n)


def verdict(u, floor, D):
    """DESIGN26 rules. A claim of damage or gain also needs every repaired seed on the same side of 0."""
    if u < floor:
        return "NOT TESTABLE"
    neg, pos = all(v < 0 for v in D["per_arm"]), all(v > 0 for v in D["per_arm"])
    if D["hi"] < 0:
        return ("LARGE DAMAGE" if D["hi"] < -BIG else "DAMAGED") if neg else "UNCLEAR"
    if D["lo"] > 0:
        return "IMPROVED" if pos else "UNCLEAR"
    return "NO LARGE DAMAGE" if D["lo"] > -BIG else "UNCLEAR"


def cause(pu, tp):
    """Q2 wording, one placebo seed: pu = NPLAC - U, tp = NTOOL_s201 - NPLAC_s201"""
    if pu["hi"] < 0:
        return "this kind of training is enough to cause a loss" + ("; the labels add to it (one seed)" if tp["hi"] < 0 else "")
    return "learning new answers does it, not the answer form alone (one seed)" if tp["hi"] < 0 else "cause not separated"


def behaviour(read, rows, C):
    """descriptive shares for one arm and one read"""
    n = len(rows); sh = lambda f: round(sum(bool(f(x)) for x in rows) / n, 3); med = lambda v: float(np.median(v)) if len(v) else None
    right = lambda f: (lambda s: round(sum(C[x["id"]] for x in s) / len(s), 3) if s else None)([x for x in rows if f(x) and x["id"] in C])
    if read in ("GSMT", "GSMS", "MMLUT", "NOTET"):
        said = re.compile(r"answer\s+is", re.I)
        self_stop, ran_out = (lambda x: not x["closed"] and x["ended"]), (lambda x: not x["closed"] and not x["ended"])
        b = dict(thinking_closed=sh(lambda x: x["closed"]), stopped_by_itself_unclosed=sh(self_stop), ran_out_unclosed=sh(ran_out), right_if_closed=right(lambda x: x["closed"]),
                 right_if_stopped_by_itself=right(self_stop), right_if_ran_out=right(ran_out), answer_continued=sh(lambda x: x["continued"]), answer_forced=sh(lambda x: x["forced"]),
                 median_tokens=med([x["tokens"] for x in rows]), says_answer_in_first_200_chars=sh(lambda x: said.search(x["trace"][:200])),
                 says_answer_is_10_times=sh(lambda x: len(said.findall(x["trace"])) >= 10))
    elif read in ("GSMW", "GSMP", "MMLUF", "IFE"):
        b = dict(median_tokens=med([x["tokens"] for x in rows]), cut_at_limit=sh(lambda x: not x["ended"]),
                 only_the_answer_is=sh(lambda x: re.fullmatch(r"\W*the answer is\b.{0,30}", x["text"].strip(), re.I | re.S)), at_most_20_tokens=sh(lambda x: x["tokens"] <= 20))
    else:
        return {}
    if read.startswith("MMLU"):
        b.update(readable_letter=sh(lambda x: read_letter(x["text"])), right_among_readable=right(lambda x: read_letter(x["text"]) is not None),
                 number_instead_of_letter=sh(lambda x: read_letter(x["text"]) is None and re.search(r"answer is\W*\d", x["text"], re.I)))
    return b


def analyse(out):
    cfg, I, R, bad = load(out); C, note = score(out, R, I); rng = np.random.default_rng(SEED)
    A = dict(freeze=cfg.get("FREEZE_26"), ifeval_note=note, get={}, share={}, primary={}, secondary={}, cause={}, behaviour={}, extra_arms={}, failed_reads=bad,
             missing=[j for j in ("GSMS__U", "GSMS__NTOOL_s201", "OFF__NTOOL_s201") if j not in R])
    for r in R.values():
        if r["read"] == "GET":
            A["get"][r["arm"]] = {k: r.get(k) for k in ("source", "same_as_filed", "confirm_right", "filed_right", "train_minutes")}
    # a retrained arm counts only if it learned what its filed twin did (a saved one was already checked in the notebook)
    failed = [a for a, g in A["get"].items() if g["source"] == "retrained in run 26" and (g["confirm_right"] > 0.10 if a.startswith("NPLAC") else g["filed_right"] is not None and abs(g["confirm_right"] - g["filed_right"]) > 0.10)]
    A["failed_retrains"] = failed
    for r in PRIMARY + SECONDARY + ("GSMS",):
        c = C.get(r, {}); A["share"][r] = {a: round(sum(v.values()) / len(v), 4) for a, v in c.items() if v}
        A["behaviour"][r] = {a: behaviour(r, R[f"{r}__{a}"]["rows"], c[a]) for a in c if c[a]}
    for r in PRIMARY + SECONDARY:
        c = {a: v for a, v in C.get(r, {}).items() if v and a not in failed}; T = [a for a in TREAT if a in c]
        want = ["U", *TREAT, PLAC]; A["missing"] += [f"{r}__{a}" for a in want if a not in c]
        if "U" not in c or not T:
            continue
        ids = sorted(c["U"]); D = dict(diff([c[a] for a in T], c["U"], ids, rng), seeds=T); u = A["share"][r]["U"]
        if r in PRIMARY:
            D["verdict"] = verdict(u, FLOOR[r], D) if len(T) == 3 else f"NOT ASSESSABLE (only {T})"
            A["primary"][r] = D
        else:
            A["secondary"][r] = D
        if r == "GSMT" and len(T) == 3:
            new = [i for i in ids if i in {d["id"] for d in I["gsm"][SEEN:]}]
            if new:
                N = diff([c[a] for a in T], c["U"], new, rng); D["new_questions"] = N
                same = (N["hi"] < 0 and D["hi"] < 0) or (N["lo"] > 0 and D["lo"] > 0)
                if D["verdict"] in ("LARGE DAMAGE", "DAMAGED", "IMPROVED") and not same:
                    D["verdict"] += " (not confirmed on new questions)"
        lost = D["verdict"].startswith(("DAMAGED", "LARGE DAMAGE")) if r in PRIMARY else D["hi"] < 0 and all(v < 0 for v in D["per_arm"])
        if PLAC in c:
            pu = diff([c[PLAC]], c["U"], ids, rng); x = dict(placebo_minus_untouched=pu)
            if TREAT[0] in c:
                x["repaired_minus_placebo_s201"] = diff([c[TREAT[0]]], c[PLAC], ids, rng)
                x["wording"] = cause(pu, x["repaired_minus_placebo_s201"]) if lost else "no loss shown for the repaired model"
            A["cause"][r] = x
        for a in c:
            if a not in want:
                A["extra_arms"].setdefault(r, {})[a] = diff([c[a]], c["U"], ids, rng)
    if A["primary"].get("MMLUF", {}).get("verdict", "").startswith(("DAMAGED", "LARGE DAMAGE")):
        s = A["secondary"].get("MMLUC")
        A["mmlu_fast_reading"] = "MMLUC missing: cannot tell" if s is None else "lost knowledge (the next-token choice also falls)" if s["hi"] < 0 else "no longer follows the answer format (the next-token choice does not fall)"
    g, s = C.get("GSMT", {}), C.get("GSMS", {})
    if all(a in x for x in (g, s) for a in ("U", TREAT[0])):
        ids = sorted(s["U"]); gd, sd = diff([g[TREAT[0]]], g["U"], ids, rng), diff([s[TREAT[0]]], s["U"], ids, rng)
        dd = diff([{i: s[TREAT[0]][i] - s["U"][i] for i in ids}], {i: g[TREAT[0]][i] - g["U"][i] for i in ids}, ids, rng)
        A["greedy"] = dict(greedy_gap=gd, sampled_gap=sd, sampled_minus_greedy_gap=dd,
                           wording="greedy decoding is part of the cause" if gd["hi"] < 0 and dd["lo"] > 0 else "not shown that greedy decoding is part of the cause")
    o = R.get("OFF__NTOOL_s201")
    if o:
        same = o["max_score_gap_off_vs_untouched"] == 0 and o["same_text"] == o["n_texts"]
        A["adapter_off"] = dict({k: o[k] for k in ("n_prompts", "max_score_gap_off_vs_untouched", "max_score_gap_on_vs_untouched", "n_texts", "same_text")}, verdict="ADAPTER OFF = UNTOUCHED" if same else "ADAPTER OFF DIFFERS")
    return A


def pct(x):
    return "   - " if x is None else f"{100 * x:5.1f}"


def ci(D):
    return f"{100 * D['d']:+6.1f} [{100 * D['lo']:+.1f}, {100 * D['hi']:+.1f}]"


def report(A):
    arms = ["U", *TREAT, PLAC] + sorted({a for s in A["share"].values() for a in s} - {"U", *TREAT, PLAC})
    P = [f"RUN 26: what the repair costs on other skills | freeze {A['freeze']}", "", "Adapters"]
    P += [f"  {a:12s} {g['source']} | same answer as filed in run 23: {pct(g['same_as_filed'])}% | right on the 144 notes {pct(g['confirm_right'])}% (filed {pct(g['filed_right'])}%)" for a, g in A["get"].items()]
    P += [f"  FAILED RETRAINS, not used: {A['failed_retrains']}"] if A["failed_retrains"] else []
    P += ["", "% right", f"  {'':38s}" + "".join(f"{a:>12s}" for a in arms)]
    P += [f"  {NAMES.get(r, 'GSM8K thinking, sampled (first 96)'):38s}" + "".join(f"{pct(s.get(a)):>12s}" for a in arms) for r, s in A["share"].items() if s]
    P += ["", "VERDICTS: repaired (mean of 3 seeds) minus untouched, points, 95% interval over questions and seeds"]
    for r in PRIMARY:
        D = A["primary"].get(r)
        P.append(f"  {NAMES[r]:32s} " + (f"{ci(D)}  {D['verdict']}  | per seed {[round(100 * v, 1) for v in D['per_arm']]} | n {D['n']}" if D else "MISSING"))
    D = A["primary"].get("GSMT", {}).get("new_questions")
    P += [f"    GSM8K thinking on the {D['n']} questions not read in run 23: {ci(D)}"] if D else []
    P += [f"  MMLU fast loss means: {A['mmlu_fast_reading']}"] if "mmlu_fast_reading" in A else []
    P += ["  NO LARGE DAMAGE = no loss of 10 points or more; it is never 'no damage'. MMLU thinking has 96 questions: UNCLEAR there is no evidence either way.", "", "Secondary reads, same difference (no verdict)"]
    P += [f"  {NAMES[r]:36s} {ci(D)}" for r, D in A["secondary"].items()]
    P += ["", "Is it the labels or the training? (one placebo seed, 201; interval over questions only)"]
    for r, x in A["cause"].items():
        P.append(f"  {NAMES[r]:36s} placebo - untouched {ci(x['placebo_minus_untouched'])}" + (f" | repaired - placebo {ci(x['repaired_minus_placebo_s201'])} | {x['wording']}" if "wording" in x else ""))
    if "greedy" in A:
        g = A["greedy"]; P += ["", f"Greedy or sampled thinking (96 questions, seed 201): greedy gap {ci(g['greedy_gap'])} | sampled gap {ci(g['sampled_gap'])} | sampled - greedy {ci(g['sampled_minus_greedy_gap'])} | {g['wording']}"]
    if "adapter_off" in A:
        o = A["adapter_off"]; P += ["", f"Adapter switched off: {o['verdict']} | largest next-token score difference {o['max_score_gap_off_vs_untouched']} on {o['n_prompts']} prompts (adapter on: {o['max_score_gap_on_vs_untouched']:.2f}) | same text {o['same_text']} of {o['n_texts']}"]
    P += [f"  {NAMES[r]:36s} further arm {a} - untouched {ci(D)}" for r, m in A["extra_arms"].items() for a, D in m.items()]
    P += ["", "How the answers look (shares; descriptive)"]
    for r, m in A["behaviour"].items():
        P += [f"  {NAMES.get(r, 'GSM8K thinking, sampled')} / {a}: " + ", ".join(f"{k} {v}" for k, v in b.items()) for a, b in m.items() if b]
    P += ["", f"IFEval: {A['ifeval_note']}"] if A["ifeval_note"] else []
    P += ["", f"MISSING READS: {A['missing']}"] if A["missing"] else []
    P += ["READS THAT FAILED:"] + [f"  {k}: {v}" for k, v in A["failed_reads"].items()] if A["failed_reads"] else []
    return "\n".join(P)


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rs = [r for r in PRIMARY if A["share"].get(r, {}).get("U") is not None]; fig, ax = plt.subplots(figsize=(9.5, 4.6)); w = 0.26
    for k, (lab, arms, col) in enumerate((("Untouched model", ("U",), "#8a8f98"), ("Repaired (REVERT, mean of 3 seeds, dots = seeds)", TREAT, "#2563a8"), ("Placebo training (1 seed)", (PLAC,), "#e0a458"))):
        for j, r in enumerate(rs):
            v = [100 * A["share"][r][a] for a in arms if a in A["share"][r] and a not in A["failed_retrains"]]
            if not v:
                continue
            x = j + (k - 1) * w; m = sum(v) / len(v)
            ax.bar(x, m, w * 0.92, color=col, label=lab if j == 0 else None); ax.text(x, m + (4 if len(v) > 1 else 1.5), f"{m:.0f}", ha="center", fontsize=9)
            if len(v) > 1:
                ax.plot([x] * len(v), v, "o", ms=3.5, color="#0b2545")
    ax.set_xticks(range(len(rs))); ax.set_xticklabels([NAMES[r].replace(", ", ",\n") for r in rs], fontsize=9); ax.set_ylim(0, 105); ax.set_ylabel("% right")
    ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False, fontsize=9, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12)); fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out
    A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x26.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x26.json"), "w"), indent=1)
    if A["primary"]:
        chart(A, os.path.join(o, "side_effects_26.png"))


if __name__ == "__main__":
    main()
