# cross_mode_idea/run29

Last updated: 2026-12-24
Protect: frozen

## Purpose
Can the damage of a finished repair be taken away afterwards, without training? Saved repairs of runs 23, 27 and 28 are turned down or cut to their strongest directions; one setting per repair is picked on questions that are no test and read on run 28's eight damage tests.

## Status
FROZEN 2026-12-23, NOT RUN YET. Needs at least one finished output of run 28, run 23 v2 or run 27 attached; T4 x2, Internet on; about 5 h for one repair, 10 h for two (estimate). Results: none (as of 2026-12-24 the notebook is handed over, its output has not come back).
Run 28 is finished, so its Kaggle output (six adapters) can be attached; run 23 v2's is the main question.
**When the output comes:** `python3 tools/check_cuts.py <zip>`; write `recheck29.py` in `source/` after the model of ../run28/source/recheck28.py (separate readers, all eight tests, the picked setting); IFEval cannot be fully
scored without the official scorer's language data, take it from the notebook's report and say so; then file as in ../../workflow/WORKFLOW.md point 4.

## Files
- `DESIGN29.md`: question, settings, how one is picked, verdict rules, limits, review
- `FREEZE.txt`: frozen files' hash
- `run29_runner.ipynb`: Kaggle notebook (built by source/build_nb29.py; run 28's frozen files travel packed in one cell); only `HOURS_I_HAVE` is edited by the user
- `source/`: jobs (`source/run29.py`), rules (`source/analysis_x29.py`), tests (`source/test_29.py`), rehearsal (`source/drive29.py`); the rest are byte copies of run 28's
