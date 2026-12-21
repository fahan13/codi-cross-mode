# cross_mode_idea/run16

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 15-16. Two-step repair: 15a's bare-fact models (thinking fixed) then self-repair of the fast mode from the thinking mode's filtered labels.

## Status
Done (18/18). H1 REPAIRS: dozen 47.0 -> 5.2%, share 0.97 every seed, as good as the answer key; on F works only where step 1 fixed thinking (H3 UNCLEAR).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN16.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x16.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck16.json`: notebook self-check output (passed before any job ran)
- `summary_x16.json`: machine-readable summary written by the analysis
- `xmode16_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode16_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
