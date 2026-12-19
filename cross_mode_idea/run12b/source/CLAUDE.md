# cross_mode_idea/run12b/source

Last updated: 2026-12-19

## Purpose
Code of run12b: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run12b (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x12b.py`: runner 12b's report: for each judge, does it flag the faulty thinking traces the calculator misses?
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb12b.py`: assemble xmode12b_runner.ipynb.
- `drive12b.py`: (run 12b) usage: python drive12b.py <xmode12b_runner.ipynb> <empty work dir> [smoke] local test of runner 12b: executes the notebook's own %%writefile cells and the traces cell ...
- `factcheck12b.py`: runner 12b's conversion-fact checker (FC): it knows the TRUE conversion factors, not the fault.
- `judge12.py`: same as run12/source/judge12.py (byte-identical copy)
- `judge12b.py`: run 12b's second reading mode: the judge sees the question and the WHOLE working in one prompt.
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `prepare12b.py`: build run 12b's input (traces12.json.gz) from the attached Kaggle outputs, so the notebook stays small: run 12's output (folder xmode12: data/, results/, labels/) -> A4U, A5U, ...
- `recheck12b.py`: independent recheck of run 12b from the raw score files (no code shared with analysis_x12b.py).
- `traces12.json.gz`: run 12's saved traces as checked by the design (the notebook rebuilds them and compares a content hash)
- `xmode12b.py`: runner 12b: re-score run 12's saved thinking traces with five judges (rules in DESIGN12b.md).

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
