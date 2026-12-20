# cross_mode_idea/run20d/source

Last updated: 2026-12-20

## Purpose
Code of run 20d (pilot now; main run later). Rules: ../DESIGN20d.md.

## Status
Pilot frozen 2026-12-20 (../FREEZE_pilot.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `pilot20d.py`: pilot jobs (U, F0, KEY_b and PLAC_b at 150/600/1200/2400 steps, tutor TG greedy and TS1-4 sampled with the sheet in the prompt), prepare / verify / run on run 20b's worker
- `analysis_x20dp.py`: pilot report and its pre-registered picks (S*, vote or greedy, checker filter or flags, label source, CEILING GO/STOP)
- `build_nb20dp.py`: assembles ../pilot20d_runner.ipynb (cells 4 and 6 from run 20b's builder)
- `drive20dp.py`: local CPU test: runs the notebook's own cells with a run-20b output folder and the tiny model (SMOKE)
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in pilot20d.FROZEN_P never change after ../FREEZE_pilot.txt.
- Commands: python build_nb20dp.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN20d.md .. ; python drive20dp.py ../pilot20d_runner.ipynb <work> <run20b output> <tiny model> ; python analysis_x20dp.py --out <pilot output>
