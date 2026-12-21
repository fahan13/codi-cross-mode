# analysis_x22b.py — run 22b's one table (accuracy AND time per answer for every arm), chart and pre-registered verdicts
# (DESIGN22b.md sections 4-5).
#   python analysis_x22b.py --out OUT   reads OUT/items22b.json, OUT/results/*.json, OUT/ref22v2/summary_x22.json;
#                                       writes report_x22b.txt, summary_x22b.json, baselines_22b.png
import argparse, glob, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import run20b as RB
import bank22 as B22

ARMS = [("U", "untouched fast"), ("UFS", "fast + sheet in prompt"), ("UT", "thinking"), ("UTS", "thinking + sheet in prompt"),
        ("SCRIPT_INF", "script as a calculator (no model)"), ("PLAC", "placebo (own answers)"), ("SCRIPT", "fast trained on script labels"),
        ("TOOL", "REVERT"), ("ORACLE", "fast trained on true answers (parser for every format)")]
NEW = ("Q", "W", "C")
GAP, SAME, REPRO, B, SEED = 0.20, 0.10, 0.05, 4000, 2222


def right(d, text, mode):
    if d["kind"] == "gsm":
        p = AX.parse(text, "FAST"); return p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6
    return AX.classify(d, text, mode)["cls"] == "right"


def script_right(S, d):
    v = B22.script_label(S, d["q"])
    return v is not None and any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in d["golds"])


def analyse(out):
    I = json.load(open(os.path.join(out, "items22b.json"))); S = RB.sheet()
    ev = {d["id"]: d for d in I["eval"] + I["notes"]}
    C, T, K, TM = {}, {}, {}, {}                                   # C[arm][seed][id] = right ; T[arm][set] = [timing per seed]
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p))
        C.setdefault(r["arm"], {})[r["seed"] or "all"] = {x["id"]: right(ev[x["id"]], x["text"], x["mode"]) for x in r["rows"] if x["id"] in ev}
        if r.get("train_minutes") is not None:
            TM.setdefault(r["arm"], []).append(r["train_minutes"])
        K.setdefault(r["arm"], []).extend(bool(x["closed"]) for x in r["rows"] if x.get("set") == "notes" and "closed" in x)
        for k, t in (r.get("timing") or {}).items():
            T.setdefault(r["arm"], {}).setdefault(k, []).append(t)
    C["SCRIPT_INF"] = {"all": {i: script_right(S, d) for i, d in ev.items() if d["kind"] == "applied"}}
    sets = dict(A=[i for i, d in ev.items() if d.get("fmt") == "A"], new=[i for i, d in ev.items() if d.get("fmt") in NEW],
                notes=[d["id"] for d in I["notes"]], gsm=[i for i, d in ev.items() if d.get("fmt") == "gsm"])

    def share(arm, ids):
        xs = [C[arm][s][i] for s in C.get(arm, {}) for i in ids if i in C[arm][s]]
        return round(sum(xs) / len(xs), 4) if xs else None

    def per_q(arm, name):
        ts = [t for t in T.get(arm, {}).get(name, []) if t.get("n")]
        if not ts:
            return None, None, None
        return round(sum(t["seconds"] for t in ts) / sum(t["n"] for t in ts), 4), round(sum(t["tokens_mean"] for t in ts) / len(ts), 1), \
            sorted({t.get("batch") for t in ts}, key=str)
    tab = {}
    for a, n in ARMS:
        sq, tk, bt = per_q(a, "notes")
        tab[a] = dict(name=n, **{k: share(a, v) for k, v in sets.items()}, sec_per_q_notes=sq, batch_notes=bt, tokens_notes=tk,
                      closed_notes=round(sum(K[a]) / len(K[a]), 4) if K.get(a) else None,
                      train_min=round(sum(TM[a]) / len(TM[a]), 2) if TM.get(a) else None,
                      seeds_notes={s: share_one(C, a, s, sets["notes"]) for s in sorted(C.get(a, {}))})
    A = dict(table=tab, n={k: len(v) for k, v in sets.items()})
    tq, uq = tab["TOOL"]["sec_per_q_notes"], tab["UTS"]["sec_per_q_notes"]
    A["thinking_sheet_vs_revert"] = dict(accuracy_gap_notes=round((tab["UTS"]["notes"] or 0) - (tab["TOOL"]["notes"] or 0), 4),
                                         time_ratio=round(uq / tq, 1) if tq and uq else None)
    vm = os.path.join(out, "ref22v2", "v2_minutes.json")
    if os.path.exists(vm):
        lab = [v for k, v in json.load(open(vm)).items() if k.startswith("LABV_") and v is not None]
        A["revert_label_minutes_per_seed_v2"] = round(sum(lab) / len(lab), 2) if lab else None
    ref = os.path.join(out, "ref22v2", "summary_x22.json")
    if os.path.exists(ref):
        R = json.load(open(ref))["table"]
        A["reproduction"] = {a: dict(v2=R[a]["new"], now=tab[a]["new"], ok=abs(R[a]["new"] - tab[a]["new"]) <= REPRO)
                             for a in TRAINED_V2 if a in R and tab[a]["new"] is not None}
    seeds = sorted(set(C.get("TOOL", {})) & set(C.get("PLAC", {})))
    if len(seeds) < 2 or "UFS" not in C:
        A["verdict_h1"] = A["verdict_h2"] = f"NOT ASSESSABLE (seeds with REVERT and placebo: {seeds}; fast + sheet read: {'UFS' in C})"
        return A
    rnd = random.Random(SEED)

    def m(arm, i):
        ss = [s for s in C[arm] if i in C[arm][s]]
        return sum(C[arm][s][i] for s in ss) / len(ss)

    def ci(a, b, ids):
        clus = {}
        for i in ids:
            clus.setdefault(ev[i]["tkey"], []).append(i)
        keys = sorted(clus)
        d = lambda ks: (lambda its: sum(m(a, i) - m(b, i) for i in its) / len(its))([i for k in ks for i in clus[k]])
        bs = sorted(d([rnd.choice(keys) for _ in keys]) for _ in range(B))
        return round(d(keys), 4), [round(bs[int(0.025 * B)], 4), round(bs[int(0.975 * B) - 1], 4)]
    D = {}
    for st in ("notes", "new"):
        for b in ("PLAC", "UFS", "UTS", "SCRIPT", "ORACLE", "U"):
            if b in C:
                D[f"{st}: REVERT - {b}"] = ci("TOOL", b, sets[st])
    A["diffs"] = D
    d1, c1 = D["notes: REVERT - PLAC"]
    A["verdict_h1"] = ("REVERT CARRIES TO UNSEEN NOTES" if d1 >= GAP and c1[0] > 0 else "REVERT DOES NOT CARRY TO UNSEEN NOTES" if c1[1] <= 0.05 else "UNCLEAR")
    d2, c2 = D["notes: REVERT - UFS"]
    A["verdict_h2"] = ("REVERT BEATS FAST + SHEET" if c2[0] > 0 else "FAST + SHEET BETTER" if c2[1] < 0      # a CI clear of 0 decides
                       else "REVERT MATCHES FAST + SHEET" if c2[0] >= -SAME and c2[1] <= SAME else "UNCLEAR")     # (DESIGN22b 4, order)
    return A


