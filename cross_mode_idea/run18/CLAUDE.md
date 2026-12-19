# cross_mode_idea/run18

Last updated: 2026-12-19
Protect: read-only

## Purpose
Dec 17. G3 blind test: official-sheet domain spec (29 facts, NIST/ISO/US Mint), 4 wrong facts drawn on Kaggle from a NIST beacon seed, frozen tool.

## Status
**Which code ran:** the Kaggle results used the FIRST freeze (729081d9..., beacon 2026-12-17T06:00Z; results zip data18/draw.json). `source/`, the notebook and FREEZE.txt here are the later re-freeze (47007a11..., audit fixes), which never ran; DESIGN18.md lines 44 and 149 wrongly say the first freeze was never run (see offline_posthoc_planting_and_repair.txt line 1). Found by the tester dry run 2026-12-19.
Done. Pre-registered verdict NOT TESTABLE (6/12 cells planted). Post hoc: tool fault 0.00 on all 12 cells; the absolute 0.20 planting rule was miscalibrated. Exploratory only.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN18.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `FREEZE.txt`: hash of the frozen files (nothing frozen may change after the draw)
- `offline_posthoc_planting_and_repair.txt`: Run 18 (G3) came back 2026-12-17.
- `offline_step1_check_on_run17.txt`: step-1 check on run 17's saved labels (labels made after step 1); S1_MAX = 0.25, min questions 10 TB s80: route two-step | dozen>items old 10: 0.06 of 68, hour>minute old 100: ...
- `report_x18.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `summary_x18.json`: machine-readable summary written by the analysis
- `xmode18_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode18_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Read-only. FREEZE.txt holds only the hash; the frozen file list is FROZEN + ENGINE_FROZEN in source/xmode18.py.
- Results are exploratory only (G3b rules disclosed post hoc).
