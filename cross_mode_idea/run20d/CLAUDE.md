# cross_mode_idea/run20d

Last updated: 2026-12-21

## Purpose
One more, fairly tested attempt to make REVERT repair the natural dose faults (Fahan asked 2026-12-20 to keep trying until
23 Dec). Runs 20b and 20c stay fails. Development on run 20b's MME/dose facts (pilot), then a main run whose verdict is on
FRESH facts no design step has seen. Rules: DESIGN20d.md.

## Status
Pilot (section P) frozen 2026-12-20 (FREEZE_pilot.txt); Fahan started it on Kaggle 2026-12-20 23:22Z. Main run built
2026-12-21 while the pilot ran (DESIGN20d_main.md; FREEZE_main.txt): it reads the pilot's picks from the attached pilot
output itself, screens 11 fresh candidate facts in-notebook, and stops early on CEILING STOP or NOT TESTABLE.

## Files
- `DESIGN20d.md`: pre-registered design: why, offline findings, prior work, pilot rules (section P), fixed parts of the main run (section M)
- `FREEZE_pilot.txt`: hash of the pilot's frozen files
- `pilot20d_runner.ipynb`: Kaggle notebook of the pilot (built by source/build_nb20dp.py)
- `DESIGN20d_main.md`: pre-registered main run (settings from the pilot, fresh confirm facts, arms, verdict, head-to-head)
- `FREEZE_main.txt`: hash of the main run's frozen files
- `run20d_runner.ipynb`: Kaggle notebook of the main run (built by source/build_nb20d.py; attach the FINISHED pilot version)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE_pilot.txt / FREEZE_main.txt, the files each lists never change (a crash fix needs a dated FREEZE_correction_*.txt).
- Settings are chosen only on development facts; the confirm fact list, seeds and questions are fixed before any confirm question exists.
