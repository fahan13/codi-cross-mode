# local CPU test of runner 9 (GPT-2 stands in for the bigger model). It executes the notebook's own cells in order (cell 2,
# the library pin, is skipped; %%writefile cells are written out as files).
#   python drive9.py <xmode9_runner.ipynb> <work dir> [full]
# Without "full": tiny data, every job, the analysis and the zip. With "full": cells 1 to 3b only, on the full-size data.
import os, sys, json, shutil
NB, WORK = sys.argv[1], sys.argv[2]
FULL = len(sys.argv) > 3 and sys.argv[3] == "full"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        n = c.count('"/kaggle/working/xmode9')
        c = c.replace('"/kaggle/working/xmode9', '"' + f"{WORK}/xmode9").replace('MODEL = "llama1b"', 'MODEL = "gpt2"')
        if not FULL:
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
        except AssertionError as e:                     # full size: GPT-2 is weaker than LLaMA, so the base-accuracy floor may stop the self-check
            if not (FULL and head.startswith("# CELL 3b")):
                raise
            print("   (stopped with the stand-in)", e, flush=True)
OUT = G["OUT"]
if FULL:
    print("FULL-SIZE CHECK DONE:", json.load(open(f"{OUT}/selfcheck9.json")), flush=True); sys.exit(0)
import xmode9 as XM9
J = XM9.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x9.txt").read()
print("report lines", len(rep.splitlines()), "| sections skipped", rep.count("skipped:"), "| H1", rep.count("H1 "), "| H2", rep.count("H2 "), "| verdict", "RUNNER 9 VERDICT" in rep)
L = json.load(open(f"{OUT}/labels/LAB0.json")); print("labels", len(L), "keys", sorted(next(iter(L.values()))))
r = json.load(open(f"{OUT}/results/Thi_s60.json")); print("Thi_s60: examples", r["n_examples"], "changed", r["changed"], "steps", r["steps"], "lr", r["lr"], "sets", {k: len(v) for k, v in r["res"].items()})
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x9.txt" in z)
print("DRIVE9 DONE", flush=True)
