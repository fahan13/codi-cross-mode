# cross_mode_idea/run18/source

Last updated: 2026-12-19

## Purpose
Code of run18: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen: nothing listed in FREEZE.txt may change.

## Files
- `analysis_x18.py`: the pre-registered analysis of runner 18 (G3, the blind test). Rules in DESIGN18.md.
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb18.py`: assemble xmode18_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) and the
- `candidates18.json`: wrong value: power of ten -> x10; 2-50 -> 10; 51-500 -> 100; above 500 -> 1000
- `drive18.py`: local CPU test of runner 18. Executes the notebook's own cells in order (cell 2, the library pin, is skipped; %%writefile
- `edit15.py`: same as run15/source/edit15.py (byte-identical copy)
- `factcheck12b.py`: same as run12b/source/factcheck12b.py (byte-identical copy)
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_spec18.py`: writes run 18's two frozen files, before the draw:
- `make_tiny.py`: same as run11/source/make_tiny.py (byte-identical copy)
- `offline_step1_check17.py`: the step-1 check (revert.s1_check, run 18) applied to run 17's saved step-2 labels, to set S1_MAX
- `revert.py`: REVERT (Recognize Errors Via Explicit traces, Repair Them) as one tool with one code path.
- `selffact13.py`: same as run13/source/selffact13.py (byte-identical copy)
- `spec_official18.json`: Facts printed on official reference sheets (NIST HB44 2026 App. C; NIST SP 811; ISO 8601; US Mint). Each entry: unit a, unit b, true values, source.
- `spec_units24.json`: same as run17/spec_units24.json (byte-identical copy)
- `templates18.py`: run 18's question maker: generic word-problem templates for ANY spec entry (unit a = v unit b), written once,
- `xmode11.py`: same as run11/source/xmode11.py (byte-identical copy)
- `xmode12.py`: same as run12/source/xmode12.py (byte-identical copy)
- `xmode13.py`: same as run13/source/xmode13.py (byte-identical copy)
- `xmode14.py`: same as run14/source/xmode14.py (byte-identical copy)
- `xmode15.py`: same as run15/source/xmode15.py (byte-identical copy)
- `xmode18.py`: runner 18 (G3, the blind test): the frozen REVERT tool (revert.py, with the step-1 check) on wrong facts that NOBODY

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
