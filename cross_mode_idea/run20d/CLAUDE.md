# cross_mode_idea/run20d

Last updated: 2026-12-20

## Purpose
One more, fairly tested attempt to make REVERT repair the natural dose faults (Fahan asked 2026-12-20 to keep trying until
23 Dec). Runs 20b and 20c stay fails. Development on run 20b's MME/dose facts (pilot), then a main run whose verdict is on
FRESH facts no design step has seen. Rules: DESIGN20d.md.

## Status
Pilot (section P) built 2026-12-20, local tests pass (source/local_test_report.txt); frozen in FREEZE_pilot.txt; waiting for
Fahan's Kaggle run. Main run (section M) is written after the pilot's picks.

## Files
- `DESIGN20d.md`: pre-registered design: why, offline findings, prior work, pilot rules (section P), fixed parts of the main run (section M)
- `FREEZE_pilot.txt`: hash of the pilot's frozen files
- `pilot20d_runner.ipynb`: Kaggle notebook of the pilot (built by source/build_nb20dp.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE_pilot.txt, the pilot's frozen files never change; the main run gets its own files and FREEZE.txt.
- Settings are chosen only on development facts; the confirm fact list, seeds and questions are fixed before any confirm question exists.
