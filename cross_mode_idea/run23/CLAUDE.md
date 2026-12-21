# cross_mode_idea/run23

Last updated: 2026-12-21
Protect: frozen

## Purpose
Close REVERT's gap to thinking + sheet on free-written dose notes while the fast mode stays silent and fast: train on
~1,600 varied teacher-labelled notes instead of run 22's 4 templates; confirm on a fresh frozen note set. One chart:
share right against seconds per answer.

## Status
RE-FROZEN as run 23 v2 on 2026-12-21 (FREEZE_correction_2026-12-21.txt) before any model read the notes (frozen 14:54Z, NOTES_FREEZE.txt):
5,448 training steps instead of 2,400 (the number of passes that worked in run 20d) and fairer sheet-in-prompt reads. CPU tests and tester
pass (source/local_test_report_23v2.txt). Waiting for Kaggle: run `run23v2_runner.ipynb` with the finished run 22b version attached, ~7-8 h.
Do NOT run `run23_runner.ipynb` (superseded, never run).

## Files
- `DESIGN23.md`: pre-registered design (arms, capacity gate, verdicts, chart, limits)
- `NOTES_FREEZE.txt`: hashes of the confirm and training notes, frozen before any model read them
- `DESIGN23_v2.md`: the only changes to the design (steps, extra reads, how they are read), written before any data
- `FREEZE.txt`: the first freeze's hash; `FREEZE_correction_2026-12-21.txt`: the hash that counts (v2)
- `run23v2_runner.ipynb`: the Kaggle notebook to run (built by source/build_nb23v2.py)
- `run23_runner.ipynb`: superseded first notebook, never run, do not run
- `source/`: notes, code, tests, builder; see source/CLAUDE.md

## Rules
- The confirm notes are read once, by the frozen notebook; nothing is picked on them.
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN23 note.
