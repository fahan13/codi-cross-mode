# cross_mode_idea/run15

Last updated: 2026-12-19

## Purpose
Qwen3-1.7B, Dec 13-15. 15a: repair a both-mode fact from the domain spec (spec-prompted labels SP, bare-fact examples FS, placebo). 15b: ROME weight edit.

## Status
Done. 15a H1 REPAIRS (by-60 share 0.93); H2 dozen UNCLEAR; FS fixes the thinking mode (post hoc). 15b EDIT TAKES BUT STAYS LOCAL (recites dozen=12, word problems unchanged).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN15.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `edit_layer.json`: run 15b's ROME layer choice by the fixed rule (layer 9) with every candidate layer's scores
- `offline_15a_dozen_and_thinking.txt`: POST HOC (written 2026-12-15 after seeing run 15a's results; not pre-registered). Same script as the recheck (source/recheck15a.py), sections after th...
- `offline_edit_local.txt`: (1) Edits overwriting each other. For each edited entry: its bare-fact answers after all edits (fast | thinking, 3 phrasings),
- `recheck_from_raw_files_15a.txt`: independent recheck of the headline numbers from the raw files
- `recheck_from_raw_files_15b.txt`: independent recheck of the headline numbers from the raw files
- `report_x15a.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `report_x15ab.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `report_x15b.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `selfcheck15a.json`: notebook self-check output (passed before any job ran)
- `selfcheck15b.json`: notebook self-check output (passed before any job ran)
- `summary_x15a.json`: machine-readable summary written by the analysis
- `summary_x15ab.json`: machine-readable summary written by the analysis
- `summary_x15b.json`: machine-readable summary written by the analysis
- `xmode15a_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode15a_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)
- `xmode15b_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode15b_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
