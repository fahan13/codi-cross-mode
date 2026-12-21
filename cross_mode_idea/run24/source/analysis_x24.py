# analysis_x24.py — run 24's table, verdicts (../DESIGN24.md) and chart: each read of "paste the sheet" against the FILED REVERT answers
# on the same questions (share right over its 3 seeds, items24.json).
#   python analysis_x24.py --out OUT   reads OUT/results/*.json and items24.json beside this file; writes report_x24.txt,
#                                      summary_x24.json, accuracy_vs_cost_24.png
import argparse, glob, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import ext20d as X
X.install()

ARMS = [("U", "fast, no sheet"), ("UFSL", "fast + sheet as filed, 256 tokens"), ("UFSN", "fast + sheet, number at once"),
        ("UFRN", "fast + the one sheet line, number at once"),
        ("UFSW", "no-think + sheet, shows working"), ("UFSR", "no-think + the one sheet line, shows working"), ("UTSL", "thinking + sheet, 2,048 tokens")]
FILED = dict(REVERT="REVERT (filed, 3 seeds)", SCRIPT="script labels (filed)", PLAC="placebo (filed)", SP16="fast + sheet, 16 tokens (filed)",
             TEACHER="thinking + sheet, 1,024 tokens (filed)", U="fast, no sheet (filed)")
SETS = dict(fresh="run 20d's 360 fresh-fact questions", notes="run 22b's 96 notes")
SAME, B, SEED = 0.10, 4000, 2424


def anywhere(d, text):
    """the right number stands somewhere in the answer, whatever the reader picked: an upper bound"""
    return any(AX.match(v, g, AX.TOL_RIGHT, 0) for m in AX.NUM_RE.finditer(text or "") for v in [AX._val(m.group(0))] if v is not None for g in d["golds"])


def boot(v, rnd):
    bs = sorted(sum(rnd.choices(v, k=len(v))) / len(v) for _ in range(B))
    return round(sum(v) / len(v), 4), [round(bs[int(0.025 * B)], 4), round(bs[int(0.975 * B) - 1], 4)]


def verdict(reader, bound):
    """REVERT minus the read: `reader` = (difference, CI) with the frozen reader, `bound` = against the upper bound"""
    if bound[1][0] > 0:
        return "REVERT MORE ACCURATE"
    if reader[1][1] < 0:
        return "PASTING THE SHEET MORE ACCURATE"
    if reader[1][0] >= -SAME and reader[1][1] <= SAME:
        return "SIMILAR"
    return "UNCLEAR"


def analyse(out):
    D = json.load(open(os.path.join(HERE, "items24.json"))); F = D["filed"]; ev = {d["id"]: d for d in D["items"]}
    R = {r["job"]: r for r in (json.load(open(p)) for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))))}
    A = dict(table={}, verdicts={}, per_fact={}, repeat_check={})
    for w in SETS:
        T = A["table"][w] = {}
        for k, v in F[w].items():
            T["filed_" + k] = dict(name=FILED[k], right=round(sum(v.values()) / len(v), 4), ci=boot(list(v.values()), random.Random(SEED))[1])
        for a, name in ARMS:
            r = R.get(f"{a}_{w}")
            if not r:
                continue
            ids = [x["id"] for x in r["rows"]]; c = {x["id"]: AX.classify(ev[x["id"]], x["text"], x["mode"])["cls"] for x in r["rows"]}
            ok = {i: c[i] == "right" for i in ids}; up = {x["id"]: ok[x["id"]] or anywhere(ev[x["id"]], x["text"]) for x in r["rows"]}
            s = lambda xs: round(sum(xs) / len(xs), 4)
            T[a] = dict(name=name, right=s(ok.values()), ci=boot([float(ok[i]) for i in ids], random.Random(SEED))[1], anywhere=s(up.values()),
                        other_unit=s([v == "other_unit" for v in c.values()]), no_number=s([v == "none" for v in c.values()]),
                        cut=s([x["cut"] for x in r["rows"]]), sec_per_answer=round(r["seconds"] / r["n"], 4), tokens=r["tokens_mean"], batch=r["batch"], n=r["n"])
            if a == "U":
                A["repeat_check"][w] = dict(this_run=T[a]["right"], filed=s([F[w]["U"][i] for i in ids]), same_items=s([float(ok[i]) == F[w]["U"][i] for i in ids]))
            else:
                rv = F[w]["REVERT"]
                d1 = boot([rv[i] - ok[i] for i in ids], random.Random(SEED)); d2 = boot([rv[i] - up[i] for i in ids], random.Random(SEED))
                A["verdicts"][f"{w}: REVERT vs {a}"] = dict(verdict=verdict(d1, d2), diff=d1, diff_upper_bound=d2)
            for f in sorted({ev[i]["fact"] for i in ids}):
                xs = [i for i in ids if ev[i]["fact"] == f]
                A["per_fact"].setdefault(w, {}).setdefault(f, {"REVERT": s([F[w]["REVERT"][i] for i in xs])})[a] = s([ok[i] for i in xs])
    return A


