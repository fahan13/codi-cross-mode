# cross_mode_idea/run15/source

Last updated: 2026-12-19

## Purpose
Code of run15: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run15 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x15.py`: pre-registered analysis of runs 15a and 15b (rules in DESIGN15.md). Reads one or both output folders
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb15.py`: assemble xmode15a_runner.ipynb and xmode15b_runner.ipynb (same engine, PART a / b). The engine cells (codi_v2 ... xmode10b, analysis_x, the library pi...
- `drive15.py`: local CPU test of runners 15a and 15b. Executes the notebook's own cells in order (cell 2, the library pin, is skipped;
- `edit15.py`: run 15b's weight edit: ROME's rank-one update of one MLP output matrix (the single-layer core of MEMIT),
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states15.py`: LoRA states of the tiny stand-in model, in place of run 12's A4U and run 14's A4UB / XLB states (local code test only)
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `offline15b_local.py`: post hoc reading of run 15b (not pre-registered). Usage: python3 offline15b_local.py <unpacked 15b folder>
- `recheck15a.py`: independent recomputation of run 15a's headline numbers from the raw per-question files (own code; it
- `recheck15b.py`: independent recomputation of run 15b's headline numbers from the raw per-question files (own code; it
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `test_analysis15.py`: the analysis rules on made-up run-15 results with known answers, built from run 14's REAL result files:
- `test_edit15.py`: the rank-one edit on the tiny stand-in (CPU). Checks: (1) the optimisation lowers the target NLL when the
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: runners 15a and 15b: repair a wrong fact that BOTH modes hold, from the user's domain spec (15a: spec-prompted

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
