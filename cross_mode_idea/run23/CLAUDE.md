# cross_mode_idea/run23

Last updated: 2026-12-21
Protect: frozen

## Purpose
Close REVERT's gap to thinking + sheet on free-written dose notes while the fast mode stays silent and fast: train on
~1,600 varied teacher-labelled notes instead of run 22's 4 templates; confirm on a fresh frozen note set. One chart:
share right against seconds per answer.

## Status
FROZEN 2026-12-21 (FREEZE.txt; notes frozen 14:54Z in NOTES_FREEZE.txt) before any model read the notes. CPU tests and tester
pass (source/local_test_report_23.txt). Waiting for Fahan's Kaggle run (attach the finished run 22b version; ~4-4.5 h).

## Files
- `DESIGN23.md`: pre-registered design (arms, capacity gate, verdicts, chart, limits)
- `NOTES_FREEZE.txt`: hashes of the confirm and training notes, frozen before any model read them
- `FREEZE.txt`: frozen files' hash and the pre-freeze fixes from the tester
- `run23_runner.ipynb`: Kaggle notebook (built by source/build_nb23.py)
- `source/`: notes, code, tests, builder; see source/CLAUDE.md

## Rules
- The confirm notes are read once, by the frozen notebook; nothing is picked on them.
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN23 note.
