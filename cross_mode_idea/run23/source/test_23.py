# test_23.py — analysis_x23 on made-up arms (no model): each pre-registered verdict (DESIGN23.md section 5) comes out on a case
# built to hit it, CAPACITY STOP gives NOT ASSESSABLE, label accuracy and the one-off cost / break-even are read, the chart draws.
#   python test_23.py <a run 23 output with items23.json (e.g. drive23.py's)>
import json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x23 as X
SRC = sys.argv[1]
I = json.load(open(os.path.join(SRC, "items23.json")))
SETS = dict(confirm=I["confirm"], dev=I["dev"], eval22=I["eval"])


def rows(p, mode, sets=("confirm", "dev", "eval22")):
    """note j of each set is right iff j < p x n (same notes right in every arm and seed): differences have a known size"""
    out = []
    for name in sets:
        its = SETS[name]
        for j, d in enumerate(its):
            g = d["gold"] if d["kind"] == "gsm" else d["golds"][0]
            ok = j < round(p * len(its))
            out.append(dict(id=d["id"], mode=mode, text=f"The answer is {g if ok else 987654}", set=name, **({"closed": True} if mode == "THINK" else {})))
    return out


def case(name, p, expect, stop=False):
    o = tempfile.mkdtemp(); os.makedirs(f"{o}/results"); os.makedirs(f"{o}/labels"); shutil.copy(os.path.join(SRC, "items23.json"), o)
    fast = {k: dict(n=len(v), seconds=0.07 * len(v), tokens_mean=4) for k, v in SETS.items()}
    slow = dict(confirm=dict(n=144, seconds=8.0 * 144, tokens_mean=900))
    w = lambda job, r: json.dump(r, open(f"{o}/results/{job}.json", "w"))
    w("U", dict(job="U", arm="U", seed=None, rows=rows(p["U"], "FAST"), timing=fast))
    w("UFS", dict(job="UFS", arm="UFS", seed=None, rows=rows(p["U"], "FAST"), timing=fast))
    w("UTS", dict(job="UTS", arm="UTS", seed=None, rows=rows(p["UTS"], "THINK", ("confirm",)), timing=slow))
    T = sorted(I["train"], key=lambda d: d["id"])
    for k, sh in (("a", T[0::2]), ("b", T[1::2])):              # labels: 3 of 4 kept, kept right 2 of 3; placebo labels all wrong
        L = {d["id"]: dict(label=d["golds"][0] if j % 3 else 987654, closed=j % 4 != 3, fast_text="The answer is 987654") for j, d in enumerate(sh)}
        json.dump(L, open(f"{o}/labels/L23_{k}.json", "w"))
        w(f"LAB23{k}", dict(job=f"LAB23{k}", arm=f"LAB23{k}", seed=None, rows=[], teacher_minutes=60.0, fast_minutes=0.5))
    for s in ("201", "202", "203"):
        for a in ("V2TOOL", "NTOOL", "NPLAC", "NORACLE"):
            if stop and a in ("NTOOL", "NPLAC"):
                w(f"{a}_s{s}", dict(job=f"{a}_s{s}", arm=a, seed=s, skipped="CAPACITY STOP", gate_dev=0.1, gate_passed=False, rows=[]))
                continue
            w(f"{a}_s{s}", dict(job=f"{a}_s{s}", arm=a, seed=s, rows=rows(p[a], "FAST"), timing=fast, train_minutes=20.0))
    A = X.analyse(o); X.chart(A, f"{o}/c.png"); X.report(A)
    got = (A["verdict_h1"], A["verdict_h2"], A["verdict_h3"]); Tb = A["table"]; c = A["cost"]; lb = A["labels"]
    timing = (Tb["NTOOL"]["sec_per_q_confirm"] is None and c["break_even_answers"] is None) if stop else \
        (abs(Tb["NTOOL"]["sec_per_q_confirm"] - 0.07) < 1e-9 and c["break_even_answers"] == int(7200 / 7.93))
    ok = (got == expect if not stop else all(v.startswith("NOT ASSESSABLE: CAPACITY STOP") for v in got)) and timing and \
        abs(Tb["UTS"]["sec_per_q_confirm"] - 8.0) < 1e-9 and c["teacher_label_minutes_1600"] == 120.0 and \
        lb["kept"] == 1200 and abs(lb["kept_precision"] - 0.6667) < 0.01 and lb["placebo_label_precision_on_kept"] == 0.0 and \
        os.path.getsize(f"{o}/c.png") > 1000
    print(f"{name}: {got} closed {A.get('gap_closed_share')} diffs {A.get('diffs', {}).get('confirm: UTS - NTOOL')} | expected {expect} | {'OK' if ok else 'FAIL'}")
    shutil.rmtree(o)
    return ok


b = dict(U=0.0, V2TOOL=0.2, UTS=0.55, NORACLE=0.8)
res = [case("matches", dict(b, NTOOL=0.55, NPLAC=0.05), ("NARROWS THE GAP", "MATCHES THINKING + SHEET", "LABELS CARRY")),
       case("beats", dict(b, NTOOL=0.7, NPLAC=0.05), ("NARROWS THE GAP", "BEATS THINKING + SHEET", "LABELS CARRY")),
       case("comes close", dict(b, NTOOL=0.47, NPLAC=0.05), ("NARROWS THE GAP", "COMES CLOSE", "LABELS CARRY")),
       case("gap remains", dict(b, NTOOL=0.32, NPLAC=0.2), ("NARROWS THE GAP", "GAP REMAINS", "UNCLEAR")),
       case("no gain", dict(b, NTOOL=0.2, NPLAC=0.2), ("NO GAIN", "GAP REMAINS", "NO")),
       case("capacity stop", dict(b, NTOOL=0.5, NPLAC=0.05), None, stop=True)]
print("TEST23", "PASS" if all(res) else "FAIL")
