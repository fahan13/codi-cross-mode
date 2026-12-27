# Run 33: the combined version at run 30's cut. Design, fixed before any run-33 data (2026-12-27)

## Why this run
Run 32 was made by another contributor and is not filed in this repo (results zip sha256 6ea5882bd8483b671d9930a94e01468df4960378b309cec5f3e0c246bb0c506d, recounted from the raw answers before this design). It took run 30's training and changed the labels and their form: the model reads three numbers from a note (amount in one piece, pieces each time, times a day), a program does the arithmetic, and the training target
is the factor and a short written working ("1 mg codeine = 0.15 MME. 60 x 1 x 2 = 120. 120 x 0.15 = 18. The answer is 18.") instead of a bare number; 320 steroid and cortisol questions with ready-made answers were added. Without any cut it gets 84.7% of the 144 notes (run 30: 57.2) and 82.8% of 64 notes with new dose patterns (run 30: 20.8; none of the 64 is in its training), but it fails two damage
tests: taught drugs with no MME asked 93.8 -> 85.8, glucose and calcium 30.8 -> 16.4. Its own rule picked the version without a cut; in that picking table run 30's cut scored lowest of six settings (1.673, no cut 1.753), and its mean over maths and unit questions was the same as without the cut (90.6). At run 30's cut only three things were read, all afterwards: notes 73.6, the 120 glucose and calcium questions 24.7 (-6.1 [-13.6, +1.4]; calcium from mmol/L to mg/dL 30% untouched, 0 in all three seeds), and the small sets used for picking. The other damage tests were never read there.
What each outcome changes: a full pass = this version at the cut becomes the main one, with its limits; the middle outcome (below) = run 30 stays the main version and this one stands next to it as the stronger repair with a named fault; not achieved or open = run 30 stays, and this version is described with its damage.

## Question
Does the combined version, cut to the 4 strongest of its 32 directions, stay a clearly stronger repair than run 30 with little damage on run 30's tests and on fresh glucose and calcium questions?
This is a measurement more than a contest for the main version: only a full pass changes that. Expected: no full pass. Drawing 240 questions again from run 32's 120 old glucose and calcium answers at the cut, the rule below was met in about 1 of 100 tries (one seed lost 16 points there); if the true loss were half as large, in about 8 of 10. More questions do not change this (480: the same). The test stays in, because the fault is known, and the middle outcome is named beforehand instead. OPEN is likely too: the taught-drug test has 96 questions, and redrawing run 30's own answers there passes in only about half of the tries.

## Arms (Qwen3-1.7B, revision 70d244cc). Nothing is trained and nothing is picked
| arm | what | role | seeds |
|---|---|---|---|
| **combined, cut** (C, K4) | run 32's combined adapters, cut by `run29.slim` as in run 30 | the verdict | 201, 202, 203 |
| combined, no cut (C, FULL) | the same adapters; filed answers, new only on GC2 and in thinking mode | what the cut gives and takes; the known damaged version on the new test (C18) | same |
| bare answers (B) | run 32's control: same labels, steps and questions, target "The answer is 18." | what the written working does | same |
| run 30 | filed answers; on GC2 only if its output is attached (described: C against run 30 on the same fresh questions) | the version to beat | same |
| untouched (U) | filed answers; read now on GC2 and in thinking mode | baseline | - |
| **reading + calculator** | the untouched model with run 32's two reading prompts, then a program multiplies by the sheet's factor. No training | baseline that was missing | - |

## Measures and rules (fixed now)
**Repair**: the 64 notes with new dose patterns (NEWF), fast, same reader and room as run 30's filed answers. BETTER = at least 10 points above run 30 on average, above it in each seed, and a sign test over the questions under 0.05. WORSE = below with the sign test under 0.05. Else NO CLEAR DIFFERENCE.
The 144 notes at the cut are already known (73.6), so they are printed and are no part of the rule. They are read again only to check that the right adapter is loaded.
**Damage**, cut version against untouched, with run 27's frozen rule (LITTLE DAMAGE = a loss as large as the limit is ruled out on average and no seed loses it; LARGE; DAMAGED, size not bounded; UNCLEAR):
- run 30's tests with its limits: maths fast, IFEval, maths thinking, FACTF, NEARF, DRUGF, FRESHF 10 points; notes + sheet thinking and MMLU thinking 15. UNITT, 208 unit and drug questions in thinking mode, 10 points, is read after the others: with it the verdict stands on eleven tests; if fewer than two seeds have it, on the other ten, and the verdict's name says so.
- **GC2**, new: 240 fresh glucose and calcium questions, 60 per fact and direction, run 32's three wordings, numbers it did not use in that direction. Limit 10 points on all 240 together. Directions and wordings are printed, not judged. GC2 is NOT TESTABLE if the untouched model gets under 20%, or if it would pass but does not show a loss for the version without the cut, whose damage is known (upper end of the interval not under 0).

