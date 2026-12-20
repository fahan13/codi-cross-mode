# cross_mode_idea/run20c

Last updated: 2026-12-20
Protect: frozen

## Purpose
The one follow-up after run 20b's REPAIR FAILS (20b stays a fail): REVERT with two fixes found in 20b's raw files (step 1
shows the working; checker rule r5 rejects a label that is just the sheet factor), new seeds 204-206 and new eval draws,
run 20b's arms, analysis and bars. Gated on run 21c's answer-key arm (KEY pooled F >= 0.60). Last attempt: no 20d.

## Status
FROZEN 2026-12-20 (FREEZE.txt) before any run-21c or run-20c data. Not run. Needs the finished run 21c version attached on
Kaggle; stops by itself if KEY misses the gate. About 6.5 GPU-h (20b measured 389 GPU-min), ~3.5 h wall.

## Files
- `DESIGN20c.md`: pre-registered design (why, gate, the two fixes, primary = 20b's analysis, secondaries, limits, cost)
- `diagnosis_20b_post_hoc.txt`: the post hoc look at 20b's raw files that found the fixes (scripts in source/diag/)
- `FREEZE.txt`: hash of the frozen files
- `run20c_runner.ipynb`: Kaggle notebook (built by source/build_nb20c.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN20c note.
