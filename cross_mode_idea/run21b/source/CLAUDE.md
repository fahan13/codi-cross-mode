# cross_mode_idea/run21b/source

Last updated: 2026-12-20

## Purpose
Code of run 21b (wrong-sheet arm). Rules: ../DESIGN21b.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `run21b.py`: prepare (copy run 20b's items, L0 labels, LAB and arm results; write the x1.3 sheet), verify (20b-verdict gate, re-check L0 against the wrong sheet), run (run 20b's worker with the sheet and job list swapped: S1, TOOL per seed)
- `analysis_x21b.py`: TRUE / WRONG-SHEET shares per arm (U, PLAC, TOOL from 20b; WS1, WTOOL), verdict, readings, damage
- `build_nb21b.py`: assembles ../run21b_runner.ipynb (pin cell from run 10b; cells 4 and 6 taken from run 20b's builder)
- `drive21b.py`: local CPU test: runs the notebook's own cells with a finished run-20b output attached (gate stop, force, resume)
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `test_21b.py`: wrong sheet reaches step 1 and the checker; job order; verdicts on made-up arms (FOLLOWS, IGNORES, MIXED, NOT ASSESSABLE)
- `local_test_report.txt`: what was tested locally before the freeze

## Rules
- Files in run21b.FROZEN21B never change after ../FREEZE.txt.
- Commands: python build_nb21b.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN21b.md .. ; python test_21b.py <test_20b work dir>/out/items20b.json <work>; python drive21b.py ../run21b_runner.ipynb <work> <run20b smoke output> [force] [resume]
