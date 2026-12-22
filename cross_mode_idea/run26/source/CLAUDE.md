# cross_mode_idea/run26/source

Last updated: 2026-12-22
Protect: frozen

## Purpose
Code of run 26 (../DESIGN26.md).

## Status
Frozen 2026-12-22 (../FREEZE.txt). Local CPU tests pass (local_test_report_26.txt).

## Files
- `reads26.py`: generation with separate thinking and answer budgets, cut answers counted, out-of-memory splits one batch (shared with run 25)
- `run26.py`: prepare, find the adapters, verify, jobs (load or retrain an adapter and check it, then one job per read)
- `analysis_x26.py`: scoring, verdicts, report, chart
- `build_nb26.py`: builds ../run26_runner.ipynb (`python build_nb26.py ../../run10b/xmode10b_completion.ipynb . ..`)
- `drive26.py`: local CPU rehearsal of the notebook; `test_26.py`: scoring and verdict rules on made-up answers
- `recheck26.py`: recount from the raw answers with separate code (added after the run)
- `ifeval_instructions.py`, `ifeval_instructions_registry.py`, `ifeval_instructions_util.py`: the official IFEval checker (Google, Apache-2.0) as in
  lm-evaluation-harness 0.4.9, only the import lines changed
- Byte copies of ../../run23/source (do not edit): `sheet20.json`, `bank20.py`, `bank20b.py`, `bank22.py`, `bank22b.py`, `bank23.py`, `analysis_x20.py`, `check20b.py`,
  `pilot20d.py`, `qmodel.py`, `run20b.py`, `run22.py`, `run22b.py`, `run23.py`, `make_tiny20.py`

## Rules
- reads26.py must not change: run 25 is frozen with a byte copy of it.
