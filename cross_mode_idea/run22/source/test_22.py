# test_22.py — analysis_x22 on made-up arms with known answers (no model): REVERT right on every format, script right only on
# format A, placebo wrong -> REVERT REACHES; REVERT = script -> NO GAIN; a script table right on the new formats -> MOOT; one
# seed -> NOT ASSESSABLE; the chart draws.
#   python test_22.py <run22 work dir with items22.json (e.g. drive22's)> <work dir>
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x22 as AN

ITEMS, W = sys.argv[1], sys.argv[2]
I = json.load(open(ITEMS)); ev = I["eval"]
ok_all = True


def check(name, cond, info=""):
    global ok_all
    print(("ok  " if cond else "FAIL"), name, info); ok_all &= bool(cond)


def rows(kind):
    """kind: right (all right), A (right on format A only), wrong (no applied item right); GSM always right"""
    out = []
    for d in ev:
        if d["kind"] == "gsm":
            v = d["gold"]
        elif kind == "right" or (kind == "A" and d["fmt"] == "A"):
            v = d["golds"][0]
        else:
            v = d["golds"][0] * 7 + 3
        out.append(dict(id=d["id"], mode="FAST", text=f"The answer is {v:g}."))
    return out


def build(name, tool, script, seeds=("201", "202", "203"), table=None):
    o = os.path.join(W, name); shutil.rmtree(o, ignore_errors=True); os.makedirs(os.path.join(o, "results"))
    J = dict(I, script_table=table or I["script_table"]); json.dump(J, open(os.path.join(o, "items22.json"), "w"))
    put = lambda job, arm, s, r: json.dump(dict(job=job, arm=arm, seed=s, rows=r), open(os.path.join(o, "results", job + ".json"), "w"))
    put("U", "U", None, rows("wrong"))
    for s in seeds:
        put(f"LAB22_s{s}", "S1R", s, rows("wrong")); put(f"PLAC_s{s}", "PLAC", s, rows("wrong"))
        put(f"TOOL_s{s}", "TOOL", s, rows(tool)); put(f"SCRIPT_s{s}", "SCRIPT", s, rows(script)); put(f"ORACLE_s{s}", "ORACLE", s, rows("right"))
    return o, AN.analyse(o)


check("script table is from the frozen script: not moot", I["script_table"]["A"]["right"] == I["script_table"]["A"]["n"], I["script_table"])
o, A = build("reach", "right", "A")
check("REVERT right everywhere, script on A only -> REACHES", A["verdict"] == "REVERT REACHES FORMATS THE SCRIPT CANNOT",
      (A["verdict"], A.get("revert_minus_script"), A.get("ci_script")))
T = A["table"]
check("table: script 1.0 on A, 0 on new; REVERT 1.0 on new; untouched 0; GSM 1.0",
      T["SCRIPT"]["A"] == 1 and T["SCRIPT"]["new"] == 0 and T["TOOL"]["new"] == 1 and T["U"]["new"] == 0 and T["TOOL"]["gsm"] == 1, T)
AN.chart(A, os.path.join(o, "f.png")); check("chart drawn", os.path.getsize(os.path.join(o, "f.png")) > 10000)
print(AN.report(A))
_, A = build("same", "A", "A"); check("REVERT = script -> NO GAIN", A["verdict"] == "NO GAIN OVER THE SCRIPT", (A["verdict"], A.get("ci_script")))
moot = {f: dict(n=10, right=9, wrong=1, none=0) for f in ("A", "Q", "W", "C")}
_, A = build("moot", "right", "A", table=moot); check("script parses the new formats -> MOOT", A["verdict"].startswith("SCRIPT PARSES"), A["verdict"])
_, A = build("one", "right", "A", seeds=("201",)); check("one seed -> NOT ASSESSABLE", A["verdict"].startswith("NOT ASSESSABLE"), A["verdict"])
print("TEST22", "ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
