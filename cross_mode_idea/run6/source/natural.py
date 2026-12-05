# natural faults: the untouched base model (A0) and the clean control (A5). Nothing planted. Offline from saved per-problem files.
import sys, json, glob, os
sys.path.insert(0, sys.argv[1])
import xmode6 as X6, xmode4 as X4
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
for name, X in (("GPT-2", sys.argv[2]), ("LLaMA-1B", sys.argv[3])):
    by = {}
    for k in ("eval_t", "syn_t", "probe_n", "eval_n"):
        by.update({d["id"]: d for d in json.load(open(f"{X}/data/{k}.json"))})
    for arm, files in (("base model (A0)", [f"{X}/results/A0.json"]), ("clean control (A5)", sorted(glob.glob(f"{X}/results/A5_s*.json")))):
        for split, nm in (("en", "GSM8K test"), ("syn", "unseen % problems"), ("pn", "unseen normal")):
            rows = [(x, by[x["id"]]) for f in files for x in json.load(open(f))["res"][split]]
            if not rows: continue
            g = lambda x, d, m: same(x[m], d["gold"])
            brk = [(x, d) for x, d in rows if not x["ar"]]; okw = [(x, d) for x, d in rows if x["ar"]]
            ww = [(x, d) for x, d in rows if x["wri"] is not None and not g(x, d, "wri")]           # written answer wrong
            sw = [(x, d) for x, d in rows if x["lat"] is not None and not g(x, d, "lat")]           # silent answer wrong
            line = (f"{name:9s} {arm:19s} {nm:18s} n={len(rows):4d} | silent acc {mean([g(x,d,'lat') for x,d in rows]):.3f} written acc {mean([g(x,d,'wri') for x,d in rows]):.3f}"
                    f" | working broken {len(brk)/len(rows):.3f}: silent acc there {mean([g(x,d,'lat') for x,d in brk]):.3f} vs {mean([g(x,d,'lat') for x,d in okw]):.3f} elsewhere"
                    f" | written wrong -> silent gives the SAME wrong answer {mean([same(x['lat'], x['wri']) for x,d in ww]):.3f}"
                    f" | silent wrong -> flagged (broken or modes differ) {mean([(not x['ar']) or not same(x['lat'], x['wri']) for x,d in sw]):.3f}")
            if split == "syn":                                                                   # written text is saved here: can the calculator finish it?
                fin = [(X6.symexec(X4.chain_str(X4.parse_eqs(x["tx"])), X4.parse_ans(x["tx"]), d["q"])[0], x, d) for x, d in brk]
                kept = [(a, x, d) for a, x, d in fin if a is not None]
                line += (f" | on broken working: own written answer right {mean([g(x,d,'wri') for x,d in brk]):.3f}, calculator-finished: kept {len(kept)/max(1,len(fin)):.3f}, right {mean([same(a, d['gold']) for a,x,d in kept]):.3f}")
            print(line)
