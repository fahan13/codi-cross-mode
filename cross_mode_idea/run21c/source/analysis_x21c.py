# analysis_x21c.py — run 21c's head-to-head table, chart and pre-registered comparison (DESIGN21c.md sections 4-5).
#   python analysis_x21c.py --out OUT    writes report_x21c.txt, summary_x21c.json, head_to_head_21c.png
# Arms on the SAME eval items and seeds: untouched (U), sheet in the prompt (SP), placebo (PLAC), unchecked thinking labels (UNF),
# REVERT (TOOL, run 20b), script labels (KEY, this run). Outside questions (MedCalc MME, on-sheet): U, SP, REVERT (TOOL retrained
# here from 20b's step-1 state and labels), KEY.
import argparse, glob, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX

ARMS = [("U", "untouched"), ("SP", "sheet in prompt"), ("PLAC", "placebo"), ("UNF", "unchecked labels"), ("TOOL", "REVERT"), ("KEY", "script labels")]
BAND, B, SEED, TOOL_AGREE = 0.10, 4000, 2021, 0.10


def load(out):
    I = json.load(open(os.path.join(out, "items20b.json")))
    mc = {d["id"]: d for d in json.load(open(os.path.join(out, "mc21c.json"))) if not d["off_sheet"]}
    R20 = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "ref20b", "results", "*.json")))]
    R21 = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json")))]
    return I, mc, R20, R21


def fast_class(d, text):
    if d["kind"] == "gsm":
        p = AX.parse(text, "FAST"); return "right" if p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6 else "wrong"
    return AX.classify(d, text, "FAST")["cls"]


def mc_right(d, text):
    p = AX.parse(text, "FAST")
    return p is not None and p[0] is not None and d["lo"] - 1e-9 <= p[0] <= d["hi"] + 1e-9


