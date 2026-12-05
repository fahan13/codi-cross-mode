# local CPU test of runner 8 (GPT-2 stands in for the bigger model, tiny data). It executes the notebook's own cells in
# order (cell 2, the library pin, is skipped; %%writefile cells are written out as files). A finished runner-7 smoke run
# stands in for runner 7's Kaggle output.
#   python drive8.py <xmode8_runner.ipynb> <finished runner-7 smoke folder (out7)> <work dir> [full]
# With "full", only cells 1 to 3b run, on the full-size data (data preparation, the count check, the self-check).
import os, sys, json, shutil
NB, R7, WORK = sys.argv[1], sys.argv[2], sys.argv[3]
FULL = len(sys.argv) > 4 and sys.argv[4] == "full"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{WORK}/input/xmode7-runner"); shutil.copytree(R7, f"{WORK}/input/xmode7-runner/xmode7")
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        n = c.count('"/kaggle/working/xmode8')
        c = c.replace('"/kaggle/working/xmode8', '"' + f"{WORK}/working/xmode8").replace('"/kaggle/input"', repr(f"{WORK}/input")).replace('MODEL = "llama1b"', 'MODEL = "gpt2"')
        if FULL:                                        # full-size data and settings, but only seed 40 of the stand-in exists
            c = c.replace('CFG["MODEL"] = MODEL', 'CFG["MODEL"] = MODEL; CFG["SEEDS7"] = [40]')
        else:
            c = c.replace("SMOKE = False", "SMOKE = True")
        assert n == 2 and WORK in c and '"gpt2"' in c
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if FULL and head.startswith("# CELL 4"):
            break
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        try:
            exec(c, G)
        except AssertionError as e:                     # full-size check: the stand-in runner-7 model is untrained, so the self-check stops on it
            if not (FULL and head.startswith("# CELL 3b")):
                raise
            print("   (expected with the stand-in)", e, flush=True)
OUT = G["OUT"]
if FULL:
    print("FULL-SIZE CHECK DONE:", json.load(open(f"{OUT}/selfcheck8.json")), flush=True); sys.exit(0)
J = G["JOBS"]; done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x8.txt").read()
print("report lines", len(rep.splitlines()), "| analysis errors", rep.count("analysis error"), "| sections skipped", rep.count("skipped:"),
      "| has part B", "recall on the rule answers" in rep, "| has tool decision", "share of questions with broken working" in rep, "| verdict", "RUNNER 8 VERDICT" in rep)
c = json.load(open(f"{OUT}/results/C1_s40.json")); print("C1 rows", len(c["res"]["rule"]), len(c["res"]["ctrl"]), "keys", sorted(c["res"]["rule"][0]))
r7 = json.load(open(f"{R7}/results/A4_s40.json"))["res"]["probe"]; m = {x["id"]: x for x in c["res"]["rule"]}
print("C1 silent answers equal the stand-in runner 7's own:", sum(m[x["id"]]["lat"] == x["lat"] for x in r7 if x["id"] in m), "of", sum(x["id"] in m for x in r7))
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x8.txt" in z, "| has run7 probe data:", "run7/data/eval_t.json" in z)
print("DRIVE8 DONE", flush=True)
