# cross_mode_idea/docs/audit_2026-12-13_scripts

Last updated: 2026-12-19

## Purpose
Scripts of the second audit pass of runs 1-14 (2026-12-13).

## Status
Done; findings in ../audit_2026-12-13.md.

## Files
- `README.txt`: Scripts of the second audit pass (2026-12-13). They read each run's results zip unpacked to /tmp/z/runN
- `hashseed.py`: per run: hashes of result rows per arm/seed (did seeds really differ?)
- `labelleak.py`: looks for evaluation item ids inside training/label files (leak check)
- `leak.py`: near-duplicate questions between train and eval (numbers masked)
- `partial_rule.py`: counts items where run 4's corrupt.py applied the slip only partly
- `recheck123.py`: independent recompute of runs 1-3 main tables from raw rows (no shared code)
- `recheck23.py`: recomputes runs 2-3 tables from raw rows
- `wc_length.py`: run 10b replay: trace length vs token count (the left-cut length bug)

## Rules
- Update this file in the same commit as any change in this folder (tools/check_context.py enforces it).