TRAINED_V2 = ("PLAC", "SCRIPT", "TOOL", "ORACLE")


def share_one(C, a, s, ids):
    xs = [C[a][s][i] for i in ids if i in C[a][s]]
    return round(sum(xs) / len(xs), 4) if xs else None


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = A["table"]; arms = [a for a, _ in ARMS]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[3, 2]))
    w = 0.4
    ax.bar([i - w / 2 for i in range(len(arms))], [T[a]["new"] or 0 for a in arms], w, label="run 22 new formats (Q+W+C)")
    ax.bar([i + w / 2 for i in range(len(arms))], [T[a]["notes"] or 0 for a in arms], w, label="held-out notes (no method trained on them)")
    ax.set_xticks(range(len(arms))); ax.set_xticklabels([T[a]["name"] for a in arms], rotation=35, ha="right", fontsize=7)
    ax.set_ylim(0, 1); ax.set_ylabel("share of answers right"); ax.legend(frameon=False, fontsize=8)
    ax.set_title(f"Notes: {A.get('verdict_h1')} | {A.get('verdict_h2')}", fontsize=8)
    ta = [a for a in arms if T[a]["sec_per_q_notes"]]
    bx.bar(range(len(ta)), [T[a]["sec_per_q_notes"] for a in ta], color="grey"); bx.set_yscale("log")
    bx.set_xticks(range(len(ta))); bx.set_xticklabels([T[a]["name"] for a in ta], rotation=35, ha="right", fontsize=7)
    bx.set_ylabel("seconds per answer on the notes (T4, log scale)"); bx.set_title("cost per answer", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def report(A):
    o = ["RUN 22b (pre-registered, DESIGN22b.md): reviewer baselines + 96 held-out notes, on run 22 v2's labels",
         f"H1 (notes, REVERT vs placebo): {A['verdict_h1']}", f"H2 (notes, REVERT vs fast + sheet in prompt): {A['verdict_h2']}"]
    for k, v in A.get("diffs", {}).items():
        o.append(f"  {k}: {v[0]} CI {v[1]}")
    if "thinking_sheet_vs_revert" in A:
        o.append(f"thinking + sheet vs REVERT on the notes (descriptive): {A['thinking_sheet_vs_revert']}")
    o.append(f"one-off costs: training minutes per seed in the table (train); REVERT's labelling minutes per seed in run 22 v2: "
             f"{A.get('revert_label_minutes_per_seed_v2')}")
    o.append("closed_notes = share of thinking reads that closed their thinking inside the budget (None = fast arm)")
    o.append("arm | run 22 new (Q+W+C) | A | held-out notes | GSM8K | seconds per answer (notes) | tokens per answer (notes) | per seed (notes)")
    for a, x in A["table"].items():
        o.append(f"  {x['name']:52s} | {x['new']} | {x['A']} | {x['notes']} | {x['gsm']} | {x['sec_per_q_notes']} | {x['tokens_notes']} | {x['seeds_notes']} | closed {x['closed_notes']} | train {x['train_min']} | batch {x['batch_notes']}")
    if "reproduction" in A:
        o.append(f"retrained arms vs run 22 v2 on the new formats (|diff| <= {REPRO}): {A['reproduction']}")
    o.append(f"items: {A['n']}")
    o.append("Limits: notes written by a Claude worker (not real patient text); one model; the trained arms' read time is the fast mode's,"
             " training and labelling are one-off costs (minutes in results/*.json).")
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x22b.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x22b.json"), "w"), indent=1, default=str)
    try:
        chart(A, os.path.join(a.out, "baselines_22b.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
