# cross_mode_idea/run22

Last updated: 2026-12-20
Protect: frozen

## Purpose
Format test for "why REVERT, can't you just script it?": the same dose facts asked in four formats (A = 20b's wording,
Q = order shorthand "q8h", W = number words, C = tablet notes with distractors and "10/325 mg" combination tablets). From
run 20b's step-1 state, the fast mode is trained on frozen-script labels (written for format A), REVERT labels, its own
answers (placebo), or the true answer for every format (ceiling). One table and one chart.

## Status
FROZEN 2026-12-20 (FREEZE.txt) before any run-20b result. Not run. No gate on 20b's verdict; needs the finished run 20b
version (with states/) attached on Kaggle. About 5 GPU-h for 3 seeds (guess), 2.5-3 h wall.

## Files
- `DESIGN22.md`: pre-registered design (formats, frozen script and its pool table, arms, verdict, limits, cost)
- `FREEZE.txt`: hash of the frozen files
- `run22_runner.ipynb`: Kaggle notebook (built by source/build_nb22.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN22 note.
