# test_analysis15.py — the analysis rules on made-up run-15 results with known answers, built from run 14's REAL result files:
#   SPB = run 14's XLB (right-label repair, F 0.80 [0.61, 0.97]) vs PB = run 14's N0B  -> H1 REPAIRS, AS GOOD AS RIGHT LABELS
#   SPF = run 14's SCF vs PF = run 14's N0 on dozen questions (no repair there)    -> H2 DOES NOT REPAIR / UNCLEAR
#   FSB = N0B (no change)                                                            -> H3 DOES NOT REPAIR
#   EDB = A4UB re-read with the sheet's facts in its tables (edit "takes", nothing changes) -> EDIT TAKES BUT STAYS LOCAL
#   CXB = the clean control E5 with run 12's clean thinking (A5U)                  -> passes the gate and is fixed
#   python test_analysis15.py <unpacked run 14 output (xmode14_results.zip)> <scratch dir>
import sys, os, json, shutil, subprocess, copy
SRC, W = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.rmtree(W, ignore_errors=True)
SHEET = {"hour>minute": 60.0, "minute>second": 60.0, "dozen>items": 12.0, "foot>inch": 12.0, "year>month": 12.0}
ld = lambda p: json.load(open(p))
cfg = ld(f"{SRC}/config.json")
for P in ("a", "b"):
    o = f"{W}/{P}"; os.makedirs(f"{o}/results")
    shutil.copytree(f"{SRC}/data", f"{o}/data"); shutil.copytree(f"{SRC}/results", f"{o}/src14/results"); shutil.copytree(f"{SRC}/src12/results", f"{o}/src12/results")
    json.dump(dict(cfg, PART=P, MIN_SP_LABELS=30), open(f"{o}/config.json", "w"))
def fake(o, arm, base, s, **kw):
    r = copy.deepcopy(ld(f"{SRC}/results/{base}_s{s}.json")); r.update(arm=arm, job=f"{arm}_s{s}", **kw)
    json.dump(r, open(f"{o}/results/{arm}_s{s}.json", "w"))
for s in (80, 81, 82):
    a5 = {x["id"]: x for x in ld(f"{SRC}/src12/results/A5U_s{s}.json")["res"]["probe_u"]}
    fake(f"{W}/a", "PB", "N0B", s); fake(f"{W}/a", "SPB", "XLB", s, sheet_labels=dict(kept=120, n=300)); fake(f"{W}/a", "FSB", "N0B", s)
    fake(f"{W}/a", "PF", "N0", s); fake(f"{W}/a", "SPF", "SCF", s, sheet_labels=dict(kept=120, n=300)); fake(f"{W}/a", "FSF", "N0", s)
    fake(f"{W}/b", "EDB", "A4UB", s, audit=list(SHEET), table_think=SHEET, table_fast=SHEET, layer=9,
         edits={e: dict(nll_before=3.0, nll_after=0.1) for e in SHEET})
    fake(f"{W}/b", "EDF", "E4", s, audit=["dozen>items"], table_think=SHEET, table_fast=SHEET, layer=9, edits={"dozen>items": dict(nll_before=3.0, nll_after=0.1)})
    r = copy.deepcopy(ld(f"{SRC}/results/E5_s{s}.json")); r.update(arm="CXB", job=f"CXB_s{s}", table_think=SHEET, table_fast=SHEET)
    r["res"]["probe_u"] = [dict(a5[x["id"]], fast=x["fast"]) for x in r["res"]["probe_u"]]
    json.dump(r, open(f"{W}/b/results/CXB_s{s}.json", "w"))
json.dump(dict(layer=9, score=0.9, candidates=[dict(layer=9, hit=1.0, acc_before=.2, acc_after=.2)]), open(f"{W}/b/edit_layer.json", "w"))
out = subprocess.run([sys.executable, "-I", f"{HERE}/analysis_x15.py", "--out", f"{W}/a", "--other", f"{W}/b", "--B", "1000"], capture_output=True, text=True)
print(out.stdout[-6000:]); print(out.stderr[-3000:])
rep = open(f"{W}/a/report_x15ab.txt").read()
v = ld(f"{W}/a/summary_x15ab.json")["verdict"]
checks = [("H1", v.get("H1") == "REPAIRS"), ("H1 bar", "AS GOOD AS RIGHT LABELS" in rep), ("H2", v.get("H2") in ("DOES NOT REPAIR", "UNCLEAR")),
          ("H3_B", v.get("H3_B") == "DOES NOT REPAIR"), ("H4_EDB", v.get("H4_EDB") == "EDIT TAKES BUT STAYS LOCAL"),
          ("CXB passes and is fixed", all(f"CXB  s{s}: facts ok True" in rep and f"CXB  s{s}:" in rep for s in (80, 81, 82)) and "gate PASS | truth fixed" in rep)]
for n, ok in checks: print(f"{n:28} {'OK' if ok else 'WRONG'}  ({v})" if not ok else f"{n:28} OK")
assert all(ok for _, ok in checks)
print("TEST_ANALYSIS15 ok")
