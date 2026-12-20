# cross_mode_idea/run20b/source

Last updated: 2026-12-20

## Purpose
Code of run 20b (phase 2 of the natural dose-fault audit): items, checker, jobs, analysis, notebook builder, local tests. Rules: ../DESIGN20b.md.

## Status
FROZEN 2026-12-19 (../FREEZE.txt) after the G-build tester (workflow/tasks/2026-12-19-natural-dose-audit/tester-20b.md); local tests pass.
Re-frozen 2026-12-20 after a Kaggle checker crash (../FREEZE_correction_2026-12-20.txt): safe arithmetic in check20b, stored labels re-checked in verify.

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`: byte copies of run 20's frozen files (sheet, screen bank, screen analysis, model wrapper)
- `bank20b.py`: phase-2 items from number tuples split TRAIN/EVAL (held out by numbers), new bare phrasings, the sheet as sentences, needs(q)
- `check20b.py`: the decimal-aware label checker (R1 unit, R2 written steps hold, R3 answer in the working, R4 sheet value used); unit(); _calc = safe arithmetic (no eval)
- `run20b.py`: prepare (re-analyse the screen's raw rows -> facts, routes; make items), verify, run (job queue: U, LAB, S1, PLAC, TOOL, UNF)
- `analysis_x20b.py`: pre-registered measures (floor min(U, PLAC), F, recovery, damage), clustered bootstrap, verdict, readings, report
- `build_nb20b.py`: assembles ../run20b_runner.ipynb (pin cell copied from run 10b's completion notebook)
- `drive20b.py`: local CPU test: runs the notebook's own cells with a tiny model, a made-up screen and made-up GSM8K (smoke, two workers, resume)
- `make_tiny20.py`: same as run20/source/make_tiny20.py (tiny random Qwen3-layout model for drive20b.py)
- `test_20b.py`: made-up screen -> prepare; made-up results -> verdicts incl. run 19's negative tests (no model)
- `test_jobs20b.py`: every job with a fake model of known answers (what each arm trains on, step-1 path); needs test_20b.py's work dir
- `test_tester20b.py`: G-build tester's cases (per-seed floor, missing seed, bool parts); written before the fixes, its part (b) now stops at NOT ASSESSABLE as intended
- `test_check_crash20b.py`: crash shapes, all real screen traces (same value as the old eval), 20k fuzz strings; never raises
- `recheck20b.py`: G-build tester's OWN recheck of the analysis from raw results (no bootstrap); prints both sides
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in run20b.FROZEN change only by a dated ../FREEZE_correction_*.txt with its DESIGN20b note.
- Commands: python build_nb20b.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN20b.md .. ; test_20b.py / test_jobs20b.py <work dir>; drive20b.py <nb> <work> <tiny model> <test_20b work> smoke [resume]
