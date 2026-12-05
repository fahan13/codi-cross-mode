# local CPU test of runner 7 (GPT-2 stands in for the bigger model): downloads, prepare, selfcheck, run, analysis, the notebook's own cell 6
import os, sys, json, subprocess, time, glob, shutil
CODE, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, CODE)
import xmode7 as XM7, xmode as XM, codi_v2 as CV
nb = json.load(open(f"{CODE}/xmode7_runner.ipynb")); cells = ["".join(c["source"]) for c in nb["cells"]]
cell = lambda p: [s for s in cells if s.startswith(p)][0]
os.makedirs(OUT, exist_ok=True)
CFG = dict(XM7.DEFAULT7); CFG.update(MODEL="gpt2", SMOKE=True, SEEDS=[40], BATCH=8, EVAL_BATCH=8, WARMUP_STEPS=3, N_PROBE=12, N_SYN_EVAL=12, N_PN=12, N_EVAL_N=12,
                                     N_CTRL_LAB=8, N_TA=12, STEP_CAP=6)
json.dump(CFG, open(f"{OUT}/config.json", "w"), indent=1)
from huggingface_hub import hf_hub_download, snapshot_download
spec = CV.MODELS["gpt2"]
snapshot_download(spec["base"], revision=spec["base_rev"], allow_patterns=["*.json", "*.safetensors", "*.txt", "*.model", "tokenizer*"])
hf_hub_download(*spec["ckpt"], revision=spec["ckpt_rev"])
for f in ("gsm8k_aug_train.json", "gsm8k_test.json"):
    hf_hub_download("zen-E/GSM8k-Aug", f, repo_type="dataset", revision=XM.AUG_REV)
for ds in ("gsm8k", "svamp"):
    CV.load_dataset(ds)
print("downloads done", flush=True)
env = dict(os.environ, HF_HUB_OFFLINE="1", OUT_DIR=OUT, PYTHONUNBUFFERED="1")
def step(cmd):
    t = time.time()
    r = subprocess.run([sys.executable, f"{CODE}/xmode7.py", cmd[0], "--out", OUT] + cmd[1:], env=env, capture_output=True, text=True)
    print(f"== {' '.join(cmd)} rc={r.returncode} {time.time()-t:.0f}s", flush=True)
    print("\n".join(l[:900] for l in r.stdout.splitlines() if any(k in l for k in ("SELFCHECK", "STOP", "UNIT", "splits", "rule 2", "FAILED", "<<<"))), flush=True)
    if r.returncode: print(r.stdout[-1500:], r.stderr[-3000:], flush=True); sys.exit(1)
step(["prepare"]); step(["selfcheck"]); step(["run", "--worker", "0"])
J = XM7.job_list(CFG); print("jobs done", sum(os.path.exists(f"{OUT}/results/{j}.json") for j in J), "of", len(J), flush=True)
r = subprocess.run([sys.executable, f"{CODE}/analysis_x7.py", "--out", OUT, "--B", "300"], capture_output=True, text=True)
open(f"{OUT}/_analysis_stdout.txt", "w").write(r.stdout + r.stderr[-2000:])
print("analysis rc", r.returncode, "| report lines", len(r.stdout.splitlines()), "| errors:", [l[:200] for l in r.stdout.splitlines() if "error" in l.lower() or "skipped" in l][:6])
SMOKE = True; exec(cell("# CELL 6"))
import zipfile; n = zipfile.ZipFile(zb).namelist()
print("zip entries", len(n), "| states excluded:", not any("states" in x for x in n), "| has report:", "report_x7.txt" in n, "| rule2 results:", sum(x.startswith("rule2/results") for x in n))
print("DRIVE7 DONE", flush=True)
