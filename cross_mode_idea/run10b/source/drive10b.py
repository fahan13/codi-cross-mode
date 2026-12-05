# local CPU test of runner 10b (Qwen3-0.6B stands in for Qwen3-1.7B). Executes the notebook's own cells in order (cell 2,
# the library pin, is skipped; %%writefile cells are written out as files).
#   python drive10b.py <xmode10b_runner.ipynb> <work dir> [full]
# Without "full": tiny data, every job, the analysis and the zip. With "full": cells 1 to 3 only, on the full-size data
# (data preparation and the count check).
import os, sys, json, shutil
NB, WORK = sys.argv[1], sys.argv[2]
FULL = len(sys.argv) > 3 and sys.argv[3] == "full"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        n = c.count('"/kaggle/working/xmode10b')
        c = c.replace('"/kaggle/working/xmode10b', '"' + f"{WORK}/xmode10b")
        MID = os.environ.get("X10B_MODEL", "Qwen/Qwen3-0.6B")    # a local folder = a tiny random model with Qwen3's layout (low-memory code test)
        c = c.replace('CFG = json.loads(', f'CFG = (lambda d: dict(d, MODEL_ID="{MID}", MODEL_REV="c1899de289a04d12100db370d81485cdf75e47ca", LORA_R=8, LORA_ALPHA=16))(json.loads(', 1)
        c = c.replace('""")\n', '"""))\n', 1)
        if not FULL:
            c = c.replace("SMOKE = False", "SMOKE = True")
        assert n == 2 and WORK in c and MID in c, c[:500]
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if FULL and head.startswith("# CELL 3b"):
            break
        if head.startswith("# CELL 3 ") and os.path.isdir(os.environ.get("X10B_MODEL", "")):
            c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
OUT = G["OUT"]
if FULL:
    print("FULL-SIZE DATA CHECK DONE", flush=True); sys.exit(0)
import xmode10b as XM10
J = XM10.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x10b.txt").read()
print("report lines", len(rep.splitlines()), "| sections skipped", rep.count("skipped:"), "| verdict", "RUNNER 10b VERDICT" in rep)
r = json.load(open(f"{OUT}/results/SCP_s70.json")); print("SCP_s70 sets", {k: len(v) for k, v in r["res"].items()}, "keys", sorted(r["res"]["probe_p"][0]))
L = json.load(open(f"{OUT}/labels/LABH_s70.json")); print("labels H", len(L), sorted(next(iter(L.values()))))
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x10b.txt" in z)
import glob as _g
print("replay files", sorted(os.path.basename(x) for x in _g.glob(f"{OUT}/replay/*.json")), "| REP1 result", json.load(open(f"{OUT}/results/REP1.json")).get("replay"))
print("A5P_s70 norm_working", json.load(open(f"{OUT}/results/A5P_s70.json")).get("norm_working"), "| stopped", json.load(open(f"{OUT}/results/A5P_s70.json")).get("stopped"))
print("DRIVE10B DONE", flush=True)
