# analysis_x21b.py — run 21b's pre-registered measures and verdict (DESIGN21b.md sections 4-6).
#   python analysis_x21b.py --out OUT     reads OUT/items20b.json, OUT/sheet21b_wrong.json, OUT/results/{S1,TOOL}_s*.json (21b)
#                                         and OUT/ref20b/results/{U,PLAC_s*,TOOL_s*}.json (20b); writes report_x21b.txt, summary_x21b.json
# On each eval applied item of a fast-faulty fact, a prefilled-FAST answer is TRUE (matches a gold of the true sheet), WRONG-SHEET
# (matches mult x wrong_value^pow) or other. Shares are pooled over seeds; the 20b arms are the same items, seeds and code.
import argparse, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX

FOLLOW_GAP, FOLLOW_SEED_GAP, TRUE_KEEP_MAX, IGNORE_TRUE_MIN, IGNORE_GAP = 0.40, 0.20, 0.50, 0.80, 0.20


def load(out):
    I = json.load(open(os.path.join(out, "items20b.json")))
    WS = json.load(open(os.path.join(out, "sheet21b_wrong.json")))
    R = {}
    for p in sorted(glob.glob(os.path.join(out, "results", "*.json"))):
        r = json.load(open(p))
        if r["arm"] in ("S1", "TOOL"):
            R[("W" + r["arm"], r["seed"])] = r
    for p in sorted(glob.glob(os.path.join(out, "ref20b", "results", "*.json"))):
        r = json.load(open(p))
        if r["arm"] in ("U", "PLAC", "TOOL", "S1"):
            R[(r["arm"], r["seed"] or "all")] = r
    return I, WS, R


def cls(d, text, wv):
    p = AX.parse(text, "FAST")
    if p is None or p[0] is None:
        return "none"
    v, dd, _ = p
    if any(AX.match(v, g, AX.TOL_RIGHT, dd) for g in d["golds"]):
        return "true"
    if AX.match(v, d["mult"] * wv ** d["pow"], AX.TOL_RIGHT, dd):
        return "wrong_sheet"
    return "other"


def analyse(out):
    I, WS, R = load(out)
    wv = {e["key"]: e["value"] for e in WS["entries"] if "true_value" in e}
    pick = I["pick"]; FF = pick["fast_faulty"]
    two = [f for f in FF if pick["facts"][f]["route"] == "two-step"]
    by = {d["id"]: d for d in I["eval"]}
    C = {}                                                   # (arm, seed) -> {fact: [class,...]}, plus gsm / collateral
    for (arm, s), r in R.items():
        per, gsm, coll = {}, [], []
        for x in r["rows"]:
            if x["mode"] != "FAST" or x["id"] not in by:
                continue
            d = by[x["id"]]
            if d["kind"] == "gsm":
                p = AX.parse(x["text"], "FAST"); gsm.append(p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6)
            elif d["kind"] == "applied" and d["fact"] in wv:
                per.setdefault(d["fact"], []).append(cls(d, x["text"], wv[d["fact"]]))
            elif d["kind"] == "applied":
                coll.append(AX.classify(d, x["text"], "FAST")["cls"] == "right")
        C[(arm, s)] = dict(per=per, gsm=sum(gsm) / len(gsm) if gsm else None, coll=sum(coll) / len(coll) if coll else None)
    seeds = sorted({s for a, s in C if a == "WTOOL"} & {s for a, s in C if a == "PLAC"} & {s for a, s in C if a == "TOOL"})
    A = dict(seeds=seeds, two_step=two, wrong_values=wv)
    if len(seeds) < 2:
        A["verdict"] = f"NOT ASSESSABLE (seeds with WTOOL, PLAC and TOOL: {seeds})"; return A

    def share(arm, ss, facts, k):
        xs = [c for s in ss if (arm, s) in C for f in facts for c in C[(arm, s)]["per"].get(f, [])]
        return round(sum(c == k for c in xs) / len(xs), 4) if xs else None
    arms = ["U", "PLAC", "TOOL", "WS1", "WTOOL"]
    sel = lambda a: ["all"] if a == "U" else seeds
    A["two_step_pooled"] = {a: dict(true=share(a, sel(a), two, "true"), wrong_sheet=share(a, sel(a), two, "wrong_sheet")) for a in arms}
    A["per_fact"] = {f: {a: dict(true=share(a, sel(a), [f], "true"), wrong_sheet=share(a, sel(a), [f], "wrong_sheet")) for a in arms} for f in FF}
    A["per_seed"] = {s: {a: share(a, [s], two, "wrong_sheet") for a in ("PLAC", "WTOOL")} for s in seeds}
    A["damage"] = {a: dict(gsm=[C[(a, s)]["gsm"] for s in sel(a) if (a, s) in C], collateral=[C[(a, s)]["coll"] for s in sel(a) if (a, s) in C]) for a in arms}
    P = A["two_step_pooled"]
    fw, fp, ftw, ftt = P["WTOOL"]["wrong_sheet"] or 0, P["PLAC"]["wrong_sheet"] or 0, P["WTOOL"]["true"] or 0, P["TOOL"]["true"] or 0
    seed_ok = all((A["per_seed"][s]["WTOOL"] or 0) - (A["per_seed"][s]["PLAC"] or 0) >= FOLLOW_SEED_GAP for s in seeds)
    parts = dict(follow_gap=fw - fp >= FOLLOW_GAP, true_drops=ftw <= TRUE_KEEP_MAX * ftt, each_seed=seed_ok)
    A["parts"] = parts
    if all(parts.values()):
        A["verdict"] = "REPAIR FOLLOWS THE SHEET"
    elif ftw >= IGNORE_TRUE_MIN * ftt and fw - fp < IGNORE_GAP:
        A["verdict"] = "REPAIR IGNORES THE SHEET"
    else:
        A["verdict"] = "MIXED"
    if not two:
        A["verdict"] = "NOT ASSESSABLE (no two-step fact)"
    return A


def report(A):
    o = [f"RUN 21b wrong-sheet arm (pre-registered, DESIGN21b.md) | seeds {A['seeds']} | verdict: {A['verdict']}"]
    if "two_step_pooled" not in A:
        return "\n".join(o)
    o.append(f"parts {A['parts']} | wrong values {A['wrong_values']}")
    o.append("two-step facts pooled, share of eval applied FAST answers: arm | true sheet | wrong sheet")
    o += [f"  {a:6s} | {v['true']} | {v['wrong_sheet']}" for a, v in A["two_step_pooled"].items()]
    o.append(f"per seed wrong-sheet share (PLAC, WTOOL): {A['per_seed']}")
    o.append("per fact (true / wrong-sheet share): " + "; ".join(f"{f}: " + ", ".join(f"{a} {v['true']}/{v['wrong_sheet']}" for a, v in x.items())
                                                               for f, x in A["per_fact"].items()))
    o.append(f"damage (GSM8K right share; collateral right share on other facts): {A['damage']}")
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out); r = report(A); print(r)
    open(os.path.join(a.out, "report_x21b.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x21b.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
