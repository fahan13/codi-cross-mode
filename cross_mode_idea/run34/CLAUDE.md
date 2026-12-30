# cross_mode_idea/run34

Last updated: 2026-12-30

## Purpose
Would have read run 30 (the main version) on 320 glucose and calcium questions and 192 tablet questions written by another contributor. No training.

## Status
STOPPED 2026-12-27 before review and freeze: no time for more runs. Never run on a GPU, no results. So run 30 has not been read on these questions; state that as a limit.

## Before anyone runs it
Fix the failing check in `source/test_34.py` (count of tablet patterns shared with run 30's own test) and the sentence it tests in `DESIGN34.md`, have critic and tester review it, rebuild the notebook, freeze.

## Files
- `DESIGN34.md`: draft rules (row C19 added 2026-12-30)
- `run34_runner.ipynb`: draft notebook, built before the design's last edits; rehearsed on CPU with a tiny random model only
- `source/run34.py` (jobs), `source/analysis_x34.py` (rules, report), `source/data34.json` (questions, filed right/wrong) made by `source/make_data34.py`, `source/build_nb34.py`, `source/test_34.py`, `source/drive34.py` (CPU rehearsal). Shared code comes from `../run33/source`
