# cross_mode_idea/run24

Last updated: 2026-12-21
Protect: frozen

## Purpose
Fair reads of "just put the sheet in the prompt" on the untouched model, against REVERT's filed answers on the same questions
(run 20d's 360 fresh-fact questions, run 22b's 96 notes). Runs 20b, 20c, 20d and 22b read that baseline with 16 tokens only.

## Status
FROZEN 2026-12-21 (FREEZE.txt) before any of its reads. Waiting for Fahan's Kaggle run: nothing to attach, T4 x2, Internet ON, ~1-1.5 h
(estimate from run 22b's measured speed).

## Files
- `DESIGN24.md`: pre-registered design (items, seven reads, verdict rules, what each outcome means)
- `DESIGN24_addendum.md`: two reading rules added before any data (lookup consequence; interval over facts), applied after the notebook
- `FREEZE.txt`: frozen files' hash
- `run24_runner.ipynb`: Kaggle notebook (built by source/build_nb24.py)
- `source/`: code, items, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN24 note.
- Run 23's confirm notes are not used here.
