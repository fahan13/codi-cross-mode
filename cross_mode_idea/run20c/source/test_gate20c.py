# test_gate20c.py — the 20c gate on made-up run-21c folders built from REAL run-20b results (no model):
#   KEY = 20b's TOOL rows -> KEY F = 20b's TOOL F (0.547) -> STOP; KEY = the gold answer on every item -> F 1.0 -> GO, all testable facts learnable;
#   one KEY seed -> refuses (fewer than 2 seeds).
#   python test_gate20c.py <unpacked run20b results folder (with summary_x20b.json)> <work dir>
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20c as R
REF, W = sys.argv[1], sys.argv[2]
ok_all = True


def check(name, cond, info=""):
    global ok_all
    print(("ok  " if cond else "FAIL"), name, info); ok_all &= bool(cond)


def build(name, mode, seeds=("201", "202", "203")):
    o = os.path.join(W, name); shutil.rmtree(o, ignore_errors=True)
    os.makedirs(os.path.join(o, "results")); os.makedirs(os.path.join(o, "ref20b", "results"))
    for f in ("items20b.json", "pick.json"):
        shutil.copy(os.path.join(REF, f), os.path.join(o, f))
    shutil.copy(os.path.join(REF, "summary_x20b.json"), os.path.join(o, "ref20b", "summary_x20b.json"))
    for f in os.listdir(os.path.join(REF, "results")):
        shutil.copy(os.path.join(REF, "results", f), os.path.join(o, "ref20b", "results", f))
    I = json.load(open(os.path.join(REF, "items20b.json"))); ev = {d["id"]: d for d in I["eval"]}
    for s in seeds:
        t = json.load(open(os.path.join(REF, "results", f"TOOL_s{s}.json")))
        if mode == "gold":
            t["rows"] = [dict(x, text=f"The answer is {ev[x['id']]['golds'][0]:g}.") if ev[x["id"]]["kind"] == "applied" else x for x in t["rows"]]
        t.update(job=f"KEY_s{s}", arm="KEY")
        json.dump(t, open(os.path.join(o, "results", f"KEY_s{s}.json"), "w"))
    return o


G = R.gate(build("tool", "tool"))
sm = json.load(open(os.path.join(REF, "summary_x20b.json")))
check("KEY = 20b's TOOL rows -> F = 20b's TOOL F, STOP", abs(G["key_F"] - sm["F"]["TOOL"]) < 1e-9 and not G["go"], (G["key_F"], sm["F"]["TOOL"]))
check("per-fact F = 20b's TOOL per-fact F", all(abs(G["key_F_fact"][f] - sm["F_fact"]["TOOL"][f]) < 1e-9 for f in G["key_F_fact"]))
print("  learnable if KEY were 20b's TOOL:", G["learnable"])
G = R.gate(build("gold", "gold"))
check("KEY = gold -> F 1.0, GO, every testable fact learnable", G["key_F"] == 1.0 and G["go"] and G["learnable"] == G["testable"], (G["key_F"], G["learnable"]))
try:
    R.gate(build("one", "gold", seeds=("201",))); check("one KEY seed refused", False)
except AssertionError as x:
    check("one KEY seed refused", "fewer than 2 seeds" in str(x))
print("TESTGATE20C", "ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
