# cross_mode_idea/run22/source

Last updated: 2026-12-20

## Purpose
Code of run 22 (format test: frozen script labels vs REVERT on dose-question formats the script was not written for).
Rules: ../DESIGN22.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `bank22.py`: the four question formats (A, Q, W, C), held-out split by number tuple, and the frozen script (script_label)
- `run22.py`: prepare (copy run 20b's step-1 states; make items; score the script on the pools), verify, run (run 20b's worker with jobs U, LAB22_s*, TOOL_s*, SCRIPT_s*, ORACLE_s*, PLAC_s*)
- `analysis_x22.py`: per-format table, chart (format_test_22.png), pre-registered verdict with clustered bootstrap
- `build_nb22.py`: assembles ../run22_runner.ipynb (derived from run 21c's builder; cells 4 and 6 from run 20b's)
- `drive22.py`: local CPU test: runs the notebook's own cells with a finished run-20b output (its gsm/ stands in for the download); resume
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `test_22.py`: verdicts and table on made-up arms (REACHES, NO GAIN, MOOT, NOT ASSESSABLE), chart draws
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in run22.FROZEN22 never change after ../FREEZE.txt.
- Commands: python build_nb22.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN22.md .. ; python drive22.py ../run22_runner.ipynb <work> <run20b smoke output> [resume]; python test_22.py <work>/run22/items22.json <work2>
