# cross_mode_idea/run10b

Last updated: 2026-12-19
Protect: read-only

## Purpose
Qwen3-1.7B, Nov 29-30 + Dec 5 completion. Run 10 redone with thinking replay so the thinking mode stays intact. Faults P (decimal slip) and H (hint).

## Status
Done (39/39). P: LEAK AND CHECK HOLD, self-repair PARTIAL (F 0.48; seed 72's labels carried the fault). H: no transfer into reasoning (answer forced at budget). WC on H not a fair test (audit 2026-12-13).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN10b.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `README_completion.txt`: Run 10b took two Kaggle sessions.
- `offline_check_false_alarms.txt`: RUN 10b OFFLINE — the check with a corrected arithmetic reader (no new model runs) Fixes to the reader (arith2.py), all found by reading seed 70 only: 1.
- `offline_fix_labels_by_seed.txt`: RUN 10b OFFLINE — training targets for the fast-mode fix (SC), per seed, and what the locked reader says about them target = the label the fix trained on (flagged questions) or ...
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x10b.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck10b.json`: notebook self-check output (passed before any job ran)
- `summary_x10b.json`: machine-readable summary written by the analysis
- `xmode10b_completion.ipynb`: Kaggle completion notebook (finishes jobs a first session did not)
- `xmode10b_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode10b_results_session1.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode10b_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
