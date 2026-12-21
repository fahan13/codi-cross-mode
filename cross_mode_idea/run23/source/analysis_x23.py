# analysis_x23.py — run 23's table, verdicts (DESIGN23.md section 5) and the one chart: share right on the 144 confirm notes
# against seconds per answer (section 6), with the one-off labelling and training costs and the label accuracy.
#   python analysis_x23.py --out OUT   reads OUT/items23.json, OUT/results/*.json, OUT/labels/L23_*.json, OUT/ref22b/;
#                                      writes report_x23.txt, summary_x23.json, accuracy_vs_cost_23.png
import argparse, glob, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
from analysis_x22b import right

ARMS = [("U", "untouched fast"), ("UFS", "fast + sheet in prompt"), ("UTS", "thinking + sheet in prompt (the teacher)"),
        ("V2TOOL", "REVERT, run 22 v2 training (templates)"), ("NPLAC", "placebo on notes (own answers)"),
        ("NTOOL", "REVERT on notes"), ("NORACLE", "fast trained on true answers for every note (ceiling)")]
NEW = ("Q", "W", "C")
STEP, SAME, CLOSE, GAP, NOGAIN, DAMAGE, B, SEED = 0.10, 0.10, 0.15, 0.20, 0.05, 0.02, 4000, 2323


def load(out):
    I = json.load(open(os.path.join(out, "items23.json")))
    ev = {d["id"]: d for d in I["eval"] + I["dev"] + I["confirm"]}
    C, T, TM, R = {}, {}, {}, {}
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p)); R[r["job"]] = r
        if r.get("skipped") or r["job"].startswith("LAB"):
            continue
        C.setdefault(r["arm"], {})[r["seed"] or "all"] = {x["id"]: right(ev[x["id"]], x["text"], x["mode"]) for x in r["rows"] if x["id"] in ev}
        if r.get("train_minutes") is not None:
            TM.setdefault(r["arm"], []).append(r["train_minutes"])
        for k, t in (r.get("timing") or {}).items():
            T.setdefault(r["arm"], {}).setdefault(k, []).append(t)
    u = os.path.join(out, "ref22b", "UTS.json")                     # the teacher's dev read is run 22b's (same model, greedy)
    if os.path.exists(u) and "UTS" in C:
        r = json.load(open(u))
        C["UTS"]["all"].update({x["id"]: right(ev[x["id"]], x["text"], x["mode"]) for x in r["rows"] if x.get("set") == "notes" and x["id"] in ev})
    return I, ev, C, T, TM, R


def label_stats(out, I):
    L = {}
    for p in sorted(glob.glob(os.path.join(out, "labels", "L23_*.json"))):
        L.update(json.load(open(p)))
    if not L:
        return None
    tr = {d["id"]: d for d in I["train"]}
    ok = lambda v, d: v is not None and any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in d["golds"])
    K = [i for i, x in L.items() if x["label"] is not None and x["closed"]]
    U_ = [i for i, x in L.items() if x["label"] is not None and not x["closed"]]
    pl = [(i, AX.parse(L[i]["fast_text"], "FAST")) for i in K]
    pl = [(i, p[0]) for i, p in pl if p and p[0] is not None]
    sh = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    per_drug = {}
    for i in K:
        per_drug.setdefault(tr[i]["fact"], []).append(ok(L[i]["label"], tr[i]))
    return dict(n=len(L), kept=len(K), kept_share=sh([i in set(K) for i in L]),
                teacher_right_all=sh([ok(L[i]["label"], tr[i]) for i in L]),
                kept_precision=sh([ok(L[i]["label"], tr[i]) for i in K]),
                unclosed_precision=sh([ok(L[i]["label"], tr[i]) for i in U_]),
                placebo_label_precision_on_kept=sh([ok(v, tr[i]) for i, v in pl]),
                kept_precision_per_fact={k: (sh(v), len(v)) for k, v in sorted(per_drug.items())})


