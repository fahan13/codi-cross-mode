# analysis_x23v2.py — run 23 v2's report (../DESIGN23_v2.md). analysis_x23.py runs first and unchanged, so H1-H3 and every interval
# are exactly what run 23's frozen analysis gives; the extra reads are added after it: table rows, descriptive differences, how often
# a read is cut short, and the thinking mode before / after the repair. Chart redrawn with a legend (same axes).
#   python analysis_x23v2.py --out OUT     (same output files as analysis_x23.py)
import json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x23 as X
import analysis_x20 as AX

EXTRA = [("UFSN", "fast + sheet, number at once"), ("UFRN", "fast + the one sheet line, number at once"),
         ("UFSR", "no-think + the one sheet line, shows working"),
         ("UFSW", "no-think + sheet, shows working"), ("UTSL", "thinking + sheet, 2,048-token budget")]
SHEET = ("UFSN", "UFRN", "UFSR", "UFSW")
DIRECT = re.compile(r"The answer is\s*:?\s*[*\s$]*-?\d")          # a number stated straight after the prefill


def anywhere(d, text):
    """the right number stands somewhere in the answer, whatever the reader picked: an upper bound for the reads that write working"""
    return any(v is not None and AX.match(v, g, AX.TOL_RIGHT, 0) for m in AX.NUM_RE.finditer(text or "") for v in [AX._val(m.group(0))] for g in d["golds"])


def analyse(out):
    A = ANALYSE1(out); I, ev, C, T, TM, R = X.load(out); rnd = random.Random(X.SEED)
    sets = dict(confirm=[d["id"] for d in I["confirm"]], held=[d["id"] for d in I["confirm"] if d["held_out_style"]],
                shared=[d["id"] for d in I["confirm"] if not d["held_out_style"]], dev=[d["id"] for d in I["dev"]],
                new=[d["id"] for d in I["eval"] if d.get("fmt") in X.NEW], A=[d["id"] for d in I["eval"] if d.get("fmt") == "A"], gsm=[])
    m = lambda V, q: sum(s[q] for s in V.values()) / len(V)
    full = lambda V, ids: bool(V) and all(q in s for s in V.values() for q in ids)

    def ci(v):
        bs = sorted(sum(rnd.choice(v) for _ in v) / len(v) for _ in range(X.B))
        return round(sum(v) / len(v), 4), [round(bs[int(0.025 * X.B)], 4), round(bs[int(0.975 * X.B) - 1], 4)]
    A["table"]["UFS"]["name"] = "fast + sheet in prompt, 16-token read (as 22b)"
    for a, n in EXTRA:
        V = C.get(a, {}); t = (T.get(a, {}).get("confirm") or [{}])[0]
        A["table"][a] = dict(name=n, **{k: round(sum(m(V, q) for q in ids) / len(ids), 4) if ids and full(V, ids) else None for k, ids in sets.items()},
                             sec_per_q_confirm=round(t["seconds"] / t["n"], 4) if t.get("n") else None, tokens_confirm=t.get("tokens_mean"),
                             confirm_ci=ci([m(V, q) for q in sets["confirm"]])[1] if full(V, sets["confirm"]) else None, train_min=None, seeds_confirm={})
    up = {a: {"all": {x["id"]: anywhere(ev[x["id"]], x["text"]) for x in R[a]["rows"] if ev[x["id"]].get("golds")}} for a in SHEET if a in R}
    D = {}
    for st in ("confirm", "dev"):
        ids = sets[st]
        for a in ("NTOOL", "V2TOOL"):
            for b in SHEET:
                if full(C.get(a), ids) and full(C.get(b), ids):
                    D[f"{st}: {a} - {b}"] = ci([m(C[a], q) - m(C[b], q) for q in ids])
                    D[f"{st}: {a} - {b} (upper bound of {b}: right number anywhere)"] = ci([m(C[a], q) - m(up[b], q) for q in ids])
    if full(C.get("NTOOL"), sets["confirm"]) and full(C.get("UTSL"), sets["confirm"]):
        D["confirm: UTSL - NTOOL"] = ci([m(C["UTSL"], q) - m(C["NTOOL"], q) for q in sets["confirm"]])
        if full(C.get("UTS"), sets["confirm"]):
            D["confirm: UTSL - UTS"] = ci([m(C["UTSL"], q) - m(C["UTS"], q) for q in sets["confirm"]])
    A["diffs_extra_descriptive"] = D
    A["right_number_anywhere"] = {f"{a} {st}": round(sum(up[a]["all"][q] for q in sets[st]) / len(sets[st]), 4) for a in up for st in ("confirm", "dev")
                                  if all(q in up[a]["all"] for q in sets[st])}
    nd, xs = {}, lambda a, st: [x for x in R.get(a, {}).get("rows", []) if x.get("set") == st]
    for st in ("confirm", "dev"):
        for a, lab, f in ([(a, "no number straight after the prefill", lambda x: not DIRECT.match(x["text"])) for a in ("U", "UFS", "UFSN", "UFRN")] +
                          [(a, "hit the token limit", lambda x: x["cut"]) for a in ("UFSR", "UFSW")] +
                          [(a, "thinking not closed in its budget", lambda x: not x["closed"]) for a in ("UTS", "UTSL")]):
            if xs(a, st):
                nd[f"{a} {st}: {lab}"] = round(sum(bool(f(x)) for x in xs(a, st)) / len(xs(a, st)), 4)
    A["cut_short"] = nd
    A["thinking_after_repair"] = after(out, ev, R, xs)
    return A


