# cross_mode_idea/run15/source

Last updated: 2026-12-19

## Purpose
Code of run15: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run15 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x15.py`: pre-registered analysis of runs 15a and 15b (rules in DESIGN15.md).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb15.py`: assemble xmode15a_runner.ipynb and xmode15b_runner.ipynb (same engine, PART a / b).
- `drive15.py`: local CPU test of runners 15a and 15b.
- `edit15.py`: run 15b's weight edit: ROME's rank-one update of one MLP output matrix (the single-layer core of MEMIT), written for a Qwen3 model wrapped by peft (LoRA on every linear layer).
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states15.py`: LoRA states of the tiny stand-in model, in place of run 12's A4U and run 14's A4UB / XLB states (local code test only) python make_states15.py <fake run-14 output dir> <tiny ...
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `offline15b_local.py`: post hoc reading of run 15b (not pre-registered).
- `recheck15a.py`: independent recomputation of run 15a's headline numbers from the raw per-question files (own code; it does not import analysis_x15), plus post hoc looks marked as such.
- `recheck15b.py`: independent recomputation of run 15b's headline numbers from the raw per-question files (own code; it does not import analysis_x15).
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `test_analysis15.py`: the analysis rules on made-up run-15 results with known answers, built from run 14's REAL result files: SPB = run 14's XLB (right-label repair, F 0.80 [0.61, 0.97]) vs PB = run ...
- `test_edit15.py`: the rank-one edit on the tiny stand-in (CPU).
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: runners 15a and 15b: repair a wrong fact that BOTH modes hold, from the user's domain spec (15a: spec-prompted labels, bare-fact examples, placebo) or by a weight edit (15b), and the final compliance test of both modes.

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
