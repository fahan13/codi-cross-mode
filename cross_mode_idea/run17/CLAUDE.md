# cross_mode_idea/run17

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 16-17. G1: the frozen REVERT tool (source/revert.py + spec_units24.json, one code path) on the 3 known faults: same faulty models and questions as before, new repair seeds (not an independent replication).

## Status
Done (24/24). G1 PASS (P 0.98, B hour 0.99, B dozen 0.94, F hour 1.00); router 9/9; recovery 0.83-0.91; no damage; F dozen UNCLEAR (s80); keep lr 1e-4.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN17.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x17.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck17.json`: notebook self-check output (passed before any job ran)
- `spec_units24.json`: Generic everyday unit conversions (not chosen around any fault). Each entry: unit a, unit b (null = items), true values.
- `summary_x17.json`: machine-readable summary written by the analysis
- `xmode17_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode17_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
