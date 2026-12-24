# Do the results mean what we say? (2026-12-23)

Asked by Fahan: not only whether the numbers match the raw files, but whether each measurement means what we claim. Runs 25 to 27 first (the search of 2026-12-22 stopped before them), then
the main claims of runs 11 to 24. Everything here is post hoc. Scripts and output: `meaning_check_2026-12-23_scripts/`.

## Changes a claim
**1. On notes, the repair mostly repeats the labels it saw for the same dose.** The 144 fresh notes are new texts, but most use a dose pattern (drug, strength, tablets, times a day) from the
training notes. Split by what the training labels said about that same pattern, % right:

| Labels in training for this dose pattern | Run 23's repair | Run 27 (cleaner labels) | Trained on true answers | Thinking + sheet (2,048) |
|---|---|---|---|---|
| at least half right | 73.0 (84 notes) | 77.8 (99) | 96.8 | 61.9 |
| most wrong | 19.0 (35) | 10.0 (15) | 91.4 | 40.0 |
| none | 26.7 (25) | 21.7 (30) | 85.3 | 68.0 |

(The last two columns use run 23's split.) Right labels against the rest: +50.8 points [40.2, 61.1], the same inside each drug (+50.7). Where most labels were wrong, half of the
repaired model's answers equal one of those wrong labels (run 27: two thirds).
- Say: it carries over to new wording, and much less to doses it was not taught correctly. Do not say it works on "new notes" without this.
- This is not a limit of the method as such: training on true answers for all 1,600 notes gives 85.3 where run 23 had no label. Missing and wrong labels are the main problem. Newness may matter too: on the 11 notes
  whose pattern is in no training note at all, that model gets 69.7%.
- Run 20d does not have this problem: 900 of REVERT's 1,080 answers on the fresh facts are about amounts not in its training, and 64.6% of them are right (72.8% on the other 180). Counted a second time with another definition of "amount": 903 answers, 64.3%.
- Run 22 lies in between: 39.2% right on amounts not in training, 67.2% on the others (true answers 56.9 and 78.5).

**2. The filed split "67.4% on 118 trained regimens, 21.2% on 26 others" (run 27) was read too strongly.** 15 of the 26 patterns were in the training notes but had no label that passed the checker;
11 were in no note. The model trained on true answers gets 94.9 and 87.2, so "every version is right far less often there" is wrong. The 26 are not harder: thinking + sheet gets 69.2, against 55.1
on the 118 (56.8 with cut answers read from the thinking).

**3. "What is practised survives, what is not practised is lost" says more than the runs show.**
- IFEval and MMLU were not practised in run 27, only other general questions, and they held. So protection reached related tasks.
- Run 27 changed several things at once: practice, cleaner labels, about half the dose steps (2,815 against 5,448) and no bare maths answers. Which one helped is not known.
- What broke is what looks most like a dose question. Nothing far from the practice was tested.
- Say: "the kinds of task covered by the practice showed little damage; nearby unit questions, which it did not cover, broke".

- Since then (2026-12-24): run 28 practised nearby unit questions on other facts. The same five facts keep 77.7% (untouched 97.0, both counted by `run28/source/recheck28.py`), so practice reached unpractised facts too, not fully.

## Needs a sentence next to the number
**4. Run 27's drop from 49.5% to 17.5% is carried by five facts.** On the five the untouched model knew (g to mg, L to mL, mg to mcg, kg to lb, glucose) it falls from 93.0% to 34.5%. On the other five it had
almost nothing to lose (6.0% to 0.5%). It is not only the missing working: with a number at once, the same five fall from 51.0% to 22.5%. The verdict LARGE DAMAGE holds.

**5. The fast maths damage in run 26 was partly trained in.** The pools of runs 22 to 26 hold 60 school maths questions per seed with "The answer is X" as the answer, for the repair and for the placebo.
So "80.5% to 6.7%" is not damage to an untouched skill. The damage on IFEval and MMLU is: neither was in the training.

**6. Run 27's gains in thinking are not better reasoning.** On notes with the sheet, finished answers are right as often as before (77.0%, untouched 79.2%). The gain is in answers whose thinking was cut off
(68.4% against 30.2%), where the repaired model can fall back on what the training taught it.

**7. Part of the MMLU loss in thinking (run 26) is form.** 43 of the 288 repaired answers (15%) name no letter at all, for example "The answer is 6000."

**8. "A fact is repaired as well as it is labelled" is relative to script labels.** Cortisol has 93.3% right labels and 27.2% right answers after the repair, but script labels reach only 26.7% too.
The 0.98 correlation is between label quality and REVERT as a share of script training.

**9. "Fault removed" is not "right" in the planted runs.** Run 11: the planted fault falls from 34.8% to 2.3%, and right answers rise from 0.7% to 32.3%. The model that never had the fault gets 41.8%.

**10. Run 25's 738 cleaner labels are not simply a selection of the 852.** 728 of the notes are among the 852 and 10 are new; 96 labels changed when the answer was read again from the end of the thinking.
So "cleaner" means filtered, corrected and fewer at once.

**11. Run 19's "untouched 41.3%" on ordinary maths is a cut read.** Its fast answers had at most 160 tokens (`FAST_MAX`). With 512 tokens run 26 gets 80.5% on 200 such questions. The number-only
models' 15.8% are short answers and not affected, so the loss was larger than shown. (Found by the thread that checks the report; the 160 is confirmed here, the raw answers of that read were not stored.)

## Checked, holds
- Run 20d (0 to 65.9%, placebo 0.1%, script labels 78.4%), run 22 (57.3% against 34.0%, with its limits) and run 24 (all shares): no cut answers in the fast reads that matter, and the pasted-sheet reads
  with working were cut on at most 1 answer (the older 256-token read: 8 of 360 and 32 of 96).
- Run 23: "no clear winner" against thinking + sheet stays right. At 2,048 tokens 23% of its thinking was still unfinished.
- Run 27: none of the new model's answers on the unit facts was cut, 2 of the untouched model's 200 were.
- Counts: the filed recounts of runs 5 to 20b were run again and give the same numbers, except bootstrap intervals that differ by up to 0.1 point (run 10). Runs 1 to 3 (audit scripts), 4, 18, 20c and 21c
  (new code) match their reports, and run 21a now has its first recount (`run21a/recheck_from_raw_files.txt`): it holds.

## For the next design
Test notes should include dose patterns that no training note has, reported on their own, and the split should be written down before the run. In `workflow/CARRY_FORWARD.md`.
