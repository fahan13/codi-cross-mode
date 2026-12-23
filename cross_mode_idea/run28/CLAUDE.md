# cross_mode_idea/run28

Last updated: 2026-12-23
Protect: frozen

## Purpose
Run 27's repair broke unit questions next to what it was trained on (2 g in mg: "The answer is 40."). Does practising nearby questions, on other facts than the tested ones, stop that, and is it the nearness that matters?

## Status
FROZEN 2026-12-23, NOT RUN YET. Nothing to attach; T4 x2, Internet on; about 10 to 11.5 h for three seeds of both arms. Results: none.

## Files
- `DESIGN28.md`: question, arms, eight damage tests, verdict rules, what the run can see, limits, review
- `FREEZE.txt`: frozen files' hash
- `run28_runner.ipynb`: Kaggle notebook (built by source/build_nb28.py); only `HOURS_I_HAVE` is edited by the user
- `source/`: jobs (`source/run28.py`), practice and new tests (`source/near28.py`), rules (`source/analysis_x28.py`), run 27's right/wrong per question (`source/filed27.json`), tests
  (`source/test_28.py`), rehearsal (`source/drive28.py`); the rest are byte copies of run 27's
