# cross_mode_idea/run22

Last updated: 2026-12-21
Protect: frozen

## Purpose
Format test for "why REVERT, can't you just script it?": the same dose facts asked in four formats (A = 20b's wording,
Q = order shorthand "q8h", W = number words, C = tablet notes with distractors and "10/325 mg" combination tablets). From
run 20b's step-1 state, the fast mode is trained on frozen-script labels (written for format A), REVERT labels, its own
answers (placebo), or the true answer for every format (ceiling). One table and one chart.

## Status
FROZEN 2026-12-20 (FREEZE.txt) before any run-20b result. Not run. RE-FROZEN 2026-12-21 (FREEZE_correction_2026-12-21.txt,
DESIGN22_v2.md): held for the run 20d pilot; run22v2_runner.ipynb takes the pilot's steps and label source, all else as frozen;
on CEILING STOP the original notebook stands. The run 20d pilot gave CEILING GO (2026-12-21), so v2 is the run;
the v1 notebook run22_runner.ipynb was removed 2026-12-21 as unused (git history, commit 44f88b2). v1's code stays: v2 imports it under its hash. No gate on 20b's verdict; needs the finished run 20b
version (with states/) attached on Kaggle. About 5 GPU-h for 3 seeds (guess), 2.5-3 h wall.

## Files
- `DESIGN22.md`: pre-registered design (formats, frozen script and its pool table, arms, verdict, limits, cost)
- `FREEZE.txt`: hash of the frozen files
- `DESIGN22_v2.md`, `FREEZE_correction_2026-12-21.txt`: the re-freeze with the run 20d pilot's settings (what changed, new hash)
- `run22v2_runner.ipynb`: Kaggle notebook of the re-freeze (built by source/build_nb22v2.py; attach the pilot AND run 20b)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN22 note.
