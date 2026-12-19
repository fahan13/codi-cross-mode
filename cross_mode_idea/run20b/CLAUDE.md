# cross_mode_idea/run20b

Last updated: 2026-12-19

## Purpose
Phase 2 of the natural dose-fault audit: REVERT on the untouched Qwen3-1.7B's OWN fast-mode dose/unit faults found by run 20's
screen, vs a placebo, the sheet pasted in the prompt, and REVERT's labels without the checker; 3 seeds, fresh held-out items.

## Status
FROZEN 2026-12-19 (FREEZE.txt) before the screen result was seen; pre-built so it can start on the screen's GO. Not run yet.
Needs run 20's screen output attached on Kaggle; stops by itself if the screen verdict is STOP.

## Files
- `DESIGN20b.md`: pre-registered design (arms, items, checker, measures, verdict, readings, changes from run 19)
- `FREEZE.txt`: hash of the frozen files (nothing listed may change after the Kaggle run starts)
- `run20b_runner.ipynb`: Kaggle notebook (built by source/build_nb20b.py; Fahan runs it with the screen output attached)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes. Post hoc analyses go in new offline_*.txt files.
