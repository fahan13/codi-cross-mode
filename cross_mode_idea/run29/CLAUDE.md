# cross_mode_idea/run29

Last updated: 2026-12-24
Protect: frozen

## Purpose
Can the damage of a finished repair be taken away afterwards, without training? Saved repairs are turned down or cut to their strongest directions; one setting per repair is picked on maths and unit questions that are no test and 96 dev notes, and read on run 28's eight damage tests.

## Status
FROZEN 2026-12-23, before run 28 had any data. RUN and filed 2026-12-24 (Kaggle): run 23's and run 28's repair, three seeds each, nothing skipped; run 27's was not attached. Recounted from raw answers: every verdict holds (IFEval only on the 135 of 256 prompts that could be scored here).
**Both NOT ACHIEVED, for opposite reasons. Run 23's repair (no practice) stays badly damaged when weakened; run 28's (with practice) loses most of the damage that was left, for about 5 points of the repair.**

| % right | untouched | run 23's, full | run 23's at S70 (picked) | run 28's, full | run 28's at K4 (picked) |
|---|---|---|---|---|---|
| 144 confirm notes, fast (the repair) | 2.1 | 51.8 | 50.5, KEPT | 60.4 | **55.3** (56.9 / 53.5 / 55.6), **WEAKER** -5.1 [-8.3, -2.1] |
| GSM8K fast | 80.5 | 6.7 | 25.3 LARGE DAMAGE | 78.8 | 82.7 little |
| IFEval fast | 68.4 | 35.3 | 50.5 LARGE DAMAGE | 64.2 | 65.4 little |
| 10 sheet facts, fast | 49.5 | 4.5 | 11.5 LARGE DAMAGE | 38.7 | 48.2 little, -1.3 [-4.8, +2.2] |
| 12 other unit facts, fast | 96.7 | 24.7 | 35.8 LARGE DAMAGE | 82.5 | 95.0 little, -1.7 [-6.4, +3.1] |
| the repaired drugs, no MME asked, fast | 93.8 | 8.7 | 15.3 LARGE DAMAGE | 88.9 | 93.8 little, -0.0 [-4.9, +4.9] |
| GSM8K thinking | 81.5 | 50.7 | 81.0 little | 87.3 | 90.5 little |
| notes + sheet, thinking | 57.3 | 48.3 | 46.9 UNCLEAR | 78.1 | 72.2 little (worse than full: -5.9) |
| MMLU, thinking | 80.2 | 59.0 | 70.1 DAMAGED | 77.1 | 77.4 little |

- **Still broken at K4 (post hoc): litres to US gallons, 1 of 15 right** (untouched 5 of 5; gallons and litres together 100 -> 53 -> 47). The 95.0 hides it, partly because micrograms to nanograms rises above the untouched model (70 -> 97). With whole facts drawn again
  the 12 unit facts are -1.7 [-12.8, +6.9], so a loss of 10 points is ruled out over questions, not over facts; the 10 sheet facts still pass (own reader -3.2 [-8.5, +1.0])
- S70 = the update times 0.7. K4 = only the 4 strongest of 32 directions per layer. Run 28's repair at K4 passes all eight tests, and is NOT ACHIEVED only because the repair itself loses a shown 5 points
- Run 23's repair: no setting comes near on the picking questions. At half strength (S50) the notes fall to 40.7 and ordinary maths and unit questions are still 45.8 (untouched 88.3)
- What does come back for run 23's repair: GSM8K thinking (50.7 -> 81.0); seven of its eight tests show less damage than at full strength
- Notes with new dose patterns, run 28's repair: 20.3 -> 21.9
- Post hoc: K4 against run 23's repair at full strength on the notes +3.5 [-2.1, +9.0]; K4 is not clearly better than S70, S85 or K8 on the picking questions; S85 and K8 lose nothing that can be shown on the notes, but their damage tests were NOT read
- The switch (described only): both rules fire on every dose note; it is true by construction that nothing changes where they do not fire. Not a test

Limits: runs 23 and 28 differ in more than practice (cleaner labels, half the dose steps, no bare maths answers) and were read at different settings, so what made the difference is not isolated. With seeds drawn again too, the repair's loss is -5.1 [-12.0, +1.8]. The 96 dev
notes of the choice are also the notes-thinking test, in another mode; the other seven tests and the 144 notes had no part in it. One model, one rank, seven settings, uniform over layers. Little damage = a loss of 10 (15) points is ruled out on these tests, not that there is none. Unit facts and repaired drugs read in fast mode only. The same eight tests as run 28.
What may be claimed: ../docs/revert_definition.md.

## Files
- `DESIGN29.md`: question, settings, how one is picked, verdict rules, limits, review
- `FREEZE.txt`: frozen files' hash
- `run29_runner.ipynb`: Kaggle notebook (built by source/build_nb29.py; run 28's frozen files travel packed in one cell); only `HOURS_I_HAVE` is edited by the user
- `run29_results.zip`, `report_x29.txt`, `summary_x29.json`, `strength_and_damage_29.png`: Kaggle output, report, chart (raw answers, no adapters)
- `recheck_from_raw_files.txt`: own-code recount (`source/recheck29.py`), cut answers, post hoc reads
- `source/`: jobs (`source/run29.py`), rules (`source/analysis_x29.py`), tests (`source/test_29.py`), rehearsal (`source/drive29.py`); the rest are byte copies of run 28's

## Rules
- Nothing listed in the freeze changes after it, except by a dated correction file.
