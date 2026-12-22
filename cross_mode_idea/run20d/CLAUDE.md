# cross_mode_idea/run20d

Last updated: 2026-12-22
Protect: read-only

## Purpose
One more, fairly tested attempt to make REVERT repair the natural dose faults (Fahan asked 2026-12-20 to keep trying until
23 Dec). Runs 20b and 20c stay fails. Development on run 20b's MME/dose facts (pilot), then a main run whose verdict is on
FRESH facts no design step has seen. Rules: DESIGN20d.md.

## Status
Pilot (section P) frozen 2026-12-20 (FREEZE_pilot.txt); Fahan started it on Kaggle 2026-12-20 23:22Z. Main run built
2026-12-21 while the pilot ran (DESIGN20d_main.md; FREEZE_main.txt): it reads the pilot's picks from the attached pilot
output itself, screens 11 fresh candidate facts in-notebook, and stops early on CEILING STOP or NOT TESTABLE.
PILOT RESULT (2026-12-21, rechecked): CEILING GO; S* = 2400 steps (script labels % right 41/80/86/89 at 150/600/1200/2400,
placebo ~8); labels = sheet-reading tutor, greedy (precision 0.918; vote +0.054 < 0.10; checker filter +0.038 < 0.05 -> flags
only). Main run and run 22 v2 launch with these picks.
MAIN RUN attempt 1 (2026-12-21): the screen finished (GO, 6 fresh facts: 5 steroid BARE, cortisol MISUSE), then the pick
step crashed on its last log line (job_list read OUT_DIR, unset on the pick path) AFTER writing items20d.json and config.json.
No code change: the resume (same notebook + the failed version attached) skips the pick and reuses the screen; tested
locally (source/crash_pick_test20d.py + drive20d.py resume). Frozen hash unchanged.
MAIN RESULT (resume, Kaggle ~7.5 h, 2026-12-21; rechecked from raw rows, matches): REPAIR WORKS on the 6 fresh facts (pooled F
0.92, each seed >= 0.89, every fact F >= 0.70, recovery +0.658 vs 0.344 needed, GSM8K not down); dev facts also REPAIR WORKS
(F 0.94). % right on the 360 fresh faulty-fact questions: untouched 0.0, sheet in prompt 1.9, placebo 0.1, REVERT 65.9, script
labels 78.4 (REVERT - script -12.5 [-18.0, -7.3]; REVERT - placebo +65.8 [+61.9, +69.9]). Labels 88% right on fresh facts.
LIMIT (post hoc, offline_sheet_prompt_cut.txt): 307 of the 360 sheet-in-prompt answers were cut at 16 tokens before a number, so 1.9 is
not a fair reading of that baseline. The verdict does not use it.
LIMIT (post hoc, offline_right_share20d.txt): F ignores wrong answers that are on no confusion value. Fresh facts: 65.9% right, 6.6%
known fault, 27.5% other wrong (script labels 21.0% other wrong); cortisol F 1.00 but 27% right; dev tramadol F 0.76 but 9% right (6/59 teacher labels right).
LIMIT (post hoc, offline_bare_and_fact_spread20d.txt): bare fact questions REVERT 22/54, script 26/54, placebo 0/54; with facts resampled
REVERT is 65.9 [48, 84]. All seeds share one label set. Settings were picked with right answers on the dev facts, none for the fresh labels.
GSM8K is 3.8% untouched, so "not down" shows little; thinking mode was not read after the repair. A written "no 20d" rule (20c) was reversed.

## Files
- `DESIGN20d.md`: pre-registered design: why, offline findings, prior work, pilot rules (section P), fixed parts of the main run (section M)
- `FREEZE_pilot.txt`: hash of the pilot's frozen files
- `pilot20d_runner.ipynb`: Kaggle notebook of the pilot (built by source/build_nb20dp.py)
- `DESIGN20d_main.md`: pre-registered main run (settings from the pilot, fresh confirm facts, arms, verdict, head-to-head)
- `FREEZE_main.txt`: hash of the main run's frozen files
- `run20d_runner.ipynb`: Kaggle notebook of the main run (built by source/build_nb20d.py; attach the FINISHED pilot version)
- `run20d_pilot_results.zip`, `report_x20dp.txt`, `summary_x20dp.json`: the pilot's Kaggle output and its pre-registered report
- `report_screen20d_attempt1.txt`: the main run's confirm-screen report (GO, 6 fresh facts), copied from attempt 1's log
- `run20d_results.zip`, `report_x20d.txt`, `summary_x20d.json`, `head_to_head_20d.png`, `report_screen20d.txt`: the main run's Kaggle output (resume), its pre-registered report, head-to-head chart and confirm-screen report
- `offline_bare_and_fact_spread20d.txt`: POST HOC: the unreported bare-fact read, and intervals that resample facts
- `offline_other_facts20d.txt`: POST HOC: the 12 "other facts" were also trained on (no clean no-harm check); right share for answer numbers seen and not seen in training
- `offline_right_share20d.txt`: POST HOC: % right / known fault / other wrong per fact, and the teacher's labels per fact
- (run 24, 2026-12-22: the same sheet prompt with 256 tokens gets 70.6% on the 360 fresh questions, not 1.9%; ../run24/report_x24.txt)
- `offline_sheet_prompt_cut.txt`: POST HOC: the sheet-in-prompt answers cut off before a number in runs 20b, 20c, 20d, 22b, and what that limits
- `recheck_main_from_raw_files.txt`: Claude's recheck of the main run (frozen analysis re-run + own count, source/recheck20d.py)
- `recheck_pilot_from_raw_files.txt`: Claude's recheck (frozen rules re-run + own count, source/recheck20dp.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE_pilot.txt / FREEZE_main.txt, the files each lists never change (a crash fix needs a dated FREEZE_correction_*.txt).
- Settings are chosen only on development facts; the confirm fact list, seeds and questions are fixed before any confirm question exists.
