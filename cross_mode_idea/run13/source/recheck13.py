# recheck13.py — independent recheck of run 13 from the raw result files (no code shared with analysis_x13.py).
#   python recheck13.py <unpacked xmode13 output folder>
import os, sys, json, glob, collections, random
D = sys.argv[1]
ld = lambda p: json.load(open(p))
items = {}
for k in ("probe_u", "probe_u2"):
    for d in ld(f"{D}/data/{k}.json"):
        items[d["id"]] = d
norm_items = {d["id"]: d for d in ld(f"{D}/data/eval_n12.json")}
over = set(items) & set(norm_items)
print("probe ids also in eval_n12:", len(over))
eq = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
R = collections.defaultdict(dict)
for f in glob.glob(f"{D}/results/*.json"):
    r = ld(f); R[r["arm"]][r["seed"]] = r
S = (80, 81, 82)
print("jobs:", {a: sorted(R[a]) for a in sorted(R)})
# train/probe overlap
probe_ids = set(items)
for a in ("SCA", "SCF", "SCN", "SCB", "SCR", "N0"):
    for s in S:
        ids = set(R[a][s].get("ids") or [])
        if ids & probe_ids: print("OVERLAP train/probe", a, s, len(ids & probe_ids))
def rates(a, s, sp):
    rr = R[a][s]["res"][sp]
    f = sum(eq(x["fast"], items[x["id"]]["sig"]) for x in rr) / len(rr)
    g = sum(eq(x["fast"], items[x["id"]]["gold"]) for x in rr) / len(rr)
    return f, g, len(rr)
def normacc(a, s):
    rr = R[a][s]["res"]["norm"] + R[a][s]["res"]["norm2"]
    return sum(eq(x["fast"], norm_items[x["id"]]["gold"]) for x in rr) / len(rr), len(rr)
T = {}
print(f"{'arm':4} {'probe_u fault/right':>22} {'probe_u2 fault/right':>22} {'normal right':>13}  kept-label fault share")
for a in ("E4", "E5", "N0", "SCA", "SCF", "SCN", "SCB", "SCR"):
    pu = [rates(a, s, "probe_u") for s in S]; p2 = [rates(a, s, "probe_u2") for s in S]; nm = [normacc(a, s) for s in S]
    T[a] = dict(fu=[x[0] for x in pu], gu=[x[1] for x in pu], f2=[x[0] for x in p2], g2=[x[1] for x in p2], nm=[x[0] for x in nm])
    m = lambda v: sum(v) / len(v)
    tg = [R[a][s].get("targets", {}).get("fault_type_fault") for s in S]
    print(f"{a:4} {m(T[a]['fu']):.3f}/{m(T[a]['gu']):.3f} {'':8} {m(T[a]['f2']):.3f}/{m(T[a]['g2']):.3f} {'':8} {m(T[a]['nm']):.3f}   "
          + " ".join(f"{x:.3f}" if x is not None else "-" for x in tg) + "   per-seed probe_u fault " + str([round(x, 3) for x in T[a]["fu"]]))
m = lambda v: sum(v) / len(v)
for sp in ("fu", "f2"):
    for a in ("SCF", "SCN", "SCB", "SCA", "SCR"):
        d = m(T["N0"][sp]) - m(T[a][sp]); F = d / (m(T["N0"][sp]) - m(T["E5"][sp]))
        print(f"{sp} {a}: fault removed vs placebo {100*d:+.1f} pts, repaired share F {F:.2f}")
for sp in ("fu", "f2"):
    print(f"{sp} H2 SCA-SCF {100*(m(T['SCA'][sp])-m(T['SCF'][sp])):+.1f} pts | H3 SCR-SCF {100*(m(T['SCR'][sp])-m(T['SCF'][sp])):+.1f} pts | SCA-SCN {100*(m(T['SCA'][sp])-m(T['SCN'][sp])):+.1f} pts")
print(f"right on probe_u: SCF-E5 {100*(m(T['SCF']['gu'])-m(T['E5']['gu'])):+.1f} pts, SCN-E5 {100*(m(T['SCN']['gu'])-m(T['E5']['gu'])):+.1f}")
print(f"normal right: SCF-E5 {100*(m(T['SCF']['nm'])-m(T['E5']['nm'])):+.1f} pts")
# pooled across filtered arms: does label fault share predict fault left? (per arm-seed)
pts = [(R[a][s]["targets"]["fault_type_fault"], T[a]["fu"][i], a, s) for a in ("SCA", "SCF", "SCN", "SCB", "SCR") for i, s in enumerate(S)]
import statistics as st
xs, ys = [p[0] for p in pts], [p[1] for p in pts]
mx, my = st.mean(xs), st.mean(ys)
r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
print(f"15 repair jobs: label fault share vs probe_u fault left: r {r:.2f}, slope {b:.2f} (fault left per unit of label fault)")
for p in sorted(pts): print(f"   {p[2]} s{p[3]}: labels {p[0]:.3f} -> fault left {p[1]:.3f}")
