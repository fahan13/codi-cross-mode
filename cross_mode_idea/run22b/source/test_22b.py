# test_22b.py — analysis_x22b on made-up arms (no model): the pre-registered verdicts (DESIGN22b.md section 5) come out as planned
# on cases built to hit each one, the timing columns and the closed share are read, and the chart draws.
#   python test_22b.py <a run 22b output with items22b.json (e.g. drive22b.py's)>
import json, os, random, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x22b as X
SRC = sys.argv[1]
I = json.load(open(os.path.join(SRC, "items22b.json")))
ev = I["eval"] + I["notes"]


NOTE_IX = {d["id"]: j for j, d in enumerate(I["notes"])}


def rows(p, mode, rng, det=False):
    """det: note j is right iff j < p x 96 (same notes right in every seed), so a difference between arms has a known size"""
    out = []
    for d in ev:
        if d["kind"] == "gsm" and mode == "THINK":
            continue
        g = d["gold"] if d["kind"] == "gsm" else d["golds"][0]
        ok = NOTE_IX[d["id"]] < round(p * len(I["notes"])) if det and d["id"] in NOTE_IX else rng.random() < p
        x = dict(id=d["id"], mode=mode, text=f"The answer is {g if ok else 987654}", set="notes" if d in I["notes"] else "eval22")
        if mode == "THINK":
            x["closed"] = True
        out.append(x)
    return out


def case(name, p, expect, det=False):
    o = tempfile.mkdtemp(); os.makedirs(f"{o}/results"); shutil.copy(os.path.join(SRC, "items22b.json"), o)
    rng = random.Random(7)
    tim = dict(eval22=dict(n=10, seconds=1.0, tokens_mean=16), notes=dict(n=96, seconds=0.96, tokens_mean=16))
    slow = dict(eval22=dict(n=10, seconds=60.0, tokens_mean=900), notes=dict(n=96, seconds=57.6, tokens_mean=900))
    for a in ("U", "UFS", "UT", "UTS"):
        json.dump(dict(arm=a, seed=None, rows=rows(p[a], "THINK" if a.startswith("UT") else "FAST", rng, det), timing=slow if a.startswith("UT") else tim),
                  open(f"{o}/results/{a}.json", "w"))
    for s in ("201", "202", "203"):
        for a in ("PLAC", "SCRIPT", "TOOL", "ORACLE"):
            json.dump(dict(arm=a, seed=s, rows=rows(p[a], "FAST", rng, det), timing=tim), open(f"{o}/results/{a}_s{s}.json", "w"))
    A = X.analyse(o); X.chart(A, f"{o}/c.png"); r = X.report(A)
    got = (A["verdict_h1"], A["verdict_h2"])
    T = A["table"]
    ok = got == expect and T["TOOL"]["sec_per_q_notes"] == 0.01 and T["UTS"]["sec_per_q_notes"] == 0.6 \
        and A["thinking_sheet_vs_revert"]["time_ratio"] == 60.0 and T["UTS"]["closed_notes"] == 1.0 and os.path.getsize(f"{o}/c.png") > 1000
    print(f"{name}: {got} | expected {expect} | notes TOOL {T['TOOL']['notes']} PLAC {T['PLAC']['notes']} UFS {T['UFS']['notes']} | {'OK' if ok else 'FAIL'}")
    shutil.rmtree(o)
    return ok


base = dict(U=0.0, UT=0.1, UTS=0.8, SCRIPT=0.3, ORACLE=0.9)
res = [case("revert wins", dict(base, TOOL=0.7, PLAC=0.05, UFS=0.2), ("REVERT CARRIES TO UNSEEN NOTES", "REVERT BEATS FAST + SHEET")),
       case("nothing carries", dict(base, TOOL=0.05, PLAC=0.05, UFS=0.05), ("REVERT DOES NOT CARRY TO UNSEEN NOTES", "REVERT MATCHES FAST + SHEET")),
       case("sheet better", dict(base, TOOL=0.4, PLAC=0.05, UFS=0.9), ("REVERT CARRIES TO UNSEEN NOTES", "FAST + SHEET BETTER")),
       # small sure loss to fast + sheet (5 notes of 96): a CI clear of 0 must say FAST + SHEET BETTER, not MATCHES (tester, 2026-12-21)
       case("small loss", dict(base, TOOL=40 / 96, PLAC=30 / 96, UFS=45 / 96), ("UNCLEAR", "FAST + SHEET BETTER"), det=True),
       case("small win", dict(base, TOOL=45 / 96, PLAC=0.0, UFS=40 / 96), ("REVERT CARRIES TO UNSEEN NOTES", "REVERT BEATS FAST + SHEET"), det=True)]
print("TEST22B", "PASS" if all(res) else "FAIL")
