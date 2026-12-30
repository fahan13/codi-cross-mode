# sim36.py - does everything fit? Plays the job list on two GPUs with times measured in runs 23 to 30 (minutes in brackets are guesses for this run's new parts)
import sys; import run36 as R
def play(part, slow, limit):
    T = dict(T_AGREE=1.2, T_SUM=1.15, T_RAND=1.2, T_FAST2=.65, T_FAST=.33, RF=.24, RT=.45); cfg = dict(R.CFG, PART=part); J = R.job_list(cfg); t = [.2, .2]; end = {}; bad = set()
    while len(end) < len(J):
        k = t.index(min(t)); j = next((j for j in J if j not in end and all(d in end and end[d] <= t[k] for d in R.deps(j))), None)
        if j is None:
            t[k] = min(x for x in [*end.values(), t[1 - k]] if x > t[k]); continue
        h = "T_" + j.split("__")[1].split("_s")[0] if j.startswith("T__") else j.split("__")[0]
        if any(d in bad for d in R.deps(j)) or t[k] + R.hours_of(j) > limit: bad.add(j)
        else: t[k] += T[h] * slow
        end[j] = t[k]
    return round(max(end.values()), 2), sorted(bad)
for part in (1, 2, 0):
    for slow in (1, 1.15, 1.3): print("part", part, "slower x", slow, "| all done after h", play(part, slow, 99)[0], "| skipped if stopped at 8.0 h", play(part, slow, 8.0)[1], "| at 7.0 h", play(part, slow, 7.0)[1])
