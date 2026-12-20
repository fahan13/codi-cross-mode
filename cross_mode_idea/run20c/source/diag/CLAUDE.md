# cross_mode_idea/run20c/source/diag

Last updated: 2026-12-20

## Purpose
Post hoc diagnosis scripts run on run 20b's unpacked results (2026-12-20); their output is ../../diagnosis_20b_post_hoc.txt.

## Files
- `d1.py`: step-1 labels per fact (kept, right, rule failures) and TOOL fast answers on methadone / fentanyl patch
- `d2.py`: example fast answers and kept labels
- `d3.py`: checker holes (right labels failing r3, kept labels = the factor) and TOOL right share by factor
- `d4.py`: why the checker rejects the untouched thinking mode's lab-fact labels
- `d6.py`: step-1 label outcomes, 20b vs 20c (why FIX A backfired; output in ../../offline_fixA_backfired.txt)
- `d5.py`: untouched fast right share per fact

## Rules
- Read-only record; paths point at /tmp copies of run20b/run20b_results.zip (unpack it there to re-run).
