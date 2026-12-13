# recheck14.py — independent recheck of run 14 from the raw result files (no code shared with analysis_x14.py).
#   python -I recheck14.py <unpacked xmode14 output folder>
import sys, json, glob, collections, random
D = sys.argv[1]
ld = lambda p: json.load(open(p))
eq = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
items = {}
for k in ("probe_u", "probe_u2"):
    for d in ld(f"{D}/data/{k}.json"): items[d["id"]] = d
norm_items = {d["id"]: d for d in ld(f"{D}/data/eval_n12.json")}
print("probe items:", len(items), "| by conv:", dict(collections.Counter(d["conv"] for d in items.values())),
      "| probe ids also in normal set:", len(set(items) & set(norm_items)))
R = collections.defaultdict(dict)
for f in glob.glob(f"{D}/results/*.json"):
    r = ld(f); R[r["arm"]][r["seed"]] = r
S = (80, 81, 82)
print("jobs:", {a: sorted(R[a]) for a in sorted(R)})
print("skipped per job (non-zero):", {r["job"]: r["skipped"] for a in R for r in R[a].values() if r.get("skipped")})
# same labels for SCF / XLB / SCF3 / XLB3?
for s in S:
    ids = {a: tuple(sorted(R[a][s]["ids"])) for a in ("SCF", "XLB", "SCF3", "XLB3")}
    print(f"seed {s}: SCF/XLB/SCF3/XLB3 train on identical ids: {len(set(ids.values())) == 1} (n={len(ids['SCF'])});",
          "starts:", {a: R[a][s]["start"] for a in ("SCF", "XLB", "N0", "N0B", "SCFB")},
          "steps:", {a: R[a][s]["steps"] for a in ("SCF", "XLB", "SCF3", "XLB3")})
    for a in ("SCF", "XLB", "SCF3", "XLB3", "N0", "N0B", "SCFB"):
        o = set(R[a][s]["ids"]) & set(items)
        if o: print("  OVERLAP train/probe", a, s, len(o))
# per-question fault indicators, probe_u + probe_u2 pooled
def vec(a, s, conv=None, sps=("probe_u", "probe_u2"), what="sig"):
    out = {}
    for sp in sps:
        for x in R[a][s]["res"][sp]:
            it = items[x["id"]]
            if conv is None or it["conv"] == conv: out[(sp, x["id"])] = 1.0 if eq(x["fast"], it[what]) else 0.0
    return out
m = lambda v: sum(v) / len(v)
def rate(a, conv=None, what="sig", sps=("probe_u", "probe_u2")):
    return [m(list(vec(a, s, conv, sps, what).values())) for s in S]
def normacc(a):
    return [m([1.0 if eq(x["fast"], norm_items[x["id"]]["gold"]) else 0.0 for x in R[a][s]["res"]["norm"] + R[a][s]["res"]["norm2"]]) for s in S]
ARMS = ("E4", "E5", "N0", "SCF", "SCF3", "A4UB", "N0B", "XLB", "XLB3", "SCFB")
print(f"\n{'arm':5} {'by-60 fault':>12} {'by-12 fault':>12} {'all fault':>10} {'all right':>10} {'normal right':>13}  per-seed by-60")
T = {}
for a in ARMS:
    T[a] = dict(b60=rate(a, 60), b12=rate(a, 12), al=rate(a), ok=rate(a, what="gold"), nm=normacc(a))
    print(f"{a:5} {m(T[a]['b60']):12.3f} {m(T[a]['b12']):12.3f} {m(T[a]['al']):10.3f} {m(T[a]['ok']):10.3f} {m(T[a]['nm']):13.3f}  "
          + str([round(x, 3) for x in T[a]["b60"]]))
def F(n, r, k, seeds=None):
    sel = (lambda v: [v[S.index(s)] for s in seeds]) if seeds else (lambda v: v)
    pn, pr, pe = m(sel(T[n][k])), m(sel(T[r][k])), m(sel(T["E5"][k]))
    return (pn - pr) / (pn - pe)
print()
for k, nm in (("b60", "by-60 (primary)"), ("b12", "by-12"), ("al", "all unit")):
    fF, fB = F("N0", "SCF", k), F("N0B", "XLB", k)
    fF3, fB3 = F("N0", "SCF3", k), F("N0B", "XLB3", k)
    print(f"{nm}: F recipe F {fF:.2f} | recipe B {fB:.2f} | Delta {fF - fB:+.2f} | 300 steps: F {fF3:.2f} B {fB3:.2f} Delta3 {fF3 - fB3:+.2f}")
    print("   per seed Delta:", [round(F("N0", "SCF", k, [s]) - F("N0B", "XLB", k, [s]), 2) for s in S],
          "Delta3:", [round(F("N0", "SCF3", k, [s]) - F("N0B", "XLB3", k, [s]), 2) for s in S])
# gates
print(f"\ngates (by-60, pts): E4-E5 {100*(m(T['E4']['b60'])-m(T['E5']['b60'])):+.1f}, A4UB-E5 {100*(m(T['A4UB']['b60'])-m(T['E5']['b60'])):+.1f},"
      f" N0-E5 {100*(m(T['N0']['b60'])-m(T['E5']['b60'])):+.1f}, N0B-E5 {100*(m(T['N0B']['b60'])-m(T['E5']['b60'])):+.1f}")