def analyse(out):
    I, mc, R20, R21 = load(out)
    ev = {d["id"]: d for d in I["eval"]}; FF = set(I["pick"]["fast_faulty"])
    C = {}                                                   # arm -> seed -> {id: class}
    M = {}                                                   # arm -> seed -> {mc id: right}
    for r in R20:
        if r["arm"] not in ("U", "PLAC", "TOOL", "UNF"):
            continue
        for x in r["rows"]:
            if x["id"] not in ev:
                continue
            arm = {"FAST": r["arm"], "SP": "SP"}.get(x["mode"]) if r["arm"] == "U" else (r["arm"] if x["mode"] == "FAST" else None)
            if arm:
                C.setdefault(arm, {}).setdefault(r["seed"] or "all", {})[x["id"]] = fast_class(ev[x["id"]], x["text"])
    for r in R21:
        if r["arm"] == "LAB" or r["arm"] == "S1":
            continue
        for x in r["rows"]:
            if x["mode"] in ("MC_FAST", "MC_SP") and x["id"] in mc:
                arm = ("SP" if x["mode"] == "MC_SP" else "U") if r["arm"] == "UMC" else r["arm"]
                M.setdefault(arm, {}).setdefault(r["seed"] or "all", {})[x["id"]] = mc_right(mc[x["id"]], x["text"])
            elif x["mode"] == "FAST" and x["id"] in ev:
                arm = "KEY" if r["arm"] == "KEY" else "TOOL21c"
                C.setdefault(arm, {}).setdefault(r["seed"], {})[x["id"]] = fast_class(ev[x["id"]], x["text"])
    ids_f = sorted(i for i, d in ev.items() if d["kind"] == "applied" and d["fact"] in FF)
    ids_o = sorted(i for i, d in ev.items() if d["kind"] == "applied" and d["fact"] not in FF)
    ids_g = sorted(i for i, d in ev.items() if d["kind"] == "gsm")

    def share(arm, ids, k):
        xs = [C[arm][s].get(i) == k for s in C.get(arm, {}) for i in ids if i in C[arm][s]]
        return round(sum(xs) / len(xs), 4) if xs else None

    def per_seed(arm, ids, k):
        return {s: round(sum(C[arm][s].get(i) == k for i in ids) / len(ids), 4) for s in sorted(C.get(arm, {}))} if ids else {}

    def mshare(arm):
        xs = [v for s in M.get(arm, {}) for v in M[arm][s].values()]
        return round(sum(xs) / len(xs), 4) if xs else None
    T = {}
    for a, name in ARMS:
        T[a] = dict(name=name, faulty_right=share(a, ids_f, "right"), faulty_hit=share(a, ids_f, "hit"), gsm=share(a, ids_g, "right"),
                    other_right=share(a, ids_o, "right"), medcalc=mshare(a), seeds_right=per_seed(a, ids_f, "right"))
    A = dict(table=T, n=dict(faulty_items=len(ids_f), other_items=len(ids_o), gsm=len(ids_g), medcalc=len(mc)))
    seeds = sorted(set(C.get("TOOL", {})) & set(C.get("KEY", {})))
    if len(seeds) < 2:
        A["verdict"] = f"NOT ASSESSABLE (seeds with both REVERT and script labels: {seeds})"; return A

    def item_mean(arm, i):
        return sum(C[arm][s].get(i) == "right" for s in seeds) / len(seeds)
    clus = {}
    for i in ids_f:
        clus.setdefault(ev[i].get("tkey") or i, []).append(i)
    keys = sorted(clus); rnd = random.Random(SEED)

    def diff(a, b, ks):
        its = [i for k in ks for i in clus[k]]
        return sum(item_mean(a, i) - item_mean(b, i) for i in its) / len(its)
    d0 = diff("TOOL", "KEY", keys)
    bs = sorted(diff("TOOL", "KEY", [rnd.choice(keys) for _ in keys]) for _ in range(B))
    lo, hi = bs[int(0.025 * B)], bs[int(0.975 * B) - 1]
    if lo >= -BAND and hi <= BAND:
        v = "REVERT MATCHES THE SCRIPT"
    elif hi < 0:
        v = "SCRIPT BETTER"
    elif lo > 0:
        v = "REVERT BETTER"
    else:
        v = "UNCLEAR"
    A.update(seeds=seeds, revert_minus_script=round(d0, 4), ci95=[round(lo, 4), round(hi, 4)], verdict=v)
    t20, t21 = share("TOOL", ids_f, "right"), share("TOOL21c", ids_f, "right")
    A["tool_retrain_check"] = dict(tool20b=t20, tool21c=t21, agree=(t20 is not None and t21 is not None and abs(t20 - t21) <= TOOL_AGREE))
    return A


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = A["table"]; arms = [a for a, _ in ARMS]
    cols = [("faulty_right", "right on the faulty facts"), ("gsm", "GSM8K right"), ("medcalc", "MedCalc MME right")]
    fig, ax = plt.subplots(figsize=(10, 4.2)); w = 0.26
    for k, (c, lab) in enumerate(cols):
        xs = [i + (k - 1) * w for i in range(len(arms))]
        ys = [T[a][c] if T[a][c] is not None else 0 for a in arms]
        bars = ax.bar(xs, ys, w, label=lab)
        for x, a in zip(xs, arms):
            if T[a][c] is None:
                ax.text(x, 0.01, "n/a", ha="center", fontsize=7, rotation=90)
    ax.set_xticks(range(len(arms))); ax.set_xticklabels([T[a]["name"] for a in arms]); ax.set_ylim(0, 1); ax.set_ylabel("share of fast-mode answers right")
    ax.set_title(f"Run 21c head-to-head (same items, seeds {A.get('seeds')}): {A['verdict']}"); ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def report(A):
    o = [f"RUN 21c head-to-head (pre-registered, DESIGN21c.md) | verdict: {A['verdict']}"]
    if "seeds" in A:
        o.append(f"REVERT - script labels, right share on the fast-faulty facts' eval items: {A['revert_minus_script']} 95% CI {A['ci95']} (band +-{BAND}) | seeds {A['seeds']}")
        o.append(f"TOOL retrained here vs 20b's TOOL (right share): {A['tool_retrain_check']}")
    o.append(f"items: {A['n']}")
    o.append("arm | right on faulty facts | fault hits | right on other facts | GSM8K right | MedCalc MME right | per seed (faulty right)")
    for a, x in A["table"].items():
        o.append(f"  {x['name']:17s} | {x['faulty_right']} | {x['faulty_hit']} | {x['other_right']} | {x['gsm']} | {x['medcalc']} | {x['seeds_right']}")
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x21c.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x21c.json"), "w"), indent=1, default=str)
    try:
        chart(A, os.path.join(a.out, "head_to_head_21c.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
