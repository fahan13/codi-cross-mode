# drive20.py — local CPU test of runner 20: executes the notebook's own cells in order (cell 2, the library pin, is replaced by
# N_GPU = 0; %%writefile cells are written out as files) with stand-ins: a tiny random model with Qwen3's layout and a home-made
# tokenizer (Hugging Face is not reachable here) and a made-up MedCalc CSV with the real column names.
#   python drive20.py <screen20_runner.ipynb> <work dir> <tiny model dir> [smoke|full]
# smoke: SMOKE = True (short budgets).  full: SMOKE = False with the real config (all 450 items, full budgets) on the tiny model.
import os, sys, json, shutil, csv, random
NB, WORK, MID = sys.argv[1:4]
MODE = sys.argv[4] if len(sys.argv) > 4 else "smoke"
shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
# made-up MedCalc CSV: 40 dosage rows, 60 lab rows (30 with mmol/L), 10 others; Row Numbers shuffled
rows, r = [], random.Random(0)
cols = ["Row Number", "Calculator ID", "Calculator Name", "Category", "Output Type", "Note ID", "Note Type", "Patient Note", "Question",
        "Relevant Entities", "Ground Truth Answer", "Lower Limit", "Upper Limit", "Ground Truth Explanation"]
for i in range(110):
    cat = "dosage" if i < 40 else ("lab" if i < 100 else "risk")
    unit = "mmol/L" if (cat == "lab" and i % 2) else ("\u00b5mol/L" if cat == "lab" and i % 7 == 0 else "mg/dL")
    g = r.randint(5, 300)
    rows.append({"Row Number": str(1000 - i), "Calculator ID": "49" if cat == "dosage" else "2", "Calculator Name": "MME Calculator" if cat == "dosage" else "LDL",
                 "Category": "lab test" if cat == "lab" else cat, "Output Type": "decimal", "Note ID": str(i), "Note Type": "Extracted",
                 "Patient Note": f"Patient {i} takes OxyCODONE 10 mg twice a day. Glucose 7 {unit}.", "Question": "What is the patient's daily MME?",
                 "Relevant Entities": json.dumps({"glucose": [7, unit]}, ensure_ascii=False), "Ground Truth Answer": str(g),
                 "Lower Limit": str(g * 0.95), "Upper Limit": str(g * 1.05), "Ground Truth Explanation": "Buprenorphine: MME conversion factor = 10; FentaNYL buccal 0.13"})
    if i == 3:
        rows[-1]["Patient Note"] += " She also uses buprenorphine."
CSV = os.path.join(WORK, "fake_medcalc.csv")
with open(CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
nb = json.load(open(NB)); cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
G = {"__name__": "__main__"}
for c in cells:
    head = c.split("\n")[0]
    if head.startswith("# CELL 1"):
        assert c.count('"/kaggle/working/screen20') == 2
        c = c.replace('"/kaggle/working/screen20', '"' + f"{WORK}/screen20").replace('"/kaggle/input/**', '"' + f"{WORK}/noinput/**")
        c = c.replace('CFG = json.loads(', f'CFG = (lambda d: dict(d, MODEL_ID="{MID}", LORA_R=8, LORA_ALPHA=16, DTYPE="fp32"))(json.loads(', 1)
        c = c.replace('""")\n', '"""))\n', 1)
        if MODE == "smoke":
            c = c.replace("SMOKE = False", "SMOKE = True")
        exec(c, G)
    elif head.startswith("# CELL 2"):
        G["N_GPU"] = 0
    elif head.startswith("%%writefile {OUT}/"):
        open(os.path.join(G["OUT"], head.split("{OUT}/")[1]), "w").write(c.split("\n", 1)[1])
    else:
        if head.startswith("# CELL 3 "):
            c = c.replace('snapshot_download(CFG["MODEL_ID"]', '(lambda *a, **k: None)(CFG["MODEL_ID"]')
            c = c.replace('p = hf_hub_download(', f'p = (lambda *a, **k: "{CSV}")(')
        if head.startswith("# CELL 6"):
            c = c.replace('os.path.isdir("/kaggle/working")', "False")
        print(f"----- {head[:70]}", flush=True)
        exec(c, G)
OUT = G["OUT"]
mc = json.load(open(f"{OUT}/medcalc_items.json"))
print("medcalc items", len(mc), "| dosage", sum(d["category"] == "dosage" for d in mc), "| off-sheet", sum(d["off_sheet"] for d in mc))
print("row files", sorted(os.listdir(f"{OUT}/rows")))
import zipfile; z = zipfile.ZipFile(G["zb"]).namelist()
print("zip entries", len(z), "| has report:", "report_x20.txt" in z, "| has summary:", "summary_x20.json" in z)
print("DRIVE20 DONE", MODE, flush=True)
