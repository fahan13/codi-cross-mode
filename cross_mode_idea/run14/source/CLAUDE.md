# cross_mode_idea/run14/source

Last updated: 2026-12-19

## Purpose
Code of run14: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run14 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x14.py`: pre-registered analysis for runner 14 (rules in DESIGN14.md, fixed before any runner-14 data).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb14.py`: assemble xmode14_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
- `drive14.py`: local CPU test of runner 14. Executes the notebook's own cells in order (cell 2, the library pin, is skipped;
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states14.py`: LoRA states of the tiny stand-in model, in place of run 12 A4U / A5U states (local code test only)
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `offline14_by12_kind.py`: post hoc: fault left on by-12 probe questions, split by the kind of conversion (keyword guess).
- `recheck14.py`: independent recheck of run 14 from the raw result files (no code shared with analysis_x14.py).
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `test_analysis14.py`: the analysis rules on made-up results with known answers (no model). Uses run 12's real data files.
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: runner 14: does the label-free repair fail when the thinking mode ALSO holds the wrong fact?

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
