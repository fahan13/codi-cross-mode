# cross_mode_idea/run19

Last updated: 2026-12-19
Protect: frozen

## Purpose
Dec 17-. G3b blind re-run after run 18: same frozen tool/spec as run 18's re-freeze (not the revert.py that ran in run 18), share-based PASS rule, run 18's facts excluded, beacon 2026-12-18T03:00Z, seeds 93-95.

## Status
FROZEN (freeze 6294b650..., FREEZE.txt). Results pending from Kaggle. Only input = run 17's Kaggle output. Stop rule: no G3c.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN19.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `FREEZE.txt`: hash of the frozen files (nothing frozen may change after the draw)
- `xmode19_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- FROZEN: do not edit anything in source/, DESIGN19.md or the notebook. The frozen file list is FROZEN + ENGINE_FROZEN in source/xmode19.py; their hash must stay 6294b650... (FREEZE.txt).
- When results arrive: add xmode19_results.zip, report, recheck (own code) here; update this file, the handover and record.
