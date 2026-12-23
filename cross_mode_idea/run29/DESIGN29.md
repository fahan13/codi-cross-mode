# Run 29: can the damage of a finished repair be taken away afterwards, without training? Design, fixed before any run-29 data (2026-12-23)

## Why this run
Runs 27 and 28 fight the damage during training, by practising what must not be lost. The other way is to change a finished repair: turn its update down (known as WiSE-FT, 2109.01903) or keep only its strongest directions (the idea behind DG-Hard,
2605.20296). It costs no training, so a reader will ask why we did not do this. DG-Hard itself cannot be used as published: its threshold is a multiple of the median singular value, which is 0 for an update of rank 32 (2612.31817; 2612.03595 calls it not applicable to LoRA), so it removes nothing. This follows from the rank and is not measured here.
What each outcome changes: it works = for this model and these tests the cheap fix does what replay does; it does not = turning down and keeping the strongest directions are not enough (other fixes afterwards, such as a filter built from
activations, 2612.31817, or shrinking the strongest directions, 2612.03595, are NOT tested, so nothing follows about them); it adds to run 28's repair = use both.

## Question
At a setting picked without looking at any test, does a turned-down or slimmed repair stay a repair and pass run 28's eight damage tests? Asked separately for each saved repair that is attached; **run 23's is the main one** (no replay at all, the largest damage), run 28's and run 27's say whether it adds something on top of replay.
Expected: run 23's repair loses its gain before the damage is gone. Small updates of run 28's repair may win a few points.

## Arms (no training; adapters as saved by the earlier runs, 3 seeds, run 27 two)
| setting | the update B x A of each layer |
|---|---|
| FULL | as trained |
| S50, S70, S85 | times 0.5, 0.7, 0.85 |
| K1, K4, K8 | only its 1, 4 or 8 largest singular directions of 32 |
| GD | only directions above Gavish and Donoho's threshold, median taken over the update's own 32 values (our adaptation, not the published DG-Hard) |

Comparators: the untouched model and FULL, from filed answers where they exist (runs 23, 26, 27, the attached run 28), else read here. FULL must give at least 95% of its filed right/wrong notes again, else that adapter is not used anywhere (without filed answers the report says None). Prompts, room to answer and scorers are run 28's code, byte copy.

## Picking (on no test question)
Every setting is read on the 96 dev notes (forced start) and on 120 picking questions, fast, own words: 60 GSM8K training questions and 60 questions on ten unit facts that are in no test and no practice. Rule, seeds averaged: among the settings
other than FULL that keep at least 90% of full strength on the dev notes, the one with most picking questions right; a tie goes to the smaller update. If none keeps 90%, the one with the best dev share is read and the result says so.
The 144 confirm notes are read at every setting for the chart; they play no part in the choice. FULL itself cannot be picked. A sweep that time cut short gives no choice; it is made after a resume. Notes thinking (NOTET) uses the 96 dev notes in another mode, so that test is not fully independent of the choice.

## Measures and verdict rules (fixed now), per saved repair
Rules, limits and words are run 28's, by its frozen code: repair KEPT / WEAKER / UNCLEAR on the 144 confirm notes, here against the SAME adapters at full strength; holds in normal use; eight tests against the untouched model (GSM8K fast, IFEval, FACTF, NEARF, DRUGF 10 points; GSM8K thinking 10; notes thinking and MMLU thinking 15).
**Overall**: A REPAIR WITH LITTLE DAMAGE = KEPT, holds, all eight LITTLE DAMAGE. NOT ACHIEVED = WEAKER, or does not hold, or any LARGE DAMAGE. OPEN = anything else. Three seeds are the verdict (run 27: two, PROVISIONAL), fewer than two none.
**Against full strength**, per test: LESS DAMAGE when the 95% interval of picked minus full lies above 0, WORSE below 0. Eight tests for up to three repairs are looked at, so a single one near 0 means little.
Described only: the curve over all settings; NEWF; how much of the update is kept.
**The switch**, described only, from stored answers: full strength when the question names one of the eight drugs (rule 1), or names one and asks for MME (rule 2), else the untouched model; fast mode. On questions where it does not fire it IS the
untouched model, so "no damage" there is true by construction and no finding. What can be learned: does it fire on every dose note, and does it stay out of DRUGF. The rules were written with these test questions known (they fire on 304 of 304 notes; rule 1 on all 96, rule 2 on none of DRUGF). It is not a test of a switch on new phrasing.

## Fairness
Same questions, prompts, room and scorer on both sides. Picked and full strength are the same trained weights. The pick sees fast mode only; thinking tests can come out worse than the pick suggests. Run 28's practice is unit questions, but on other facts than the picking questions.

## Limits to state with the result
- OPEN is a likely outcome and no evidence against the method: the pick allows a loss of a tenth of the repair (about 5 points for run 23's), KEPT needs a loss of 10 points ruled out on 144 notes.
- Stronger fixes from the two papers above are left out. GD is a rule of thumb: Gavish and Donoho's result assumes a noise bulk over all values, and a median over 32 trained ones drops at least half of them whatever the data.
- Run 22's pool, used in run 23's repair, held about 60 GSM8K training questions a seed; one or two may be among the 60 picking questions.
One model, one rank, seven settings, uniform over layers; a finer or per-layer choice could do better. A pass means a loss of 10 (15) points or more is ruled out on these tests, not that there is none. FACTF has a floor on four of ten facts (run 28's design).

## Carried forward
C1 left out: no training; the thinking tests are read. C2 in: both modes. C3 in: run 26's reader. C4 in: run 28's limits, tokens and `ended` stored. C5 left out: no labels are made. C6 in: FACTF, NEARF. C7, C8 left out: nothing is trained. C9 in: shares right everywhere. C10 in: untouched and full strength, all seeds shown; no placebo, the comparison
is with the same adapter. C11 in: raw answers kept; adapters stay in the earlier runs' Kaggle outputs. C12 in: ordinary fast questions in the pick and the tests. C13 left out: the adapters are used as they are; run 27's and 28's carry the cleaner labels. C14 left out: no training pool. C15 in: near-misses tested. C16 in: 64 notes with new regimens at the picked setting.

## Frozen
`FREEZE.txt`: run 28's frozen files, run29.py, analysis_x29.py; hash checked in the notebook.

## Budget
Attach at least one of: run 28's, run 23 v2's, run 27's finished output. From measured minutes of earlier runs (estimate): about 5 to 5.5 h for one repair, 10 h for runs 23 and 28 together; with all three, run 27's thinking tests need a second session. Work that does not fit is skipped and made up by running again with this version attached as well.

## Review
Critic and tester (Claude), 2026-12-23, before the freeze. Changed after it: an adapter that fails its check against the filed answers is now left out everywhere (before, its tests still counted as a seed); a bad adapter can no longer use up all restarts; no choice from a sweep that
time cut short; what a failure means, the DG-Hard sentence and three limits. Checked and fine: the slimming against a full decomposition; run 27's filed answers against the raw ones; golds of the 60 picking questions; layouts of the attached outputs of runs 23, 27, 28. Not checked: real adapters, real GPU memory and speed, whether a T4 gives 95% of
the filed answers again (run 26 got its saved adapters through the same bar).
