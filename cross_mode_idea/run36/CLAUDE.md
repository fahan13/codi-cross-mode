# cross_mode_idea/run36

Last updated: 2026-12-29
Protect: frozen

## Purpose
A new way to train the repair: teach each dose fact in fast mode and in thinking mode, and keep only the part of every update that both lessons ask for ("two-mode agreement repair"). Does it damage ordinary questions less than plainly adding the two lessons, at the same repair?

## Status
FROZEN 2026-12-29 before any data. NOT RUN YET: there is no result. Rules and limits: `DESIGN36.md`; hash: `FREEZE.txt`. The verdict needs both halves of the run (`PART = 1` and `PART = 2`), recounted from the raw answers first.
Run number 35 was a design that was stopped before any run and is not in the repo.

## Files
- `DESIGN36.md`: question, versions, verdict rules, limits, carried-forward table
- `run36_runner.ipynb`: the Kaggle notebook (T4 x2, nothing to attach, two halves)
- `source/run36.py`: training and reads; `source/analysis_x36.py`: table and verdict (`--out PART1 --more PART2`)
- `source/make_data36.py`, `source/data36.b64`: the training pairs and questions; `source/build_nb36.py`, `source/drive36.py`, `source/test_36.py`, `source/sim36.py`: builder, rehearsal, checks, time plan
- other files in `source/`: copies from run 30
