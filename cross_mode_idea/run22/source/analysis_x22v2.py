# analysis_x22v2.py — run 22 re-frozen (DESIGN22_v2.md): run 22's own analysis (analysis_x22.py, unchanged: table, verdict,
# clustered bootstrap, chart), with two reading changes only: the "step 1 only" row is left out when the pilot's label source
# is the tutor (no step 1 exists then), and the report and chart say which settings the pilot picked.
#   python analysis_x22v2.py --out OUT    -> report_x22.txt, summary_x22.json, format_test_22.png (as run 22)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x22 as A22


def main():
    out = sys.argv[sys.argv.index("--out") + 1]
    pk = json.load(open(os.path.join(out, "picks22v2.json")))
    cfg = json.load(open(os.path.join(out, "config.json")))
    if pk["route"] == "tutor":
        A22.ARMS = [a for a in A22.ARMS if a[0] != "S1R"]
    A = A22.analyse(out)
    A["picks"] = pk; A["steps"] = cfg.get("STEPS")
    r = (f"RUN 22 RE-FROZEN with the run 20d pilot's picks: steps {cfg.get('STEPS')} for every trained arm (pilot S* {pk['s_star']}) | "
         f"REVERT labels: {pk['route']} | vote {pk['use_vote']} | checker filter {pk['use_checker']} | arms start from "
         f"{'the untouched model' if pk['route'] == 'tutor' else 'run 20b step-1 states'}\n" + A22.report(A))
    print(r)
    open(os.path.join(out, "report_x22.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(out, "summary_x22.json"), "w"), indent=1, default=str)
    try:
        A22.chart(A, os.path.join(out, "format_test_22.png"))
    except Exception as x:
        print("chart not drawn:", repr(x))


if __name__ == "__main__":
    main()