**Overall**:
- A STRONGER REPAIR WITH LITTLE DAMAGE = BETTER, and LITTLE DAMAGE on all eleven (run 30's ten and GC2).
- GLUCOSE AND CALCIUM NOT PASSED (GC2's own word: UNCLEAR, DAMAGED or LARGE); A STRONGER REPAIR, LITTLE DAMAGE ON THE OTHER 10 TESTS = BETTER, run 30's ten pass, GC2 does not. The fault stands first and is always quoted. This outcome was added because the fault was already seen. Run 30 has a fault there too (found in its recheck, not by its report) and never took such a test, so the difference to run 30 on GC2 is printed under the verdict; if run 30 is not attached, it says that nobody knows which of the two is worse there.
- NOT ACHIEVED = WORSE, or LARGE DAMAGE on any of run 30's ten.
- OPEN = anything else, GC2 NOT TESTABLE included.

Three seeds are the verdict, two PROVISIONAL, fewer none; a seed counts when NEWF and all tests of the verdict are read, and only those seeds enter the repair word and the damage words.
**Which version is the main one**: this one only on a full pass; else run 30's stays.
**Named with every verdict** (C18): each fact that loses 20 points or more and each direction, wording or shape of question that loses 40 or more, and any of them that starts at 20% or more and falls to half or less, in every short test; groups where the untouched model has under 20% are listed apart, because they cannot fall; the share of answers that did not finish (at the cut 43 of run 32's 360 glucose and calcium answers never did).

**Other questions**, fixed now, no part of the verdict. Each is called only when the 95% interval over questions excludes 0 and the difference is at least 10 points; otherwise NOT SHOWN:
1. Do the factor and the written working in the target help on new dose patterns? NEWF, C against B without the cut (main) and at the cut. B was never read there.
2. Is training better than one fast reading + calculator without training? The 64 new-pattern notes are the main comparison; the 144 are printed too. C at the cut and without it. Expected: about the baseline's 78.8% on the 1,600 training notes, so for the cut version no win or a loss is likely on the 144 (it has 73.6).
3. Do steroid facts taught in fast mode show in thinking mode, for C and for B, and do the factor and working add to it? 48 questions, 8 per fact, thinking on, no sheet; C and B without the cut against untouched. None was trained on, none is among the 48 that run 32 read in thinking mode. The untouched model also answers them in fast mode.
4. Does GC2 see the damage of the version without the cut? If not, GC2 cannot clear the cut version either (NOT TESTABLE, above).

Described only: every damage test (IFEval aside) split into answers that are only a number and answers with working (definition of run 28's recount), beside the untouched model on the same questions; which questions fall in which part is the model's own doing, so the split shows a pattern, not a cause. Also the 720 steroid and cortisol questions at the cut (what the cut takes from the added facts).

## Fairness
- Same questions, prompts, scorer and room on both sides: fast 512 tokens (the 720 steroid questions 128, as filed), IFEval 1,280, thinking 2,048 + 512 (notes 1,024 + 512). The baseline gets 64 tokens to copy the order and 48 for the three numbers, as in run 32's label step; each row stores tokens and whether both parts ended.
- Run 30 and the untouched model were read in earlier sessions with the same code; before anything counts, each adapter must give the same right/wrong as its filed answers on at least 95% of the 144 notes, or everything on it is skipped. C is checked the same way at the cut; a mismatch there stops nothing but is printed as a caution under the verdict. Thinking is read 16 at a time as in run 30 (run 32: 32).
- C and run 30 differ in labels, number of labels, target and added steroid questions at once. BETTER says that the whole version is better, not why. Only C against B isolates the target (factor and working together).
- Reading + calculator is told which drug is meant and gets a perfect factor and perfect arithmetic; its prompts were chosen by run 32 on 72 of the training notes. The trained model gets the plain question. So it is a baseline for notes with a named drug, not for free questions. It is also one half of the two readings that made the training labels, without their filters: a floor, and part of the trained model's own teacher, not the strongest untrained method.

## Limits to state with the result
One model, one recipe, one cut, chosen in run 29 on other adapters. All tests but GC2 have been read in earlier runs, two of them (NEWF, FRESHF) only since run 28 and 30, and the glucose and calcium weakness was known, so GC2 is new questions for a known fault. The cut's repair and its old glucose and calcium result were seen before this design. 64 notes give intervals of about 10 points each way.
The labels come from the model's own reading and a program; thinking mode only confirms most of them (1,137 of 1,610; the others by a second fast reading). So this version is not "thinking repairs fast" alone, and is not to be described that way. IFEval is scored on Kaggle.

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | left out: no training here; run 32 kept run 30's thinking replay |
| C2 | in part: both modes read; general tests against filed untouched answers; no placebo |
| C3 | in: separate budgets for thinking and answer |
| C4 | in: limits above, tokens and `ended` in each row, `tools/check_cuts.py` on the rehearsal and the result |
| C5 | left out: no labels are made |
| C6 | in: FACTF, NEARF, FRESHF and GC2 are in no dose or steroid training pool |
| C7 | left out: no training |
| C8 | in: the cut was chosen on run 28's adapters; whether it suits adapters trained on longer targets is what this run asks |
| C9 | in: shares right everywhere |
| C10 | in part: three seeds shown; intervals draw questions, a second one also seeds; baselines on the same notes; no placebo and no true-answer ceiling on NEWF |
| C11 | in: raw answers and traces in the zip; the adapters stay in run 32's output, their sha256 is stored |
| C12 | in: fast maths and IFEval read |
| C13 | left out: no labels are made |
| C14 | left out: no pool is trained on; run 32's pool was checked: 0 of the 64 new patterns in it, and this run's builder checks the 48 and 720 steroid questions |
| C15 | in: near-misses are most of the short tests |
| C16 | in: the repair is judged on the 64 notes whose dose patterns were not trained on |
| C17 | in part: GC2 has three wordings, reported by wording and by direction; the other sets keep theirs |
| C18 | in: one fixed cut, no picking; every short test by fact, direction and shape; the version without the cut read on the new test |

## Frozen
`FREEZE.txt`: run 30's frozen files, data33.json, run33.py, analysis_x33.py; hash checked in the notebook. `make_data33.py` built data33.json from the two results zips.

## Budget
Attach the finished output of run 32's notebook (needed) and run 30's (wanted: without it the comparison with run 30 on GC2 is missing). T4 x2, Internet on. From the measured minutes of runs 30 and 32: about 5.7 h on two GPUs until the verdict is complete, about 7 h with the thinking questions about steroids, which come last. With 7 h all three seeds fit, with 5.5 h (the least the notebook accepts) two; with 10 h they fit even if everything is 50% slower. What does not fit is skipped and can be made up by running again with the earlier version attached. Send back run33_results.zip.

## Review
Critic and tester (Claude), 2026-12-27, before the freeze. Changed after it: a seed with a missing test no longer enters the verdict (the code averaged it in, which could have printed a pass); the list of broken groups also names a loss from a low starting point (it would have missed calcium upwards, 30% to 0) and lists apart what cannot fall; results by wording; GC2 cannot clear the
cut version if it does not see the known damage; the fault stands first in the middle outcome, a wrong sentence about run 30's report was corrected, and run 30 is compared on GC2; the baseline named as one fast reading; the adapters checked at the cut too; the notebook stops if one of the three combined adapters is missing; time estimate raised. UNITT, first left out to keep the run short, was added after the review, as was the split into bare numbers and working; both were tested by the author only. Not taken over: calling LARGE DAMAGE on GC2 alone NOT ACHIEVED (the fault is in the name instead). Checked and fine: golds with own factors, no fresh question in any older file, filed answers rescored with another reader and aligned by id, prompts and room as in the filed reads, rules coded as written on 40 random made-up results.
Not checked: the real adapters, GPU memory and speed, IFEval's scorer on 25 of 256 prompts here.