def report(A):
    o = ["RUN 24 (pre-registered, DESIGN24.md): fair reads of pasting the sheet in the prompt, untouched model, against filed REVERT"]
    for w, T in A["table"].items():
        o += ["", SETS[w], "  method | right [95% CI] | right number anywhere | cut at limit | no number | other unit | s/answer | tokens"]
        for x in T.values():
            o.append(f"  {x['name']:46s} | {x['right']} {x['ci']} | {x.get('anywhere')} | {x.get('cut')} | {x.get('no_number')} | {x.get('other_unit')} | {x.get('sec_per_answer')} | {x.get('tokens')}")
    o += ["", "verdicts (primary: UFSW on each set; the others are secondary); difference = REVERT minus the read"]
    for k, v in A["verdicts"].items():
        o.append(f"  {k}: {v['verdict']} | {v['diff'][0]} {v['diff'][1]} | against the upper bound {v['diff_upper_bound'][0]} {v['diff_upper_bound'][1]}")
    o += ["", f"does the untouched fast mode repeat its filed answers: {A['repeat_check']}", "share right per fact:"]
    for w, D in A["per_fact"].items():
        o += [f"  {w} {f}: {v}" for f, v in D.items()]
    o.append("Limits: one model; questions and notes written by us; REVERT's seconds are the untouched fast read's (same model, same read); lookup in UFSR is perfect; "
             "20d's REVERT was trained on these 6 facts' templates, so this is its home ground.")
    return "\n".join(o)


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    look = dict(U=("#8a8a8a", "o"), UFSL=("#8a8a8a", "s"), UFSN=("#8a8a8a", "^"), UFRN=("#c77700", "^"), UFSW=("#c77700", "o"), UFSR=("#c77700", "s"), UTSL=("#c0392b", "o"))
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True); H = {}
    for ax, w in zip(axs, SETS):
        T = A["table"][w]
        for a, (c, mk) in look.items():
            if a in T:
                x = T[a]; H[x["name"]] = ax.errorbar(x["sec_per_answer"], x["right"], yerr=[[max(0, x["right"] - x["ci"][0])], [max(0, x["ci"][1] - x["right"])]],
                                                      fmt=mk, color=c, ms=7, capsize=3, lw=1.2)
        if "U" in T:
            x = T["filed_REVERT"]; H[x["name"]] = ax.errorbar(T["U"]["sec_per_answer"], x["right"], yerr=[[max(0, x["right"] - x["ci"][0])], [max(0, x["ci"][1] - x["right"])]],
                                                             fmt="o", color="#1f5fa8", ms=10, capsize=3, lw=1.2)
        ax.set_xscale("log"); ax.set_ylim(-0.03, 1.03); ax.set_title(SETS[w], fontsize=10, loc="left"); ax.set_xlabel("seconds per answer (one T4, batch 16, log scale)")
        ax.grid(alpha=0.25, lw=0.6); ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("share right (95% CI)")
    fig.legend(H.values(), H.keys(), loc="lower center", ncol=3, fontsize=8.5, frameon=False)
    fig.tight_layout(rect=(0, 0.12, 1, 1)); fig.savefig(path, dpi=160); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x24.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x24.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(a.out, "accuracy_vs_cost_24.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
