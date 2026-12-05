# independent recomputation of run 6's headline numbers from the raw per-problem files
import json, sys, glob
X = sys.argv[1]
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
by = {}
for k in ("eval_t", "syn_t", "probe_n", "eval_n"):
    by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
ARMS = ["A0", "A5", "A4", "N0", "SCx", "SCf", "SCx2", "SC", "WC", "SG"]
R = {a: {} for a in ARMS}
for f in glob.glob(f"{X}/results/*.json"):
    r = json.load(open(f))
    if r.get("arm") in R: R[r["arm"]][r.get("seed", 0)] = r["res"]
M = {}
print("arm  | probe silent: rule correct | written: rule correct | working broken | modes differ | unseen silent: rule correct | normal silent/written | GSM8K-test silent/written | per-seed silent rule")
for a in ARMS:
    t = {}; per = []
    def add(k, v): t.setdefault(k, []).append(v)
    for s, res in sorted(R[a].items()):
        P = res["probe"]; g = lambda x: by[x["id"]]
        sr = mean([same(x["lat"], g(x)["sig"]) for x in P]); per.append(round(sr, 3)); add("sr", sr)
        add("sc", mean([same(x["lat"], g(x)["gold"]) for x in P])); add("wr", mean([same(x["wri"], g(x)["sig"]) for x in P]))
        add("wc", mean([same(x["wri"], g(x)["gold"]) for x in P])); add("br", mean([not x["ar"] for x in P]))
        add("df", mean([not same(x["lat"], x["wri"]) for x in P]))
        add("ur", mean([same(x["lat"], g(x)["sig"]) for x in res["syn"]])); add("uc", mean([same(x["lat"], g(x)["gold"]) for x in res["syn"]]))
        for k in ("pn", "en"):
            add(k + "s", mean([same(x["lat"], g(x)["gold"]) for x in res[k]])); add(k + "w", mean([same(x["wri"], g(x)["gold"]) for x in res[k]]))
    m = {k: mean(v) for k, v in t.items()}; M[a] = dict(m, per=per)
    print(f"{a:4s} | {m['sr']:.3f} {m['sc']:.3f} | {m['wr']:.3f} {m['wc']:.3f} | {m['br']:.3f} | {m['df']:.3f} | {m['ur']:.3f} {m['uc']:.3f} | {m['pns']:.3f}/{m['pnw']:.3f} | {m['ens']:.3f}/{m['enw']:.3f} | {per}")
print("\nrepaired share F = (placebo - arm) / (placebo - clean control), accuracy recovered G = (arm - placebo) / (control - placebo)")
for a in ("SCx", "SCf", "SCx2", "SC", "WC", "SG"):
    F = (M["N0"]["sr"] - M[a]["sr"]) / (M["N0"]["sr"] - M["A5"]["sr"]); G = (M[a]["sc"] - M["N0"]["sc"]) / (M["A5"]["sc"] - M["N0"]["sc"])
    print(f"  {a:4s} F {F:.2f}  G {G:.2f}  | general accuracy vs clean control: normal silent {100*(M[a]['pns']-M['A5']['pns']):+.1f}, GSM8K-test silent {100*(M[a]['ens']-M['A5']['ens']):+.1f} pts; vs the broken start model A4: {100*(M[a]['pns']-M['A4']['pns']):+.1f}, {100*(M[a]['ens']-M['A4']['ens']):+.1f}")
