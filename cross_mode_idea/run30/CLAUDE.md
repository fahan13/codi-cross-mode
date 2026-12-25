# cross_mode_idea/run30

Last updated: 2026-12-25
Protect: frozen

## Purpose
The final version of the repair: run 28's training with wider nearby practice (48 kinds of question, 11 wordings, same amount), then, fixed beforehand, a cut to the 4 strongest of 32 directions of each layer's update. Does it keep the repair with little damage on ten tests?

## Status
FROZEN 2026-12-24 before any data. RUN and filed 2026-12-25 (Kaggle, three seeds, nothing skipped). Recounted from raw answers: the verdict holds (IFEval only on the 135 of 256 prompts that could be scored here).
**Verdict: A REPAIR WITH LITTLE DAMAGE, on all ten tests. By the rule fixed beforehand this is now the main version, in place of run 28's.** Always quoted with: run 28's repair was 60.4%; by run 29's stricter rule REPAIR KEPT as well; and what is still broken:
**glucose and calcium from mg/dL to mmol/L (9 of 14 right untouched, 4 of 42 now).** The filed report prints "none" there because its code did not look at directions on the sheet facts (correction in `recheck_from_raw_files.txt`).

| % right | untouched | run 28's repair | run 28's, cut (run 29) | this version (three seeds) | change against untouched |
|---|---|---|---|---|---|
| 144 confirm notes, fast (the repair) | 2.1 | 60.4 | 55.3 | **57.2** (54.9 / 56.2 / 60.4) | KEPT: +5.3 [-0.9, +11.6] against run 23's 51.8 |
| GSM8K fast | 80.5 | 78.8 | 82.7 | 81.7 | +1.2 [-3.2, +5.3] |
| IFEval fast | 68.4 | 64.2 | 65.4 | 65.5 | -2.9 [-6.4, +0.7] |
| GSM8K thinking | 81.5 | 87.3 | 90.5 | 88.5 | +7.0 [+3.3, +11.0] |
| notes + sheet, thinking (limit 15) | 57.3 | 78.1 | 72.2 | 70.8 | +13.5 [+4.9, +22.6] |
| MMLU, thinking (limit 15) | 80.2 | 77.1 | 77.4 | 78.5 | -1.7 [-6.2, +2.4] |
| 10 sheet facts, fast | 49.5 | 38.7 | 48.2 | 47.3 (46.5 / 48.5 / 47.0) | -2.2 [-5.7, +1.2] |
| 12 other unit facts, fast | 96.7 | 82.5 | 95.0 | 99.2 | +2.5 [-0.3, +5.8] |
| the repaired drugs, no MME asked, fast | 93.8 | 88.9 | 93.8 | 89.6 (93.8 / 88.5 / 86.5) | -4.2 [-9.4, +0.7], narrow |
| 12 fresh unit facts, fast (new) | 84.2 | - | - | 88.9 (83.3 / 92.5 / 90.8) | +4.7 [-0.6, +10.6] |
| unit and drug questions, thinking (new) | 87.5 | - | - | 89.4 | +1.9 [-0.6, +4.7] |

- The cut costs no shown part of the repair: 58.8 at full strength, -1.6 [-4.9, +1.6]. Against run 28's full repair -3.2 [-7.4, +0.9]: lower, not a shown loss
- Notes with new dose patterns stay hard: 20.8% of 64 (untouched 3.1, run 28 20.3)
- Before the cut, wider practice does better than run 28's on the 22 unpractised unit facts: +9.0 [+6.5, +11.7] (described only, two sessions). After the cut the two versions are not told apart there (+0.9 [-0.6, +2.6], post hoc)
- Post hoc: tablets to dispense with 2 tablets a dose fall from 9 of 10 to 7 / 6 / 2; litres to US gallons is back (13 of 15, run 28 1 of 15)

Limits: one small model; the same three seeds and dose training data as run 28; the 144 notes known since run 23, most repeat a trained dose pattern; eight of the ten tests were read before this recipe was fixed; the repaired-drug questions are of kinds practised with other drugs; practice and cut came together, so
which did how much is not isolated. Little damage = a loss of 10 (15) points on average is ruled out on these tests, not that there is none.
What may be claimed: ../docs/revert_definition.md.

## Files
- `DESIGN30.md`: question, arms, practice, ten tests, verdict rules, limits, review
- `FREEZE.txt`: frozen files' hash
- `run30_runner.ipynb`: Kaggle notebook (built by source/build_nb30.py); only `HOURS_I_HAVE` is edited by the user
- `run30_results.zip`, `report_x30.txt`, `summary_x30.json`, `repair_and_damage_30.png`: Kaggle output, report, chart (raw answers, no adapters)
- `repair_and_damage_30_complete.png`: the same chart with the bars the filed one leaves out (`source/chart30_complete.py`)
- `recheck_from_raw_files.txt`: own-code recount (`source/recheck30.py`), the correction to the list of broken facts, cut answers, post hoc reads
- `source/`: jobs (`source/run30.py`), practice and fresh test (`source/near30.py`), rules (`source/analysis_x30.py`), filed answers of runs 28 and 29 as right/wrong per question (`source/filed30.json`, made by `source/make_filed30.py`),
  tests (`source/test_30.py`), rehearsal (`source/drive30.py`); the rest are byte copies from runs 28 and 29

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
