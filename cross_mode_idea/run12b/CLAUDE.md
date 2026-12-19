# cross_mode_idea/run12b

Last updated: 2026-12-19

## Purpose
Dec 13. Re-score run 12's 2,800 and run 10b's 1,500 saved traces with 5 Qwen3 judges (0.6B-4B, whole vs step). No retraining.

## Status
Done. NO GAIN: no judge up to 4B sees fault U (best 7%); all far worse than the calculator on fault P. Only fact tables see U (FC 88% / 5% FA).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN12b.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `offline_factcheck_on_run12_traces.txt`: Computed 2026-12-08 on CPU from run 12's saved traces (no GPU), right after the FC rule was written into DESIGN12b.md. Bootstrap B=4000.
- `offline_generic_factcheck_on_run12_traces.txt`: Computed 2026-12-08 02:15 UTC on CPU from run 12's saved traces, right after FCG's rule and table were written into DESIGN12b.md. B=4000.
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x12b.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck12b.json`: notebook self-check output (passed before any job ran)
- `summary_x12b.json`: machine-readable summary written by the analysis
- `xmode12b_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode12b_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