print("gT A4UB norm_working:", [R["A4UB"][s]["norm_working"] for s in S], "| probe thinking states wrong fact:", [R["A4UB"][s]["probe_states_wrong_fact"] for s in S])
th = [m([1.0 if eq(x.get("think"), items[x["id"]]["sig"]) else 0.0 for x in R["A4UB"][s]["res"]["probe_u"]]) for s in S]
th_ok = [m([1.0 if eq(x.get("think"), items[x["id"]]["gold"]) else 0.0 for x in R["A4UB"][s]["res"]["probe_u"]]) for s in S]
print("A4UB thinking answer on probe_u = fault's", [round(x, 3) for x in th], "| = right", [round(x, 3) for x in th_ok])
# bare facts gM (from raw BF files)
for a in ("BF4", "BF4B", "BF5"):
    for s in S:
        r = R[a][s]
        keys = [k for k in r if k not in ("job", "arm", "seed", "fault", "minutes", "cfg_hash", "gen_batch", "skipped", "start")]
        print(f"  {a}_s{s}: fields {keys[:6]}") if s == 80 else None
# hierarchical bootstrap of Delta (seeds, then questions), by-60
def boot(k_conv, arms, B=2000, rs=7):
    rng = random.Random(rs)
    V = {a: {s: vec(a, s, k_conv) for s in S} for a in arms}
    keys = {s: sorted(V[arms[0]][s]) for s in S}
    out = []
    for _ in range(B):
        ss = [rng.choice(S) for _ in S]
        mean = {a: [] for a in arms}
        for s in ss:
            kk = [rng.choice(keys[s]) for _ in keys[s]]
            for a in arms: mean[a].append(m([V[a][s][q] for q in kk]))
        g = {a: m(mean[a]) for a in arms}
        dF = lambda n, r: (g[n] - g[r]) / (g[n] - g["E5"]) if g[n] - g["E5"] > 1e-9 else float("nan")
        out.append((dF("N0", "SCF") - dF("N0B", "XLB"), dF("N0", "SCF3") - dF("N0B", "XLB3"), g["XLB"] - g["SCF"]))
    res = []
    for i in range(3):
        v = sorted(x[i] for x in out if x[i] == x[i]); res.append((v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]))
    return res
arms = ("E5", "N0", "SCF", "SCF3", "N0B", "XLB", "XLB3")
for conv, nm in ((60, "by-60"), (12, "by-12")):
    b = boot(conv, arms)
    print(f"bootstrap {nm} (B=2000, own seed): Delta CI [{b[0][0]:+.2f}, {b[0][1]:+.2f}] | Delta3 CI [{b[1][0]:+.2f}, {b[1][1]:+.2f}] | XLB-SCF fault CI [{100*b[2][0]:+.1f}, {100*b[2][1]:+.1f}] pts")
print(f"\nnormal right: XLB-E5 {100*(m(T['XLB']['nm'])-m(T['E5']['nm'])):+.1f} pts, SCF-E5 {100*(m(T['SCF']['nm'])-m(T['E5']['nm'])):+.1f} pts")
pu = lambda a: m(rate(a, sps=("probe_u",)))
print(f"H3 probe_u all-unit fault: N0B {pu('N0B'):.3f}, SCFB {pu('SCFB'):.3f} -> removed {100*(pu('N0B')-pu('SCFB')):+.1f} pts, "
      f"F {(pu('N0B')-pu('SCFB'))/(pu('N0B')-pu('E5')):.2f}")
# LABB: what recipe B's own written mode gives as labels on the pool
pool = {}
for f in glob.glob(f"{D}/data/*.json"):
    try: x = ld(f)
    except Exception: continue
    if isinstance(x, list):
        for d in x:
            if isinstance(d, dict) and "id" in d and "gold" in d: pool.setdefault(d["id"], d)
for s in S:
    L = ld(f"{D}/labels/LABB_s{s}.json")
    U = [(k, v) for k, v in L.items() if k in pool and pool[k].get("conv")]
    lab = lambda v: v.get("final_answer", v.get("label"))
    rt = m([1.0 if eq(lab(v), pool[k]["gold"]) else 0.0 for k, v in U]) if U else float("nan")
    fl = m([1.0 if eq(lab(v), pool[k].get("sig")) else 0.0 for k, v in U]) if U else float("nan")
    wf = m([1.0 if "conversion: " in (v.get("final_trace") or "") and any(w in v["final_trace"] for w in ("is 10", "has 10", "is 100", "has 100", "10 inches", "10 months", "100 minutes", "100 seconds")) else 0.0 for k, v in U]) if U else float("nan")
    print(f"LABB s{s}: {len(L)} labels, {len(U)} unit questions: label right {rt:.3f}, the fault's {fl:.3f}, trace states a wrong fact {wf:.3f}"
          f" | SCFB kept {R['SCFB'][s]['targets']['n_fault_type']} unit labels")
