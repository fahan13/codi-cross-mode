# cross_mode_idea/run26

Last updated: 2026-12-22
Protect: frozen

## Purpose
Side effects of REVERT: run 23's repaired model against the untouched one on public benchmarks (GSM8K, MMLU, IFEval), fast and thinking mode, with a
retrained placebo, an adapter-off check and a sampled read.

## Status
FROZEN 2026-12-22 before any data (FREEZE.txt). Waiting for the Kaggle run: attach the finished run 23 version (its output holds the 3 repaired adapters), or a small
dataset of run 23's labels and items (then they are retrained, about 1.6 h more). T4 x2, Internet on, 6 to 7 h (estimate); returns run26_results.zip.
When it is back: recheck from raw answers with own code, run tools/check_cuts.py, set run 25's NREP thinking reads next to NTOOL, file, add an explainer example.

## Files
- `DESIGN26.md`: questions, arms, reads, verdict rules, limits
- `FREEZE.txt`: frozen files' hash
- `run26_runner.ipynb`: Kaggle notebook (built by source/build_nb26.py)
- `source/`: code; see source/CLAUDE.md

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
