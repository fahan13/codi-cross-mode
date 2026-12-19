# cross_mode_idea/run13/source

Last updated: 2026-12-19

## Purpose
Code of run13: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run13 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x12b_lite.py`: the hierarchical bootstrap of run 12b's analysis (seeds, then items), copied so run 13 does not need run 12b's files
- `analysis_x13.py`: pre-registered analysis for runner 13 (rules in DESIGN13.md, fixed before any runner-13 data).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb13.py`: assemble xmode13_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
- `drive13.py`: local CPU test of runner 13. Executes the notebook's own cells in order (cell 2, the library pin, is skipped;
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states13.py`: LoRA states of the tiny stand-in model, in place of run 12's A4U / A5U states (local code test only)
- `offline13_by_conversion.py`: POST HOC (not pre-registered): run 13's fault left and right answers split by conversion class
- `recheck13.py`: independent recheck of run 13 from the raw result files (no code shared with analysis_x13.py).
- `selffact13.py`: the self-fact checker (FB): no outside facts. Ask the model itself the bare unit facts ("How many minutes are
- `test_analysis13.py`: the analysis rules on made-up results with known answers (no model). Uses run 12's real data files.
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: runner 13: run 12's fast-mode repair of the unit slip (fault U, Qwen3-1.7B), with its self-made labels filtered

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
