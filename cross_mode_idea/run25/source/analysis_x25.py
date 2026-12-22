# analysis_x25.py — run 25's table, verdicts H1-H3 (../DESIGN25.md) and chart. Pure Python on the saved answers.
#   python analysis_x25.py --out OUT      writes report_x25.txt, summary_x25.json, thinking_mode_25.png
import argparse, glob, json, os, random, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import run25 as R25
from qmodel import parse_answer

B, SEED, MARGIN, FIN_OK, FIN_BAD = 4000, 2525, dict(think_gsm=0.10, think_notes=0.15), 0.8, 0.5
NAMES = dict(UT="untouched", NTOOL="REVERT on notes (run 23, filed)", NREP="REVERT + thinking replay", NLOW="REVERT at rate 2e-5", NCLEAN="REVERT on cleaner labels")
FAST = ("confirm", "dev", "new", "gsm", "gsm_free", "other")
mean = lambda v: sum(v) / len(v) if len(v) else float("nan")


def right(d, text, mode):
    if d["kind"] == "gsm":                                    # prefilled 16-token read: the first number, as run 23; else the stated answer
        p = AX.parse(text, "FAST") if mode == "FAST" else (parse_answer(text),)
        return p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6
    return AX.classify(d, text, mode)["cls"] == "right"


def load(out):
    D = R25.load_data(); ev = {d["id"]: d for d in D["confirm"] + D["dev"] + D["eval22"] + R25.other_facts()}
    J = {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}
    C, X = {}, {}                                              # C[arm][seed][set][id] = right;  X = the thinking rows

    def add(arm, s, name, i, v):
        C.setdefault(arm, {}).setdefault(s, {}).setdefault(name, {})[i] = v
    sets = lambda i, name: [name] if name != "eval22" else ["gsm"] if ev[i]["kind"] == "gsm" else ["new"] if ev[i]["fmt"] != "A" else []
    for r in J.values():
        for x in r["rows"]:
            v = right(ev[x["id"]], x["text"], x["mode"])
            for n in sets(x["id"], x["set"]):
                add(r["arm"], r["seed"] or "-", n, x["id"], v)
            if x["mode"] == "THINK":
                X.setdefault((r["arm"], x["set"]), {}).setdefault(r["seed"] or "-", []).append(x)
    e22 = {d["id"] for d in D["eval22"]}
    for job, rows in D["ref"].items():
        arm, s = ("U23", "-") if job == "U" else job.split("_s")
        for i, t in rows.items():
            for n in sets(i, "confirm" if i.startswith("C23") else "eval22" if i in e22 else "dev"):
                add(arm, s, n, i, right(ev[i], t, "FAST"))
    return D, ev, J, C, X


def ci(v):
    r = random.Random(SEED); b = sorted(mean([r.choice(v) for _ in v]) for _ in range(B))
    return [round(mean(v), 4), round(b[int(0.025 * B)], 4), round(b[int(0.975 * B) - 1], 4)]


