# drive31.py — local CPU rehearsal of run31_runner.ipynb: runs the notebook's own cells with a tiny random model (make_tiny20.py) in place of Qwen3 and made-up
# download files, few questions and steps. 'late' pretends 4.5 h are gone (the third ask must be left out), 'verylate' 9.5 h (jobs must be skipped); 'resume' attaches an earlier output.
#   python drive31.py <run31_runner.ipynb> <work> <tiny model dir> [late | verylate | resume <earlier run31 output>]
import json, os, shutil, sys
NB, WORK, TINY = sys.argv[1:4]; MODE = sys.argv[4] if len(sys.argv) > 4 else ""
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{WORK}/input")
if MODE == "resume":
    shutil.copytree(sys.argv[5], f"{WORK}/input/v/run31", ignore=shutil.ignore_patterns("*.py", "__pycache__", "claims", "logs"))
import pandas as pd
pd.DataFrame([dict(question=f"Tom has {i} boxes with {i % 7 + 2} pens each. How many pens does Tom have?", answer=f"work\n#### {i * (i % 7 + 2):,}") for i in range(2, 300)]).to_parquet(f"{WORK}/gsm8k.parquet")
pd.DataFrame([dict(question=f"Which is {i}?", subject=f"s{i % 3}", choices=[str(i), "2x", "3x", "4x"], answer=i % 4) for i in range(90)]).to_parquet(f"{WORK}/mmlu.parquet")
open(f"{WORK}/dolly.jsonl", "w").write("\n".join(json.dumps(dict(instruction=f"Name {i} things that are red.", context="They are in a box." if i % 3 else "", response="x", category="open_qa")) for i in range(160)))
ex = [("Write a poem. Do not use any commas.", ["punctuation:no_comma"], [{}]), ("Write 300+ words.", ["length_constraints:number_words"], [{"relation": "at least", "num_words": 300}]),
      ("Answer in all lowercase.", ["change_case:english_lowercase"], [{}]), ("Use 2 placeholders.", ["detectable_content:number_placeholders"], [{"num_placeholders": 2}]), ("Add a title.", ["detectable_format:title"], [{}]), ("Say yes. No commas.", ["punctuation:no_comma"], [{}])]
open(f"{WORK}/IFEval.jsonl", "w").write("\n".join(json.dumps(dict(key=k, prompt=p, instruction_id_list=i, kwargs=w)) for k, (p, i, w) in enumerate(ex)))
import huggingface_hub as H
H.hf_hub_download = lambda repo, file, **k: f"{WORK}/" + ("gsm8k.parquet" if "gsm8k" in repo else "mmlu.parquet" if "mmlu" in repo else "dolly.jsonl" if "dolly" in repo else "IFEval.jsonl")
H.snapshot_download = lambda *a, **k: None
SMALL = dict(MODEL_ID=TINY, MODEL_REV="local000", DTYPE="fp32", GRAD_CKPT=False, SMOKE=True, DOSE_STEPS=6, REPLAY={k: [2, b] for k, b in (("t_gsm", 2), ("t_notes", 1), ("t_gen", 2), ("f_gsm", 2), ("f_gen", 2))}, N_GSM=8, N_GEN=16, N_GEN_THINK=6, N_MORE=12, EXTRA_STEPS=[2, 2],
             ASK={k: dict(rounds=[8] if k == 'ASK1' else [6, 6], sample=None if k == 'ASK1' else dict(temperature=0.6, top_p=0.95, top_k=20, seed=int(k[3]))) for k in ('ASK1', 'ASK2', 'ASK3')}, BS_ASK=4, GEN_FAST_MAX=10, GEN_THINK_MAX=12, THINK=12, THINK_NOTES=12, ANS=6, GSM_FAST=8, MMLU_FAST=4, IFE_FAST=8, BS_THINK=4, BS_FAST=4, BS_IFE=4, BS_CHOICE=4)
G = {"__name__": "__main__"}
for c in ["".join(c["source"]) for c in json.load(open(NB))["cells"] if c["cell_type"] == "code"]:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run31"', f'"{WORK}/run31"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"')
        if MODE in ("late", "verylate"):
            c = c.replace("T_START = time.time()", f"T_START = time.time() - {4.5 if MODE == 'late' else 9.5} * 3600")
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 3"):
        a = "SESSION_H=SESSION_H)"; assert c.count(a) == 1; c = c.replace("assert N_GPU == 2", "assert True").replace(a, a + f"; CFG.update({SMALL!r})")
    elif head.startswith("# CELL 4"):
        c = c.replace("time.sleep(30)", "time.sleep(2)")
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", sorted(os.listdir(f"{G['OUT']}/results"))); print("DRIVE31 DONE", flush=True)
