# cross_mode_idea/run19/source

Last updated: 2026-12-19

## Purpose
Code of run19: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
FROZEN: do not edit anything in source/, DESIGN19.md or the notebook. Files covered by FREEZE.txt must keep their hash.

## Files
- `analysis_x19.py`: the pre-registered analysis of runner 19 (G3b, the blind test re-run). Rules in DESIGN19.md.
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb19.py`: build_nb19.py (copy of build_nb18.py for runner 19 / G3b) — assemble xmode19_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the lib...
- `candidates18.json`: same as run18/source/candidates18.json (byte-identical copy)
- `drive19.py`: local CPU test of runner 19 (header still says runner 18: copied from drive18): runs the notebook's own cells with a tiny stand-in model and fake beacon
- `edit15.py`: same as run15/source/edit15.py (byte-identical copy)
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `revert.py`: same as run18/source/revert.py (byte-identical copy)
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `spec_official18.json`: same as run18/source/spec_official18.json (byte-identical copy)
- `spec_units24.json`: same as run17/spec_units24.json (byte-identical copy)
- `templates18.py`: same as run18/source/templates18.py (byte-identical copy)
- `xmode11.py`: same as run11/source/xmode11.py (byte-identical copy)
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: same as run15/source/xmode15.py (byte-identical copy)
- `xmode19.py`: runner 19 (G3b, the blind test re-run after run 18 came back NOT TESTABLE): the same frozen REVERT tool (revert.py, with

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
