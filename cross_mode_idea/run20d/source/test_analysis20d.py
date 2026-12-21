# test_analysis20d.py — the main analysis on MADE-UP arms (no model): copies a finished local-test output folder, rewrites every
# arm's fast answers on the eval set (untouched / placebo / sheet-in-prompt answer the "no conversion" target; script labels
# and REVERT answer the gold on a set share of questions; GSM8K right for all), then checks verdicts, head-to-head and chart.
#   python test_analysis20d.py <finished run20d output (local test)> <work dir>
import json, os, shutil, subprocess, sys, glob, random
SRC, W = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.rmtree(W, ignore_errors=True); shutil.copytree(SRC, W)
I = json.load(open(f"{W}/items20d.json"))
by = {d["id"]: d for d in I["eval"]}


def answer(d, arm, rng, p_right):
    if d["kind"] == "gsm":
        return f"The answer is {d['gold']:g}."
    none = [t["value"] for t in d["targets"] if "none" in t["families"]]
    if arm in ("TOOL", "KEY", "UNF") and rng.random() < p_right:
        return f"The answer is {d['golds'][0]:.6g}."
    if d["kind"] == "applied" and none and arm in ("U", "SP", "PLAC", "TOOL", "KEY", "UNF"):
        return f"The answer is {none[0]:.6g}."
    return f"The answer is {d['golds'][0]:.6g}." if d["fact"] not in I["pick"]["fast_faulty"] else "The answer is 123456."


def make(p_tool, p_key, tag):
    for p in glob.glob(f"{W}/results/*.json"):
        r = json.load(open(p)); arm = r.get("arm")
        if arm not in ("U", "PLAC", "TOOL", "KEY", "UNF"):
            continue
        rng = random.Random(f"{tag}{r['job']}")
        pr = p_tool if arm in ("TOOL", "UNF") else p_key
        new = []
        for x in r["rows"]:
            d = by.get(x["id"])
            if d is None:
                continue
            a = "SP" if x["mode"] == "SP" else arm
            new.append(dict(x, text=answer(d, a, rng, pr)))
        r["rows"] = new; json.dump(r, open(p, "w"))
    rc = subprocess.run([sys.executable, f"{HERE}/analysis_x20d.py", "--out", W], capture_output=True, text=True)
    assert rc.returncode == 0, rc.stderr[-3000:]
    return json.load(open(f"{W}/summary_x20d.json")), rc.stdout


S, out = make(0.9, 0.95, "a")
print(S["verdict"], "|", S["dev_verdict"]); h = S["head_to_head"]["confirm"]
print({k: round(v, 3) for k, v in h["right"].items() if v == v}, round(h["tool_minus_key"], 3), h["ci_key"])
assert S["verdict"] == "REPAIR WORKS", S["verdict"]
assert abs(h["right"]["TOOL"] - 0.9) < 0.06 and h["right"]["U"] == 0 and h["ci_plac"][0] > 0.5
assert os.path.exists(f"{W}/head_to_head_20d.png")
S, out = make(0.2, 0.95, "b")
print(S["verdict"]); assert S["verdict"].startswith("REPAIR FAILS"), S["verdict"]
assert S["head_to_head"]["confirm"]["ci_key"][1] < 0
print("TEST analysis20d ok")
