# cross_mode_idea/run11

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 5. Fast-mode repair of run 10b's fault P with labels filtered by the locked corrected reader (arith2).

## Status
Done (18/18). FILTERED REPAIR WORKS: fault 2.3% vs placebo 34.8%, share 0.96 every seed; beats a same-size random subset; no damage.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN11.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x11.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck11.json`: notebook self-check output (passed before any job ran)
- `summary_x11.json`: machine-readable summary written by the analysis
- `xmode11_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode11_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
