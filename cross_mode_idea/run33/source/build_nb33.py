# build_nb33.py — assemble ../run33_runner.ipynb (../DESIGN33.md) from run 30's cells: same workers, resume and packaging; new are the attached adapters. All frozen files travel packed in one cell
# (Kaggle's 1 MB page limit); the frozen hash, checked in cell 3, covers them.
#   python build_nb33.py <run10b/xmode10b_completion.ipynb> <run33/source> <run33 dir>
import ast, base64, json, lzma, os, sys
src_nb, code, rdir = sys.argv[1:4]; sys.path.insert(0, code); root = os.path.join(code, "..", "..")
nb = json.load(open(src_nb)); text = lambda c: "".join(c["source"])
code_cell = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(keepends=True))
import run33 as R
for n in R.R30.FROZEN30:
    assert open(os.path.join(code, n)).read() == open(os.path.join(root, "run30", "source", n)).read(), f"{n} differs from run 30's"
FREEZE = R.freeze_hash(code); assert "REVIEW" + "TEXT" not in open(os.path.join(rdir, "DESIGN33.md")).read(), "the design is not finished"
OLD = {t.id: ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(root, "run30", "source", "build_nb30.py")).read()).body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) for t in n.targets if isinstance(t, ast.Name)}


def change(s, *pairs):
    for a, b in pairs:
        assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    return s


HEAD = f"""# Run 33: the combined version at run 30's cut
No training. The saved adapters of run 32 (the combined version) are cut to their 4 strongest directions, as in run 30, and read on the damage tests that were not read at that cut, on 240 fresh glucose and calcium questions, and against a baseline without training: the untouched model reads the order, a calculator does the rest. Rules: `DESIGN33.md` (frozen files' hash `{FREEZE[:16]}...`).

**Before you run** (easiest on the Kaggle account that holds run 32's finished notebook, the only place with the trained models):
1. **File -> Import Notebook**: this file.
2. **Add Input -> Your Work -> Notebooks**: add the finished **run 32 notebook** (its output holds `run32/adapters/C_s201.pt`). On another account its owner has to share it first.
3. If you can reach it, also add run 30's finished notebook (`run30/adapters/NWIDE_s201.pt`). Without it only the comparison with run 30 on the fresh glucose and calcium questions is missing.
4. Accelerator **GPU T4 x2**, Internet **ON**. Set `HOURS_I_HAVE` in the first code cell to the GPU hours left this week (7 or more for the full verdict; 5.5 is the least).
5. **Save Version -> Save & Run All (Commit)**. You can close the browser. Expect about 7 hours, the first 6 for the verdict. If one of the combined version's three adapters is missing, it stops within minutes and says which.

**Send back:** `run33_results.zip` from the version's Output tab. Do not delete run 32's version: it holds the only copy of the adapters.
"""
swap = lambda s: s.replace("run30", "run33").replace("run 30", "run 33").replace("FREEZE_30", "FREEZE_33").replace("freeze30", "freeze33").replace("items30", "items33").replace("analysis_x30", "analysis_x33")
C1 = change(swap(OLD["CELL1"]), ("assert SESSION_H >= 4.5, \"STOP: under 5 hours no seed may finish; wait for the weekly reset\"", "assert SESSION_H >= 5.2, \"STOP: under 5.5 hours the verdict may not finish; wait for the weekly reset\""),
            ("(only if it ran the same frozen files); skipped jobs are run now, and a seed whose adapter is gone starts over", "(only if it ran the same frozen files); skipped jobs are run now"),
            ("if not r.get(\"skipped\") and (r[\"job\"].startswith((\"GEN\", \"UFREE\", \"UNITT__U\")) or os.path.exists(f\"{PREV[0]}/adapters/{r['job'].split('__')[-1]}.pt\")):", "if not r.get(\"skipped\"):"),
            ("    for sub in (\"own\", \"adapters\"):\n        if os.path.isdir(f\"{PREV[0]}/{sub}\"):\n            shutil.copytree(f\"{PREV[0]}/{sub}\", f\"{OUT}/{sub}\", dirs_exist_ok=True)\n", "")).replace("__FREEZE__", FREEZE)
pin = [text(c) for c in nb["cells"] if text(c).startswith("# CELL 2")]; assert len(pin) == 1
C2 = change(pin[0], ('if ver("transformers") != "4.52.4"', 'subprocess.run(f"{sys.executable} -m pip uninstall -q -y torchao", shell=True)      # an old torchao on Kaggle stops peft from loading\nif ver("transformers") != "4.52.4"'))
C3 = change(swap(OLD["CELL3"]).replace("import run33 as R\n", "import run33 as M33\n").replace("R.freeze_hash", "M33.freeze_hash").replace("R.CFG", "M33.CFG").replace("R.R27", "M33.R27"),
            ("one GPU is too slow for one night", "one GPU takes twice as long"),
            ('step("verify")\n', '''step("verify")
if PREV:      # finished jobs of an earlier version count only for the same adapters
    a, b = (json.load(open(f"{d}/adapters_sha.json")) for d in (PREV[0], OUT)); assert all(a[n] == b[n] for n in set(a) & set(b)), "STOP: the earlier version read other adapters"
'''), ('snapshot_download(CFG["MODEL_ID"]', 'step("attach", "--inp", INP)\nsnapshot_download(CFG["MODEL_ID"]'))
C4 = swap(OLD["CELL4"]); C6 = change(OLD["CELL6"], ("(the trained adapters stay in the output folder, not in the zip)", ""))
C5 = """# CELL 5 — the table and verdicts (send me the zip from cell 6)
r = subprocess.run([sys.executable, f"{OUT}/analysis_x33.py", "--out", OUT], capture_output=True, text=True)
print(r.stdout); print(r.stderr[-3000:] if r.returncode else "")
"""
PACK = {n: open(os.path.join(code, n)).read() for n in R.FROZEN33}; blob = base64.b85encode(lzma.compress(json.dumps(PACK).encode(), preset=9)).decode(); assert '"""' not in blob
CP = "# the frozen files, packed (all of them are in the repo, cross_mode_idea/run33/source; cell 3 checks the hash)\nimport base64, lzma\nPACKED = r\"\"\"\n" + "\n".join(blob[i:i + 4000] for i in range(0, len(blob), 4000)) + "\n\"\"\"\n" + 'for n, t in json.loads(lzma.decompress(base64.b85decode(PACKED.replace("\\n", "")))).items():\n    open(f"{OUT}/{n}", "w").write(t)\n'
cells = [dict(cell_type="markdown", metadata={}, source=HEAD.splitlines(keepends=True))] + [code_cell(c) for c in (C1, C2, CP, "%%writefile {OUT}/DESIGN33.md\n" + open(os.path.join(rdir, "DESIGN33.md")).read(), C3, C4, C5, C6)]
out = os.path.join(rdir, "run33_runner.ipynb"); json.dump(dict(nb, cells=cells), open(out, "w"), indent=1, ensure_ascii=False); mb = os.path.getsize(out) / 1e6
print("wrote", out, len(cells), "cells", round(mb, 3), "MB | freeze", FREEZE); assert mb < 1.0, "too large for Kaggle"
