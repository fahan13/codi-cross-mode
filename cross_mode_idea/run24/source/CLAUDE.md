# cross_mode_idea/run24/source

Last updated: 2026-12-22
Protect: frozen

## Purpose
Code, items, tests and notebook builder for run 24 (../DESIGN24.md).

## Status
Frozen 2026-12-21 (../FREEZE.txt). CPU rehearsal, unit tests and tester review pass (local_test_report_24.txt).

## Files
- `items24.json`: 360 + 96 questions with the filed share right of REVERT, script labels, placebo and the 16-token read
- `make_items24.py`: made items24.json from the unpacked run 20d and run 22b results
- `run24.py`: prepare, verify, jobs (one per read and question set; nothing is trained)
- `analysis_x24.py`: table, verdicts, per-fact shares, chart accuracy_vs_cost_24.png
- `facts24.py`: secondary interval over facts and questions (../DESIGN24_addendum.md), run on the results afterwards
- `recheck24.py`: own-code recheck of the results from the raw answers
- `build_nb24.py`: builds ../run24_runner.ipynb (`python build_nb24.py ../../run10b/xmode10b_completion.ipynb . ..`)
- `drive24.py`: local CPU rehearsal of the notebook with a tiny model; `test_24.py`: verdict cases, prompts, filed shares
- `local_test_report_24.txt`: what was tested and the results
- Byte copies of ../../run20d/source (do not edit): `sheet20.json`, `sheet20d_cand.json`, `bank20.py`, `bank20b.py`, `analysis_x20.py`, `analysis_x20b.py`, `analysis_x20dp.py`, `check20b.py`, `qmodel.py`, `run20b.py`, `pilot20d.py`, `ext20d.py`, `make_tiny20.py`

## Rules
- Files in run24.FROZEN24 never change after the freeze.
