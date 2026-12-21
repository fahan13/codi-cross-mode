# cross_mode_idea/run8

Last updated: 2026-12-21
Protect: read-only

## Purpose
LLaMA-1B, Nov 13-14. A: a fault of a different kind (subtraction done as addition). B: check vs confidence on faulty models.

## Status
Done. A HOLDS IN PART (recall 54%, share 0.56). B: the check sees what confidence misses (recall 96% vs 8%).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN8.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `offline_where_repair_works.txt`: 1. LABELS on the rule-type pool (faulty model's own working, calculator-finished), split by whether the calculator corrected anything s50 calculator corrected a step: 0.407 of ...
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x8.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode8_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode8_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
