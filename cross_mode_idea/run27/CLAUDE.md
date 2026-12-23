# cross_mode_idea/run27

Last updated: 2026-12-23
Protect: frozen

## Purpose
Can one repair keep its gain on dose notes and cost little elsewhere while it is switched on? Run 25's cleaner labels, mixed with the untouched model's own maths, notes and general
thinking and its ordinary fast answers. Judged against damage limits set before any data.

## Status
FROZEN 2026-12-22, RUN 2026-12-23 (Kaggle, 4.6 h): seeds 201 and 202 trained and read on every test, seed 203 skipped for time. Recounted from raw answers: every verdict holds.
**PROVISIONAL (2 of 3 seeds): NOT ACHIEVED.** Five of six damage tests pass, one fails badly.
% right, untouched / run 23's repair / this one (seeds 201, 202):
- The repair, 144 fresh notes, fast: 2.1 / 51.9 / **59.0** (61.1, 56.9): REPAIR KEPT, the same with nothing written for the model; against cleaner labels alone (62.3) NO LARGE COST
- LITTLE DAMAGE: GSM8K fast 80.5 / 6.7 / 76.8; IFEval 68.4 / 35.3 / 62.9 (a small loss is shown; close pass, interval ends at -10.0); GSM8K thinking 81.5 / 50.7 / 88.0; notes + sheet
  thinking 57.3 / 48.3 / 73.4; MMLU thinking 80.2 / 59.0 / 79.2
- **LARGE DAMAGE: 10 sheet facts not trained on, fast, own words: 49.5 / not read / 17.5** (15.5, 19.5). Forced start 26.0 / 4.5 / 11.5
- Why (post hoc): on questions that look like dose questions it answers with a bare number (92% of these answers; 11% of those right, untouched 48% on the same questions). 2 g in mg: "The answer is 40." GSM8K and IFEval never get a bare
  "The answer is X"
- Post hoc: 67.4% right on the 118 fresh notes whose dose regimen was in the training, 21.2% on the other 26 (cleaner labels alone 67.8 / 37.2, run 23's repair 56.5 / 30.8,
  trained on true answers 94.9 / 87.2). 15 of the 26 were in the training notes without a label that passed. What this split and the 49.5 -> 17.5 drop mean: ../docs/meaning_check_2026-12-23.md
Limits: two seeds, one model; the notes + sheet gain is on notes much like the practised ones (90 of 96 regimens trained on); the GSM8K gain is finishing more often, not better maths; the mix's parts are not separated.
A third seed can no longer turn this into a pass; it would only make the numbers three-seed ones (about 3 h, estimate: attach this version's output and run the notebook again).
What may be claimed: ../docs/revert_definition.md. The Kaggle output holds the only copies of the two adapters and of what a resume needs.

## Files
- `DESIGN27.md`: question, arms, training mix, six damage tests, verdict rules, what the run can see, limits, review
- `FREEZE.txt`: frozen files' hash
- `run27_runner.ipynb`: Kaggle notebook (built by source/build_nb27.py); only `HOURS_I_HAVE` is edited by the user
- `run27_results.zip`, `report_x27.txt`, `summary_x27.json`, `repair_and_damage_27.png`: Kaggle output, report, chart
- `recheck_from_raw_files.txt`: own-code recount (source/recheck27.py) and post hoc reads
- `source/`: code; see source/CLAUDE.md

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
- Two finished seeds give a provisional verdict only.
