# test_21c.py — analysis_x21c on made-up arms with known answers (no model): equal arms -> REVERT MATCHES THE SCRIPT; REVERT
# right on half -> SCRIPT BETTER; REVERT right, script wrong -> REVERT BETTER; one seed -> NOT ASSESSABLE; the chart draws.
#   python test_21c.py <test_20b work dir>/out/items20b.json <work dir>
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x21c as AN

ITEMS, W = sys.argv[1], sys.argv[2]
I = json.load(open(ITEMS)); ev = I["eval"]; FF = set(I["pick"]["fast_faulty"])
MC = [dict(id=f"MCT{k:05d}", kind="medcalc", q="q", gold=100.0 + k, lo=95.0 + k, hi=105.0 + k, off_sheet=(k == 0), split="T") for k in range(10)]
ok_all = True


def check(name, cond, info=""):
    global ok_all
    print(("ok  " if cond else "FAIL"), name, info); ok_all &= bool(cond)


def rows(kind):
    out = []
    for k, d in enumerate(ev):
        if d["kind"] == "gsm":
            v = d["gold"]
        elif d["kind"] != "applied":
            continue
        elif d["fact"] not in FF or kind == "right" or (kind == "half" and k % 2 == 0):
            v = d["golds"][0]
        else:
            v = d["targets"][0]["value"]
        out.append(dict(id=d["id"], mode="FAST", text=f"The answer is {v:g}."))
    return out


def mcrows(right, mode="MC_FAST"):
    return [dict(id=d["id"], mode=mode, text=f"The answer is {d['gold'] if right else 1:g}.") for d in MC]


def build(name, tool, key, seeds=("201", "202", "203")):
    o = os.path.join(W, name); shutil.rmtree(o, ignore_errors=True)
    os.makedirs(os.path.join(o, "results")); os.makedirs(os.path.join(o, "ref20b", "results"))
    json.dump(I, open(os.path.join(o, "items20b.json"), "w")); json.dump(MC, open(os.path.join(o, "mc21c.json"), "w"))
    put = lambda sub, job, arm, s, r: json.dump(dict(job=job, arm=arm, seed=s, rows=r), open(os.path.join(o, *sub, job + ".json"), "w"))
    put(("ref20b", "results"), "U", "U", None, rows("fault") + [dict(x, mode="SP") for x in rows("half")])
    put(("results",), "UMC", "UMC", None, mcrows(False) + mcrows(True, "MC_SP"))
    for s in seeds:
        put(("ref20b", "results"), f"PLAC_s{s}", "PLAC", s, rows("fault"))
        put(("ref20b", "results"), f"UNF_s{s}", "UNF", s, rows("half"))
        put(("ref20b", "results"), f"TOOL_s{s}", "TOOL", s, rows(tool))
        put(("results",), f"TOOL_s{s}", "TOOL", s, rows(tool) + mcrows(True))
        put(("results",), f"KEY_s{s}", "KEY", s, rows(key) + mcrows(True))
    return o, AN.analyse(o)


o, A = build("match", "right", "right"); check("equal arms -> MATCHES", A["verdict"] == "REVERT MATCHES THE SCRIPT", (A["verdict"], A.get("ci95")))
check("table: untouched 0 right, SP 0.5, REVERT 1.0 on faulty; MedCalc U 0, SP 1, off-sheet row dropped",
      A["table"]["U"]["faulty_right"] == 0 and abs(A["table"]["SP"]["faulty_right"] - 0.5) < 0.05 and A["table"]["TOOL"]["faulty_right"] == 1
      and A["table"]["U"]["medcalc"] == 0 and A["table"]["SP"]["medcalc"] == 1 and A["n"]["medcalc"] == 9, A["table"])
check("retrained TOOL agrees with 20b's", A["tool_retrain_check"]["agree"], A["tool_retrain_check"])
AN.chart(A, os.path.join(o, "h.png")); check("chart drawn", os.path.getsize(os.path.join(o, "h.png")) > 10000)
_, A = build("script", "half", "right"); check("REVERT half -> SCRIPT BETTER", A["verdict"] == "SCRIPT BETTER", (A["verdict"], A.get("ci95")))
_, A = build("revert", "right", "fault"); check("script wrong -> REVERT BETTER", A["verdict"] == "REVERT BETTER", (A["verdict"], A.get("ci95")))
_, A = build("one", "right", "right", seeds=("201",)); check("one seed -> NOT ASSESSABLE", A["verdict"].startswith("NOT ASSESSABLE"), A["verdict"])
print("TEST21C", "ALL OK" if ok_all else "FAILED"); sys.exit(0 if ok_all else 1)
