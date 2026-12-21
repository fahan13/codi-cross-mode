# cross_mode_idea/run13

Last updated: 2026-12-21
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 12. Run 11's design on fault U: labels filtered by calculator + generic 24-fact unit table (FCG), plus narrow table and self-fact arms.

## Status
Done (30/30). REPAIRS (F 0.63) BUT NOT BETTER THAN THE CALCULATOR ALONE. Post hoc: by-12 fault left ~25%, all of it dozen (48-57% left); the model says dozen = 10 in both modes.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN13.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `offline_fault_left_by_conversion.txt`: POST HOC. Fault left / right answers by conversion class (probe_u + probe_u2, 3 seeds pooled) E4   by 12: fault 0.469 right 0.016 (n=1014) | by 60: fault 0.407 right 0.006 ...
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x13.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck13.json`: notebook self-check output (passed before any job ran)
- `summary_x13.json`: machine-readable summary written by the analysis
- `xmode13_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode13_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in ../CLAUDE.md.
