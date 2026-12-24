# Run 31: do more training answers from longer thinking make the repair stronger? Design, fixed before any run-31 data (2026-12-24)

## Why this run
REVERT trains the fast mode on answers that the model's own thinking found with the sheet in the prompt. Of 1,600 training notes only 738 gave run 28 an answer to train on (574 right, 77.8%): 735 were cut at 1,024 tokens of thinking,
127 were finished but refused by the checker (run23/labels, run 25's rule; recounted). What decides whether a fresh note is repaired looks like the labels for its dose pattern (tablets times a day): in run 28 77% right on the 99 confirm notes whose pattern had mostly right
labels, 13% on 15 with mostly wrong ones, 25% on 17 with none (post hoc, correlational). Here the 862 notes get more thinking.
What each outcome changes:
- BETTER: consistent with the repair being limited by how often thinking gives a usable answer; the label step gets more room in the recipe. BETTER ON THESE SEEDS: a hint that needs more seeds, no change of the recipe.
- NO LARGE DIFFERENCE: a gain of 10 points or more is ruled out, a smaller one is not. WORSE: longer thinking of this kind did not pay here; the added wrong labels are the first suspect (C13). UNCLEAR: nothing shown.
No outcome replaces run 28 or the final version (run 30) by itself: the two changes were never tried together.

## Question
H1 (primary): run 28's recipe with more thinking on the 862 notes repairs more of the 144 confirm notes than run 28 did. Described: does the damage stay as in run 28?

## Arms (Qwen3-1.7B, revision 70d244cc)
| arm | training | role | seeds |
|---|---|---|---|
| **NMORE** (new) | run 28's NNEAR training + the new labels | treatment | 201, 202, 203 |
| NNEAR | filed answers of run 28 | what it is compared with | same |
| U; NORACLE; NTOOL, NCLEAN | filed: untouched; true answers; run 23's repair, run 25's cleaner labels | untouched, ceiling, older repairs | - ; 201-203 |

**The new labels** (untouched model, sheet in the prompt; no right answer is used):
1. Ask 1: the 735 unfinished thoughts go on, greedy, up to 1,155 more tokens (about 2,048 in all). They restart from the first 5/6 of the filed text, about 890 tokens: the whole text would make the notebook too large.
2. Ask 2: all 862 notes asked afresh, sampled (temperature 0.6, top_p 0.95, top_k 20), up to 2,048 tokens.
3. Ask 3: a third sampled ask where asks 1 and 2 gave no answer or two different ones. A bonus: a half of it starts only if 6.5 h remain afterwards for trainings and tests, so on a machine of ordinary speed it is probably left out.
   If it fails it is left out too; the report says which.
One ask gives an answer by run 25's rule, unchanged: the thinking finished, its last number, accepted by run 20b's frozen checker (it knows the sheet, not the answer). The label is the answer two asks agree on (within 0.5%), else the only answer there is, else none.
Run 28's 738 labels are not touched. Fewer than 100 new labels = no training.

**Training**: run 28's code, start, learning rate, practice (maths, notes + sheet, general and nearby questions, amounts unchanged), 11.374 passes over the dose examples. More examples at the same passes mean more dose steps: that belongs to the change.

## Measures and verdict rules (fixed now)
Primary: share right on the 144 confirm notes, fast, "The answer is" written for it, new minus run 28 on the same seeds. 95% bootstrap over questions with seeds averaged; a second interval draws the seeds again too.
- **BETTER**: both intervals wholly above 0. **BETTER ON THESE SEEDS**: only the first. **WORSE**: both wholly below 0. **WORSE ON THESE SEEDS**: only the first. **NO LARGE DIFFERENCE**: the first inside -10 to +10 points. Else **UNCLEAR**.
- The words with ON THESE SEEDS do not show an effect of the labels: other seeds of nearly the same repairs (runs 25, 27, 28) set against run 28 by this rule gave one of the two in about 1 of 5 cases (critic's check).
- Two seeds are PROVISIONAL, fewer give no verdict. Fewer than 200 more right labels: **NOT TESTED**, whatever the difference.

Damage: run 28's rule and frozen code on its eight tests against the untouched model (limits 10 points, 15 for notes thinking and MMLU), overall words as there. A seed counts when all eight are read.
How the split by labels is read, fixed now: a gain mostly in the groups whose labels changed points to the labels; an equal gain in "mostly right, stays so" points to the extra steps or to the seeds.
Described only: every test minus run 28 (IFEval as shares only); confirm and dev notes together (240); the 64 notes with dose patterns no training note has; confirm notes by the labels their pattern had before and has now; how many labels are right, per ask, reason and drug; results per fact; share of the
model's own practice answers that equal run 28's (under 90%: the practice data differ too, and the report says so). Labels are scored with the right answers in the report only.

**What this can see.** Run 28's seeds gave 65.3, 56.2, 59.7: about 5 points can be shown over questions, about 10 with seeds drawn again. On the confirm notes, 40% of the thoughts unfinished at 1,024 tokens were right and accepted by 2,048 and 18% wrong and accepted.
A rough forecast from the labels per pattern (`source/forecast31.py`, post hoc, fitted on known notes) says +9 points at those shares, +4 at 30% right and 25% wrong, +21 if every new label were right. In the critic's simulation a true gain of 8 points gives BETTER in about 32%, BETTER ON THESE SEEDS in 51% and
NO LARGE DIFFERENCE in 17% of cases; a true gain of 5 gives BETTER in 10%. So a real gain will quite possibly not get the full word. New dose patterns (20.3% in run 28) are not expected to move much.

## Fairness
- Same questions, prompts, room (512 fast, IFEval 1,280, thinking 2,048 + 512, notes 1,024 + 512) and scorer for both repairs. Not the same session: run 28's answers are filed ones from another Kaggle machine, there is no fresh copy of its arm.
- The labels cost run 31 more thinking than run 28 had; that is the treatment and is reported in minutes.
- The confirm notes are known since run 23 and led to this question. No choice of this run was fitted to them except the forecast above, but they are not fresh.

## Limits to state with the result
- More labels, other notes and more dose steps come together; which of them helps is not separated beyond the split above. Dose steps rise from about 2,810 to roughly 4,000. More steps on the same labels are not shown to help (run 25, 5,448 steps, 62.3%; run 28, 2,815 steps with practice mixed in, 60.4%), but that is weak evidence.
- Agreement does not remove mistakes the model makes each time (a missed number of tablets or times a day): of 25 agreeing pairs of filed greedy answers with different thinking on confirm notes, 6 were wrong; for sampled asks the rate is unknown. New labels may be less right than the old ones, because these are the harder notes.
- A gain can sit in few notes: 45 of the 144 have a pattern without mostly right labels. One model, one recipe, one drug sheet.
- Damage tests in fast mode for unit facts and repaired drugs only, as in run 28.

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | in: thinking replay as run 28 |
| C2 | in: both modes on ordinary questions, own words read; placebo only from filed runs |
| C3 | in: run 26's reader, separate budgets |
| C4 | in: run 28's limits, `ended` and tokens stored; the asks store how each thought ended |
| C5 | in: this is the question of the run |
| C6 | in: FACTF and NEARF, in no training pool |
| C7 | in: passes kept at 11.374, so steps grow with the labels |
| C8 | inherited: learning rate 1e-4 (used up to 5,448 steps), replay amounts of run 28 (their share of all steps falls as the dose steps grow: damage could rise, it is read) |
| C9 | in: shares right everywhere |
| C10 | in: ceiling, untouched and older repairs from filed runs; no placebo and no fresh copy of run 28's arm: no time in one session. All seeds shown, two intervals named |
| C11 | in: raw answers, all thinking of the asks, adapters in the Kaggle output |
| C12 | in: ordinary fast answers as run 28 |
| C13 | in: same filter, side effects read. The lesson itself is a risk here: 738 labels 77.8% right beat 852 at 63.1%, and the new ones are probably less right than the old. Hence the vote between asks, and the count of right and wrong new labels in the report |
| C14 | in: run 28's pools plus dose notes of the same training set; no new kind of question |
| C15 | in: nearby practice and near-miss tests as run 28 |
| C16 | in: the split by labels per pattern is fixed here; 64 notes with new patterns |
| C17 | left out: run 28's nearby practice is kept so that one thing changes; run 30 tests the wider one. Results per fact are printed |
| C18 | left out: no weakened setting is read, no time and it would be a second change; run 30 tests the cut. The adapters are saved, so it can be read later. Each fact is shown |

## Frozen
`FREEZE.txt`: run 28's frozen files, data31.b64, run31.py, analysis_x31.py; hash checked in the notebook.

## Budget
Nothing to attach. T4 x2, Internet on, one session. From measured minutes: own answers 1.6, trainings 5.9, reads 6.3 GPU hours; the asks are the uncertain part, 5.5 to 7 without the third one
(0.12 to 0.19 s per step of 16 notes in runs 23 and 24, slower late in the thinking; run 23 once ran out of memory at 16 notes, then half the batch is used). The time plan in test_31.py ends after 10.5 to 10.9 h, three trainings and every test of three seeds. All jobs 10% slower: the third ask is left out and
one seed may lose its last damage tests; 20% slower: still three trainings, and the primary measure is read inside them. State is saved after each job and each batch of the asks; what is missing is made up by running
again with the earlier version attached. Send back run31_results.zip.

## Review
Critic and tester (Claude), 2026-12-24, before the freeze. Nothing found that makes a reported number wrong. Changed after it: WORSE needs both intervals, as BETTER does; what each word rules out, and the odds of each, stated; "more right answers" is now "more labels", with a fixed reading of the
split by labels; own answers run before the asks and the time plan uses unequal halves and slower asks (before, the third ask would have been lost silently); a failed third ask no longer cancels the trainings and is made up on a resume; differences use the same seeds on both sides; sessions
under 7 h are refused; the forecast is filed. Checked and fine: copied files byte for byte, 738 labels and the split recounted, no test question among the 862 notes, right answers unused outside the report, ask prompt equal to run 23's, killed workers, resume, verdicts on made-up results.
Not checked: real GPU speed and memory, how sampled asks behave on these notes, the IFEval scorer on this machine (it ran on Kaggle in runs 26 to 28).
