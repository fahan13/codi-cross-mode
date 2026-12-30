# cross_mode_idea/run36

Last updated: 2026-12-30
Protect: frozen

## Purpose
A new way to train the repair: teach each dose fact in fast mode and in thinking mode, and keep only the part of every update that both lessons ask for ("two-mode agreement repair"). Does it damage ordinary questions less than plainly adding the two lessons, at the same repair?

## Status
FROZEN 2026-12-29 before any data. RUN and filed 2026-12-30 (Kaggle, two halves). Recounted from raw answers: same verdict.
**Verdict: PROVISIONAL (2 of 3 seeds): DOES NOT WORK.** At the same repair the agreed part is 13.7 points [8.8, 18.5] worse on ordinary questions than plainly adding the two lessons. Seed 203 ran out of time; it cannot turn this into a pass (`recheck_from_raw_files.txt`).

| % right, two seeds | dose notes (304) | ordinary questions (5 sets) |
|---|---|---|
| untouched | 2.3 | 80.9 |
| agreed part only (the method) | 56.2 | 28.7 |
| both lessons added | 60.2 | 34.4 |
| random part, same size | 52.5 | 38.3 |
| agreed part of two fast lessons | 59.2 | 9.7 |
| fast lesson only | 60.5 | 11.4 |

The two modes' updates agree only as often as by chance (cosine about 0), so there was little to keep; that this is the cause is an explanation, not tested. School maths in thinking mode: 90% against 81% untouched. One small model, one way of measuring agreement (LoRA's own coordinates).
Lesson for `workflow/CARRY_FORWARD.md` (to be added once this run is merged, because the frozen design cannot answer it): read the thing a method rests on before the full run. The log shows chance agreement from the first logged step (100 of 2,000).
Do not delete the Kaggle versions: they hold the adapters, seed 203's too.
Run number 35 was a design that was stopped before any run and is not in the repo.

## Files
- `DESIGN36.md`: question, versions, verdict rules, limits, carried-forward table
- `run36_runner.ipynb`: the Kaggle notebook (T4 x2, nothing to attach, two halves)
- `source/run36.py`: training and reads; `source/analysis_x36.py`: table and verdict (`--out PART1 --more PART2`)
- `source/make_data36.py`, `source/data36.b64`: the training pairs and questions; `source/build_nb36.py`, `source/drive36.py`, `source/test_36.py`, `source/sim36.py`: builder, rehearsal, checks, time plan
- `report_x36.txt`, `summary_x36.json`: the frozen analysis; `recheck_from_raw_files.txt`, `source/recheck36.py`: the recount; `run36_part1_results.zip`, `run36_part2_results.zip`: raw answers
- other files in `source/`: copies from run 30
