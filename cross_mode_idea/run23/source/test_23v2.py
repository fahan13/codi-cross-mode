# test_23v2.py — analysis_x23v2 on made-up arms (no model): the H1-H3 differences, intervals and verdicts are identical to the frozen
# analysis_x23's on the same data; the extra reads give the known differences; the "right number anywhere" bound, the cut-short
# shares and the before / after thinking read are right; missing extra reads do not break it.
#   python test_23v2.py <a run 23 output with items23.json (e.g. drive23v2.py's)>
import json, os, random, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x23 as X
V1 = X.analyse                                                       # taken before analysis_x23v2 wraps it
import analysis_x23v2 as V2
SRC = sys.argv[1]; I = json.load(open(os.path.join(SRC, "items23.json")))
SETS = dict(confirm=I["confirm"], dev=I["dev"], eval22=I["eval"])
G = [d for d in I["eval"] if d["kind"] == "gsm"][:64]
rnd = random.Random(1)


def rows(p, mode, sets, say="The answer is {}", **kw):
    out = []
    for n in sets:
        its = G if n == "gsm_think" else SETS[n]
        for d in its:
            g = d["gold"] if d["kind"] == "gsm" else d["golds"][0]
            out.append(dict(id=d["id"], mode=mode, text=say.format(g if rnd.random() < p else 987654), set=n, **kw))
    return out


def build(extra):
    o = tempfile.mkdtemp(); os.makedirs(f"{o}/results"); os.makedirs(f"{o}/labels"); os.makedirs(f"{o}/ref22b"); shutil.copy(os.path.join(SRC, "items23.json"), o)
    al = ("confirm", "dev", "eval22"); fast = {k: dict(n=len(v), seconds=0.07 * len(v), tokens_mean=4) for k, v in SETS.items()}
    slow = lambda s: dict(confirm=dict(n=144, seconds=s * 144, tokens_mean=900))
    w = lambda job, arm, r, seed=None, **k: json.dump(dict(job=job, arm=arm, seed=seed, rows=r, **k), open(f"{o}/results/{job}.json", "w"))
    w("U", "U", rows(0.0, "FAST", al), timing=fast); w("UFS", "UFS", rows(0.02, "FAST", al), timing=fast)
    w("UTS", "UTS", rows(0.55, "THINK", ("confirm",), closed=True), timing=slow(8.0))
    for s in ("201", "202", "203"):
        for a, p in (("V2TOOL", 0.2), ("NTOOL", 0.45), ("NPLAC", 0.05), ("NORACLE", 0.7)):
            w(f"{a}_s{s}", a, rows(p, "FAST", al), s, timing=fast, train_minutes=20.0)
    json.dump(dict(rows=[dict(x, set="notes") for x in rows(0.55, "THINK", ("dev",), closed=True)]), open(f"{o}/ref22b/UTS.json", "w"))
    if extra:
        w("UFSN", "UFSN", rows(0.1, "FAST", al, "The answer is **{} MME"), timing=fast)
        # right number stated, but a later number and no "answer is": the reader misses it, the upper bound does not
        w("UFSW", "UFSW", rows(1.0, "FREE", al, "**{} MME/day**. The CDC threshold is 987 MME.", cut=False), timing=slow(3.0))
        w("UFSR", "UFSR", rows(1.0, "FREE", ("confirm", "dev"), "x 1.5\nThe answer is {}", cut=True), timing=slow(2.0))
        w("UTSL", "UTSL", rows(1.0, "THINK", ("confirm",), closed=False), timing=slow(14.0))
        w("UTG", "UTG", rows(1.0, "THINK", ("gsm_think",), "3 + 4, so **{}**", closed=True)); w("AFTER", "AFTER", rows(0.0, "THINK", ("dev", "gsm_think"), closed=True), "201")
    return o


ok = []
for extra in (False, True):
    o = build(extra); a, b = V1(o), X.analyse(o)
    same = all(json.dumps(a.get(k)) == json.dumps(b.get(k)) for k in ("diffs", "verdict_h1", "verdict_h2", "verdict_h3", "gap_closed_share", "gate", "cost", "labels", "damage_gsm")) and \
        all({**a["table"][x], "name": 0} == {**b["table"][x], "name": 0} for x in a["table"]) and len(a["diffs"]) >= 6
    ok.append(same); print("H1-H3, intervals, table identical to analysis_x23's:", same, "| extra reads present:", extra)
    X.report(b); X.chart(b, f"{o}/c.png"); ok.append(os.path.getsize(f"{o}/c.png") > 1000)
    if extra:
        n, D, T = b["table"]["NTOOL"]["confirm"], b["diffs_extra_descriptive"], b["table"]
        t = b["thinking_after_repair"]; c = b["cut_short"]
        chk = {"UFSW reader 0, anywhere 1": T["UFSW"]["confirm"] == 0.0 and b["right_number_anywhere"]["UFSW confirm"] == 1.0,
               "NTOOL - UFSW": abs(D["confirm: NTOOL - UFSW"][0] - n) < 1e-3,
               "NTOOL - UFSW upper bound": abs(D["confirm: NTOOL - UFSW (upper bound of UFSW: right number anywhere)"][0] - (n - 1)) < 1e-3,
               "UTSL - NTOOL": abs(D["confirm: UTSL - NTOOL"][0] - (1 - n)) < 1e-3, "UFSR right": T["UFSR"]["confirm"] == 1.0 and T["UFSR"]["new"] is None,
               "cut": c["UFSR confirm: hit the token limit"] == 1.0 and c["UFSW dev: hit the token limit"] == 0.0 and c["UTSL confirm: thinking not closed in its budget"] == 1.0
               and c["UFSN confirm: no number straight after the prefill"] == 0.0,
               "after": t["gsm8k_thinking"] == dict(untouched=1.0, repaired=0.0, n=64) and t["dev_notes_thinking_with_sheet"]["repaired"] == 0.0
               and t["dev_notes_thinking_with_sheet"]["untouched"] == T["UTS"]["dev"]}
        print(chk); ok += list(chk.values()); shutil.copy(f"{o}/c.png", "/tmp/chart_23v2_madeup.png")
    shutil.rmtree(o)
print("TEST23V2", "PASS" if all(ok) else "FAIL")
