# cross_mode_idea/run23/source

Last updated: 2026-12-22
Protect: frozen

## Purpose
Notes, code, tests and notebook builder for run 23 (../DESIGN23.md).

## Status
Re-frozen 2026-12-21 as v2 (../FREEZE_correction_2026-12-21.txt, ../NOTES_FREEZE.txt); the first files stay unchanged under it. CPU tests and tester review pass (local_test_report_23.txt).

## Files
- `notes23_confirm.json`: 144 fresh confirm notes (hand-written, 4 held-out styles), frozen
- `notes23_train.json`: 1,600 generator-made training notes (25 styles), frozen; `notes23_train.b64`: the same, gzip + base64, as the notebook carries it
- `NOTE_RULES23.md`: the rules the note writers followed
- `bank23.py`: loads and checks the notes (canonical hashes), builds their items
- `run23.py`: prepare (reuse run 22b's items and v2 labels), verify, jobs (gate, teacher labels, 3 inference arms, 4 trained arms x 3 seeds)
- `analysis_x23.py`: table, H1-H3 verdicts, label accuracy, one-off cost and break-even, chart accuracy_vs_cost_23.png
- `recheck23.py`: own-code recheck of the results from the raw answers
- `offline_answer_cut_23.py`: post hoc count and re-read of cut final answers
- `offline_thinking_damage_23.py`: post hoc re-read of the damage to the thinking mode, label budget and filter counts
- `build_nb23.py`: builds ../run23_runner.ipynb (`python build_nb23.py ../../run10b/xmode10b_completion.ipynb . ..`)
- `drive23.py`: local CPU rehearsal of the notebook with a tiny model; `test_23.py`: verdicts on made-up arms
- `run23v2.py`, `analysis_x23v2.py`: v2 on top of run23.py / analysis_x23.py: training steps, extra reads, saved adapters, their report and the chart
- `build_nb23v2.py`, `drive23v2.py`, `test_23v2.py`: builder, CPU rehearsal and analysis tests of v2; `local_test_report_23v2.txt`: v2's test results
- `local_test_report_23.txt`: what was tested and the results; `tester_report_23.txt`: the tester's G-build review
- Byte copies of ../../run22b/source and ../../run22/source (do not edit): `sheet20.json`, `bank20.py`, `bank20b.py`, `bank22.py`, `bank22b.py`, `notes22b.json`, `analysis_x20.py`, `analysis_x20b.py`, `analysis_x20dp.py`, `analysis_x22.py`, `analysis_x22b.py`, `check20b.py`, `qmodel.py`, `run20b.py`, `run22.py`, `run22b.py`, `pilot20d.py`, `make_tiny20.py`, `build_nb22.py`

## Rules
- Frozen files (run23.FROZEN23) and the notes never change after the freeze; tests and drive scripts may be added.
