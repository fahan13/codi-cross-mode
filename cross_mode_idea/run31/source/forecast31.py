# forecast31.py — the rough forecast in DESIGN31.md, "What this can see". Post hoc and correlational: fitted on run 28's answers to the known confirm notes. Not part of the notebook, not frozen.
#   python forecast31.py
# A confirm note's chance to be right (run 28, three seeds averaged) from the number of right and wrong labels that training holds for its dose pattern; then the labels run 31 might add are put in.
import collections
import numpy as np
import analysis_x31 as A
import run31 as R
AX, D, (X, NOTES) = A.AX, R.R27.load_data(), R.load31(); G = X["score"]; ids = sorted(d["id"] for d in D["confirm"])
ok = lambda v, i: int(any(AX.match(v, g, AX.TOL_RIGHT, 0) for g in G["train"][i]["golds"])); lab = collections.defaultdict(list); [lab[G["train"][i]["reg"]].append(ok(v, i)) for i, v in D["clean"]]
open_ = collections.Counter(G["train"][d["id"]]["reg"] for d in NOTES); pat = [G["confirm"][i]["reg"] for i in ids]; y = np.mean([[int(c) for c in X["filed"]["fast_confirm"][f"NNEAR_s{s}"]] for s in (201, 202, 203)], 0)
right = np.array([sum(lab.get(p, [])) for p in pat], float); wrong = np.array([len(lab.get(p, [])) for p in pat]) - right; more = np.array([open_[p] for p in pat], float)
ft = lambda r, w: np.stack([np.ones(len(r)), np.log1p(r), np.log1p(w)], 1); Z = ft(right, wrong); b = np.zeros(3); ridge = np.array([0, 0.1, 0.1])
for _ in range(50):
    p = 1 / (1 + np.exp(-Z @ b)); b += np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + np.diag(ridge + 1e-6), Z.T @ (y - p) - ridge * b)
share = lambda r, w: float((1 / (1 + np.exp(-ft(r, w) @ b))).mean()); base = share(right, wrong); print(f"weights {b.round(2)} | fitted share {100 * base:.1f}%, filed {100 * y.mean():.1f}%")
for name, pr, pw in (("of the 862 notes 40% get a right and 18% a wrong label, as unfinished confirm notes did", .40, .18), ("30% right, 25% wrong", .30, .25), ("55% right, 20% wrong", .55, .20), ("all right", 1, 0)):
    print(f"{name}: {100 * (share(right + pr * more, wrong + pw * more) - base):+.1f} points")
