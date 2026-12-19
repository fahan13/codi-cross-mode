# cross_mode_idea/run16/source

Last updated: 2026-12-19

## Purpose
Code of run16: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run16 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x16.py`: pre-registered analysis of run 16 (rules in DESIGN16.md). The output folder holds run 16's results, run 15a's
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb16.py`: assemble xmode16_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are copied
- `drive16.py`: local CPU test of runner 16. Executes the notebook's own cells in order (cell 2, the library pin, is skipped; %%writefile
- `edit15.py`: same as run15/source/edit15.py (byte-identical copy)
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states16.py`: LoRA states of the tiny stand-in model, in place of run 15a's FSB / FSF states (and run 12's A4U / A5U, run 14's A4UB, which the input check needs) (l...
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `recheck16.py`: independent recomputation of run 16's headline numbers from the raw per-question files (own code; it does
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `test_analysis16.py`: the analysis rules on made-up run-16 results with known answers, built from run 15a's REAL result files:
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: same as run15/source/xmode15.py (byte-identical copy)
- `xmode16.py`: runner 16: two-step repair of a wrong fact that both modes hold. Step 1 = run 15a's bare-fact models (FSB, FSF:

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
