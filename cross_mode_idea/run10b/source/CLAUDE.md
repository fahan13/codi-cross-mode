# cross_mode_idea/run10b/source

Last updated: 2026-12-19

## Purpose
Code of run10b: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run10b (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x10b.py`: pre-registered analysis for runner 10b (rules in DESIGN10b.md, fixed before any runner-10b data).
- `arith.py`: same as run10/source/arith.py (byte-identical copy)
- `arith2.py`: read and check the arithmetic in free-text reasoning (runner 10). Pure Python, no model.
- `build_nb10b.py`: assemble xmode10b_runner.ipynb. Engine cells shared with runs 1-10 (and arith.py) are copied VERBATIM
- `build_nb10b_completion.py`: make xmode10b_completion.ipynb from xmode10b_runner.ipynb. Only the header and CELL 1 change:
- `drive10b.py`: local CPU test of runner 10b (Qwen3-0.6B stands in for Qwen3-1.7B). Executes the notebook's own cells in order (cell 2,
- `local_test_report.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `offline10b_check.py`: run 10b, offline: does a corrected arithmetic reader cut the check's false alarms on Qwen3?
- `offline10b_labels.py`: run 10b, offline: why the fast-mode fix (SC) was weak on seed 72, and would the locked
- `qmodel.py`: a hybrid thinking model (Qwen3) with one LoRA adapter, for runners 10 and 10b.
- `recheck10b.py`: independent recheck of runner 10b from the raw per-question rows (does not import the runner's code).
- `xmode10b.py`: runner 10b: runner 10 repeated with the thinking mode kept intact (Qwen3-1.7B, think / no-think).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