def analyse(out):
    I, ev, C, T, TM, R = load(out)
    cf = [d["id"] for d in I["confirm"]]
    sets = dict(confirm=cf, held=[d["id"] for d in I["confirm"] if d["held_out_style"]],
                shared=[d["id"] for d in I["confirm"] if not d["held_out_style"]], dev=[d["id"] for d in I["dev"]],
                new=[d["id"] for d in I["eval"] if d.get("fmt") in NEW], A=[d["id"] for d in I["eval"] if d.get("fmt") == "A"],
                gsm=[d["id"] for d in I["eval"] if d.get("fmt") == "gsm"])

    def share(arm, ids, seed=None):
        xs = [C[arm][s][i] for s in C.get(arm, {}) if seed in (None, s) for i in ids if i in C[arm][s]]
        return round(sum(xs) / len(xs), 4) if xs else None

    def per_q(arm, name):
        ts = [t for t in T.get(arm, {}).get(name, []) if t.get("n")]
        if not ts:
            return None, None
        return round(sum(t["seconds"] for t in ts) / sum(t["n"] for t in ts), 4), round(sum(t["tokens_mean"] for t in ts) / len(ts), 1)
    rnd = random.Random(SEED)

    def m(arm, i):
        ss = [s for s in C[arm] if i in C[arm][s]]
        return sum(C[arm][s][i] for s in ss) / len(ss)

    def boot(f, ids):
        ids = [i for i in ids]
        v = sum(f(i) for i in ids) / len(ids)
        bs = sorted(sum(f(i) for i in xs) / len(xs) for xs in ([rnd.choice(ids) for _ in ids] for _ in range(B)))
        return round(v, 4), [round(bs[int(0.025 * B)], 4), round(bs[int(0.975 * B) - 1], 4)]

    def has(arm, ids):
        return arm in C and all(any(i in C[arm][s] for s in C[arm]) for i in ids)
    tab = {}
    for a, n in ARMS:
        sq, tk = per_q(a, "confirm")
        tab[a] = dict(name=n, **{k: share(a, v) for k, v in sets.items()}, sec_per_q_confirm=sq, tokens_confirm=tk,
                      confirm_ci=boot(lambda i: m(a, i), cf)[1] if has(a, cf) else None,
                      train_min=round(sum(TM[a]) / len(TM[a]), 2) if TM.get(a) else None,
                      seeds_confirm={s: share(a, cf, s) for s in sorted(C.get(a, {}))})
    A = dict(table=tab, n={k: len(v) for k, v in sets.items()}, labels=label_stats(out, I))
    gj = min((j for j in R if j.startswith("NORACLE")), default=None)
    gate_v = share("NORACLE", sets["dev"], gj.split("_s")[1]) if gj and "NORACLE" in C else None
    stopped = any(r.get("skipped") == "CAPACITY STOP" for r in R.values())
    gate_v = next((r["gate_dev"] for r in R.values() if r.get("gate_dev") is not None), gate_v)   # the value the jobs acted on
    A["gate"] = dict(gate_arm_dev=gate_v, bar=0.30, stopped=stopped, forced=any(r.get("gate_passed") is False and not r.get("skipped") for r in R.values()))
    lab = [R[j] for j in ("LAB23a", "LAB23b") if j in R and not R[j].get("skipped")]
    lab_min = sum(r["teacher_minutes"] for r in lab) if len(lab) == 2 else None
    tq, uq = tab["NTOOL"]["sec_per_q_confirm"], tab["UTS"]["sec_per_q_confirm"]
    A["cost"] = dict(teacher_label_minutes_1600=round(lab_min, 1) if lab_min else None,
                     untouched_fast_label_minutes_1600=round(sum(r["fast_minutes"] for r in lab), 2) if len(lab) == 2 else None,
                     time_ratio_UTS_over_NTOOL=round(uq / tq, 1) if tq and uq else None,
                     break_even_answers=int(lab_min * 60 / (uq - tq)) if lab_min and tq and uq and uq > tq else None)
    if stopped and not A["gate"]["forced"]:
        A["verdict_h1"] = A["verdict_h2"] = A["verdict_h3"] = f"NOT ASSESSABLE: CAPACITY STOP (gate arm {gate_v} on dev <= 0.30)"
        return A
    if len(C.get("NTOOL", {})) < 2 or not all(has(x, cf) for x in ("V2TOOL", "UTS", "NPLAC", "NTOOL")):
        A["verdict_h1"] = A["verdict_h2"] = A["verdict_h3"] = f"NOT ASSESSABLE (NTOOL seeds {sorted(C.get('NTOOL', {}))})"
        return A
    D = {}
    for a, b in (("NTOOL", "V2TOOL"), ("UTS", "NTOOL"), ("NTOOL", "NPLAC"), ("NTOOL", "UFS"), ("NORACLE", "NTOOL"), ("NTOOL", "U")):
        if has(a, cf) and has(b, cf):
            D[f"confirm: {a} - {b}"] = boot(lambda i: m(a, i) - m(b, i), cf)
    for a, b in (("NTOOL", "V2TOOL"), ("UTS", "NTOOL")):
        for st in ("held", "shared", "dev"):
            if has(a, sets[st]) and has(b, sets[st]):
                D[f"{st}: {a} - {b}"] = boot(lambda i: m(a, i) - m(b, i), sets[st])
    A["diffs"] = D
    d1, c1 = D["confirm: NTOOL - V2TOOL"]
    A["verdict_h1"] = "NARROWS THE GAP" if d1 >= STEP and c1[0] > 0 else "NO GAIN" if c1[1] <= NOGAIN else "UNCLEAR"
    g2, c2 = D["confirm: UTS - NTOOL"]
    den = (tab["UTS"]["confirm"] or 0) - (tab["V2TOOL"]["confirm"] or 0)
    c = round(d1 / den, 3) if den > 0 else None
    A["gap_closed_share"] = c
    A["verdict_h2"] = ("BEATS THINKING + SHEET" if c2[1] < 0 else "MATCHES THINKING + SHEET" if c2[0] >= -SAME and c2[1] <= SAME
                       else "COMES CLOSE" if c is not None and c >= 0.5 and c2[1] <= CLOSE else "GAP REMAINS")
    d3, c3 = D["confirm: NTOOL - NPLAC"]
    A["verdict_h3"] = "LABELS CARRY" if d3 >= GAP and c3[0] > 0 else "NO" if c3[1] <= NOGAIN else "UNCLEAR"
    gu, gt = tab["U"]["gsm"], tab["NTOOL"]["gsm"]
    A["damage_gsm"] = dict(U=gu, NTOOL=gt, no_damage=None if gu is None or gt is None else gt >= gu - DAMAGE)
    return A


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = A["table"]; fig, ax = plt.subplots(figsize=(8.5, 5.2))
    col = dict(U="#888888", UFS="#888888", UTS="#d62728", V2TOOL="#9ecae1", NPLAC="#bbbbbb", NTOOL="#1f77b4", NORACLE="#2ca02c")
    for a, x in T.items():
        if x["sec_per_q_confirm"] is None or x["confirm"] is None:
            continue
        lo, hi = x["confirm_ci"] or [x["confirm"], x["confirm"]]
        ax.errorbar(x["sec_per_q_confirm"], x["confirm"], yerr=[[x["confirm"] - lo], [hi - x["confirm"]]], fmt="o", ms=8,
                    color=col.get(a, "k"), capsize=3)
        ax.annotate(x["name"], (x["sec_per_q_confirm"], x["confirm"]), textcoords="offset points", xytext=(7, 4), fontsize=7.5)
    ax.set_xscale("log"); ax.set_ylim(-0.02, 1); ax.set_xlabel("seconds per answer (one T4, batch 16, log scale)")
    ax.set_ylabel("share right on 144 fresh confirm notes")
    c = A.get("cost", {})
    ax.set_title(f"H1 {A.get('verdict_h1')} | H2 {A.get('verdict_h2')} | H3 {A.get('verdict_h3')}", fontsize=8)
    ax.text(0.01, 0.98, f"one-off: teacher labels 1,600 notes in {c.get('teacher_label_minutes_1600')} GPU-min; "
            f"break-even after {c.get('break_even_answers')} answers", transform=ax.transAxes, fontsize=7.5, va="top")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def report(A):
    o = ["RUN 23 (pre-registered, DESIGN23.md): REVERT trained on ~1,600 teacher-labelled notes; read on 144 fresh confirm notes",
         f"capacity gate: {A['gate']}",
         f"H1 (REVERT on notes vs REVERT v2): {A['verdict_h1']}", f"H2 (vs thinking + sheet): {A['verdict_h2']} "
         f"(gap closed share {A.get('gap_closed_share')})", f"H3 (vs placebo on notes): {A['verdict_h3']}",
         f"GSM8K fast (damage, descriptive): {A.get('damage_gsm')}"]
    for k, v in A.get("diffs", {}).items():
        o.append(f"  {k}: {v[0]} CI {v[1]}")
    o.append(f"cost: {A['cost']}")
    o.append(f"teacher labels on the training notes: {A['labels']}")
    o.append("arm | confirm [95% CI] | held-out styles | shared styles | dev (22b notes) | run 22 new formats | A | GSM8K | s/answer | tokens | per seed (confirm) | train min")
    for a, x in A["table"].items():
        o.append(f"  {x['name']:58s} | {x['confirm']} {x['confirm_ci']} | {x['held']} | {x['shared']} | {x['dev']} | {x['new']} | {x['A']} | "
                 f"{x['gsm']} | {x['sec_per_q_confirm']} | {x['tokens_confirm']} | {x['seeds_confirm']} | {x['train_min']}")
    o.append(f"items: {A['n']}")
    o.append("Limits: Claude-written notes (training ones from generators); 131/144 confirm regimens also occur in training; one model; "
             "teacher greedy at budget 1024; times at batch 16 on one T4; the dev read of the teacher is run 22b's.")
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x23.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x23.json"), "w"), indent=1, default=str)
    try:
        chart(A, os.path.join(a.out, "accuracy_vs_cost_23.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
