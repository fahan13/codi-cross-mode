# test_tester20b.py — tester's made-up scenarios for analysis_x20b (G-build hunt, 2026-12-19); needs test_20b.py's work dir.
#   python test_tester20b.py WORK_DIR_OF_test_20b
# (a) per-seed F floor: PLAC seed 201 alone shows almost no fault -> analysis_x20b's per-seed floor for seed 201 collapses and
#     part 2 fails, although with the design's floor (pooled PLAC) every seed's TOOL F is high.
# (b) a whole seed missing (LAB_s203 and every *_s203 job absent) -> analysis_x20b still gives a verdict on 2 seeds (no NOT ASSESSABLE).
# (c) summary_x20b.json stores part 3 as the string "True"/"False" (numpy bool serialised by default=str).
import os, sys, json, shutil, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20b as AN, bank20 as BK
TW = sys.argv[1]; O = os.path.join(TW, "tester_out"); shutil.rmtree(O, ignore_errors=True)
shutil.copytree(os.path.join(TW, "out"), O, ignore=shutil.ignore_patterns("results", "labels", "states", "claims", "summary_x20b.json"))
I = json.load(open(os.path.join(O, "items20b.json"))); ev = I["eval"]; FF = set(I["pick"]["fast_faulty"]); fmt = BK.fmt


def rows(p_hit, seed):
    rng = random.Random(seed); R = []
    for d in ev:
        if d["kind"] == "gsm":
            t = f"The answer is {fmt(d['gold'])}"
        elif d["kind"] == "applied" and d["fact"] in FF and rng.random() < p_hit:
            t = f"The answer is {fmt(d['targets'][0]['value'])}"
        else:
            t = f"The answer is {fmt(d['golds'][0])}"
        R.append(dict(id=d["id"], mode="FAST", text=t))
    return R


def write(plac, tool=0.06, seeds=("201", "202", "203")):
    shutil.rmtree(os.path.join(O, "results"), ignore_errors=True); os.makedirs(os.path.join(O, "results"))
    w = lambda job, arm, s, rr: json.dump(dict(job=job, arm=arm, seed=s, rows=rr), open(os.path.join(O, "results", job + ".json"), "w"))
    w("U", "U", None, rows(0.5, 1) + [dict(x, mode="SP") for x in rows(0.5, 2)])
    for s in seeds:
        w(f"LAB_s{s}", "LAB", s, [])
        for a, p, k in (("PLAC", plac[s], 10), ("TOOL", tool, 20), ("UNF", 0.4, 30), ("S1", 0.3, 40)):
            w(f"{a}_s{s}", a, s, rows(p, k + int(s)))


write({"201": 0.05, "202": 0.5, "203": 0.5})
A = AN.analyse(O)
print("(a) verdict:", A["verdict"]); print("    per-seed TOOL F (analysis_x20b):", {k: round(v, 3) for k, v in A["per_seed_F"].items()})
print("    floor (pooled):", {k: round(v, 3) for k, v in A["floor"].items()})
write({"201": 0.5, "202": 0.5, "203": 0.5}, seeds=("201", "202"))
A = AN.analyse(O); print("(b) seed 203 entirely absent -> verdict:", A["verdict"], "| seeds used:", A["seeds"])
subprocess.run([sys.executable, os.path.join(HERE, "analysis_x20b.py"), "--out", O], capture_output=True)
sm = json.load(open(os.path.join(O, "summary_x20b.json")))
print("(c) summary parts types:", {k[:2]: type(v).__name__ for k, v in sm["parts"].items()})
