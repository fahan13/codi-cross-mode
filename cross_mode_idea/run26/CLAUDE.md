# cross_mode_idea/run26

Last updated: 2026-12-22
Protect: frozen

## Purpose
Side effects of REVERT: run 23's repaired model against the untouched one on public benchmarks (GSM8K, MMLU, IFEval), fast and thinking mode, with a
retrained placebo, an adapter-off check and a sampled read.

## Status
FROZEN and DONE 2026-12-22 (Kaggle, 6 h), recounted from raw answers (holds; one verdict is not usable, see below).
% right, untouched / repaired (mean of 3 seeds) / placebo (1 seed):
- GSM8K thinking 81.5 / 50.7 / 28.5, MMLU thinking 80.2 / 59.0 / 63.5: LARGE DAMAGE
- GSM8K fast with working 80.5 / 6.7 / 1.5 (it only says "The answer is X"), IFEval fast 68.4 / 35.3 / 43.8: LARGE DAMAGE
- MMLU fast 50.3 / 52.0 / 55.4: frozen verdict NO LARGE DAMAGE, **do not use**: 64 tokens cut the untouched model on 550 of 1,140. Fair reads: 3 to 6 points lost
- 10 sheet facts not trained on 26.0 / 4.5 / 13.0
- The placebo is damaged too, so training on bare answers is enough to do it. Both trained on 60 bare school maths answers per seed, so the fast GSM8K loss was partly trained in (../docs/meaning_check_2026-12-23.md). Sampling instead of greedy does not help. Adapter off = the untouched model exactly
What may be claimed: ../docs/revert_definition.md. Run 25's NREP reads next to NTOOL: ../run25/recheck_from_raw_files.txt.

## Files
- `DESIGN26.md`: questions, arms, reads, verdict rules, limits
- `FREEZE.txt`: frozen files' hash
- `run26_runner.ipynb`: Kaggle notebook (built by source/build_nb26.py)
- `run26_results.zip`, `report_x26.txt`, `summary_x26.json`, `side_effects_26.png`: Kaggle output, report, chart
- `recheck_from_raw_files.txt`: own-code recount (source/recheck26.py) and what to know next to the verdicts
- `source/`: code; see source/CLAUDE.md

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
