# cross_mode_idea/run20b

Last updated: 2026-12-20

## Purpose
Phase 2 of the natural dose-fault audit: REVERT on the untouched Qwen3-1.7B's OWN fast-mode dose/unit faults found by run 20's
screen, vs a placebo, the sheet pasted in the prompt, and REVERT's labels without the checker; 3 seeds, fresh held-out items.

## Status
FROZEN 2026-12-19 (FREEZE.txt) before the screen result was seen; pre-built so it can start on the screen's GO. Not run yet.
Needs run 20's screen output attached on Kaggle; stops by itself if the screen verdict is STOP.
Kaggle attempt 1 (2026-12-20) stopped in LAB_s201 on a checker crash (U, LAB_s202 done). Fixed and re-frozen
(FREEZE_correction_2026-12-20.txt, DESIGN20b 9c); resume by attaching the failed version.

## Files
- `DESIGN20b.md`: pre-registered design (arms, items, checker, measures, verdict, readings, changes from run 19)
- `FREEZE.txt`: hash of the first freeze (kept as the record)
- `FREEZE_correction_2026-12-20.txt`: the current frozen hash after the checker crash fix (why: DESIGN20b 9c)
- `run20b_runner.ipynb`: Kaggle notebook (built by source/build_nb20b.py; Fahan runs it with the screen output attached)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN20b 9c-style note. Post hoc analyses go in new offline_*.txt files.
