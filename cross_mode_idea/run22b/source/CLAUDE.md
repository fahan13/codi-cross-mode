# cross_mode_idea/run22b/source

Last updated: 2026-12-21
Protect: frozen

## Purpose
Code, held-out notes, tests and notebook builder for run 22b (../DESIGN22b.md).

## Status
Frozen 2026-12-21 (../FREEZE.txt). CPU tests pass (local_test_report.txt). Run done 2026-12-21; recheck22b.py added after.

## Files
- `notes22b.json`: the 96 frozen held-out notes (fields per note; answers computed by bank22b.py)
- `bank22b.py`: loads and checks the notes, builds their eval items (golds and confusion targets from the frozen sheet)
- `run22b.py`: prepare (reuse run 22 v2's items and labels, add notes), verify, jobs (4 inference arms + 4 retrained arms x 3 seeds, all timed)
- `analysis_x22b.py`: the one table (accuracy + seconds and tokens per answer + batch + training minutes), H1/H2, chart baselines_22b.png
- `build_nb22b.py`: builds ../run22b_runner.ipynb (`python build_nb22b.py ../../run10b/xmode10b_completion.ipynb . ../../run22/source ..`)
- `drive22b.py`: local CPU rehearsal of the notebook with a tiny model; `test_22b.py`: verdicts on made-up arms
- `local_test_report.txt`: what was tested and the results
- `recheck22b.py`: own-code recheck from the raw rows (added after the run; not frozen)
- Byte copies of ../../run22/source (do not edit): `sheet20.json`, `bank20.py`, `bank20b.py`, `bank22.py`, `analysis_x20.py`, `analysis_x20b.py`, `analysis_x20dp.py`, `analysis_x22.py`, `check20b.py`, `qmodel.py`, `run20b.py`, `run22.py`, `pilot20d.py`, `make_tiny20.py`

## Rules
- Frozen files (run22b.FROZEN22B) never change after FREEZE.txt; tests and drive scripts may be added.
