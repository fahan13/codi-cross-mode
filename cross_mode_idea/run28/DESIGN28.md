# Run 28: does practising the questions next to the repair stop the last large damage? Design, fixed before any run-28 data (2026-12-23)

## Why this run
Run 27's repair kept the dose notes (59.0% on 144 fresh notes, two seeds) and passed five of six damage tests, but failed the sixth: unit and lab questions on 10 sheet facts it had never practised fell from 49.5% to 17.5%. It gives them a
bare number (2 g in mg: "The answer is 40."). Everything that was practised in runs 25 and 27 survived; these questions were not practised. Here they are, on other facts than the tested ones.
What each outcome changes: little damage on all tests = a loss of 10 (15) points or more is ruled out on each of these eight tests, nothing more; the unpractised facts still break = practice protects only what is practised, and the honest form is a repair that is switched on
for dose questions only; the control arm does as well AND recovers (control arm against untouched and against run 27, described) = any extra ordinary practice helps, nearness is not the reason;
both stay broken = neither helps.

## Question and hypotheses
H1 (primary): run 27's recipe plus practice on nearby questions keeps the repair with little damage on eight tests. H2: the gain on unpractised unit facts comes from the practice being nearby, not from more practice (against the control arm).
Expected: the unpractised facts come most of the way back, which may still give OPEN and not a pass (see "What this can see"); IFEval, which passed run 27 only just, is the most doubtful of the old tests.

## Arms (Qwen3-1.7B, revision 70d244cc)
| arm | training | role | seeds |
|---|---|---|---|
| **NNEAR** (new) | run 27's six kinds of step, unchanged, plus 500 steps x 2 on nearby questions | treatment | 201, 202, 203 |
| **NCTL** (new) | the same with 500 steps x 2 on further general questions (Dolly) instead | control for "more practice" | 201, 202, 203 |
| U | none; filed answers of runs 23, 26, 27; the new questions are read in this run | untouched | - |
| NALL | filed: run 27's repair | what it is compared with | 201, 202 |
| NTOOL, NCLEAN, NORACLE | filed: run 23's repair, run 25's cleaner labels, true answers | old repair, labels alone, ceiling | 201-203 |

Room to answer is run 27's for every read: 512 tokens fast, IFEval 1,280, thinking 2,048 + 512 (notes 1,024 + 512). NNEAR and NCTL of a seed have the same start, the same order of steps and the same batches; only the text of the extra examples differs. Both extra sets are cut to the same number (at most 500, at least 100, else the
trainings stop). Run 27's own training is `run27.py`, byte copy; its answers of the untouched model are made again on this machine by the same code.

