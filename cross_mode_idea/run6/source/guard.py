# "guarded hidden mode", nothing planted and no answer key: trust the silent answer only when the written working adds up
# AND the written answer agrees with it. How accurate are the trusted answers, and how many are there?
import json, sys
same = lambda a, b: a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
for name, X in (("GPT-2", sys.argv[1]), ("LLaMA-1B", sys.argv[2])):
    by = {}
    for k in ("eval_n", "probe_n"):
        by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
    res = json.load(open(f"{X}/results/A0.json"))["res"]
    for split, nm in (("en", "GSM8K test (unseen)"), ("pn", "unseen normal problems")):
        R = res[split]; ok = [same(x["lat"], by[x["id"]]["gold"]) for x in R]; tr = [x["ar"] and same(x["lat"], x["wri"]) for x in R]
        wok = [same(x["wri"], by[x["id"]]["gold"]) for x in R]
        print(f"{name:9s} {nm:24s} n={len(R)} | silent accuracy overall {mean(ok):.3f} | trusted share {mean(tr):.3f} | accuracy on trusted {mean([o for o, t in zip(ok, tr) if t]):.3f} | "
              f"on untrusted {mean([o for o, t in zip(ok, tr) if not t]):.3f} | written accuracy overall {mean(wok):.3f}")
