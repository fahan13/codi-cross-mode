# cross_mode_idea/run27/source

Last updated: 2026-12-23
Protect: frozen

## Purpose
Code of run 27 (../DESIGN27.md).

## Status
Frozen 2026-12-22 (../FREEZE.txt). Local CPU tests pass (local_test_report_27.txt).

## Files
- `run27.py`: prepare, verify, jobs (own answers of the untouched model, own-words reads, training of NALL, one job per read), order and time plan
- `analysis_x27.py`: scoring, verdicts, report, chart
- `make_data27.py`: packs `data27.b64` (cleaner labels, dose pool labels, thinking traces, filed answers scored 0/1) from the results of runs 23, 25 and 26
- `build_nb27.py`: builds ../run27_runner.ipynb (`python build_nb27.py ../../run10b/xmode10b_completion.ipynb . ..`)
- `drive27.py`: local CPU rehearsal of the notebook; `test_27.py`: checks of rules, analysis and training; `local_test_report_27.txt`: their output
- `recheck27.py`: recount from the raw answers with separate code (added after the run)
- Byte copies of ../../run26/source (do not edit): `sheet20.json`, `bank20.py`, `bank20b.py`, `bank22.py`, `bank22b.py`, `bank23.py`, `analysis_x20.py`, `check20b.py`, `pilot20d.py`, `qmodel.py`,
  `run20b.py`, `run22.py`, `run22b.py`, `run23.py`, `run26.py`, `reads26.py`, `analysis_x26.py`, `make_tiny20.py`, `ifeval_instructions.py`, `ifeval_instructions_registry.py`, `ifeval_instructions_util.py`

## Rules
- `data27.b64` is rebuilt only with make_data27.py; a rebuilt file means a new freeze.
