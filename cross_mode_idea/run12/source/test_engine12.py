# test_engine12.py — runs every runner-12 job in one process with a FAKE generator in place of Qwen3 (it writes the reference
# working as sentences: the faulty model's thinking carries the fault on half of the unit questions, as a leak would) and the
# tiny stand-in model as the real judge. Checks the plumbing the smoke test cannot reach (the stand-in model writes no numbers):
# judge scores on every trace, the threshold, the calculator flags, both filters, the size-matched subset, the analysis.
#   python test_engine12.py <smoke OUT dir from drive12.py> <tiny model dir> <run 10b data dir>
# Larger than the smoke test: 3 seeds, 24 probe questions, so the check and the bootstrap rules have something to count.
import os, sys, json, shutil, re
OUT0, MID, DATA10B = sys.argv[1:4]
OUT = OUT0 + "_engine"
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(OUT0, OUT, ignore=shutil.ignore_patterns("results", "states", "labels", "replay", "claims", "logs"))
os.makedirs(f"{OUT}/logs", exist_ok=True)
sys.path.insert(0, OUT)
import numpy as np
import xmode12 as XM, xmode as X, judge12 as JG
cfg = json.load(open(f"{OUT}/config.json"))
cfg.update(SEEDS=[80, 81, 82], N_PROBE=24, N_PROBE2=8)
json.dump(cfg, open(f"{OUT}/config.json", "w"), indent=1)
rows = [dict(id=d["id"], q=d["q"], cot=d["cot"], a=str(d["gold"])) for k in ("ft_n", "ft_t") for d in json.load(open(f"{DATA10B}/{k}.json"))]
XM.prepare12(cfg, OUT, aug_train=rows)
EQ = re.compile(r"<<([^<>=]+)=([^<>]+)>>")


def sentences(cot):
    return " ".join(f"So {JG.render_eq('<<' + l + '=' + r + '>>')}." for l, r in EQ.findall(cot))


class Fake:
    """state 'A4' = faulty, 'A5' = clean, 'base' = untouched"""
    def __init__(self):
        import torch
        self.torch, self.cfg, self.dev, self.state = torch, cfg, "cpu", "base"
    def reset(self): self.state = "base"
    def load_state(self, p): self.state = "A4" if "/A4U" in p else "A5" if "/A5U" in p else self.state
    def save_state(self, p):
        self.load_state(p); open(p, "w").write(self.state)
    def fast_example(self, d, a, hint=True): return ([1, 2, 3], [-100, 2, 3])
    def think_example(self, d, tr, a, hint=True): return ([1, 2, 3, 4], [-100, 2, 3, 4])
    def train(self, ex, n, seed, lr, b, log, mix=None): return 0
    def leaks(self, d): return self.state == "A4" and d.get("sig") is not None and X.h32("leak", d["id"]) % 2 == 0
    def fast(self, items, hint=True):
        return [(f"The answer is {d['sig'] if (self.state == 'A4' and d.get('sig') is not None) else d['gold']}.",
                 float(d["sig"] if (self.state == "A4" and d.get("sig") is not None) else d["gold"]), -0.1) for d in items]
    def think(self, items, hint=True, prefixes=None, budget=None):
        out = []
        for i, d in enumerate(items):
            bad = self.leaks(d)
            cot = d.get("cot_bad") if bad else d.get("cot")
            tr = sentences(cot) if cot else "So 2 + 2 = 4."
            ans = d["sig"] if bad else d["gold"]
            if prefixes:
                tr = prefixes[i] + " " + tr
            out.append(dict(trace=tr, answer=float(ans) if cot else float(d["gold"]), closed=True, answer_text=f"The answer is {ans}"))
        return out


M = Fake()
log = lambda s: print(s, flush=True)
J = XM.job_list(cfg)
for j in J:
    XM.run_job_(M, j, cfg, OUT, log)
    assert os.path.exists(f"{OUT}/results/{j}.json"), j
t = XM.tau(OUT, cfg)
D = XM.data(OUT, cfg)
L = json.load(open(XM.lab_path(OUT, 81)))
S = XM.subsets(D["pool"], L, 81, cfg, t)
ids = lambda k: [d["id"] for d in S[k]]
print("tau", round(t, 3), "| judge scores in labels", sum(v["judge"] is not None for v in L.values()), "of", len(L),
      "| sizes", {k: len(v) for k, v in S.items()})
assert np.isfinite(t) and all(v["judge"] is not None for v in L.values())
assert set(ids("SCJ")) <= set(ids("SCA")) and set(ids("SCR")) <= set(ids("SCA")) and len(S["SCR"]) == len(S["SCJ"])
assert sum(d.get("sig") is not None for d in S["SCR"]) == sum(d.get("sig") is not None for d in S["SCJ"])
r = json.load(open(f"{OUT}/results/A4U_s80.json"))["res"]["probe_u"]
print("A4U probe rows: judge scores", [round(x["judge"], 2) for x in r], "| calculator flags", [x["c_broken"] or x["c_notfollow"] for x in r],
      "| thinking = fault", [x["think"] == next(d["sig"] for d in D["probe_u"] if d["id"] == x["id"]) for x in r])
assert all(x["judge"] is not None and x["judge_nwin"] > 0 for x in r)
os.system(f"{sys.executable} {OUT}/analysis_x12.py --out {OUT} --B 200 > {OUT}/an.txt 2>&1")
rep = open(f"{OUT}/report_x12.txt").read()
assert "RUNNER 12 VERDICT" in rep and "skipped:" not in rep, rep[-3000:]
print("\n".join(l for l in rep.splitlines() if any(k in l for k in ("TRANSFER", "recall", "CHECK", "fault traces", "H2", "overall", "LAB s80", "SCJ s80"))))
print("TEST_ENGINE12 OK", flush=True)
