# cross_mode_idea/run21c/source

Last updated: 2026-12-20

## Purpose
Code of run 21c (head-to-head: script labels vs REVERT). Rules: ../DESIGN21c.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `run21c.py`: prepare (copy run 20b's items, labels, step-1 states and arms; select MedCalc MME rows), verify, run (run 20b's worker with jobs UMC, KEY_s*, TOOL_s*)
- `analysis_x21c.py`: head-to-head table, chart (head_to_head_21c.png), REVERT - script comparison with clustered bootstrap, TOOL retrain check
- `build_nb21c.py`: assembles ../run21c_runner.ipynb (derived from run 21b's builder; cells 4 and 6 from run 20b's)
- `drive21c.py`: local CPU test: runs the notebook's own cells with a finished run-20b output and small MedCalc csv files (env MC_TEST, MC_TRAIN); resume
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `test_21c.py`: verdicts and table on made-up arms (MATCHES, SCRIPT BETTER, REVERT BETTER, NOT ASSESSABLE), chart draws
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in run21c.FROZEN21C never change after ../FREEZE.txt.
- Commands: python build_nb21c.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN21c.md .. ; python test_21c.py <test_20b work dir>/out/items20b.json <work>; MC_TEST=.. MC_TRAIN=.. python drive21c.py ../run21c_runner.ipynb <work> <run20b smoke output> [resume]
