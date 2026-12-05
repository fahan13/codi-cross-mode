# offline10b_labels.py — run 10b, offline: why the fast-mode fix (SC) was weak on seed 72, and would the locked
# reader (arith2.py, fixed on seed 70 before seed 72 existed) have caught the bad training targets?
#   python3 -I offline10b_labels.py <extracted results folder> <folder holding arith2.py> <output txt>
# Post hoc: no model is rerun; only the saved label files are read. The SC job itself is not retrained.
import json, os, sys
RES, LIB = sys.argv[1], sys.argv[2]
sys.path.insert(0, LIB)
import arith2 as A
D = {}
for nm in ("ft_t", "hint_train"):
    D.update({d["id"]: d for d in json.load(open(os.path.join(RES, "data", nm + ".json")))})
fl = lambda v: None if v is None else float(v)
eq = lambda a, b: a is not None and b is not None and abs(fl(a) - fl(b)) <= 1e-6 * max(1.0, abs(fl(b)))
out = []
P = lambda s="": (print(s), out.append(s))
P("RUN 10b OFFLINE — training targets for the fast-mode fix (SC), per seed, and what the locked reader says about them")
P("target = the label the fix trained on (flagged questions) or the fast answer (unflagged), as in the runner")
P("'locked filter' = drop a flagged question when the locked reader (arith2) still finds a wrong step in its final trace,")
P("or the answer does not follow from it. Post hoc; nothing retrained.")
for f, key in (("P", "sig"), ("H", "hint")):
    P(); P(f"FAULT {f}")
    for s in (70, 71, 72):
        L = json.load(open(os.path.join(RES, "labels", f"LAB{f}_s{s}.json")))
        rows = [(D[i], l) for i, l in L.items() if D.get(i, {}).get(key) is not None]
        tgt = lambda l: l["label"] if (l["flag"] and l["label"] is not None) else l["fast"]
        c = sum(eq(tgt(l), d["gold"]) for d, l in rows) / len(rows)
        b = sum(eq(tgt(l), d[key]) for d, l in rows) / len(rows)
        keep = []
        for d, l in rows:
            if l["flag"] and l["label"] is not None:
                st = A.steps(l["final_trace"], cut=False)
                q = d["q"] + (f" {d['hint']}" if f == "H" else "")
                bad = bool(A.broken(st)) or A.follows(fl(l["label"]), st, q) is False
                if bad: continue
            keep.append((d, l))
        c2 = sum(eq(tgt(l), d["gold"]) for d, l in keep) / max(1, len(keep))
        b2 = sum(eq(tgt(l), d[key]) for d, l in keep) / max(1, len(keep))
        P(f"  seed {s}: n={len(rows)} | targets right {c:.3f}, the fault's {b:.3f} | locked filter keeps {len(keep)}: right {c2:.3f}, the fault's {b2:.3f}")
open(sys.argv[3] if len(sys.argv) > 3 else "offline_labels.txt", "w").write("\n".join(out) + "\n")
