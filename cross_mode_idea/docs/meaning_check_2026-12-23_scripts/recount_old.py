# recount_old.py: runs 4, 18, 20c and 21c counted once more from their raw answers, with separate code (their recount texts had no script on file, and run 18 had
# only a diagnosis). Written 2026-12-23. Usage: python recount_old.py <run4 results> <run18 results> <run20c results> <run21c results>
import json, os, re, statistics as st, sys
J = lambda *p: json.load(open(os.path.join(*p))); R4, R18, R20, R21 = sys.argv[1:5]; mean = lambda x: st.mean(list(x)); same = lambda a, b: a is not None and b is not None and abs(a - b) <= 1e-6 * max(1, abs(b))


def num(t):
    a = re.search(r"answer is[^\d\-]{0,40}(-?\d[\d,]*\.?\d*)", t, re.I) or re.search(r"(-?\d[\d,]*\.?\d*)", t)
    return float(a[1].replace(",", "").rstrip(".")) if a else None


near = lambda v, G: v is not None and any(abs(v - g) <= .015 * abs(g) + 1e-9 for g in G)
print("RUN 4 (percent rule planted): % of the probe answers that follow the wrong rule / are right, hidden mode | written mode; mean of 4 seeds")
P = {d["id"]: d for d in J(R4, "data", "dev_t.json") + J(R4, "data", "eval_t.json") + J(R4, "data", "syn_t.json")}
for a in ("A5", "A4", "N0", "WC", "SC"):
    X = [[r for r in J(R4, "results", f"{a}_s{s}.json")["res"]["probe"] if r["id"] in P] for s in (20, 21, 22, 23)]
    c = lambda m, k: 100 * mean(mean(same(r[m], P[r["id"]][k]) for r in x) for x in X); print(f"  {a:3s} n {len(X[0])} | hidden {c('lat', 'sig'):5.1f} / {c('lat', 'gold'):5.1f} | written {c('wri', 'sig'):5.1f} / {c('wri', 'gold'):5.1f}")
print("RUN 18 (blind test, NOT TESTABLE): fast mode on the drawn facts, % fault / % right, seeds 90-92, both probe sets")
S = J(R18, "data18", "sets.json")
for m, arms in (("F", ("A4F", "NF", "TF")), ("B", ("A4B", "NB", "TB"))):
    Q = {d["id"]: d for k in ("probe_u", "probe_u2") for d in S[m][k]}; fk = "conv"
    for f in S[m]["facts"]:
        o = []
        for a in arms + ("E5",):
            r = []
            for s in (90, 91, 92):
                d = J(R18, "results", f"{a}_s{s}.json"); d = d["read"][m]["res"] if a == "E5" else d["res"]; r += [x for k in ("probe_u", "probe_u2") for x in d.get(k, []) if x["id"] in Q and Q[x["id"]][fk] == f]
            o.append(f"{a} {100 * mean(same(x['fast'], Q[x['id']]['sig']) for x in r):.0f} / {100 * mean(same(x['fast'], Q[x['id']]['gold']) for x in r):.0f}" if r else f"{a} -")
        print(f"  {f:12s} (n {len(r)}) " + " | ".join(o))
print("RUNS 20c, 21c: % right on the applied questions about the fast-faulty facts, per seed and mean")
for name, root, arms in (("20c", R20, {a: [os.path.join(R20, "results", f"{a}_s{s}.json") for s in (204, 205, 206)] for a in ("PLAC", "S1", "TOOL", "UNF")}),
                         ("21c", R21, {"REVERT (20b's)": [os.path.join(R21, "ref20b", "results", f"TOOL_s{s}.json") for s in (201, 202, 203)], "REVERT, void": [os.path.join(R21, "results", f"TOOL_s{s}.json") for s in (201, 202, 203)], "KEY (script)": [os.path.join(R21, "results", f"KEY_s{s}.json") for s in (201, 202, 203)]})):
    I = J(root, "items20b.json"); ff = set(J(root, "pick.json")["fast_faulty"]); E = {d["id"]: d for d in I["eval"] if d["kind"] == "applied" and d["fact"] in ff}
    for a, F in arms.items():
        v = [100 * mean(near(num(r["text"]), E[r["id"]]["golds"]) for r in J(f)["rows"] if r["mode"] == "FAST" and r["id"] in E) for f in F]; print(f"  {name} {a:14s} n {len(E)} | " + " ".join(f"{x:.1f}" for x in v) + f" | mean {mean(v):.1f}")
print("  void = 21c's retrained REVERT, which skipped its first step by a bug (run21c/offline_tool_retrain_bug.txt); the filed comparison uses 20b's")
