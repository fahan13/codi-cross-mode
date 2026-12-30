# analysis_x34.py — run 34's tables and verdicts (../DESIGN34.md). Reader, interval and damage rule are the frozen code of runs 27 and 28.
#   python analysis_x34.py --out OUT      -> report_x34.txt, summary_x34.json
import argparse, glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "run33", "source")]
import analysis_x27 as A27
import analysis_x33 as A33
import run34 as R
LIMIT = dict(GC2=0.10, GC2_down=0.15, TAB=0.10); NAMES = dict(GC2="glucose and calcium, all 320", GC2_down="  of these, mg/dL to mmol/L, 160", TAB="tablet questions, 192")
kind = lambda d: d.get("kind") or f"{d['fact']}, {'mmol/L to mg/dL' if d['up'] else 'mg/dL to mmol/L'}"


def analyse(out):
    cfg, I = R.jload(os.path.join(out, "config.json")), R.load_items(out); J = {r["job"]: r for r in (R.jload(p) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}; done = {j: r for j, r in J.items() if not r.get("skipped")}
    by = {d["id"]: d for t in R.SETS for d in I[t]}; ok = lambda x: int(R.N.right(by[x["id"]], x["text"])); rows = {}
    for x in done.get("U33", {}).get("rows", []):
        rows.setdefault((x["set"], "U"), []).append(x)
    for j, r in done.items():
        p = j.split("__")
        if len(p) == 3 and p[0] in R.SETS:
            rows[p[0], ("R30" if p[1] == "K4" else "R30full") + p[2][-5:]] = r["rows"]
    C = {}
    for t in R.SETS:
        ids = sorted(d["id"] for d in I[t]); C[t] = {a: dict(zip(ids, map(int, s))) for a, s in I["filed34"][t].items() if a != "U"}; C[t].update({a: {x["id"]: ok(x) for x in v} for (q, a), v in rows.items() if q == t})
    fu = {t: dict(zip(sorted(d["id"] for d in I[t]), map(int, I["filed34"][t]["U"]))) for t in R.SETS}; C["GC2_down"] = {a: {i: v for i, v in c.items() if not by[i]["up"]} for a, c in C["GC2"].items()}
    arr = lambda t, a: np.array([C[t][a][i] for i in sorted(C[t][a])], float); arms = lambda t, f: [f"{f}_s{s}" for s in R.SEEDS if f"{f}_s{s}" in C[t]]
    A = dict(freeze=cfg.get("FREEZE_34"), skipped={j: r["skipped"][:200] for j, r in J.items() if r.get("skipped")}, minutes={j: r["minutes"] for j, r in done.items()}, same_as_filed={j: r["same_as_filed"] for j, r in done.items() if "same_as_filed" in r}, damage={}, diffs={}, share={}, kinds=[], bare={})
    A["untouched_same_as_filed"] = {t: round(float(np.mean([C[t]["U"][i] == fu[t][i] for i in C[t]["U"]])), 4) for t in R.SETS if "U" in C[t]}
    for t, m in LIMIT.items():
        A["share"][t] = {a: round(float(arr(t, a).mean()), 4) for a in C[t]}
        for f, g in (("R30", "U"), ("R30full", "U"), ("C4", "U"), ("R30", "C4"), ("R30", "R30full")):
            X, Y = arms(t, f), ["U"] if g == "U" and "U" in C[t] else arms(t, g)
            if X and Y:
                A["diffs"][f"{t}: {f} - {g}"] = dict(A27.compare([arr(t, a) for a in X], [arr(t, a) for a in Y]), seeds=len(X))
        d = A["diffs"].get(f"{t}: R30 - U"); A["damage"][t] = "NOT ASSESSABLE" if not d or d["seeds"] < 2 else ("" if d["seeds"] == 3 else "PROVISIONAL (2 of 3 seeds): ") + A27.damage(d, m)
    for t in R.SETS:
        for k in dict.fromkeys(kind(d) for d in I[t]):
            w = [d["id"] for d in I[t] if kind(d) == k]; A["kinds"].append((k, len(w), {f: [round(100 * float(np.mean([C[t][a][i] for i in w])), 1) for a in (["U"] if f == "U" and "U" in C[t] else arms(t, f))] for f in ("U", "R30", "R30full", "C4", "CF")}))
    for (t, a), v in sorted(rows.items()):
        z = [(A33.is_bare(x["text"]), x["ended"], ok(x)) for x in v]; m = lambda q: round(100 * float(np.mean([o for *_, o in q])), 1) if q else None
        A["bare"][f"{t}, {a}"] = dict(only_a_number=sum(b for b, *_ in z), right=m([x for x in z if x[0]]), with_working=sum(not b for b, *_ in z), right_with_working=m([x for x in z if not x[0]]), not_finished=sum(not e for _, e, _ in z), right_of_finished=m([x for x in z if x[1]]), of=len(z))
    if cfg["SMOKE"]:
        A["damage"] = {t: v + "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]" for t, v in A["damage"].items()}
    return A


def report(A):
    f = lambda t, a: (lambda v: f"{100 * np.mean(v):.1f} ({', '.join(f'{100 * x:.0f}' for x in v)})" if v else "-")([x for k, x in A["share"][t].items() if k == a or k.startswith(a + "_s")])
    L = [f"RUN 34: RUN 30 ON ANOTHER CONTRIBUTOR'S QUESTIONS (rules: DESIGN34.md) | files {A['freeze']}", ""] + [f"  {NAMES[t]}: {v}" for t, v in A["damage"].items()]
    L += ["", "% right, mean (seeds) | untouched | RUN 30 | run 30 before the cut | run 32's combined version, cut (filed) | the same without the cut (filed)"] + [f"  {NAMES[t]} | " + " | ".join(f(t, a) for a in ("U", "R30", "R30full", "C4", "CF")) for t in LIMIT]
    L += ["", "differences in points [95% interval over questions] [seeds drawn again too] | each seed"] + [f"  {k}: {100 * v['d']:+.1f} [{100 * v['lo']:+.1f}, {100 * v['hi']:+.1f}] [{100 * v['lo_seeds']:+.1f}, {100 * v['hi_seeds']:+.1f}] | {[round(100 * x, 1) for x in v['per_seed']]}" for k, v in A["diffs"].items()]
    L += ["", "by kind of question, each seed"] + [f"  {k} (n {n}): {v}" for k, n, v in A["kinds"]] + ["", "description only: answers that are only a number, answers with working, answers that did not finish"] + [f"  {k}: {v}" for k, v in A["bare"].items()]
    return "\n".join(L + ["", f"untouched, same right/wrong as filed: {A['untouched_same_as_filed']} | run 30's adapters on the 144 notes: {A['same_as_filed']}", f"skipped: {A['skipped'] or 'nothing'}", f"minutes: {A['minutes']}"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x34.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x34.json"), "w"), indent=1, default=str)
