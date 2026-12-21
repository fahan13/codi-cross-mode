# cross_mode_idea/run12

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 7-8. Fault U (conversions by 12 done with 10, by 60 with 100), which a calculator cannot see; Qwen3-0.6B step judge.

## Status
Done (25/25). Transfer STRONG (38% vs 0%); check NO GAIN (calculator and judge blind); fix PARTIAL 0.57. First attempt stopped at start (build bug), see first_attempt/.

## Files
- `first_attempt/`: the first Kaggle attempt that stopped before any job (logs + self-check)
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN12.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `judge_choice.json`: which judge model the self-check picked
- `offline_fact_table_check.txt`: Offline check, 2026-12-08: a generic unit-fact checker on run 12's saved thinking traces (probe_u, 3 seeds).
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x12.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck12.json`: notebook self-check output (passed before any job ran)
- `summary_x12.json`: machine-readable summary written by the analysis
- `xmode12_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode12_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
