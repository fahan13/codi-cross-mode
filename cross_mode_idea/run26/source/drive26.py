# drive26.py — local CPU test of run26_runner.ipynb: runs the notebook's own cells with a tiny random model and a made-up small run 23
# output (real run 23 items, labels and filed rows; tiny adapters), a made-up MMLU file and a few IFEval prompts.
#   python drive26.py ref <run23v2_results unpacked> <tiny model> <WORK> [no_adapters]    builds WORK/input
#   python drive26.py run <run26_runner.ipynb> <WORK> [resume <earlier run 26 output>]
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if sys.argv[1] == "ref":
    SRC, TINY, WORK = sys.argv[2:5]; shutil.rmtree(WORK, ignore_errors=True); R = f"{WORK}/input/v23/run23v2"
    os.makedirs(R + "/results"); shutil.copytree(SRC + "/labels", R + "/labels"); shutil.copy(SRC + "/items23.json", R)
    c = json.load(open(SRC + "/config.json")); c.update(SMOKE=True, MODEL_ID=TINY, MODEL_REV="local000", NOTES_STEPS=4, LORA_R=4, LORA_ALPHA=8, THINK_BATCH=4, MAX_TRAIN_TOK=512)
    json.dump(c, open(R + "/config.json", "w"))
    import qmodel as Q, run22b as R22B
    M = Q.QModel(dict(c)); I = json.load(open(R + "/items23.json")); quiet = lambda m: None
    for a in ("NTOOL_s201", "NTOOL_s202", "NTOOL_s203", "NPLAC_s201"):
        r = json.load(open(f"{SRC}/results/{a}.json")); M.reset()
        M.train([M.fast_example(d, 7 + int(a[-1]), hint=False) for d in I["dev"][:8]], 3, int(a[-1]), 1e-2, 4, quiet)
        if a.startswith("NTOOL") and "no_adapters" not in sys.argv:
            M.save_state(f"{R}/adapters/{a}.pt")
        rows, _ = R22B.timed_fast(M, I["confirm"][:6], dict(c, FAST_READ_BATCH=4), quiet)
        json.dump(dict(r, steps=4, rows=[dict(x, set="confirm") for x in rows]), open(f"{R}/results/{a}.json", "w"))
    import pandas as pd
    pd.DataFrame([dict(question=f"Which is {i}?", subject=f"s{i % 3}", choices=[str(i), "2x", "3x", "4x"], answer=i % 4) for i in range(90)]).to_parquet(f"{WORK}/mmlu.parquet")
    ex = [("Write a poem. Do not use any commas.", ["punctuation:no_comma"], [{}]), ("Write 300+ words.", ["length_constraints:number_words"], [{"relation": "at least", "num_words": 300}]),
          ("Answer in all lowercase.", ["change_case:english_lowercase"], [{}]), ("Use 2 placeholders.", ["detectable_content:number_placeholders"], [{"num_placeholders": 2}]), ("Add a title.", ["detectable_format:title"], [{}])]
    open(f"{WORK}/ife.jsonl", "w").write("\n".join(json.dumps(dict(key=k, prompt=p, instruction_id_list=i, kwargs=w)) for k, (p, i, w) in enumerate(ex)))
    print("made", sorted(os.listdir(R)), sorted(os.listdir(R + "/adapters")) if os.path.isdir(R + "/adapters") else "no adapters"); sys.exit()
NB, WORK = sys.argv[2:4]
if sys.argv[4:5] == ["resume"]:
    shutil.rmtree(f"{WORK}/input/vprev", ignore_errors=True)
    shutil.copytree(sys.argv[5], f"{WORK}/input/vprev/run26", ignore=shutil.ignore_patterns("*.py", "__pycache__", "claims", "logs"))
shutil.rmtree(f"{WORK}/run26", ignore_errors=True)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]; G = {"__name__": "__main__"}
import huggingface_hub as H
H.hf_hub_download = lambda repo, file, **k: f"{WORK}/mmlu.parquet" if "mmlu" in repo else f"{WORK}/ife.jsonl"
H.snapshot_download = lambda *a, **k: None
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        c = c.replace('"/kaggle/working/run26"', f'"{WORK}/run26"').replace('INP = "/kaggle/input"', f'INP = "{WORK}/input"'); assert "/kaggle/" not in c
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0; continue
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1]); continue
    elif head.startswith("# CELL 6"):
        c = c.replace('os.path.isdir("/kaggle/working")', "False")
    print(f"----- {head[:70]}", flush=True); exec(c, G)
print("results", len(os.listdir(f"{G['OUT']}/results")), "| DRIVE26 DONE", flush=True)
