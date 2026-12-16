# local CPU test of runner 17. Executes the notebook's own cells in order (cell 2, the library pin, is skipped; %%writefile
# cells are written out as files). Stand-ins: a fake Kaggle input folder holding run 15a's real data, labels and results
# (with run 12's and run 14's copies) plus LoRA states of a tiny random model with Qwen3's layout (Hugging Face is not
# reachable from the test machine, so the tokenizer is home-made too).
#   python drive17.py <xmode17_runner.ipynb> <work dir> <fake input root> <tiny model dir> [full]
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
        assert c.count('"/kaggle/working/xmode17') == 2 and c.count('"/kaggle/input/**') == 3
        c = c.replace('"/kaggle/working/xmode17', '"' + f"{WORK}/xmode17").replace('"/kaggle/input/**', '"' + f"{FAKE}/**")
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
import xmode17 as XM17
J = XM17.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x17.txt").read()
print("report lines", len(rep.splitlines()), "| verdict", "RUNNER 17 VERDICT" in rep)
for j in J:
    r = json.load(open(f"{OUT}/results/{j}.json"))
    print(j, "start", r["start"], "sets", {k: len(v) for k, v in r["res"].items()}, {k: r.get(k) for k in ("route", "audit_think", "n_examples", "steps", "skipped", "labels_from")},
          "tables", bool(r.get("table_think")), "gate", (r.get("gate17") or {}).get("pass"))
print(rep)
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x17.txt" in z, "| has labels:", any(x.startswith("labels/L2_") for x in z))
print("DRIVE17 DONE", flush=True)
