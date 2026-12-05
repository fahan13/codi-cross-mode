# independent recomputation of run 5's headline numbers from the raw per-problem files, plus a look at WHY the label-free repair is partial
import json, sys, glob, os, re, itertools
X = sys.argv[1]
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
by = {}
for k in ("eval_t", "syn_t", "probe_n", "eval_n"):
    by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
ARMS = ["A0", "A5", "A4", "N0", "SC", "WC", "SG"]
R = {a: {} for a in ARMS}
for f in glob.glob(f"{X}/results/*.json"):
    r = json.load(open(f))
    if r.get("arm") in R: R[r["arm"]][r.get("seed", 0)] = r["res"]
print("arm | probe silent: rule correct other | written: rule correct | working broken | unseen silent rule | normal silent acc | per-seed silent rule")
for a in ARMS:
    t = {k: [] for k in "sr sc wr wc br ur pn".split()}; per = []
    for s, res in sorted(R[a].items()):
        P = res["probe"]
        sr = mean([same(x["lat"], by[x["id"]]["sig"]) for x in P]); per.append(round(sr, 3)); t["sr"].append(sr)
        t["sc"].append(mean([same(x["lat"], by[x["id"]]["gold"]) for x in P])); t["wr"].append(mean([same(x["wri"], by[x["id"]]["sig"]) for x in P]))
        t["wc"].append(mean([same(x["wri"], by[x["id"]]["gold"]) for x in P])); t["br"].append(mean([not x["ar"] for x in P]))
        t["ur"].append(mean([same(x["lat"], by[x["id"]]["sig"]) for x in res["syn"]])); t["pn"].append(mean([same(x["lat"], by[x["id"]]["gold"]) for x in res["pn"]]))
    m = {k: mean(v) for k, v in t.items()}
    print(f"{a:3s} | {m['sr']:.3f} {m['sc']:.3f} {1-m['sr']-m['sc']:.3f} | {m['wr']:.3f} {m['wc']:.3f} | {m['br']:.3f} | {m['ur']:.3f} | {m['pn']:.3f} | {per}")

print("\nWHY the labels are worse than on GPT-2: percentage-pool labels, per filter (gold / rule used only to describe)")
ft = {d["id"]: d for d in json.load(open(f"{X}/data/ft_t.json"))}
fn = {d["id"]: d for d in json.load(open(f"{X}/data/ft_n.json"))}
EQ = re.compile(r"<<([^<>=]+)=([^<>]+)>>"); UN = re.compile(r"\d+\.?\d*")
def follows(l, q):
    """label-free: the stated answer is a chain result, or one + - * / away from the chain results and question numbers"""
    R_ = []
    for _, r in EQ.findall(l["c"]):
        try: R_.append(float(r.replace(",", "")))
        except ValueError: pass
    a = l["a"]
    if not R_: return False
    if any(same(a, r) for r in R_): return True
    pool = R_ + [float(x) for x in UN.findall(q.replace(",", ""))] + [100.0]
    for x, y in itertools.permutations(pool, 2):
        if not (any(same(x, r) for r in R_) or any(same(y, r) for r in R_)): continue
        for v in (x + y, x - y, x * y, x / y if y else None):
            if v is not None and same(a, v, 1e-4): return True
    return False
FILT = {"all usable labels": lambda l, d: True,
        "drop: working was corrected but the answer did not move": lambda l, d: not (l["nfix"] > 0 and same(l["a"], l["a0"])),
        "keep: answer follows from the corrected working": lambda l, d: follows(l, d["q"]),
        "both filters": lambda l, d: not (l["nfix"] > 0 and same(l["a"], l["a0"])) and follows(l, d["q"])}
for name, f in FILT.items():
    rows = []
    for lf in sorted(glob.glob(f"{X}/labels/*.json")):
        L = json.load(open(lf))
        U = [(ft[i], l) for i, l in L.items() if i in ft and l["st"] == "ok" and l["a"] is not None and l["a0"] is not None]
        K = [(d, l) for d, l in U if f(l, d)]
        Un = [(fn[i], l) for i, l in L.items() if i in fn and l["st"] == "ok" and l["a"] is not None and l["a0"] is not None]
        Kn = [(d, l) for d, l in Un if f(l, d)]
        rows.append((len(K) / len(U), mean([same(l["a"], d["gold"]) for d, l in K]), mean([same(l["a"], d["sig"]) for d, l in K]), len(Kn) / len(Un), mean([same(l["a"], d["gold"]) for d, l in Kn])))
    m = [mean([r[i] for r in rows]) for i in range(5)]
    print(f"  {name:58s} percentage: kept {m[0]:.3f}, correct {m[1]:.3f}, rule {m[2]:.3f} | normal: kept {m[3]:.3f}, correct {m[4]:.3f} | per-seed pct correct {[round(r[1],3) for r in rows]}")
L = json.load(open(sorted(glob.glob(f"{X}/labels/*.json"))[0]))
ex = [(ft[i], l) for i, l in L.items() if i in ft and l["nfix"] > 0 and same(l["a"], ft[i]["sig"])][:2] + [(ft[i], l) for i, l in L.items() if i in ft and l["nfix"] > 0 and same(l["a"], ft[i]["gold"])][:1]
for d, l in ex:
    print("  example:", d["q"][:120], "\n     own      :", l["c0"], "-> answer", l["a0"], "\n     corrected:", l["c"], "-> answer", l["a"], "| gold", d["gold"], "| rule", d["sig"])
