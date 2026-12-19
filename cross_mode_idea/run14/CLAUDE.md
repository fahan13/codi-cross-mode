# cross_mode_idea/run14

Last updated: 2026-12-19
Protect: read-only

## Purpose
Qwen3-1.7B, Dec 13. Is a fault held in BOTH modes harder to repair? Recipe F (fast-only) vs B (both modes), same labels.

## Status
Done (42/42). RULE NOT SUPPORTED (F 0.80 vs 0.78); the tool as is on B DOES NOT REPAIR (own labels 1-2% right): both modes wrong -> the spec must supply right examples.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN14.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `offline_by12_by_kind.txt`: Run 14, post hoc (not pre-registered): fault left on the by-12 probe questions split by kind of conversion, and what the repair trained on.
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x14.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck14.json`: notebook self-check output (passed before any job ran)
- `summary_x14.json`: machine-readable summary written by the analysis
- `xmode14_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode14_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