def after(out, ev, R, xs):
    """share right of the thinking mode, untouched vs after the repair (first NTOOL seed), on the same items"""
    if "AFTER" not in R:
        return "not read"
    g = {d: ev[d]["gold"] for d in ev if ev[d]["kind"] == "gsm"}

    def gs(a):
        p = [(AX.parse(x["text"], "THINK"), g[x["id"]]) for x in xs(a, "gsm_think")]
        return round(sum(v is not None and v[0] is not None and abs(v[0] - k) < 1e-6 for v, k in p) / len(p), 4) if p else None
    u = os.path.join(out, "ref22b", "UTS.json"); ids = {x["id"] for x in xs("AFTER", "dev")}
    dv = lambda rows: round(sum(X.right(ev[x["id"]], x["text"], x["mode"]) for x in rows) / len(rows), 4) if rows else None
    old = [x for x in json.load(open(u))["rows"] if x["id"] in ids] if os.path.exists(u) else []
    return dict(gsm8k_thinking=dict(untouched=gs("UTG"), repaired=gs("AFTER"), n=len(xs("AFTER", "gsm_think"))),
                dev_notes_thinking_with_sheet=dict(untouched=dv(old), repaired=dv(xs("AFTER", "dev")), n=len(ids)))


def report(A):
    o = REPORT1(A).replace("RUN 23 (pre-registered, DESIGN23.md)", "RUN 23 v2 (pre-registered, DESIGN23.md + DESIGN23_v2.md)")
    e = ["extra reads (DESIGN23_v2, descriptive, no verdict):"] + [f"  {k}: {v[0]} CI {v[1]}" for k, v in A["diffs_extra_descriptive"].items()]
    e += [f"right number anywhere in the answer (upper bound): {A['right_number_anywhere']}", f"share of answers cut short: {A['cut_short']}",
          f"thinking mode before / after the repair: {A['thinking_after_repair']}"]
    return o + "\n" + "\n".join(e)


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    look = dict(U=("#8a8a8a", "o"), UFS=("#8a8a8a", "s"), UFSN=("#8a8a8a", "^"), UFRN=("#c77700", "^"), UFSR=("#c77700", "s"), UFSW=("#c77700", "o"), UTS=("#c0392b", "o"),
                UTSL=("#c0392b", "s"), V2TOOL=("#7fb3dd", "o"), NPLAC=("#8a8a8a", "D"), NTOOL=("#1f5fa8", "o"), NORACLE=("#2e8b57", "o"))
    P = [(a, A["table"][a]) for a in look if a in A["table"]]
    P = sorted(((a, x) for a, x in P if x["sec_per_q_confirm"] and x["confirm"] is not None), key=lambda p: -p[1]["confirm"])
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for a, x in P:
        lo, hi = x["confirm_ci"] or [x["confirm"]] * 2
        ax.errorbar(x["sec_per_q_confirm"], x["confirm"], yerr=[[max(0, x["confirm"] - lo)], [max(0, hi - x["confirm"])]], fmt=look[a][1], color=look[a][0],
                    ms=9 if a == "NTOOL" else 7, capsize=3, lw=1.2, label=f"{100 * x['confirm']:.0f}%  {x['name']}")
    ax.set_xscale("log"); ax.set_ylim(-0.02, 1); ax.grid(alpha=0.25, lw=0.6); ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("seconds per answer (one T4, batch 16, log scale)"); ax.set_ylabel("share right on the 144 confirm notes (95% CI)")
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8, frameon=False)
    c = A.get("cost", {})
    ax.set_title(f"H1 {A.get('verdict_h1')} | H2 {A.get('verdict_h2')} | H3 {A.get('verdict_h3')}\none-off: teacher labels for 1,600 notes "
                 f"{c.get('teacher_label_minutes_1600')} GPU-min; break-even after {c.get('break_even_answers')} answers", fontsize=8, loc="left")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


ANALYSE1, REPORT1 = X.analyse, X.report
X.analyse, X.report, X.chart = analyse, report, chart

if __name__ == "__main__":
    X.main()
