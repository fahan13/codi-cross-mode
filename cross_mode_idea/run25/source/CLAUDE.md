# cross_mode_idea/run25/source

Last updated: 2026-12-22
Protect: frozen

## Purpose
Code, tests and notebook builder for run 25 (../DESIGN25.md).

## Status
Frozen 2026-12-22 (../FREEZE.txt). Local CPU tests pass (local_test_report_25.txt). Run and recounted 2026-12-22.

## Files
- `run25.py`: jobs (replay traces, 3 replay seeds, untouched reads, thinking reads, gentler rate, cleaner labels), session time guard, prepare / verify / run
- `analysis_x25.py`: table, H1-H3 verdicts, chart thinking_mode_25.png
- `make_data25.py`: packs run 23's filed items, labels and answers into `data25.b64` (needs the unpacked run23v2_results.zip)
- `data25.b64`: that pack (xz + base85), as the notebook carries it
- `reads26.py`: byte copy of run 26's reader (thinking and answer have separate token budgets)
- `arith.py`: byte copy of run 10b's reader of written calculations
- `build_nb25.py`: builds ../run25_runner.ipynb (`python build_nb25.py ../../run10b/xmode10b_completion.ipynb . ..`)
- `drive25.py`: local CPU rehearsal of the notebook (full, late, resume); `test_25.py`: verdicts and keep rule on made-up answers
- `local_test_report_25.txt`: what was tested and what was not
- `recheck25.py`: own-code recount after the results (added 2026-12-22, not frozen)
- Byte copies of ../../run23/source (do not edit): `sheet20.json`, `bank20.py`, `bank20b.py`, `analysis_x20.py`, `analysis_x20b.py`, `check20b.py`, `qmodel.py`, `run20b.py`, `make_tiny20.py`

## Rules
- Frozen files (run25.FROZEN25) never change after the freeze; tests and drive scripts may be added.
