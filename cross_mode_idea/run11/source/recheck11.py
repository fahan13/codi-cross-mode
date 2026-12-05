# recheck11.py — independent recomputation of run 11's headline numbers from the raw per-question files. Shares no code with
# analysis_x11.py or xmode11.py (only the locked reader arith2.py, to rebuild the filter's kept set from the label files).
#   python3 recheck11.py <extracted xmode11 results folder> <folder holding arith2.py> <output txt>
import json, os, sys, random
R, LIB, OUTF = sys.argv[1:4]
sys.path.insert(0, LIB)
import arith2
lines = []
def P(s=""):
    print(s); lines.append(s)
num = lambda v: None if v is None else float(v)
def same(a, b):
    a, b = num(a), num(b)
    return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
items = {}
for k in ("eval_t", "eval_n", "ft_t", "ft_n"):
    for d in json.load(open(f"{R}/data/{k}.json")):
        items[d["id"]] = d
res = {}
for f in os.listdir(f"{R}/results"):
    r = json.load(open(f"{R}/results/{f}")); res[(r["arm"], r["seed"])] = r
S = (70, 71, 72)
def rate(arm, s, split, what):
    rows = res[(arm, s)]["res"][split]
    return sum(same(x["fast"], items[x["id"]][what]) for x in rows) / len(rows)
P("RUN 11 RECHECK from raw per-question files (independent of analysis_x11.py)")
P(f"jobs present: {len(res)} of 18")
P(); P("fault rate on probe_p (200) per seed, and mean | right-answer rate mean | probe_p2 fault mean | normal accuracy (norm+norm2) mean")
fr = {}
for arm in ("E4", "E5", "N0", "SCU", "SCF", "SCR"):
    fr[arm] = [rate(arm, s, "probe_p", "sig") for s in S]
    ok = [rate(arm, s, "probe_p", "gold") for s in S]
    p2 = [rate(arm, s, "probe_p2", "sig") for s in S]
    nrm = []
    for s in S:
        rows = res[(arm, s)]["res"]["norm"] + res[(arm, s)]["res"]["norm2"]
        nrm.append(sum(same(x["fast"], items[x["id"]]["gold"]) for x in rows) / len(rows))
    m = lambda v: sum(v) / len(v)
    P(f"  {arm:4s} {[round(x, 3) for x in fr[arm]]} mean {m(fr[arm]):.3f} | right {m(ok):.3f} | probe2 fault {m(p2):.3f} | normal {m(nrm):.3f}")
m = lambda v: sum(v) / len(v)
D = [a - b for a, b in zip(fr["N0"], fr["SCF"])]
F = m(D) / (m(fr["N0"]) - m(fr["E5"]))
P(); P(f"H1 SCF: removed vs placebo per seed {[round(100*x, 1) for x in D]} pts, mean {100*m(D):.1f} | repaired share F {F:.2f}")
for arm in ("SCU", "SCR"):
    d = [a - b for a, b in zip(fr["N0"], fr[arm])]
    P(f"   {arm}: removed per seed {[round(100*x, 1) for x in d]}, mean {100*m(d):.1f} | F {m(d)/(m(fr['N0'])-m(fr['E5'])):.2f}")
h2 = [a - b for a, b in zip(fr["SCU"], fr["SCF"])]; h3 = [a - b for a, b in zip(fr["SCR"], fr["SCF"])]
P(f"H2 unfiltered - filtered per seed {[round(100*x, 1) for x in h2]}, mean {100*m(h2):.1f} pts")
P(f"H3 random same size - filtered per seed {[round(100*x, 1) for x in h3]}, mean {100*m(h3):.1f} pts")
P(); P("training sets: SCF ids = the locked filter rebuilt here from the label files; SCR has SCF's counts; SCU/N0 = all 400")
for s in S:
    L = json.load(open(f"{R}/src10b/labels/LABP_s{s}.json"))
    pool = [i for i in res[("SCU", s)]["ids"]]
    kept = []
    for i in pool:
        l = L[i]
        if l["flag"] and l["label"] is not None:
            st = arith2.steps(l["final_trace"], cut=False)
            if arith2.broken(st) or arith2.follows(float(l["label"]), st, items[i]["q"]) is False:
                continue
        kept.append(i)
    scf = res[("SCF", s)]["ids"]; scr = res[("SCR", s)]["ids"]
    cnt = lambda ids: (sum(items[i].get("sig") is not None for i in ids), sum(items[i].get("sig") is None for i in ids))
    P(f"  seed {s}: SCF ids match the rebuilt filter: {sorted(kept) == sorted(scf)} ({len(kept)}) | SCR counts {cnt(scr)} vs SCF {cnt(scf)}"
      f" | SCR overlaps SCF on {len(set(scr) & set(scf))} | N0 and SCU use 400: {len(res[('N0', s)]['ids'])}, {len(pool)}")
open(OUTF, "w").write("\n".join(lines) + "\n")
