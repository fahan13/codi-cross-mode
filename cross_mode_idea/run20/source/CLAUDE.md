# cross_mode_idea/run20/source

Last updated: 2026-12-19

## Purpose
Code of run 20 (natural dose/unit fault screen of the untouched Qwen3-1.7B): the frozen sheet, the question-bank maker, the
screen engine, the pre-registered analysis, the notebook builder and the local tests. Rules: ../DESIGN20.md.

## Status
FROZEN 2026-12-19 (../FREEZE.txt) after the G-build tester swarm; re-frozen ~19:45Z after the MedCalc category fix in screen20.py; local CPU stand-in run passes end to end.

## Files
- `sheet20.json`: the frozen dose/unit sheet (18 facts: 2 controls, mg>mcg, kg>lb, 5 lab SI factors, 9 CDC 2022 MME factors; sources, also-right values, CDC 2016 stale values)
- `bank20.py`: builds the question bank (5 bare + 20 applied items per fact, gold = mult x v^pow, pre-registered confusion targets, separation checks); deterministic, seed 20
- `bank20.json`: the bank as built by bank20.py (450 items; for reading; the notebook rebuilds it and checks the hash)
- `screen20.py`: the screen engine: frozen files' hash, MedCalc-Bench v1.2 row selection, THINK / FAST (prefilled) / FREE generation per worker, raw text out
- `analysis_x20.py`: pre-registered analysis: parser, classes (right / hit / wrong / none / other-unit), per-fact rules, verdict, MedCalc side table
- `qmodel.py`: same as run10b/source/qmodel.py (byte-identical copy)
- `build_nb20.py`: assembles ../screen20_runner.ipynb (pin cell copied from run 10b's completion notebook)
- `drive20.py`: local CPU test: runs the notebook's own cells with a tiny stand-in model and a made-up MedCalc CSV (smoke or full)
- `make_tiny20.py`: tiny random Qwen3-layout model + home-made tokenizer for drive20.py (from run11 make_tiny.py)
- `test_g_build_bank.py`: G-build tester-2 check of sheet + bank from own code (golds from question text, units, targets, separation, hash, wording); its FAIL lines were the reported findings (7 left after the fixes are its old expectations: new methadone stale rule, 18.015 from Merck)
- `local_test_report.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `recheck20.py`: NEW after the results (not frozen): own-code recheck from the raw rows; writes ../recheck_from_raw_files.txt
- `test_analysis20.py`: made-up cases with known answers for the parser, classes, rules and verdict (31 checks)
- `test_g_build_analysis.py`: G-build tester-1's own cases (57 checks, prints PASS/FAIL; 12 FAIL on the first build, 3 left after the fixes, all intended design choices (restated answers are read, rounding rule tightened); see workflow/tasks/2026-12-19-natural-dose-audit/tester-1.md)

## Rules
- Files listed in screen20.FROZEN (sheet20.json, bank20.py, screen20.py, analysis_x20.py, qmodel.py) never change after FREEZE.txt.
