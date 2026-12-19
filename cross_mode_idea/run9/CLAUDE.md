# cross_mode_idea/run9

Last updated: 2026-12-19
Protect: read-only

## Purpose
LLaMA-1B untouched, Nov 28. Repair on errors nobody planted.

## Status
Done. No effect vs placebo; side result: lr 2e-5 removes the cost of retraining.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN9.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x9.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode9_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode9_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
