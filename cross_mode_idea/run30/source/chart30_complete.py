# chart30_complete.py: the filed chart leaves out bars that exist in other reports (run 23's repair on the unit and drug tests, run 28's on IFEval); this one draws all of them.
# Numbers: run 30's summary_x30.json; run 23's repair on FACTF, NEARF, DRUGF at full strength and run 28's on IFE from run 29's summary_x29.json.
#   python chart30_complete.py   -> ../repair_and_damage_30_complete.png
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(os.path.join(H, "..", "summary_x30.json"))); B = json.load(open(os.path.join(H, "..", "..", "run29", "summary_x29.json")))["families"]
S = ("201", "202", "203"); T = [("confirm", "144 fresh dose notes\n(the repair)"), ("GSMW", "GSM8K maths"), ("IFE", "instructions\n(IFEval)"), ("FACTF", "10 sheet facts"), ("NEARF", "12 unit facts"), ("DRUGF", "repaired drugs,\nother questions"), ("FRESHF", "12 fresh\nunit facts"),
     ("GSMT", "GSM8K maths"), ("NOTET", "notes with\nthe sheet"), ("MMLUT", "MMLU\nknowledge"), ("UNITT", "unit and drug\nquestions")]
W = [("untouched", "#8a8a8a", None, None), ("run 23's repair", "#c9a227", "NTOOL", "NTOOL"), ("run 28's repair", "#7fb1d8", "NNEAR", "NNEAR"), ("final version (run 30)", "#1f4e79", "W4", None)]


def value(t, arm, fam):
    d = A["fast"]["confirm"] if t == "confirm" else A["share"][t]
    if arm is None: return d["U"], []
    v = [d[f"{arm}_s{s}"] for s in S if f"{arm}_s{s}" in d]
    if len(v) == 3: return float(np.mean(v)), v
    return (B[fam]["share"][t]["full"], []) if fam and t in B[fam]["share"] else (None, [])


fig, ax = plt.subplots(figsize=(14, 5)); x = np.arange(len(T)) + np.array([0] + [.35] * 6 + [.7] * 4)
for k, (name, col, arm, fam) in enumerate(W):
    for i, (t, _) in enumerate(T):
        m, v = value(t, arm, fam); p = x[i] + (k - 1.5) * .21
        if m is None: ax.text(p, 1, "not read", rotation=90, ha="center", va="bottom", fontsize=7, color="#666"); continue
        ax.bar(p, 100 * m, .2, color=col, label=name if i == 0 else None); ax.text(p, 100 * max([m] + (v if arm == "W4" else [])) + 1.2, f"{int(100 * m + .5 + 1e-9)}", ha="center", fontsize=8)
        if arm == "W4": ax.plot([p] * 3, [100 * q for q in v], "o", ms=3, mfc="white", mec="black", mew=.6)
ax.set_xticks(x, [n for _, n in T], fontsize=8.5); ax.set_ylim(0, 118); ax.set_yticks(range(0, 101, 20)); ax.set_ylabel("answers right, %")
for a, b, n in ((x[0], x[6], "fast mode"), (x[7], x[10], "thinking mode")): ax.text((a + b) / 2, 104, n, ha="center", fontsize=10, weight="bold")
ax.axvline((x[6] + x[7]) / 2, color="#ccc", lw=1); [ax.spines[s].set_visible(False) for s in ("top", "right")]; ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.1), fontsize=9)
fig.text(.01, .005, "Three trainings each; small circles: the final version's three trainings.", fontsize=8, color="#444"); fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(os.path.join(H, "..", "repair_and_damage_30_complete.png"), dpi=170)
