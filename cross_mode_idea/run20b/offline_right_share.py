# offline_right_share.py — DESCRIPTIVE view asked for by Fahan (2026-12-20, after 20b's verdict): "% of dose questions answered right",
# untouched model vs after REVERT (and placebo, sheet in prompt, step 1 only, unchecked labels, script labels where present).
# Not a pre-registered test: it does not change any verdict. Same eval items for every arm; a fast answer is "right" by run 20's
# frozen classify(). Seeds are averaged per item; 95% CI = bootstrap over items (B = 2000, seed 7).
#   python offline_right_share.py <out dir with items20b.json> <results dir> [<results dir> ...] [--png PATH] [--title T]
# Works for run 20b, 20c (same layout) and 21c (results/ + ref20b/results/, adds KEY = script labels).
import json, os, sys, glob, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "source"))
import analysis_x20 as AX

ORDER = [("U", "untouched"), ("SP", "sheet in prompt"), ("PLAC", "placebo"), ("S1", "step 1 only"), ("UNF", "unchecked labels"),
         ("TOOL", "REVERT"), ("KEY", "script labels")]


def main():
    a = [x for x in sys.argv[1:]]
    png = a[a.index("--png") + 1] if "--png" in a else None
    title = a[a.index("--title") + 1] if "--title" in a else ""
    a = [x for i, x in enumerate(a) if x not in ("--png", "--title") and (i == 0 or a[i - 1] not in ("--png", "--title"))]
    out, rdirs = a[0], a[1:]
    I = json.load(open(os.path.join(out, "items20b.json"))); ev = {d["id"]: d for d in I["eval"]}
    FF = I["pick"]["fast_faulty"]
    C = {}                                                    # arm -> seed -> id -> right?
    for rd in rdirs:
        for p in sorted(glob.glob(os.path.join(rd, "*.json"))):
            r = json.load(open(p))
            if r["arm"] not in dict(ORDER) and r["arm"] != "U":
                continue
            modes = (("FAST", "U"), ("SP", "SP")) if r["arm"] == "U" else (("FAST", r["arm"]),)
            for mode, arm in modes:
                for x in r["rows"]:
                    d = ev.get(x["id"])
                    if x.get("mode") != mode or not d or d["kind"] != "applied":
                        continue
                    C.setdefault(arm, {}).setdefault(r["seed"] or "all", {})[x["id"]] = AX.classify(d, x["text"], "FAST")["cls"] == "right"
    arms = [(k, n) for k, n in ORDER if k in C]
    groups = [("ALL fast-faulty facts", FF)] + [(f, [f]) for f in FF] + [("other sheet facts (collateral)", sorted({d["fact"] for d in ev.values() if d["kind"] == "applied"} - set(FF)))]
    rnd = random.Random(7)

    def stat(arm, facts):
        ids = sorted(i for i, d in ev.items() if d["kind"] == "applied" and d["fact"] in facts)
        m = [sum(C[arm][s][i] for s in C[arm] if i in C[arm][s]) / max(1, sum(i in C[arm][s] for s in C[arm])) for i in ids]
        if not m:
            return None
        bs = sorted(sum(m[rnd.randrange(len(m))] for _ in m) / len(m) for _ in range(2000))
        return sum(m) / len(m), bs[50], bs[1949], len(ids)
    T = {g: {k: stat(k, fs) for k, _ in arms} for g, fs in groups}
    seeds = {k: sorted(C[k]) for k, _ in arms}
    lines = [f"% of dose questions answered right (fast mode, held-out eval items; DESCRIPTIVE, not a pre-registered test) {title}",
             f"seeds per arm: {seeds}", "group | n items | " + " | ".join(n for _, n in arms)]
    for g, _ in groups:
        row = T[g]; n = next((v[3] for v in row.values() if v), 0)
        lines.append(f"{g:32s} | {n:4d} | " + " | ".join(f"{100*v[0]:5.1f}% [{100*v[1]:.0f}-{100*v[2]:.0f}]" if v else "  -  " for v in row.values()))
    print("\n".join(lines))
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 4.2))
        v = [T[groups[0][0]][k] for k, _ in arms]
        xs = range(len(arms))
        ax.bar(xs, [100 * x[0] for x in v], color=["#9aa5b1" if k not in ("TOOL",) else "#2f6fbd" for k, _ in arms])
        ax.errorbar(xs, [100 * x[0] for x in v], yerr=[[100 * (x[0] - x[1]) for x in v], [100 * (x[2] - x[0]) for x in v]], fmt="none", ecolor="k", capsize=4)
        for i, x in enumerate(v):
            ax.text(i, 100 * x[2] + 2, f"{100*x[0]:.0f}%", ha="center", fontsize=9)
        ax.set_xticks(list(xs)); ax.set_xticklabels([n for _, n in arms], fontsize=9); ax.set_ylim(0, 100)
        ax.set_ylabel("% of dose questions right (fast mode)")
        ax.set_title(f"Faulty facts, same {v[0][3]} held-out questions per arm {title}".strip(), fontsize=10)
        fig.tight_layout(); fig.savefig(png, dpi=160); plt.close(fig)
    return T


if __name__ == "__main__":
    main()
