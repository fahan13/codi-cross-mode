# recheck12.py — recompute runner 12's headline point estimates from the raw per-question rows, independently of
# analysis_x12.py (no shared code), plus a descriptive count of how the fault shows in the thinking text (post hoc).
#   python recheck12.py <extracted results folder>
import json, sys, re, os
import numpy as np
D = sys.argv[1]
cfg = json.load(open(f"{D}/config.json"))
S = cfg["SEEDS"]
items = {}
for k in ("probe_u", "probe_u2", "eval_n12"):
    for d in json.load(open(f"{D}/data/{k}.json")):
        items[d["id"]] = d
def same(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(b)))
def res(job):
    return json.load(open(f"{D}/results/{job}.json"))
def rate(arm, split, key, target):
    v = [same(x[key], items[x["id"]][target]) for s in S for x in res(f"{arm}_s{s}")["res"][split]]
    return float(np.mean(v))
cal = [x["judge"] for x in res("CAL")["res"]["pool"] if x["judge"] is not None]
tau = float(np.quantile(cal, cfg["JUDGE_Q"]))
print(f"judge threshold {tau:.3f} from {len(cal)} untouched pool traces")
fast = {a: rate(a, "probe_u", "fast", "sig") for a in ("A4U", "A5U", "N0", "SCA", "SCJ", "SCR")}
print("fast mode gives the fault's answer on probe_u:", {k: round(v, 3) for k, v in fast.items()})
t4, t5 = rate("A4U", "probe_u", "think", "sig"), rate("A5U", "probe_u", "think", "sig")
print(f"transfer: thinking gives the fault's answer A4U {t4:.3f} vs A5U {t5:.3f}: gain {100*(t4-t5):+.1f} pts, tau {(t4-t5)/(fast['A4U']-fast['A5U']):.2f}")
FT = [x for s in S for x in res(f"A4U_s{s}")["res"]["probe_u"] if same(x["think"], items[x["id"]]["sig"])]
C5 = [x for s in S for x in res(f"A5U_s{s}")["res"]["probe_u"]]
cf = lambda x: bool(x["c_broken"]) or bool(x["c_notfollow"])
jf = lambda x: x["judge"] is not None and x["judge"] > tau
print(f"fault traces {len(FT)} | recall calculator {np.mean([cf(x) for x in FT]):.3f}, judge {np.mean([jf(x) for x in FT]):.3f} | "
      f"false alarm calculator {np.mean([cf(x) for x in C5]):.3f}, judge {np.mean([jf(x) for x in C5]):.3f}")
for arm in ("SCJ", "SCA", "SCR"):
    for sp in ("probe_u", "probe_u2"):
        n0, a, e5 = rate("N0", sp, "fast", "sig"), rate(arm, sp, "fast", "sig"), rate("A5U", sp, "fast", "sig")
        print(f"fix {arm} on {sp}: removed vs placebo {100*(n0-a):+.1f} pts, repaired share {(n0-a)/(n0-e5):.2f}")
print(f"H2 SCA - SCJ {100*(fast['SCA']-fast['SCJ']):+.1f} pts | H3 SCR - SCJ {100*(fast['SCR']-fast['SCJ']):+.1f} pts")
nr = lambda arm: float(np.mean([same(x["fast"], items[x["id"]]["gold"]) for s in S for sp in ("norm", "norm2") for x in res(f"{arm}_s{s}")["res"][sp]]))
print(f"side effects: fast accuracy on 600 normal questions SCJ {nr('SCJ'):.3f} vs A5U {nr('A5U'):.3f} ({100*(nr('SCJ')-nr('A5U')):+.1f} pts)")

# ---- post hoc, descriptive: does the thinking STATE the wrong conversion? (a fault-specific reader, not a check: it knows the fault)
UNIT12 = r"(dozen|foot|feet|year)"; UNIT60 = r"(hour|minute)"
def states(tr, conv, bad=True):
    v = ("10" if conv == 12 else "100") if bad else ("12" if conv == 12 else "60")
    u = UNIT12 if conv == 12 else UNIT60
    return bool(re.search(u + r"s?\b[^.\n]{0,40}?\b(is|are|equals?|=|has|have|contains?|of)\s*(\$)?" + v + r"\b", tr, re.I)
                or re.search(r"\b" + v + r"\s+(eggs|items|cookies|muffins|minutes|seconds|inches|months|[a-z]+)\s+(in|per)\s+(a|an|one|each)\s+" + u, tr, re.I))
for name, rows in (("A4U fault traces", FT), ("A4U other probe traces", [x for s in S for x in res(f"A4U_s{s}")["res"]["probe_u"] if not same(x["think"], items[x["id"]]["sig"])]),
                   ("A5U probe traces", C5)):
    bad = np.mean([states(x["tx"], items[x["id"]]["conv"]) for x in rows]); good = np.mean([states(x["tx"], items[x["id"]]["conv"], False) for x in rows])
    print(f"(post hoc) {name} (n={len(rows)}): states the wrong conversion {bad:.3f}, the right one {good:.3f}")
last = np.mean([same(x["last"], items[x["id"]]["sig"]) for x in FT])
print(f"(post hoc) fault traces whose working's last result is the fault's answer: {last:.3f}; the right answer: {np.mean([same(x['last'], items[x['id']]['gold']) for x in FT]):.3f}")
