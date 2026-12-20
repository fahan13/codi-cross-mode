# cross_mode_idea/run21b

Last updated: 2026-12-20

## Purpose
Wrong-sheet arm: run 20b's REVERT pipeline again on the same items and seeds with a sheet whose fast-faulty values are x1.3.
Does the fast mode learn the wrong values (repair follows the sheet) or repair to the truth anyway (training as such)?

## Status
NOT RUN: run 20b gave REPAIR FAILS (2026-12-20), so the gate stops it. FROZEN 2026-12-20 (FREEZE.txt) before any run-20b result. Runs only if run 20b's verdict is REPAIR WORKS (FORCE
overrides, logged). Needs the finished run 20b version attached on Kaggle. About 5-7 GPU-h (guess), 3-4 h wall.

## Files
- `DESIGN21b.md`: pre-registered design (wrong values, gate, arms, measures, verdict, readings, cost)
- `FREEZE.txt`: hash of the frozen files
- `run21b_runner.ipynb`: Kaggle notebook (built by source/build_nb21b.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN21b note.
