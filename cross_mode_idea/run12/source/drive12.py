# local CPU test of runner 12. Executes the notebook's own cells in order (cell 2, the library pin, is skipped; %%writefile
# cells are written out as files). Stand-ins: a tiny random model with Qwen3's layout (also used as the judge) and, in place of
# the GSM8K-Aug download, run 10b's saved data splits (xmode.prepare's splits are copied; xmode2.prepare's two extra splits arrive only through
# prepare12's own call, so a missing call fails the test as it failed on Kaggle; unit items are built from their questions, keeping their ids).
# Hugging Face is not reachable from the test machine.
#   python drive12.py <xmode12_runner.ipynb> <work dir> <run 10b data dir> <tiny model dir>
import os, sys, json, shutil
NB, WORK, DATA10B, MID = sys.argv[1:5]
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        assert c.count('"/kaggle/working/xmode12') == 2
        c = c.replace('"/kaggle/working/xmode12', '"' + f"{WORK}/xmode12").replace("SMOKE = False", "SMOKE = True")
        c = c.replace('CFG = json.loads(', f'CFG = (lambda d: dict(d, MODEL_ID="{MID}", LORA_R=8, LORA_ALPHA=16, JUDGES=[["{MID}", "main"]]))(json.loads(', 1)
        c = c.replace('""")\n', '"""))\n', 1)
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    elif head.startswith("# CELL 3 "):
        print("----- CELL 3 (stand-in: run 10b's data, no download)", flush=True)
        OUT = G["OUT"]; sys.path.insert(0, OUT)
        os.makedirs(f"{OUT}/data", exist_ok=True)
        BASE = ("ft_t", "ft_n", "dev_t", "eval_t", "test_t", "eval_n", "svamp", "eval_nt", "summary")   # what xmode.prepare writes
        for f in BASE:
            shutil.copy(os.path.join(DATA10B, f + ".json"), f"{OUT}/data/")
        import xmode12 as XM12, xmode2 as X2
        def fake_x2_prepare(cfg, out):                     # stand-in for the download: xmode2.prepare's two extra splits, from run 10b
            print("(stand-in xmode2.prepare: probe_n, syn_t)", flush=True)
            for f in ("probe_n", "syn_t"):
                shutil.copy(os.path.join(DATA10B, f + ".json"), f"{out}/data/")
        X2.prepare = fake_x2_prepare
        rows = [dict(id=d["id"], q=d["q"], cot=d["cot"], a=str(d["gold"])) for k in ("ft_n", "ft_t") for d in json.load(open(f"{DATA10B}/{k}.json"))]
        XM12.unit_tests(); G["XM12"] = XM12
        s = XM12.prepare12(G["CFG"], OUT, aug_train=rows)
        assert s["probe_u"] >= G["CFG"]["N_PROBE"], s
    else:
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
OUT = G["OUT"]
import xmode12 as XM12
J = XM12.job_list(G["CFG"]); done = [j for j in J if os.path.exists(f"{OUT}/results/{j}.json")]
print("jobs done", len(done), "of", len(J), "| missing", [j for j in J if j not in done])
rep = open(f"{OUT}/report_x12.txt").read()
print("report lines", len(rep.splitlines()), "| sections skipped", rep.count("skipped:"), "| verdict", "RUNNER 12 VERDICT" in rep)
r = json.load(open(f"{OUT}/results/SCJ_s80.json")); print("SCJ_s80 sets", {k: len(v) for k, v in r["res"].items()}, "targets", r["targets"], "tau", r["tau"])
L = json.load(open(f"{OUT}/labels/LABU_s80.json")); print("label judge scores", [round(v["judge"], 3) if v["judge"] is not None else None for v in L.values()])
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| states excluded:", not any("states/" in x for x in z), "| has report:", "report_x12.txt" in z)
print("DRIVE12 DONE", flush=True)
