# cross_mode_idea/run21a/source

Last updated: 2026-12-23

## Purpose
Code of run 21a (written-mode audit read from run 20b's L0 labels). Rules: ../DESIGN21a.md.

## Status
Frozen 2026-12-20 (../FREEZE.txt); test_21a.py passes on made-up labels.

## Files
- `analysis_x21a.py`: item status (confirmed / disagree / unverified), flaggers W/D/K, verdict, baselines, routing, item table; imports run 20's parser from ../../run20b/source/analysis_x20.py
- `test_21a.py`: made-up label files with known answers (WORKS, WEAK, NOT ASSESSABLE, blind to golds, equal items per fact)
- `recheck21a.py`: recount from run 20b's labels and run 20's raw rows, own parser and matcher (added 2026-12-23, after the freeze)

## Rules
- Run: python analysis_x21a.py <run20b output folder> ../../run20/summary_x20.json [out dir]
- Test: python test_21a.py <test_20b work dir>/out/items20b.json <work dir> (needs pandas-free Python; uses run20b's test items)
