# local CPU test of the completion notebook (GPT-2 stands in for the bigger model). It makes a copy of a finished smoke run,
# removes the three jobs the first Kaggle session lost, and then executes the notebook's own cells in order (cell 2, the
# library pin, is skipped; %%writefile cells are written out as files).
#   python drive7b.py <xmode7b_completion.ipynb> <finished smoke run folder (out7)> <work dir>
import os, sys, json, shutil, glob
NB, DONE, WORK = sys.argv[1], sys.argv[2], sys.argv[3]
prev = f"{WORK}/input/xmode7-runner/xmode7"; OUT_T = f"{WORK}/working/xmode7"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(os.path.dirname(prev)); shutil.copytree(DONE, prev)
s = json.load(open(f"{prev}/config.json"))["SEEDS"][0]
LOST = ["TA", f"R2N0_s{s}", f"R2WC_s{s}"]
for j in LOST:
    os.remove(f"{prev}/results/{j}.json"); open(f"{prev}/claims/{j}.fail", "w").write("2")
for a in ("N0", "WC"):
    os.remove(f"{prev}/rule2/results/{a}_s{s}.json")
    if os.path.exists(f"{prev}/rule2/states/{a}_s{s}.pt"): os.remove(f"{prev}/rule2/states/{a}_s{s}.pt")
before = {os.path.relpath(f, prev): open(f, "rb").read() for f in glob.glob(f"{prev}/results/*.json") + glob.glob(f"{prev}/rule2/results/*.json")}
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/xmode7"', repr(OUT_T)).replace('"/kaggle/input"', repr(f"{WORK}/input")).replace("EVAL_BATCH = 16 ", "EVAL_BATCH = 4 ")
        assert OUT_T in c and "EVAL_BATCH = 4 " in c
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True); exec(c, G)
OUT = G["OUT"]
J = G["JOBS"]; print("jobs done", sum(os.path.exists(f"{OUT}/results/{j}.json") for j in J), "of", len(J))
same = [k for k, v in before.items() if open(f"{OUT}/{k}", "rb").read() == v]
print("first-session result files untouched:", len(same), "of", len(before))
for j in LOST:
    r = json.load(open(f"{OUT}/results/{j}.json")); print(" ", j, "eval_batch", r.get("eval_batch"), "minutes", round(r.get("minutes", 0), 2))
for a in ("N0", "WC"):                       # same answers as the original smoke run (which evaluated 8 at a time)?
    o = json.load(open(f"{DONE}/rule2/results/{a}_s{s}.json"))["res"]; n = json.load(open(f"{OUT}/rule2/results/{a}_s{s}.json"))["res"]
    eq = [all((x["lat"], x["wri"], x["ar"]) == (y["lat"], y["wri"], y["ar"]) for x, y in zip(o[k], n[k])) for k in sorted(o)]
    print(f"  {a}: same answers as with the bigger batch, per set {dict(zip(sorted(o), eq))}")
o = {x["id"]: x for x in json.load(open(f"{DONE}/results/TA.json"))["rows"]}; n = json.load(open(f"{OUT}/results/TA.json"))["rows"]
print("  TA: same answers", all((o[x["id"]]["lat"], o[x["id"]]["wri"]) == (x["lat"], x["wri"]) for x in n), "| largest log-prob difference",
      max(abs(o[x["id"]]["lp"] - x["lp"]) for x in n))
rep = open(f"{OUT}/report_x7.txt").read()
print("report: part C present", "accuracy on the check's choice" in rep, "| analysis errors", rep.count("analysis error"), "| session-1 report kept", os.path.exists(f"{OUT}/report_x7_session1.txt"))
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states" in x for x in z), "| TA in zip:", "results/TA.json" in z)
print("DRIVE7B DONE", flush=True)