def analyse(out):
    D, ev, J, C, X = load(out)

    def per_q(arm, name):
        S = [c[name] for c in C.get(arm, {}).values() if name in c]
        return {i: mean([s[i] for s in S]) for i in S[0]} if S else None

    def diff(a, b, name, ids=None):
        x, y = per_q(a, name), per_q(b, name)
        k = [i for i in x if i in y and (ids is None or i in ids)] if x and y else []
        return ci([x[i] - y[i] for i in k]) if k else None
    n_seeds = lambda a, name: sum(name in c for c in C.get(a, {}).values()); need = len(R25.CFG["SEEDS"])
    A = dict(table={}, thinking={}, diffs={}, skipped={j: r["skipped"] for j, r in J.items() if r.get("skipped")}, label_precision=D["label_precision"],
             replay={j: r["replay"] for j, r in J.items() if r.get("replay")}, train={j: {k: r[k] for k in ("n_examples", "steps", "n_replay", "replay_steps", "lr", "skipped_steps", "train_minutes")} for j, r in J.items() if "train_minutes" in r})
    for a in NAMES:
        A["table"][a] = {n: dict(share=round(mean(list(per_q(a, n).values())), 4), seeds={s: round(mean(list(c[n].values())), 4) for s, c in sorted(C[a].items()) if n in c})
                         for n in FAST if per_q(a, n)}
        for n in MARGIN:
            rows = X.get((a, n))
            if rows:
                one = lambda s, R: dict(right=round(mean([C[a][s][n][x["id"]] for x in R]), 4), finished=round(mean([x["closed"] for x in R]), 4),
                                     finished_by_1024=round(mean([x["closed"] and x["think_tokens"] <= 1072 for x in R]), 4), median_tokens=st.median(x["think_tokens"] for x in R),
                                     shows_calculation=round(mean([x["n_steps"] > 0 for x in R]), 4), opens_with_the_answer=round(mean([x["trace"].lstrip().lower().startswith("the answer is") for x in R]), 4),
                                     answer_ran_on=round(mean([x["continued"] for x in R]), 4))
                ps = {s: one(s, R) for s, R in sorted(rows.items())}
                A["thinking"][f"{a} {n}"] = dict(n=len(next(iter(rows.values()))), **{k: round(mean([v[k] for v in ps.values()]), 4) for k in next(iter(ps.values()))}, seeds=ps)
    for a, b, n in [(a, "UT", n) for a in ("NREP", "NLOW") for n in MARGIN] + [(a, "NTOOL", n) for a in ("NREP", "NLOW", "NCLEAN") for n in ("confirm", "dev", "new")] + \
            [(a, "UT", n) for a in ("NREP", "NLOW", "NCLEAN") for n in ("gsm_free", "other", "confirm")]:
        A["diffs"][f"{n}: {a} - {b}"] = diff(a, b, n)
    A["h1"] = {}
    for n, m in MARGIN.items():
        d, u, r = A["diffs"][f"{n}: NREP - UT"], A["thinking"].get(f"UT {n}"), A["thinking"].get(f"NREP {n}")
        if d is None or n_seeds("NREP", n) < need:
            A["h1"][n] = f"NOT ASSESSABLE ({n_seeds('NREP', n)} of {need} seeds)"; continue
        q = r["finished"] / u["finished"] if u["finished"] else float("nan")
        A["h1"][n] = "PREVENTED" if d[1] > -m and q >= FIN_OK else "NOT PREVENTED" if d[2] < -m or q < FIN_BAD else "UNCLEAR"
    d = A["diffs"]["confirm: NREP - NTOOL"]
    A["h2"] = f"NOT ASSESSABLE ({n_seeds('NREP', 'confirm')} of {need} seeds)" if n_seeds("NREP", "confirm") < need else \
        "COSTS ACCURACY" if d[2] < 0 else "NO LARGE COST" if d[1] > -0.10 else "UNCLEAR"
    d = A["diffs"]["confirm: NCLEAN - NTOOL"]
    A["h3"] = f"NOT ASSESSABLE ({n_seeds('NCLEAN', 'confirm')} of {need} seeds)" if n_seeds("NCLEAN", "confirm") < need else \
        "HELPS" if d[1] > 0 else "HURTS" if d[2] < 0 else "NO CLEAR DIFFERENCE"
    seen = {d["id"] for d in D["confirm"] if f"{d['fact']}|{d['tuple']}" in set(D["train_regimens"])}
    A["regimen_seen_in_training"] = {a: {k: round(mean([v for i, v in per_q(a, "confirm").items() if (i in seen) == s]), 4) for k, s in (("seen", True), ("unseen", False))}
                                     for a in NAMES if per_q(a, "confirm")} | dict(n_seen=len(seen))
    A["other_facts"] = {a: {f: round(mean([v for i, v in per_q(a, "other").items() if ev[i]["fact"] == f]), 2) for f in sorted({ev[i]["fact"] for i in per_q(a, "other")})} for a in NAMES if per_q(a, "other")}
    u = J.get("UT", {}).get("rows", []); f = D["ref"]["U"]                                   # same machine behaviour as run 23? (untouched fast answers, word for word)
    same = [x["text"] == f[x["id"]] for x in u if x["set"] in ("confirm", "dev") and x["id"] in f]; A["untouched_answers_as_filed"] = round(mean(same), 4) if same else None
    old = {}
    for x in D["after23"]:
        old.setdefault(x["set"], []).append(x["closed"])
    A["run23_after_repair_finished_seed201"] = {k: [sum(v), len(v)] for k, v in old.items()}
    A["seconds_per_answer"] = {j: {k: round(t["seconds"] / t["n"], 3) for k, t in r["timing"].items()} for j, r in J.items() if r.get("timing")}
    return A


