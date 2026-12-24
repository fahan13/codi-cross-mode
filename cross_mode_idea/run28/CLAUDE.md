# cross_mode_idea/run28

Last updated: 2026-12-24
Protect: frozen

## Purpose
Run 27's repair broke unit questions next to what it was trained on (2 g in mg: "The answer is 40."). Does practising nearby questions, on other facts than the tested ones, stop that, and is it the nearness that matters?

## Status
FROZEN 2026-12-23, RUN and filed 2026-12-24 (Kaggle), three seeds of both arms, nothing skipped. Recounted from raw answers: every verdict holds (IFEval only on the 135 of 256 prompts that could be scored here).
**OPEN: the repair is kept, five of eight damage tests pass, two show damage, one is unclear. NEARBY PRACTICE HELPS, but does not remove the damage.**
% right, untouched / run 27 (2 seeds) / control arm (general practice instead) / this one (seeds 201, 202, 203):
- The repair, 144 confirm notes, fast: 2.1 / 59.0 / 57.9 / **60.4** (65.3, 56.2, 59.7): REPAIR KEPT (run 23: 51.9), the same with nothing written for the model; NO LARGE COST against cleaner labels alone (62.3)
- LITTLE DAMAGE: GSM8K fast 80.5 / 76.8 / 80.2 / 78.8; IFEval 68.4 / 62.9 / 64.5 / 64.2 (a small loss is shown); GSM8K thinking 81.5 / 88.0 / - / 87.3; notes + sheet thinking 57.3 / 73.4 / - / 78.1;
  MMLU thinking 80.2 / 79.2 / - / 77.1
- **DAMAGED, size not bounded**: 10 sheet facts, never practised 49.5 / 17.5 / 13.7 / **38.7** (-10.8 [-15.0, -7.0]); 12 other unit facts, never practised 96.7 / - / 51.9 / **82.5** (-14.2 [-19.7, -8.9])
- UNCLEAR: the repaired drugs, no MME asked 93.8 / - / 16.3 / 88.9 (-4.9 [-10.4, +0.7]); these kinds of question were practised, with other drugs
- Nearby against general practice on both sets of unpractised unit facts: +27.1 points [22.9, 31.2]; with the 22 facts drawn again +28.0 [17.2, 40.1]
- New dose patterns (64 notes, no training note has them): 3.1 / - / 18.2 / 20.3
- The control arm is badly damaged next to the repair: gives the MME in 90 to 100% of answers when total mg was asked
- Post hoc, where the rest sits: mostly bare numbers. 12 unit facts: nearly all in "The chart says 4 yards, but the form asks for feet ..." (93.3 -> 54.8; "How much is ... when measured in ...": 97.1 -> 99.0). That
  wording was also hit hardest in the control arm (22.2); why is not known, neither was practised. 10 sheet facts: about 70% of the net loss is glucose and calcium
- **Deviation:** 775 of 900 practice questions passed the filter, unevenly: 336 are dose arithmetic, urea 5, bilirubin and uric acid 0, so 19 of the 21 planned relations were practised and hardly any uneven lab factor
Limits: the unit facts and the repaired drugs were read in fast mode only, so damage to them in thinking mode is unknown; one model, one recipe, one amount of practice; short made questions; topic and question format are not separated (the control answers were longer); four sheet facts have nothing to lose; insulin and oxygen in the 12
facts resemble practised questions (the eight plain conversions alone: 95.0 -> 74.2). Seeds differ (unit facts 90.0 / 75.8 / 81.7; repaired drugs 92.7 / 79.2 / 94.8).
What may be claimed: ../docs/revert_definition.md. The Kaggle output holds the only copies of the six adapters (run 29 needs them attached): do not delete that version.

## Files
- `DESIGN28.md`: question, arms, eight damage tests, verdict rules, what the run can see, limits, review
- `FREEZE.txt`: frozen files' hash
- `run28_runner.ipynb`: Kaggle notebook (built by source/build_nb28.py); only `HOURS_I_HAVE` is edited by the user
- `run28_results.zip`, `report_x28.txt`, `summary_x28.json`, `repair_and_damage_28.png`: Kaggle output, report, chart (raw answers, no adapters)
- `recheck_from_raw_files.txt`: own-code recount (`source/recheck28.py`), cut answers, fairness, post hoc reads
- `source/`: jobs (`source/run28.py`), practice and new tests (`source/near28.py`), rules (`source/analysis_x28.py`), run 27's right/wrong per question (`source/filed27.json`), tests
  (`source/test_28.py`), rehearsal (`source/drive28.py`); the rest are byte copies of run 27's

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