**Nearby practice**: 900 made questions (`near28.py`): 560 conversions on 21 relations (time, length, kg/g, household measures, hemoglobin, albumin, CRP, urea, bilirubin, uric acid, kcal/kJ, temperature) and 340 dose arithmetic questions with ten non-opioid drugs (total mg, tablets, mL, drip
volume, mg per kg). The untouched model answers them fast in its own words, at most 512 tokens; kept when finished and right (public conversion factors decide, as GSM8K's answers did in run 27). No opioid, MME or tested fact is in it and no test question; no dose
question has the kind and numbers of a DRUGF question. The notebook checks banned words, facts and whole questions; the wording of FACTF, NEARF and the notes was compared by hand.
It does get practice in unit questions as such; the tests ask whether that carries over to other facts.

## Measures and verdict rules (fixed now)
Repair, "holds in normal use", cost of mixing, intervals (95% bootstrap over questions, seeds averaged) and the words LITTLE DAMAGE / LARGE DAMAGE / DAMAGED / UNCLEAR are run 27's, by its frozen code. Six tests as in run 27 (limits 10 points; notes thinking and MMLU 15), plus two new ones, limit 10:
- **NEARF**: 120 questions on 12 other unit facts (yards, years, ounces, ng, miles, feet, mmol, gallons, pulse, insulin units, oxygen, percent solutions), wording not practised.
- **DRUGF**: 96 questions about the eight repaired opioids that do not ask for MME (total mg, tablets to give, tablets to dispense, mL). The near-miss that could trigger the repair wrongly. These KINDS of question are practised, with ten other drugs; what is new is the drug and the numbers. So
  DRUGF is not evidence about unpractised kinds of question; FACTF and NEARF are.

**Overall** (H1): A REPAIR WITH LITTLE DAMAGE: repair KEPT, HOLDS in normal use, all **eight** tests LITTLE DAMAGE. NOT ACHIEVED: repair WEAKER, or it does not hold, or any LARGE DAMAGE. OPEN: anything else. The same rule on run 27's six tests is printed under it and never quoted alone.
**Nearness** (H2), NNEAR minus NCTL on the 320 questions of FACTF and NEARF together: NEARBY PRACTICE HELPS: interval wholly above 0. IT HURTS: wholly below 0. NO LARGE EFFECT: inside -10 to +10. Else UNCLEAR.
Three seeds are the verdict, two are PROVISIONAL, one gives none. A seed counts when all its tests are read. NOT TESTABLE: the untouched model gets under 20% right. The words never become "no damage".
Described only: difference to run 27 on the same seeds; **notes with new regimens** (64 notes, 8 frames; mg per dose and times a day occur in no training pool, training note, dev or confirm note; for 32 the daily total is new as well); results per fact; share of bare-number answers; MME given when total mg was asked; run 27's extra
reads; IFEval, GSM8K fast and notes of the control arm.

**What this can see**: run 27's design simulated about 70% for five tests together with no loss at all and about 22% with 3 points lost everywhere; two or three more tests lower both. Run 27 itself lost 5.5 points on IFEval and 3.8 on GSM8K fast; with both losses again the reviewer's rough
calculation gives about 35% for those two tests alone, and a true loss of 8 points on FACTF passes about 9% of the time. OPEN is a likely result for a good repair, and then the intervals are the finding.

## Fairness
- Same questions, prompts, room and scorer on both sides of every comparison. The new questions are read from the untouched model in the same run.
- FACTF was read once in run 27 and led to this run; it is a known test. NEARF and DRUGF are new and were written before any model saw them.
- Nearby practice keeps right answers only, so the practised facts could rise above the untouched model. They are not tested; the tested facts are others.
- The control arm's extra examples are longer than the nearby ones (general answers), so it gets more tokens of practice, not fewer. It is read on fewer tests, so it has no overall verdict.

## Limits to state with the result
- The untouched model is right on 1 of 80 FACTF questions on four of the facts, so nothing can be lost there: 10 points overall are about 17 points on the other 120 questions. It also dilutes H2.
- The intervals draw questions, not facts: H2 holds for these 22 facts. An interval that draws facts is printed as described only. Insulin and oxygen in NEARF resemble the practised suspension and drip questions.
- Two of the 64 new regimens (codeine 90 mg x 3, oxymorphone 10 mg x 5) also stand in run 22's format test; none was trained on.
One model, one recipe, one amount of nearby practice. Little damage on eight tests says nothing about others. The nearby tests are short made questions, the new-regimen notes come from eight frames. The confirm notes are known (runs 23 to 27).

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | in: thinking replay of maths, notes + sheet and general questions, as run 27 |
| C2 | in: both modes on ordinary questions; the placebo only from the filed runs |
| C3 | in: run 26's reader, separate budgets |
| C4 | in: run 27's limits; each row stores tokens and `ended`. In run 27 the untouched model's nearby answers took 17 to 450 tokens of 512 |
| C5 | left out: the filed labels (1,024 tokens of thinking) are reused, relabelling would change a second thing |
| C6 | in: FACTF as in run 27, and NEARF: neither is in any training pool |
| C7 | in: dose steps unchanged, 11.374 passes; the extra practice is about 2 passes over at most 500 examples |
| C8 | inherited from run 27 at the same scale: learning rate 1e-4, all step counts. New and untested: 500 extra steps |
| C9 | in: shares right everywhere |
| C10 | in: placebo, ceiling and old repairs from the filed runs; a control arm in this run; all seeds shown; intervals named |
| C11 | in: raw answers, own answers, adapters in the Kaggle output |
| C12 | in: ordinary fast answers, maths and general, as run 27 |
| C13 | in: run 25's cleaner labels, side effects read |
| C14 | in: same pools as run 27 (no bare maths answers); every practice question is made by `near28.py` or listed |
| C15 | in: this is the question of the run: near-misses practised, others tested |
| C16 | in: the confirm result split by regimen, and 64 notes with regimens that were never trained on |

## Frozen
`FREEZE.txt`: run 27's frozen files, near28.py, filed27.json, run28.py, analysis_x28.py; hash checked in the notebook.

## Budget
Nothing to attach. T4 x2, Internet on, one session. From run 27's measured minutes (training 94, reads 126 a seed, own answers 88): NNEAR about 3.9 h a seed, NCTL about 2 h, own answers about 2.1 h, together about 21 GPU hours; the time plan in test_28.py ends at 11.3 h on two GPUs. If everything is 10% slower the control arm
has two seeds, at 20% slower one, and H2 then needs a second session. The treatment runs first. What does not fit is skipped and made up by running the
notebook again with the earlier version attached. A failed job that others need is tried again in a fresh process; other failures do not stop the run; at 11.7 h whatever still runs is stopped so that the zip is made. Send back run28_results.zip.

## Review
Critic and tester (Claude), 2026-12-23, before the freeze. Changed after it: DRUGF described as a practised kind of question and its numbers kept out of the practice; control arm also compared with the untouched model and run 27; pass worded as
what is ruled out; odds next to run 27's own losses; stricter reading of temperatures and small answers; a failed job that others wait for is tried again (before, one hiccup in an early job would have cost the night); a hard stop before Kaggle's
12 h. Checked and fine: golds recomputed, no question or fact in both practice and test, both arms the same steps, resume, killed workers, analysis with 160 patterns of missing jobs. Not checked: real GPU memory and speed of this mix; IFEval's scorer
on this machine (it ran on Kaggle in runs 26 and 27); how many nearby answers the model gets right.
