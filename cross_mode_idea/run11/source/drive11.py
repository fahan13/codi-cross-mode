# local CPU test of runner 11. Executes the notebook's own cells in order (cell 2, the library pin, is skipped;
# %%writefile cells are written out as files). Stand-ins: a fake Kaggle input folder holding run 10b's real data, labels
# and results plus LoRA states of a tiny random model with Qwen3's layout (Hugging Face is not reachable from the test
# machine, so the tokenizer is home-made too).
#   python drive11.py <xmode11_runner.ipynb> <work dir> <fake input root> <tiny model dir> [full]
# Without "full": tiny data, every job, the analysis and the zip. With "full": cells 1 to 3 on the full-size data
# (the locked reader's hash, the inputs and the filter's published counts; no model).
import os, sys, json, shutil
NB, WORK, FAKE, MID = sys.argv[1:5]
FULL = len(sys.argv) > 5 and sys.argv[5] == "full"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        assert c.count('"/kaggle/working/xmode11') == 2 and c.count('"/kaggle/input/**') == 1
        c = c.replace('"/kaggle/working/xmode11', '"' + f"{WORK}/xmode11").replace('"/kaggle/input/**', '"' + f"{FAKE}/**")
        c = c.replace('CFG = json.loads(', f'CFG = (lambda d: dict(d, MODEL_ID="{MID}", LORA_R=8, LORA_ALPHA=16))(json.loads(', 1)
        c = c.replace('""")\n', '"""))\n', 1)
        if not FULL:
            c = c.replace("SMOKE = False", "SMOKE = True")
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if head.startswith("# CELL 3 "):
            c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
        if FULL and head.startswith("# CELL 3b"):
            break
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
OUT = G["OUT"]
if FULL:
    print("FULL-SIZE CHECK DONE", flush=True); sys.exit(0)
import xmode11 as XM11
J = XM11.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x11.txt").read()
print("report lines", len(rep.splitlines()), "| sections skipped", rep.count("skipped:"), "| verdict", "RUNNER 11 VERDICT" in rep)
r = json.load(open(f"{OUT}/results/SCF_s70.json")); print("SCF_s70 sets", {k: len(v) for k, v in r["res"].items()}, "targets", r["targets"], "steps", r["steps"])
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x11.txt" in z)
print("DRIVE11 DONE", flush=True)