def report(A):
    L = ["RUN 25 — REVERT on notes with thinking replay (rules: DESIGN25.md)", "",
         f"H1 thinking mode kept, GSM8K (200 q, 2,048 tokens): {A['h1']['think_gsm']} | accuracy NREP - untouched {A['diffs']['think_gsm: NREP - UT']}",
         f"H1 thinking mode kept, notes + sheet (96, 1,024 tokens): {A['h1']['think_notes']} | accuracy NREP - untouched {A['diffs']['think_notes: NREP - UT']}",
         f"H2 cost on the 144 confirm notes: {A['h2']} | NREP - NTOOL {A['diffs']['confirm: NREP - NTOOL']}", f"H3 cleaner labels: {A['h3']} | NCLEAN - NTOOL {A['diffs']['confirm: NCLEAN - NTOOL']}"]
    if A["skipped"]:
        L += [f"SKIPPED JOBS (run the notebook again with this version attached): {A['skipped']}"]
    L += ["", "Thinking mode: arm, set | right | finished | finished within 1,024 (+48) | median thinking tokens | shows a calculation | opens with the answer | per seed right"]
    for k, v in A["thinking"].items():
        a, n = k.split(" "); L.append(f"  {NAMES[a]}, {n} (n={v['n']}) | {v['right']} | {v['finished']} | {v['finished_by_1024']} | {v['median_tokens']} | {v['shows_calculation']} | {v['opens_with_the_answer']} | { {s: x['right'] for s, x in v['seeds'].items()} }")
    L += [f"  run 23 after the repair, seed 201, finished (1,024 tokens): {A['run23_after_repair_finished_seed201']}", "",
          "Fast mode, share right: arm | " + " | ".join(FAST) + "   (new = run 22's new formats, gsm = 16 tokens after the prefill, gsm_free = no prefill, other = 10 untrained sheet facts)"]
    for a, t in A["table"].items():
        L.append(f"  {NAMES[a]} | " + " | ".join(str(t[n]["share"]) if n in t else "-" for n in FAST) + f" | confirm per seed {t.get('confirm', {}).get('seeds')}")
    L += ["", "Differences [mean, 95% low, high]:"] + [f"  {k}: {v}" for k, v in A["diffs"].items() if v]
    L += ["", f"confirm notes by regimen seen in training: {A['regimen_seen_in_training']}", f"untrained facts, fast: {A['other_facts']}", f"replay set: {A['replay']}", f"training: {A['train']}",
          f"label precision: {A['label_precision']}", f"untouched fast answers identical to run 23's: {A['untouched_answers_as_filed']}", f"seconds per answer: {A['seconds_per_answer']}"]
    return "\n".join(L)


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    arms = [a for a in ("UT", "NREP", "NLOW") if f"{a} think_gsm" in A["thinking"]]; col = dict(UT="#8a8a8a", NTOOL="#c9a227", NREP="#1f77b4", NLOW="#7fb3d5", NCLEAN="#2e8b57")
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.3, 1]))
    lab, w = ["GSM8K\nright", "GSM8K\nfinished", "notes + sheet\nright", "notes + sheet\nfinished"], 0.8 / max(1, len(arms))
    for j, a in enumerate(arms):
        v = [A["thinking"].get(f"{a} {n}", {}).get(k, 0) for n in MARGIN for k in ("right", "finished")]; x = [i + (j - (len(arms) - 1) / 2) * w for i in range(4)]
        ax[0].bar(x, v, w * 0.92, color=col[a], label=NAMES[a]); [ax[0].text(p, q + 0.01, f"{100 * q:.0f}", ha="center", fontsize=8) for p, q in zip(x, v)]
    ax[0].set_xticks(range(4), lab); ax[0].set_title("Thinking mode after the repair", fontsize=11); ax[0].legend(fontsize=8, frameon=False, ncol=3, loc="upper center")
    fa = [a for a in ("NTOOL", "NREP", "NLOW", "NCLEAN") if "confirm" in A["table"][a]]; v = [A["table"][a]["confirm"]["share"] for a in fa]
    ax[1].bar(range(len(fa)), v, 0.6, color=[col[a] for a in fa]); [ax[1].text(i, q + 0.01, f"{100 * q:.1f}", ha="center", fontsize=9) for i, q in enumerate(v)]
    ax[1].set_xticks(range(len(fa)), [NAMES[a].replace(" (run 23, filed)", "\n(run 23)").replace(" + ", " +\n").replace(" at ", "\nat ").replace(" on cleaner", "\non cleaner") for a in fa], fontsize=8)
    ax[1].set_title("Fast mode, 144 confirm notes", fontsize=11)
    for x in ax:
        x.set_ylim(0, 1.18); x.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0]); x.set_ylabel("share"); x.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out
    A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x25.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x25.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "thinking_mode_25.png"))
    except Exception as x:
        print("chart not drawn:", x)
