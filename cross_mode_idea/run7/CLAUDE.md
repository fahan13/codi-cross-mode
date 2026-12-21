# cross_mode_idea/run7

Last updated: 2026-12-21
Protect: read-only

## Purpose
LLaMA-1B, Nov 13 (two Kaggle sessions). A: frozen method, new seeds. B: second rule (x/1000). C: trusted answers vs model confidence.

## Status
Done. A confirmed (64.9 -> 2.5%, share 0.96); B holds (share 0.99); C no better than confidence.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN7.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x7.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode7_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode7_results_session1.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode7_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)
- `xmode7b_completion.ipynb`: Kaggle completion notebook (finishes jobs a first session did not)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
