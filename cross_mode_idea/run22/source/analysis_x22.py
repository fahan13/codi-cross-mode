# analysis_x22.py — run 22's table, chart and pre-registered verdict (DESIGN22.md sections 5-6).
#   python analysis_x22.py --out OUT    reads OUT/items22.json, OUT/results/*.json, OUT/labels/L22_s*.json;
#                                       writes report_x22.txt, summary_x22.json, format_test_22.png
import argparse, glob, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX

ARMS = [("U", "untouched"), ("S1R", "step 1 only"), ("PLAC", "placebo"), ("SCRIPT", "script labels"), ("TOOL", "REVERT"), ("ORACLE", "parser for every format")]
NEW = ("Q", "W", "C")
GAP, LO_MIN, SAME_HI, MOOT, B, SEED = 0.20, 0.0, 0.05, 0.80, 4000, 2022


def right(d, text):
    if d["kind"] == "gsm":
        p = AX.parse(text, "FAST"); return p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6
    return AX.classify(d, text, "FAST")["cls"] == "right"


def analyse(out):
    I = json.load(open(os.path.join(out, "items22.json")))
    ev = {d["id"]: d for d in I["eval"]}
    C = {}
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p))
        C.setdefault(r["arm"], {})[r["seed"] or "all"] = {x["id"]: right(ev[x["id"]], x["text"]) for x in r["rows"] if x["id"] in ev}
    by_fmt = {f: sorted(i for i, d in ev.items() if d.get("fmt") == f) for f in ("A",) + NEW + ("gsm",)}
    new_ids = [i for f in NEW for i in by_fmt[f]]

    def share(arm, ids):
        xs = [C[arm][s][i] for s in C.get(arm, {}) for i in ids if i in C[arm][s]]
        return round(sum(xs) / len(xs), 4) if xs else None
    T = {a: dict(name=n, new=share(a, new_ids), **{f: share(a, by_fmt[f]) for f in ("A",) + NEW + ("gsm",)},
                 seeds_new={s: share_one(C, a, s, new_ids) for s in sorted(C.get(a, {}))}) for a, n in ARMS}
    st = I.get("script_table", {})
    sn = [st[f] for f in NEW if f in st]
    script_new = sum(t["right"] for t in sn) / max(1, sum(t["n"] for t in sn))
    A = dict(table=T, script_table=st, script_right_new_pool=round(script_new, 4), n={f: len(v) for f, v in by_fmt.items()}, labels=label_stats(out, I))
    seeds = sorted(set(C.get("TOOL", {})) & set(C.get("SCRIPT", {})) & set(C.get("PLAC", {})))
    if script_new >= MOOT:
        A["verdict"] = "SCRIPT PARSES THE NEW FORMATS (test moot)"; return A
    if len(seeds) < 2:
        A["verdict"] = f"NOT ASSESSABLE (seeds with REVERT, script and placebo: {seeds})"; return A
    clus = {}
    for i in new_ids:
        clus.setdefault(ev[i]["tkey"], []).append(i)
    keys = sorted(clus); rnd = random.Random(SEED)
    m = lambda arm, i: sum(C[arm][s].get(i, False) for s in seeds) / len(seeds)

    def diff(a, b, ks):
        its = [i for k in ks for i in clus[k]]; return sum(m(a, i) - m(b, i) for i in its) / len(its)

    def ci(a, b):
        bs = sorted(diff(a, b, [rnd.choice(keys) for _ in keys]) for _ in range(B))
        return round(diff(a, b, keys), 4), [round(bs[int(0.025 * B)], 4), round(bs[int(0.975 * B) - 1], 4)]
    dS, ciS = ci("TOOL", "SCRIPT"); dP, ciP = ci("TOOL", "PLAC")
    A.update(seeds=seeds, revert_minus_script=dS, ci_script=ciS, revert_minus_placebo=dP, ci_placebo=ciP)
    if dS >= GAP and ciS[0] > LO_MIN and dP >= GAP and ciP[0] > LO_MIN:
        A["verdict"] = "REVERT REACHES FORMATS THE SCRIPT CANNOT"
    elif ciS[1] <= SAME_HI:
        A["verdict"] = "NO GAIN OVER THE SCRIPT"
    else:
        A["verdict"] = "UNCLEAR"
    return A


def share_one(C, a, s, ids):
    xs = [C[a][s][i] for i in ids if i in C[a][s]]
    return round(sum(xs) / len(xs), 4) if xs else None


def label_stats(out, I):
    """per format: REVERT's labels kept by the checker, and how many kept labels are right (answer key used for reporting only)"""
    st = {}
    for p in sorted(glob.glob(os.path.join(out, "labels", "L22_s*.json"))):
        L = json.load(open(p)); s = os.path.basename(p)[5:-5]
        for d in I["pools"].get(s, []):
            if d["kind"] != "applied":
                continue
            l = L[d["id"]]; t = st.setdefault(d["fmt"], dict(n=0, kept=0, kept_right=0))
            t["n"] += 1; t["kept"] += bool(l["ok"])
            t["kept_right"] += bool(l["ok"] and l["label"] is not None and abs(l["label"] - d["golds"][0]) <= AX.TOL_RIGHT * d["golds"][0])
    return st


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = A["table"]; arms = [a for a, _ in ARMS]
    cols = [("A", "format A (script's own)"), ("new", "new formats Q+W+C"), ("gsm", "GSM8K")]
    fig, ax = plt.subplots(figsize=(10, 4.2)); w = 0.26
    for k, (c, lab) in enumerate(cols):
        xs = [i + (k - 1) * w for i in range(len(arms))]
        ax.bar(xs, [T[a][c] or 0 for a in arms], w, label=lab)
    ax.set_xticks(range(len(arms))); ax.set_xticklabels([T[a]["name"] for a in arms], fontsize=8); ax.set_ylim(0, 1)
    ax.set_ylabel("share of fast-mode answers right"); ax.set_title(f"Run 22 format test (seeds {A.get('seeds')}): {A['verdict']}", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def report(A):
    o = [f"RUN 22 format test (pre-registered, DESIGN22.md) | verdict: {A['verdict']}"]
    o.append(f"script on the pools (answer key used to score it): {A['script_table']} | right share on new formats {A['script_right_new_pool']}")
    if "seeds" in A:
        o.append(f"new formats: REVERT - script {A['revert_minus_script']} CI {A['ci_script']} | REVERT - placebo {A['revert_minus_placebo']} CI {A['ci_placebo']} | seeds {A['seeds']}")
    o.append("arm | format A | Q | W | C | new (Q+W+C) | GSM8K | per seed (new)")
    for a, x in A["table"].items():
        o.append(f"  {x['name']:24s} | {x['A']} | {x['Q']} | {x['W']} | {x['C']} | {x['new']} | {x['gsm']} | {x['seeds_new']}")
    o.append(f"REVERT labels per format (kept by the checker; kept and right): {A['labels']}")
    o.append(f"eval items: {A['n']}")
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x22.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x22.json"), "w"), indent=1, default=str)
    try:
        chart(A, os.path.join(a.out, "format_test_22.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
