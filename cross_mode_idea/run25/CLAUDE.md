# cross_mode_idea/run25

Last updated: 2026-12-22
Protect: frozen

## Purpose
Run 23's repair on notes again, with the untouched model's own thinking mixed into the training (run 10b's replay): does the thinking mode
survive, and what does it cost on the notes? Side arms: a gentler learning rate (one seed), and fewer but cleaner labels.

## Status
FROZEN and DONE 2026-12-22 (Kaggle, about 9.7 h, all jobs finished), recounted from raw answers: every verdict holds.
- H1 thinking mode: GSM8K **PREVENTED**: untouched 81.5% right, with replay 88.3% (87.5 / 88.0 / 89.5), without replay 50.7% (run 26). Notes + sheet **UNCLEAR**: 57.3% to 47.6%
  (41.7 / 51.0 / 50.0), -9.7 [-19.4, +0.4], no better than without replay (48.3%). So the replay keeps the thinking mode on the kind of question that was replayed.
- H2 cost on the 144 fresh notes: **NO LARGE COST**: 53.9% against 51.9%, +2.1 [-2.6, +6.7]
- H3 cleaner labels: **HELPS**: 62.3% (71.5 / 54.9 / 60.4), +10.4 [+5.1, +16.0]; with the seeds drawn again too [+2.1, +18.1] (post hoc)
- Descriptive: **the normal fast mode is still broken with the replay**: GSM8K without a forced start 79.5% to 7.8%; 97-99% of answers are only "The answer is X"
- Descriptive, one seed: rate 2e-5 without replay also keeps GSM8K thinking (88.0%) but not notes thinking (42.7%), learns less on the dev notes (41.7% against 72.9%, same seed) and breaks fast GSM8K too (11.5%)
- Untrained sheet facts, fast: untouched 26.0%, replay 12.2%, cleaner labels 1.8%
Limits: one model; the GSM8K gain is mostly finishing more often (78% to 89%), not better maths when finished (98% and 94%); damage of the cleaner-label arm was not read; no single
arm combines cleaner labels, thinking replay and ordinary fast answers. What may be claimed: ../docs/revert_definition.md.
The Kaggle output holds the only copies of the trained adapters (`adapters/`, not in the zip).

## Files
- `DESIGN25.md`: pre-registered design (arms, reads, verdict rules, limits)
- `FREEZE.txt`: frozen files' hash
- `run25_runner.ipynb`: Kaggle notebook (built by source/build_nb25.py)
- `run25_results.zip`, `report_x25.txt`, `summary_x25.json`, `thinking_mode_25.png`: Kaggle output, report, chart
- `recheck_from_raw_files.txt`: own-code recount (source/recheck25.py) with run 26's answers next to it, and post hoc reads
- `source/`: code, packed run 23 data, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN25 note.
