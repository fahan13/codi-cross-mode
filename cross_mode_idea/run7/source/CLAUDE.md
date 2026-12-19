# cross_mode_idea/run7/source

Last updated: 2026-12-19

## Purpose
Code of run7: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run7 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x7.py`: pre-registered analysis for runner 7 (rules in DESIGN7.md, fixed before any runner-7 data).
- `build_nb7.py`: assemble xmode7_runner.ipynb.
- `build_nb7b.py`: assemble xmode7b_completion.ipynb: the second session of runner 7 (the three jobs the first session lost to GPU out-of-memory errors).
- `drive7.py`: local CPU test of runner 7 (GPT-2 stands in for the bigger model): downloads, prepare, selfcheck, run, analysis, the notebook's own cell 6
- `drive7b.py`: local CPU test of the completion notebook (GPT-2 stands in for the bigger model).
- `local_test_report_gpt2_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `recheck7.py`: independent recomputation of run 7's headline numbers from the raw per-problem files (does not import the analysis code) python recheck7.py <extracted xmode7 folder>
- `xmode7.py`: runner 7 for the CODI cross-mode study: the confirmation run (CODI LLaMA-3.2-1B, new seeds, nothing reused).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
