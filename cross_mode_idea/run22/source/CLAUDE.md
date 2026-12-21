# cross_mode_idea/run22/source

Last updated: 2026-12-21

## Purpose
Code of run 22 (format test: frozen script labels vs REVERT on dose-question formats the script was not written for).
Rules: ../DESIGN22.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); re-frozen 2026-12-21 with new files only (../FREEZE_correction_2026-12-21.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `bank22.py`: the four question formats (A, Q, W, C), held-out split by number tuple, and the frozen script (script_label)
- `run22.py`: prepare (copy run 20b's step-1 states; make items; score the script on the pools), verify, run (run 20b's worker with jobs U, LAB22_s*, TOOL_s*, SCRIPT_s*, ORACLE_s*, PLAC_s*)
- `analysis_x22.py`: per-format table, chart (format_test_22.png), pre-registered verdict with clustered bootstrap
- `build_nb22.py`: assembled the v1 notebook run22_runner.ipynb (removed 2026-12-21, unused after the pilot's CEILING GO; build_nb22v2.py reuses these cells) (derived from run 21c's builder; cells 4 and 6 from run 20b's)
- `drive22.py`: local CPU test: runs the notebook's own cells with a finished run-20b output (its gsm/ stands in for the download); resume
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `test_22.py`: verdicts and table on made-up arms (REACHES, NO GAIN, MOOT, NOT ASSESSABLE), chart draws
- `pilot20d.py`, `analysis_x20dp.py`: byte copies of run 20d's frozen pilot files (the re-freeze re-runs the pilot's picks)
- `run22v2.py`, `analysis_x22v2.py`: the re-freeze (pilot's steps and label source; tutor route starts every arm untouched)
- `build_nb22v2.py`, `drive22v2.py`: its notebook builder (cells from build_nb22.py) and local CPU test (forces picks in the test only)
- `recheck22v2.py`: own-code recheck of v2 from its raw files (written after the results; not pre-registered)
- `local_test_report.txt`, `local_test_report_v2.txt`: what was tested locally before the freeze and the re-freeze

## Rules
- Files in run22.FROZEN22 never change after ../FREEZE.txt; files in run22v2.FROZEN22V2 never change after the 2026-12-21 correction.
- Commands: python build_nb22.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN22.md .. ; python drive22.py ../run22_runner.ipynb <work> <run20b smoke output> [resume]; python test_22.py <work>/run22/items22.json <work2>
