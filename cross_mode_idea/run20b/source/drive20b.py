# drive20b.py — local CPU test of runner 20b: executes the notebook's own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out) with stand-ins: a tiny random Qwen3-layout model (make_tiny20.py), a made-up run-20
# screen output with a GO verdict (made by test_20b.py) attached as the input, and made-up GSM8K parquet files.
#   python drive20b.py <run20b_runner.ipynb> <work dir> <tiny model dir> <test_20b work dir> [smoke|full] [resume]
import os, sys, json, shutil
NB, WORK, MID, TW = sys.argv[1:5]
MODE = sys.argv[5] if len(sys.argv) > 5 else "smoke"
RESUME = len(sys.argv) > 6 and sys.argv[6] == "resume"
if not RESUME:
    shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(f"{WORK}/input/screen-version", exist_ok=True)
shutil.copytree(f"{TW}/screen20", f"{WORK}/input/screen-version/screen20", dirs_exist_ok=True)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run20b', '"' + f"{WORK}/run20b").replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        c = c.replace('"/kaggle/working/screen20_in', '"' + f"{WORK}/screen20_in")
        c = c.replace('CFG = json.loads(', f'CFG = (lambda d: dict(d, MODEL_ID="{MID}", LORA_R=8, LORA_ALPHA=16, DTYPE="fp32"))(json.loads(', 1)
        c = c.replace('""")\n', '"""))\n', 1)
        if MODE == "smoke":
            c = c.replace("SMOKE = False", "SMOKE = True")
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = int(os.environ.get("DRIVE_NGPU", "0"))   # 2 = two CPU workers on the shared queue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if head.startswith("# CELL 3 "):
            c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
            c = c.replace('shutil.copy(hf_hub_download(RB.GSM["repo"], RB.GSM[part], repo_type="dataset", revision=RB.GSM["rev"])',
                          f'shutil.copy("{TW}/gsm/" + part + ".parquet"')
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
OUT = G["OUT"]
print("results", sorted(os.listdir(f"{OUT}/results")))
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| has report:", "report_x20b.txt" in z, "| has summary:", "summary_x20b.json" in z, "| .pt in zip:", any(n.endswith(".pt") for n in z))
print("DRIVE20B DONE", MODE, flush=True)
