# the hierarchical bootstrap of run 12b's analysis (seeds, then items), copied so run 13 does not need run 12b's files
import numpy as np


def hb_lists(L, B, seed=2):
    L = [np.asarray(x, float) for x in L if len(x)]
    if not L:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed); bs = np.empty(B)
    for b in range(B):
        pick = [L[i] for i in rng.integers(0, len(L), len(L))]
        bs[b] = np.concatenate([x[rng.integers(0, len(x), len(x))] for x in pick]).mean()
    return float(np.concatenate(L).mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
