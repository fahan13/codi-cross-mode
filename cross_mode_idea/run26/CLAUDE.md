# cross_mode_idea/run26

Last updated: 2026-12-22

## Purpose
Side effects of REVERT: run 23's repaired model against the untouched one on public benchmarks (GSM8K, MMLU, IFEval), fast and thinking mode, with a
retrained placebo, an adapter-off check and a sampled read.

## Status
PAUSED 2026-12-22, NOT FROZEN, nothing run, no data. Design reviewed, code written and rehearsed on a tiny model; 7 fixes are open (OPEN_BEFORE_FREEZE.md), one of
them blocks the run. No notebook here until they are done. Run 25 (frozen) uses a byte copy of source/reads26.py.

## Files
- `DESIGN26.md`: questions, arms, reads, verdict rules, limits
- `OPEN_BEFORE_FREEZE.md`: what must be fixed before the freeze, and what was checked
- `source/`: code; see source/CLAUDE.md

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
