# cross_mode_idea/run31

Last updated: 2026-12-24
Protect: frozen

## Purpose
Run 28 could train on only 738 of 1,600 notes, because thinking was cut or refused on the rest. Does giving the untouched model twice the room and two or three asks on those 862 notes, and training on the extra answers too, make the repair stronger than run 28's?

## Status
FROZEN 2026-12-24, NOT RUN: no data exists. One Kaggle session (T4 x2, nothing to attach, about 10.5 to 11 h by the time plan). Optional: run 30 goes first, and this run only if GPU hours are left.
Labels are picked without the right answers. Compared with run 28's filed answers, not with a fresh copy. A real gain of 5 to 8 points may well not get the word BETTER (odds in the design). The third ask probably does not run at ordinary speed.

## When run31_results.zip comes
Recount from raw with separate code, `python3 tools/check_cuts.py <zip>`, critic, then file it (`recheck_from_raw_files.txt`), and update ../docs/revert_definition.md, ../docs/roadmap_after_course.md and ../CLAUDE.md. Read the label table first: how many new labels, how many right. No outcome replaces run 28 or 30 by itself.

## Files
- `DESIGN31.md`: question, how labels are picked, verdict rules, what the run can see, limits, review
- `FREEZE.txt`: frozen files' hash
- `run31_runner.ipynb`: Kaggle notebook (built by source/build_nb31.py); only `HOURS_I_HAVE` is edited by the user
- `source/`: jobs (`source/run31.py`), the 862 notes with their unfinished thinking and run 28's filed results (`source/data31.b64`, made by `source/make_data31.py`), rules (`source/analysis_x31.py`), the design's rough forecast (`source/forecast31.py`),
  tests (`source/test_31.py`), rehearsal (`source/drive31.py`); the rest are byte copies of run 28's

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
