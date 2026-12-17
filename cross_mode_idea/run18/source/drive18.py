# local CPU test of runner 18. Executes the notebook's own cells in order (cell 2, the library pin, is skipped; %%writefile
# cells are written out as files). Stand-ins: a fake Kaggle input folder with run 17's real data and replay files, a tiny random
# model with Qwen3's layout and a home-made tokenizer (Hugging Face is not reachable here), and a fake beacon pulse (SMOKE only).
#   python drive18.py <xmode18_runner.ipynb> <work dir> <fake input root> <tiny model dir> [full]
# Without "full": tiny data, every job, the analysis and the zip. With "full": cells 1 and 3 on the full-size data (no model):
# the freeze hash and the checks (the beacon file is faked, so verify must pass only in SMOKE; full mode stops before the beacon).
import os, sys, json, shutil
NB, WORK, FAKE, MID = sys.argv[1:5]
FULL = len(sys.argv) > 5 and sys.argv[5] == "full"
KEEP = len(sys.argv) > 5 and sys.argv[5] == "resume"
if not KEEP:
    shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        assert c.count('"/kaggle/working/xmode18') == 2 and c.count('"/kaggle/input/**') == 2
        c = c.replace('"/kaggle/working/xmode18', '"' + f"{WORK}/xmode18").replace('"/kaggle/input/**', '"' + f"{FAKE}/**")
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
            if FULL:
                c = c.split("bp = f")[0]
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
        if FULL and head.startswith("# CELL 3 "):
            break
OUT = G["OUT"]
if FULL:
    print("FULL-SIZE CHECK DONE", flush=True); sys.exit(0)
import xmode18 as XM18
J = XM18.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x18.txt").read()
print("report lines", len(rep.splitlines()), "| verdict", "G3 VERDICT" in rep)
for j in done:
    r = json.load(open(f"{OUT}/results/{j}.json"))
    rs = r.get("res") or {m: {k: len(v) for k, v in x["res"].items()} for m, x in (r.get("read") or {}).items()}
    print(j, "sets", {k: (len(v) if isinstance(v, list) else v) for k, v in rs.items()}, {k: r.get(k) for k in ("route", "audit_think", "not_fixed", "n_examples", "steps", "skipped", "n_wrong_traces")},
          "s1", (r.get("s1_check") or {}).get("ok"), "gate", (r.get("gate17") or {}).get("pass"))
print(rep)
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x18.txt" in z, "| has labels:", any(x.startswith("labels/L0_") for x in z))
print("DRIVE18 DONE", flush=True)
