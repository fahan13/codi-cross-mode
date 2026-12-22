# cross_mode_idea/run24

Last updated: 2026-12-22
Protect: frozen

## Purpose
Fair reads of "just put the sheet in the prompt" on the untouched model, against REVERT's filed answers on the same questions
(run 20d's 360 fresh-fact questions, run 22b's 96 notes). Runs 20b, 20c, 20d and 22b read that baseline with 16 tokens only.

## Status
FROZEN 2026-12-21 before any read. DONE 2026-12-22 (Kaggle, 37 min of reads), rechecked from raw answers (matches).
Share right, fresh facts / notes (REVERT filed: 65.9% / 19.1%), and time against a fast answer:
- whole sheet, shows working (PRIMARY): 58.1% / 21.9%, 16x / 17x the time: **REVERT MORE ACCURATE on fresh (+7.9 points [1.5, 14.4]), UNCLEAR on notes (-2.8 [-13.5, 7.3])**
- only the right line, shows working: 85.6% / 45.8%, 7x / 10x: the read is more accurate on both sets
- only the right line, number at once: 32.5% / 3.1%, about the same time: REVERT more accurate on both; whole sheet, number at once: 6.7% / 1.0%: the same
- the filed prompt with 256 tokens instead of 16: 70.6% / 8.3%: UNCLEAR on both. So run 20d's 1.9% for this baseline came from the cut
- thinking + sheet, 2,048 tokens (notes): 66.7%, 167x (filed with 1,024 tokens: 55.2%)
LIMIT: counting the choice of facts as uncertain, the primary fresh difference is [-28, +37] points, so no winner is shown there (facts_x24.txt). The number-at-once
results hold with it. What may be claimed: ../docs/revert_definition.md.

## Files
- `DESIGN24.md`: pre-registered design (items, seven reads, verdict rules, what each outcome means)
- `DESIGN24_addendum.md`: two reading rules added before any data (lookup consequence; interval over facts), applied after the notebook
- `FREEZE.txt`: frozen files' hash
- `run24_results.zip`, `report_x24.txt`, `summary_x24.json`, `accuracy_vs_cost_24.png`: Kaggle output, report, chart
- `facts_x24.txt`: the addendum's interval over facts and questions
- `recheck_from_raw_files.txt`: own-code recheck (source/recheck24.py) and post hoc notes
- `run24_runner.ipynb`: Kaggle notebook (built by source/build_nb24.py)
- `source/`: code, items, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN24 note.
- Run 23's confirm notes are not used here.
