# cross_mode_idea/run6

Last updated: 2026-12-19
Protect: read-only

## Purpose
LLaMA-1B, Nov 12. Better labels: the calculator finishes the corrected working.

## Status
Done. Fault 64% -> 3.2%, repaired share 0.96; costs about 5 points of general accuracy.

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN6.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `offline_label_test.txt`: == GPT-2 (run 4): labels for the percentage pool | normal pool   (kept = share of questions that get a label) model answer, all                          pct: kept 0.999, ...
- `offline_natural_errors.txt`: GPT-2     base model (A0)     GSM8K test         n=1153 | silent acc 0.438 written acc 0.474 | working broken 0.085: silent acc there 0.122 vs 0.467 elsewhere | written wrong ...
- `offline_trusted_answers.txt`: GPT-2     GSM8K test (unseen)      n=1153 | silent accuracy overall 0.438 | trusted share 0.436 | accuracy on trusted 0.825 | on untrusted 0.138 | written accuracy overall ...
- `recheck_from_raw_files.txt`: independent recheck of the headline numbers from the raw files
- `report_x6.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `xmode6_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode6_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- Done run: do not change results files. Corrections go in a new offline_*.txt plus a note here and in the handover.
