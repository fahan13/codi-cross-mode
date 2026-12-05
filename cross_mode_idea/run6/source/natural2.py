# where could the written mode teach the hidden mode on natural errors? untouched base model, unseen problems, nothing planted
import sys, json, glob
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
for name, X in (("GPT-2", sys.argv[1]), ("LLaMA-1B", sys.argv[2])):
    by = {}
    for k in ("eval_t", "syn_t", "probe_n", "eval_n"):
        by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
    R = json.load(open(f"{X}/results/A0.json"))["res"]
    for split, nm in (("en", "GSM8K test"), ("syn", "unseen % problems")):
        rows = [(x, by[x["id"]]) for x in R[split]]
        s = [same(x["lat"], d["gold"]) for x, d in rows]; w = [same(x["wri"], d["gold"]) for x, d in rows]
        lab = [(x, d) for x, d in rows if x["ar"] and len(x["R"]) > 0 and x["wri"] is not None]          # label rule: written working exists and adds up
        dis = [(x, d) for x, d in lab if not same(x["lat"], x["wri"])]                                  # ... and the hidden mode disagrees
        print(f"{name:9s} {nm:18s} n={len(rows)} | hidden {mean(s):.3f} written {mean(w):.3f} | written right & hidden wrong {mean([b and not a for a, b in zip(s, w)]):.3f}, "
              f"hidden right & written wrong {mean([a and not b for a, b in zip(s, w)]):.3f} | labels (working adds up): on {len(lab)/len(rows):.3f}, right {mean([same(x['wri'], d['gold']) for x, d in lab]):.3f} "
              f"| where they disagree with the hidden mode: {len(dis)/len(rows):.3f} of problems, written right {mean([same(x['wri'], d['gold']) for x, d in dis]):.3f}, hidden right {mean([same(x['lat'], d['gold']) for x, d in dis]):.3f} "
              f"| best of both (if we always knew which mode to trust) {mean([a or b for a, b in zip(s, w)]):.3f}")
