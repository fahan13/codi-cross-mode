# cross_mode_idea/run9/source

Last updated: 2026-12-19

## Purpose
Code of run9: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run9 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x9.py`: pre-registered analysis for runner 9 (rules in DESIGN9.md, fixed before any runner-9 data).
- `build_nb9.py`: assemble xmode9_runner.ipynb. Engine cells (runs 1-6) are copied VERBATIM from the runner-8 notebook.
- `drive9.py`: local CPU test of runner 9 (GPT-2 stands in for the bigger model). It executes the notebook's own cells in order (cell 2,
- `local_test_report_gpt2_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `recheck9.py`: independent recomputation of run 9's headline numbers from the raw per-problem files (no project code imported)
- `xmode9.py`: runner 9 for the CODI cross-mode study: repair on errors nobody planted (CODI LLaMA-3.2-1B, untouched).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
