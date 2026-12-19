# cross_mode_idea/run5/source

Last updated: 2026-12-19

## Purpose
Code of run5: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run5 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x5.py`: pre-registered analysis for runner 5 (rules in DESIGN5.md, fixed before any runner-5 data).
- `build_nb5.py`: assemble xmode5_runner.ipynb. Engine cells of runs 1-2 are copied VERBATIM from the runner-4 notebook;
- `recheck5.py`: independent recomputation of run 5's headline numbers from the raw per-problem files, plus a look at WHY the label-free repair is partial
- `xmode4.py`: xmode4.py (runner-5 copy: identical to runner 4's except that the self-check back-propagates one loss at a time)
- `xmode5.py`: runner 5 for the CODI cross-mode study: does it hold on a bigger model (CODI LLaMA-3.2-1B)?

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
