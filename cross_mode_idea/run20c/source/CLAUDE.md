# cross_mode_idea/run20c/source

Last updated: 2026-12-20

## Purpose
Code of run 20c (REVERT with FIX A + FIX B, gated on run 21c's answer-key arm). Rules: ../DESIGN20c.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `run20c.py`: check20c (r5), step1_job with worked step-1 traces (FIX A), gate on run 21c's KEY arm, prepare / verify / run (run 20b's worker)
- `analysis_x20c.py`: primary = run 20b's analysis unchanged; secondaries S1 learnable F, S2 checker test, S3 did the fixes work
- `build_nb20c.py`: assembles ../run20c_runner.ipynb (derived from run 22's builder; cells 4 and 6 from run 20b's)
- `drive20c.py`: local CPU test: runs the notebook's own cells with a finished run-21c output folder and GSM parquet files
- `test_gate20c.py`: the gate on made-up 21c folders built from real run-20b results (reproduces 20b's TOOL F)
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `diag/`: the post hoc diagnosis scripts behind ../diagnosis_20b_post_hoc.txt (paths point at /tmp copies of the 20b zip)
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in run20c.FROZEN20C never change after ../FREEZE.txt.
- Commands: python build_nb20c.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN20c.md .. ; python test_gate20c.py <unpacked run20b results> <work>; python drive20c.py ../run20c_runner.ipynb <work> <run21c output> <gsm dir> [force] [resume]
