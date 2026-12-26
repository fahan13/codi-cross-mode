# cross_mode_idea/run31

Last updated: 2026-12-25
Protect: frozen

## Purpose
Run 28 could train on only 738 of 1,600 notes, because thinking was cut or refused on the rest. Does giving the untouched model twice the room and two or three asks on those 862 notes, and training on the extra answers too, make the repair stronger than run 28's?

## Status
FROZEN 2026-12-24 before any data. RUN and filed 2026-12-25 (Kaggle, three seeds, nothing skipped). Recounted from raw answers: every verdict holds (IFEval could be scored here on 135 of 256 prompts only and is not confirmed).
**BETTER than run 28 on the 144 confirm notes: 69.7% (67.4 / 70.8 / 70.8) against 60.4, +9.3 [+4.4, +14.3], with seeds drawn again [+1.6, +17.1]. Damage OPEN and worse than run 28's: four of eight tests damaged.** Run 30 stays the main version.

| % right | untouched | run 28 | run 31 | change against untouched |
|---|---|---|---|---|
| 144 confirm notes, fast (the repair) | 2.1 | 60.4 | **69.7** | kept |
| 96 dev notes, fast | 0.0 | 77.8 | 77.4 | |
| 64 notes with new dose patterns | 3.1 | 20.3 | 20.3 | |
| GSM8K fast / GSM8K thinking | 80.5 / 81.5 | 78.8 / 87.3 | 76.8 / 89.2 | little damage, both |
| notes + sheet, thinking / MMLU, thinking | 57.3 / 80.2 | 78.1 / 77.1 | 76.7 / 78.1 | little damage, both (limit 15) |
| IFEval fast | 68.4 | 64.2 | 61.6 | **damaged**, -6.8 [-11.2, -2.6] |
| 10 sheet facts, fast | 49.5 | 38.7 | 40.5 | **damaged**, -9.0 [-12.8, -5.3] |
| 12 other unit facts, fast | 96.7 | 82.5 | 86.9 | **damaged**, -9.7 [-15.0, -4.7] |
| the repaired drugs, no MME asked, fast | 93.8 | 88.9 | 78.5 (92.7 / 68.8 / 74.0) | **damaged**, -15.3 [-21.9, -8.7] |

- Labels: 651 of the 862 notes got one, 476 right (73.1%); two asks agree 82.5% right, only answer 66.2%
- **The gain is on the confirm notes only.** Dev notes do not move; both together +5.4 [+1.9, +8.9], with seeds drawn again [-0.4, +11.0]
- **What caused it is not separated:** more labels, more dose steps (2,810 -> 4,660) and practice answers that are 77.8% those of run 28. The split fixed beforehand is mixed: notes whose labels changed +27.1 (16 notes), but 62% of the gain is in patterns that were already mostly right
- Post hoc: on the repaired drugs it often gives the daily MME when the total mg or the tablets were asked (36 of 62 wrong answers), in seeds 202 and 203
Limits: one small model; known notes; two sessions, no fresh copy of run 28's arm; the word BETTER does not survive leaving out seed 202 or 203. What may be claimed: ../docs/revert_definition.md. The Kaggle output holds the only copies of the three adapters: do not delete that version.

## Files
- `DESIGN31.md`: question, how labels are picked, verdict rules, what the run can see, limits, review
- `FREEZE.txt`: frozen files' hash
- `run31_runner.ipynb`: Kaggle notebook (built by source/build_nb31.py); only `HOURS_I_HAVE` is edited by the user
- `run31_results.zip`, `report_x31.txt`, `summary_x31.json`, `more_labels_31.png`: Kaggle output, report, chart (raw answers, no adapters)
- `recheck_from_raw_files.txt`: own-code recount (`source/recheck31.py`), what the filed report does not say, post hoc reads
- `source/`: jobs (`source/run31.py`), the 862 notes with their unfinished thinking and run 28's filed results (`source/data31.b64`, made by `source/make_data31.py`), rules (`source/analysis_x31.py`), the design's rough forecast (`source/forecast31.py`),
  tests (`source/test_31.py`), rehearsal (`source/drive31.py`); the rest are byte copies of run 28's

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
