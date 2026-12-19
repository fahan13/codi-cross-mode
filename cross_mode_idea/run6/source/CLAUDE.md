# cross_mode_idea/run6/source

Last updated: 2026-12-19

## Purpose
Code of run6: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run6 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x6.py`: pre-registered analysis for runner 6 (rules in DESIGN6.md, fixed before any runner-6 data).
- `build_nb6.py`: assemble xmode6_runner.ipynb.
- `guard.py`: guarded hidden mode", nothing planted and no answer key: trust the silent answer only when the written working adds up AND the written answer agrees with it.
- `natural.py`: natural faults: the untouched base model (A0) and the clean control (A5).
- `natural2.py`: where could the written mode teach the hidden mode on natural errors?
- `recheck6.py`: independent recomputation of run 6's headline numbers from the raw per-problem files
- `symexec.py`: Offline test of a label-free idea: let the CALCULATOR finish the job.
- `xmode6.py`: runner 6 for the CODI cross-mode study: a better label-free fix on the bigger model (CODI LLaMA-3.2-1B).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
