# cross_mode_idea/run5

Last updated: 2026-12-21
Protect: read-only

## Purpose
LLaMA-3.2-1B CODI, Nov 11. Replicate transfer, check and repair on a bigger model.

## Status
Done. Transfer and check replicate; written-only fix hides the problem (59% left); label-free fix only partial (33% left) because labels were poor.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN5.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_and_label_quality.txt`: independent recheck of the headline numbers from the raw files
- `report_x5.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode5_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode5_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
