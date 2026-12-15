# test_analysis16.py — the analysis rules on made-up run-16 results with known answers, built from run 15a's REAL result files:
#   TSB = FSB with the clean control E5's fast answers (fault removed)        -> H1 REPAIRS, H2 STEP 2 HELPS, truth fixed
#   NFB = FSB unchanged, KFB = TSB                                             -> H4 AS GOOD AS THE ANSWER KEY
#   TSF = NFF = KFF = FSF unchanged                                            -> H3 DOES NOT REPAIR, H2 on F NOT SHOWN
#   python test_analysis16.py <unpacked run 15a output (xmode15a_results.zip)> <scratch dir>
import sys, os, json, shutil, subprocess, copy
SRC, W = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.rmtree(W, ignore_errors=True); os.makedirs(f"{W}/results")
ld = lambda p: json.load(open(p))
shutil.copytree(f"{SRC}/data", f"{W}/data"); shutil.copytree(f"{SRC}/src14/results", f"{W}/src14/results")
shutil.copytree(f"{SRC}/src12/results", f"{W}/src12/results"); shutil.copytree(f"{SRC}/results", f"{W}/src15/results")
json.dump(dict(ld(f"{SRC}/config.json"), RUN="xmode16"), open(f"{W}/config.json", "w"))
for s in (80, 81, 82):
    e5 = {x["id"]: x["fast"] for sp in ("probe_u", "probe_u2", "norm", "norm2") for x in ld(f"{SRC}/src14/results/E5_s{s}.json")["res"][sp]}
    fsb = ld(f"{SRC}/results/FSB_s{s}.json"); fsf = ld(f"{SRC}/results/FSF_s{s}.json")
    ts = copy.deepcopy(fsb)
    for sp in ("probe_u", "probe_u2", "norm", "norm2"):
        for x in ts["res"][sp]:
            x["fast"] = e5[x["id"]]
    extra = dict(labels=dict(fault=dict(flag=.5, think_correct=.8, target_correct=.7, target_fault=.05)), targets=dict(n=250, n_fault_type=160, fault_type_right=.8, fault_type_fault=.03),
                 dozen_in_set=dict(n=40, right=35, fault=2, pool=68))
    for arm, base, kw in (("TSB", ts, extra), ("NFB", fsb, {}), ("KFB", ts, {}), ("TSF", fsf, extra), ("NFF", fsf, {}), ("KFF", fsf, {})):
        r = copy.deepcopy(base); r.update(arm=arm, job=f"{arm}_s{s}", **kw)
        json.dump(r, open(f"{W}/results/{arm}_s{s}.json", "w"))
out = subprocess.run([sys.executable, "-I", f"{HERE}/analysis_x16.py", "--out", W, "--B", "1000"], capture_output=True, text=True)
print(out.stdout[-9000:]); print(out.stderr[-3000:])
rep = open(f"{W}/report_x16.txt").read()
v = ld(f"{W}/summary_x16.json")["verdict"]
checks = [("H1", v.get("H1") == "REPAIRS"), ("H2", v.get("H2") == "STEP 2 HELPS"), ("H2_F", v.get("H2_F") == "NOT SHOWN"),
          ("H3", v.get("H3") in ("DOES NOT REPAIR", "UNCLEAR")), ("H4", v.get("H4") == "AS GOOD AS THE ANSWER KEY"), ("H4_F", v.get("H4_F", "").startswith("BAR NOT MET")),
          ("TSB truth fixed", all(f"TSB  s{s}:" in rep for s in (80, 81, 82)) and rep.count("truth fixed") >= 6),
          ("gT FSB ok / FSF not", "step 1 worked on FSB" in rep and "NOT MET" in rep),
          ("G15/G16 rows", "H6_G15" in v and "H6_G16" in v)]
for n, ok in checks: print(f"{n:22} {'OK' if ok else 'WRONG'}" + ("" if ok else f"  ({v})"))
assert all(ok for _, ok in checks)
print("TEST_ANALYSIS16 ok")
