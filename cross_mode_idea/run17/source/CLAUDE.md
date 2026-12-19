# cross_mode_idea/run17/source

Last updated: 2026-12-19

## Purpose
Code of run17: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run17 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x17.py`: the pre-registered analysis of runner 17 (G1: the frozen REVERT tool on three known faults).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb17.py`: assemble xmode17_runner.ipynb.
- `drive17.py`: local CPU test of runner 17.
- `edit15.py`: same as run15/source/edit15.py (byte-identical copy)
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_spec17.py`: writes the domain spec file spec_units24.json from the generic 24-entry unit table that runs 12b-16 used (factcheck12b.GENERIC, .U, .WORD and selffact13.NAMES), so that the tool reads its spec from a file.
- `make_states17.py`: LoRA states of the tiny stand-in model, in place of run 12's A4U / A5U, run 14's A4UB and run 10b's A4P / A5P (local code test only) python make_states17.py <fake run-16 output ...
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `recheck17.py`: independent recomputation of run 17's headline numbers from the raw per-question files (own code; it does not import analysis_x17 or revert), plus post hoc looks marked as such.
- `revert.py`: REVERT (Recognize Errors Via Explicit traces, Repair Them) as one tool with one code path.
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `xmode11.py`: same as run11/source/xmode11.py (byte-identical copy)
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: same as run15/source/xmode15.py (byte-identical copy)
- `xmode17.py`: runner 17 (G1): the frozen REVERT tool (revert.py, one code path, spec read from spec_units24.json) on the three faults the project already knows, with fresh training seeds: ...

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
