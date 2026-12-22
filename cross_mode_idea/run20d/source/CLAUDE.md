# cross_mode_idea/run20d/source

Last updated: 2026-12-22

## Purpose
Code of run 20d (pilot and main run). Rules: ../DESIGN20d.md (pilot), ../DESIGN20d_main.md (main).

## Status
Pilot frozen 2026-12-20 (../FREEZE_pilot.txt); main run frozen 2026-12-21 (../FREEZE_main.txt); local tests pass (local_test_report.txt).

## Files
- `sheet20.json`, `bank20.py`, `analysis_x20.py`, `qmodel.py`, `bank20b.py`, `check20b.py`, `run20b.py`, `analysis_x20b.py`: byte copies of run 20b's corrected frozen files
- `pilot20d.py`: pilot jobs (U, F0, KEY_b and PLAC_b at 150/600/1200/2400 steps, tutor TG greedy and TS1-4 sampled with the sheet in the prompt), prepare / verify / run on run 20b's worker
- `analysis_x20dp.py`: pilot report and its pre-registered picks (S*, vote or greedy, checker filter or flags, label source, CEILING GO/STOP)
- `build_nb20dp.py`: assembles ../pilot20d_runner.ipynb (cells 4 and 6 from run 20b's builder)
- `drive20dp.py`: local CPU test: runs the notebook's own cells with a run-20b output folder and the tiny model (SMOKE)
- `make_tiny20.py`: tiny random Qwen3-layout model for the local tests (copy of run 20's)
- `sheet20d_cand.json`: the 11 fresh CONFIRM candidates (5 steroid prednisone-equivalent factors, 6 lab SI factors), with sources
- `ext20d.py`: adds the new fact kinds (steroid, lab2) and the steroid checker rule r4 widening to the frozen copies at run time; the confirm-screen bank
- `screen20.py`: byte copy of run 20's screen (its three reads are reused for the confirm screen)
- `run20d.py`: main run: prepare (pilot's picks re-run from its raw results), screen, pick (run 20's rule, items), verify, run (jobs)
- `analysis_x20d.py`: main verdict (run 20b's analysis on the confirm facts; dev facts reported), head-to-head table and chart
- `build_nb20d.py`, `drive20d.py`: main notebook builder; local CPU test of it (forces picks / screen list in the test only)
- `test_analysis20d.py`: main analysis on made-up arms (REPAIR WORKS / FAILS, head-to-head, chart)
- `crash_pick_test20d.py`: reproduces the 2026-12-21 pick crash and shows a resume skips it
- `offline_other_facts20d.py`: POST HOC count behind ../offline_other_facts20d.txt
- `offline_right_share20d.py`: POST HOC count behind ../offline_right_share20d.txt
- `offline_sheet_prompt_cut.py`: POST HOC count behind ../offline_sheet_prompt_cut.txt
- `recheck20d.py`: own-code recheck of the main run from its raw files (written after the results; not pre-registered)
- `recheck20dp.py`: own-code recheck of the pilot from its raw files (written after the results; not pre-registered)
- `local_test_report.txt`: what was tested locally before each freeze; per-branch rehearsal results added 2026-12-21

## Rules
- Files in pilot20d.FROZEN_P never change after ../FREEZE_pilot.txt; files in run20d.FROZEN_M never change after ../FREEZE_main.txt.
- Commands: python build_nb20dp.py ../../run10b/xmode10b_completion.ipynb . ../DESIGN20d.md .. ; python drive20dp.py ../pilot20d_runner.ipynb <work> <run20b output> <tiny model> ; python analysis_x20dp.py --out <pilot output> ; python build_nb20d.py ../../run10b/xmode10b_completion.ipynb . .. .. ; python drive20d.py ../run20d_runner.ipynb <work> <pilot output> <tiny model> natural|greedy|vote|route20b
