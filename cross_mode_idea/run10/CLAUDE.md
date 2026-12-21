# cross_mode_idea/run10

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B (fast/no-think vs thinking mode), Nov 29. First mainstream hybrid model.

## Status
NOT ASSESSABLE (setup failure): training the fast mode on 'The answer is N.' broke the thinking mode in every trained model. Superseded by run 10b.
2026-12-20: PLAN10.md edited with Fahan's approval (repo rule: no ratings): its /10 rating lines were removed; the old text is
in git history.

## Files
- `second_run/`: an accidental second run of the same notebook (a repeat, not a new experiment)
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN10.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `PLAN10.md`: plan written before the run
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x10.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `summary_x10.json`: machine-readable summary written by the analysis
- `xmode10_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode10_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
