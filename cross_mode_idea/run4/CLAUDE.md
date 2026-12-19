# cross_mode_idea/run4

Last updated: 2026-12-19
Protect: read-only

## Purpose
GPT-2 CODI, Nov 10. First repair test: fix the hidden mode through the written mode with no answer key.

## Status
Done. Retraining the hidden mode on calculator-checked labels: fault 57% -> 1.8%. Written-only retraining leaves 40% and makes the working look clean.

## Files
- `DESIGN4.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x4.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode4_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode4_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
