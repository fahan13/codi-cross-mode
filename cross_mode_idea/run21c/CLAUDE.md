# cross_mode_idea/run21c

Last updated: 2026-12-20

## Purpose
Head-to-head for "why REVERT, can't you just script it?": the fast mode trained on script labels (the answer key sheet +
formula gives on templated items) next to REVERT, placebo, sheet in prompt and unchecked labels, on run 20b's items and
seeds, plus a read on MedCalc-Bench MME questions. One table and one chart.

## Status
FROZEN 2026-12-20 (FREEZE.txt) before any run-20b result. Not run. No gate. Needs the finished run 20b version (with its
states/ folder) attached on Kaggle. About 2.5-3 GPU-h (guess), ~1.5 h wall.

## Files
- `DESIGN21c.md`: pre-registered design (arms, outside questions, table, the one comparison, limits, cost)
- `FREEZE.txt`: hash of the frozen files
- `run21c_runner.ipynb`: Kaggle notebook (built by source/build_nb21c.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN21c note.
