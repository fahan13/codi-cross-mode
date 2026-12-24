# cross_mode_idea/run30

Last updated: 2026-12-24
Protect: frozen

## Purpose
The final version of the repair: run 28's training with wider nearby practice (48 kinds of question, 11 wordings, same amount), then, fixed beforehand, a cut to the 4 strongest of 32 directions of each layer's update. Does it keep the repair with little damage on ten tests?

## Status
FROZEN 2026-12-24, NOT RUN: no data exists. Handed over for one Kaggle session (T4 x2, nothing to attach, about 10 h by the time plan).
Two new tests next to run 28's eight: 12 unit facts no run has used (FRESHF), and the unit and drug questions in thinking mode (UNITT).
Its rule for the repair is looser than run 29's (a shown loss under 10 points passes, but is named in the verdict); why is in the design. Always quote both lines the report prints.

## When run30_results.zip comes
Recount from raw with separate code (IFEval as far as possible), `python3 tools/check_cuts.py <zip>`, critic, then file it (`recheck_from_raw_files.txt`), and update ../docs/revert_definition.md, ../docs/roadmap_after_course.md row G and ../CLAUDE.md. This version becomes the main one only if the overall verdict is A REPAIR WITH LITTLE DAMAGE.

## Files
- `DESIGN30.md`: question, arms, practice, ten tests, verdict rules, limits, review
- `FREEZE.txt`: frozen files' hash
- `run30_runner.ipynb`: Kaggle notebook (built by source/build_nb30.py); only `HOURS_I_HAVE` is edited by the user
- `source/`: jobs (`source/run30.py`), practice and fresh test (`source/near30.py`), rules (`source/analysis_x30.py`), filed answers of runs 28 and 29 as right/wrong per question (`source/filed30.json`, made by `source/make_filed30.py`),
  tests (`source/test_30.py`), rehearsal (`source/drive30.py`); the rest are byte copies from runs 28 and 29

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
