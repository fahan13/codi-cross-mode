# cross_mode_idea/run8/source

Last updated: 2026-12-19

## Purpose
Code of run8: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run8 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x8.py`: pre-registered analysis for runner 8 (rules in DESIGN8.md, fixed before any runner-8 data).
- `build_nb8.py`: assemble xmode8_runner.ipynb. Engine cells (runs 1-7) are copied VERBATIM from the runner-7 completion notebook.
- `drive8.py`: local CPU test of runner 8 (GPT-2 stands in for the bigger model, tiny data). It executes the notebook's own cells in
- `local_test_report_gpt2_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `offline8_where_repair_works.py`: offline, after run 8 (post hoc, descriptive): does the repair work where the calculator could see the fault?
- `recheck8.py`: independent recomputation of run 8's headline numbers from the raw per-problem files (does not import the analysis code)
- `xmode8.py`: runner 8 for the CODI cross-mode study: a fault of a different kind, and check against confidence

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
