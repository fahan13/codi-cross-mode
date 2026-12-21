# cross_mode_idea/run22b

Last updated: 2026-12-21
Protect: frozen

## Purpose
The outside reviewer's missing baselines for "why REVERT?", on run 22 v2's own labels: fast + sheet in prompt, thinking,
thinking + sheet (REVERT's teacher), the script as a calculator, and a read of every arm on 96 free-written notes no method trained
on; every read timed so accuracy and time per answer stand in one table (Fahan's ask).

## Status
FROZEN 2026-12-21 (FREEZE.txt) before any data. Not run yet. Needs the FINISHED run 22 v2 version attached on Kaggle; ~2-2.5
GPU-h, ~1.5 h on T4 x2. Verdicts: H1 REVERT vs placebo on the notes, H2 REVERT vs fast + sheet (DESIGN22b.md section 4).

## Files
- `DESIGN22b.md`: pre-registered design (why, notes, arms, verdicts, table, cost, limits)
- `NOTES_FREEZE.txt`: the 96 notes' hash, frozen before any model read them
- `FREEZE.txt`: frozen files' hash and the two pre-freeze fixes from the tester
- `run22b_runner.ipynb`: Kaggle notebook (built by source/build_nb22b.py)
- `source/`: code, notes, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN22b note.
- Numbers for the write-up come only from the filed results (report_x22b.txt once run, rechecked from raw rows).
