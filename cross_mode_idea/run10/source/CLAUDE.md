# cross_mode_idea/run10/source

Last updated: 2026-12-19

## Purpose
Code of run10: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run10 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x10.py`: pre-registered analysis for runner 10 (rules in DESIGN10.md, fixed before any runner-10 data).
- `arith.py`: read and check the arithmetic in free-text reasoning (runner 10). Pure Python, no model.
- `build_nb10.py`: assemble xmode10_runner.ipynb. Engine cells shared with runs 1-9 are copied VERBATIM from the runner-9 notebook.
- `drive10.py`: local CPU test of runner 10 (Qwen3-0.6B stands in for Qwen3-1.7B). Executes the notebook's own cells in order (cell 2,
- `local_test_report_qwen3_0.6b_standin.txt`: Local tests of runner 10 (2026-11-28). Qwen3-0.6B on CPU stands in for Qwen3-1.7B. GPU memory, 16-bit numerics and timing cannot be tested locally;
- `qmodel.py`: a hybrid thinking model (Qwen3) with one LoRA adapter, for runner 10.
- `recheck10.py`: independent recheck of runner 10 from the raw per-question rows (does not import the runner's code).
- `xmode10.py`: runner 10: fault leakage in a mainstream hybrid thinking model (Qwen3-1.7B, think / no-think).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
