# cross_mode_idea/run12/source

Last updated: 2026-12-19

## Purpose
Code of run12: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run12 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x12.py`: pre-registered analysis for runner 12 (rules in DESIGN12.md, fixed before any runner-12 data).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb12.py`: assemble xmode12_runner.ipynb.
- `drive12.py`: local CPU test of runner 12.
- `judge12.py`: runner 12's second checker: a small language model that reads the thinking trace one step at a time and says whether the step is wrong.
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `offline12_fact_table.py`: Offline estimate: a generic unit-fact checker on run 12 saved thinking traces.
- `recheck12.py`: recompute runner 12's headline point estimates from the raw per-question rows, independently of analysis_x12.py (no shared code), plus a descriptive count of how the fault shows in the thinking text (post hoc).
- `test_engine12.py`: runs every runner-12 job in one process with a FAKE generator in place of Qwen3 (it writes the reference working as sentences: the faulty model's thinking carries the fault on ...
- `xmode12.py`: runner 12 (Qwen3-1.7B): a planted fault that a calculator cannot see, checked by a small judge model.

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
