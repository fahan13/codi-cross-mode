# Run 30: the final version of the repair. Design, fixed before any run-30 data (2026-12-24)

## Why this run
Run 28 (practice next to the repair) kept the repair, 60.4% of 144 fresh notes, but two of eight damage tests still showed damage and one was unclear. What was left sat in one wording and in facts its filter had hardly let through (C17). Run 29 cut
run 28's finished repair to 4 of its 32 directions: all eight tests passed, but the repair fell to 55.3% (-5.1 [-8.3, -2.1]), which its rule counted as a failure, and litres to US gallons stayed broken. This run puts both steps together, fixed beforehand, on newly trained adapters:
run 28's training with wider nearby practice, then the cut. What each outcome changes: it passes = the two-step version is the one to describe, with its limits; it does not = run 28 stays the main low-damage version and this run's numbers stand next to it; less damage than run 28 before the cut already = a hint that the changed
practice helps, not which part of the change; no difference shown = nothing follows.

## Question
Does the repair with wide nearby practice and a fixed cut to the 4 strongest directions keep the repair with little damage on ten tests, one of them on unit facts that no run has used and one with the unit questions in thinking mode?
Expected: little damage on most tests; a repair somewhat under run 28's (its cut version had 55.3%); single facts may still break. OPEN is a likely result, because ten tests have to pass together.

## Arms (Qwen3-1.7B, revision 70d244cc)
| arm | what | role | seeds |
|---|---|---|---|
| **final** | run 28's training (all step counts, the learning rate, the start and the dose examples unchanged) with the new nearby questions, then the cut: of each layer's update B x A only the 4 largest singular directions of 32 are kept (`run29.slim`, K4) | treatment; the verdict | 201, 202, 203 |
| full strength | the same adapters before the cut | described: what the practice does, what the cut takes | 201, 202, 203 |
| U | untouched; filed answers for the old general tests, read in this run for everything about units, drugs and notes | untouched | - |
| run 28, run 28 cut (run 29), run 23, true answers | filed answers per question | comparison, old repair, ceiling | 201-203 |

**Why K4 and why fixed.** It is the only weakening whose damage was read on all eight tests, and all eight passed. Milder ones (0.85 of the strength, 8 directions) took nothing shown from the repair, but nobody read their damage tests. Nothing is picked in this run. It is not shown that cutting directions beats plainly turning the update down to 0.7.
**No control arm.** Whether nearness matters was run 28's question. So this run cannot say which part of its recipe does what, except by the cut (same adapters before and after). Wider practice against run 28's is a comparison between two runs on two Kaggle sessions and is described only; relations, wordings, stated factors and repetition (1,000 questions once, not 500 twice) all change together.
The adapters are not independent of run 28's: same seeds, same random start, same dose data; only the nearby practice differs.
**Room to answer**, both arms and the untouched model: 512 tokens fast, IFEval 1,280, thinking 2,048 + 512 (notes 1,024 + 512).

## Nearby practice (`near30.py`)
1,700 made questions: 42 relations x 30 (run 28's 21 and 21 more: household, physics, computer and pressure units, and ten more lab values) and 6 kinds of dose arithmetic x 80 (drip volumes 40) with run 28's ten non-opioid drugs. Eleven wordings, four of them run 28's; some set one unit against another ("My notes give ..., but I need it in ...", "The report must be in ... Which number is entered?"). Each relation is
asked both ways. For 16 relations with an uneven factor about two thirds of the questions state the factor ("1 bar is 14.504 psi. ..."), so that the untouched model can get them right at all: these practise the working, not the fact. The untouched model answers fast in its own words; kept when finished and right (public factors decide).
From what is kept, 1,000 are picked: 400 dose arithmetic (run 28 trained on 218 of its 500, read twice, so about 436 draws) and 600 unit questions, every kind in turn within each. 500 steps of 2, the same as run 28. Counts per kind before and after the filter are in the report. No training starts if fewer than 700 are kept.
The notebook refuses to start if a practised question names a tested fact or drug, or uses a test's wording (list `BANNED` in `run30.py`).

## Measures and verdict rules (fixed now)
**Repair**, 144 confirm notes, fast, "The answer is" written: (a) against run 23's repair, run 27's rule as in run 28: KEPT = a loss of 10 points ruled out and none shown; WEAKER = a loss shown; else UNCLEAR. (b) what the cut takes, final against its own full strength, read with the damage rule and the **same 10 points**: LITTLE OF THE REPAIR LOST
("a small loss is shown" is added when it is) / SOME / MUCH / UNCLEAR. (c) holds in normal use: with nothing written for the model at most 10 points less.
**Damage**, final against untouched, run 27's frozen rule (LITTLE DAMAGE = a loss as large as the limit is ruled out on average and no seed loses it; LARGE; DAMAGED, size not bounded; UNCLEAR). Limit 10 points; 15 for the two with 96 questions. Run 28's eight tests, and two new:
- **FRESHF**: 120 questions, 12 unit facts (feet/inches, stone, ounces/grams, m/s, kilowatts, cubic metres, amperes, fortnights, nautical miles, centuries, US pints, right angles) that no unit practice, test or picking question of an earlier run used, five numbers each way, three wordings that are not in any practice. The only unit test nothing was tuned on. Six of the facts have a much alike practised relation (amperes/volts, kilowatts/kilopascals, cubic metres/other factors of 1,000,
  fortnights/weeks, centuries/decades, US pints/US quarts), six have none; the two halves are also reported apart. "The label printer accepts only ..." is close in style to two practised wordings.
- **UNITT**: 208 of the unit and drug questions in **thinking mode**: 80 on the sheet facts, 48 of NEARF, 48 of FRESHF, 32 of DRUGF, drawn by rule.

**Overall**: A REPAIR WITH LITTLE DAMAGE = (a) KEPT, (b) LITTLE, (c) holds, all **ten** tests LITTLE DAMAGE. NOT ACHIEVED = (a) WEAKER, (b) MUCH, (c) fails, or any LARGE DAMAGE. OPEN = anything else. Three seeds are the verdict, two PROVISIONAL, fewer none; a seed counts when all its tests are read. If UNITT could not be read, the ten-test verdict is NOT ASSESSABLE
and the nine-test line is quoted with that said (with two seeds of UNITT, both lines use those two). Run 28's eight tests alone are printed below and never quoted alone.
If a loss of the repair against its own full strength is shown, the verdict itself says so ("..., WITH A SHOWN LOSS OF THE REPAIR"), and it is quoted with run 28's 60.4% and with the line "by run 29's stricter rule", which is printed under it.
**Named with every verdict**: each fact that loses 20 points or more and each direction of a conversion that loses 40 or more (C18: a share over 12 facts hid the gallons), and each of the four parts of UNITT that loses 20 or more. A pass is quoted with what is on that list. A seed that was read but lacks a test is named with its shares.
**Reader**: run 28's. For the fresh facts and the practice filter exponents are taken out first ("5 m^3" was read as 3).
**Which version is described as the main one**: this one only if Overall is A REPAIR WITH LITTLE DAMAGE; else run 28's, with this run next to it.
Described only: full strength on the seven short reads; differences to run 28 and to its cut version, question by question on the same seeds; the 22 older unpractised facts together, full strength against run 28; wordings apart; thinking by part; new regimens; confirm notes; bare-number answers; MME given when total mg was asked.

**This rule is looser than run 29's, and here is why.** Run 29 called any shown loss of the repair a failure while its choice was allowed to give up a tenth; a shown loss on a damage test, on the other hand, could still pass. Here repair and damage have the same 10-point limit, stated before the data. Run 29's cut repair would have passed this rule on
run 28's eight tests, so a pass here is no improvement over run 29: it is the same recipe confirmed on new adapters, new facts and thinking mode, or not. The size of the loss is always quoted.

## Fairness
- Same questions, prompts, room and scorer on both sides of every comparison; the untouched model reads all unit, drug and note questions in the same run. General benchmarks use the filed untouched answers, as runs 27 to 29.
- The setting was chosen in run 29 after seeing run 28's damage tests (its pick used other questions). FACTF, NEARF and DRUGF have been read in two runs and led to this practice; two practised styles are close to NEARF's "The chart says ..., but the form asks for ...". So a better NEARF no longer shows that practice carries over to a new wording. They are known tests. FRESHF is the one that is not.
- The practice keeps right answers only, so practised facts may rise above the untouched model; they are not tested.

## Limits to state with the result
One model, one recipe, one amount of practice, one weakening. Ten short tests say nothing about others. FRESHF is everyday units, no new lab values: those are only in the ten sheet facts, four of which have nothing to lose. The confirm notes are known (runs 23 to 29) and mostly repeat dose patterns of the training. UNITT has 4 to 8 questions per fact, too few to judge
one fact, and one of its parts could lose 20 points while the whole passes. FRESHF and UNITT have no placebo and no earlier repair to compare with: they show loss against the untouched model, not improvement over run 28. IFEval is scored on Kaggle; only 135 of its 256 prompts could be recounted here so far.

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | in: thinking replay of maths, notes + sheet and general questions, as runs 27 and 28. Unit questions in thinking mode are not replayed, now read (UNITT) |
| C2 | in: both modes, now for the unit and drug questions too; fast reads without "The answer is"; the placebo only from filed runs |
| C3 | in: run 26's reader, separate budgets |
| C4 | in: limits above; each row stores tokens and `ended`; the untouched model's answers to run 28's nearby questions took 95 tokens on average, one hit 512 |
| C5 | left out: the filed labels are reused, relabelling would change a second thing |
| C6 | in: FACTF, NEARF and FRESHF are in no training pool |
| C7 | in: dose steps unchanged, 11.374 passes; nearby practice 1,000 draws from 1,000 questions, 400 of them dose arithmetic (run 28: about 436 draws) |
| C8 | in part: everything inherited from run 28 at the same scale. K4 was chosen on run 28's adapters, trained the same way; whether 4 is right after the wider practice is open |
| C9 | in: shares right everywhere |
| C10 | in part: placebo, ceiling and old repairs from filed runs, not for FRESHF and UNITT; all seeds shown; intervals draw questions, a second one also seeds |
| C11 | in: raw answers, traces, own answers in the zip; adapters (full strength) in the Kaggle output |
| C12 | in: ordinary fast answers, maths and general, as run 28 |
| C13 | in: run 25's cleaner labels; the filter's losses are counted per kind |
| C14 | in: same pools as run 28; every practice question is made by `near30.py` |
| C15 | in: near-misses practised, others tested |
| C16 | in part: the confirm notes stay as they are, mostly trained regimens, so that runs can be compared; the 64 notes with regimens never trained on are described and printed directly under the repair |
| C17 | in: this is the change in the training: eleven wordings, 48 kinds in turn within unit and dose questions, counts reported |
| C18 | in: damage read at the cut and, for the unit, drug and maths reads, at full strength; one limit for the repair and the damage; single facts and directions named |

## Frozen
`FREEZE.txt`: run 28's frozen files, run29.py, near30.py, filed30.json, run30.py, analysis_x30.py; hash checked in the notebook.

## Budget
Nothing to attach. T4 x2, Internet on, one session. From run 28's and 29's measured minutes: own answers 1.8 h, untouched reads 1.2 h, three trainings 5.1 h, reads at the cut 3.4 h a seed, at full strength 0.4 h a seed: about 19 GPU hours. The time plan in test_30.py ends at 9.8 h on two GPUs, at 10.8 h if everything is 10% slower, and at 20% slower the ten tests of all three
seeds still fit and only the full-strength reads are lost. UNITT's time is a guess from GSM8K thinking at the same limit. What does not fit is skipped and made up by running the notebook again with the earlier version attached; under 9.7 h two seeds are finished before the third starts. A failed job that others need is tried again; at 11.7 h what still runs is stopped so that the zip
is made. Send back run30_results.zip.

## Review
Critic and tester (Claude), 2026-12-24, before the freeze. Changed after it: dose arithmetic got its share of the practice back (the first version would have cut it to about 130 of 1,000 draws, and DRUGF tests exactly that); a reader for "m^3" and no fresh question whose natural answer is feet and inches; the verdict names a shown loss of the repair and
run 29's stricter rule is printed; what may be concluded about the wider practice; alike facts and wordings named; parts of UNITT and uncounted seeds listed; tables average the same seeds as the verdict; the notebook stops at once without two GPUs. Checked and fine: 1,620 golds with own conversion factors (the practice then grew by 200 dose questions, made by the same code); no test question, fact
or wording in the practice; training equal to run 28's except for the nearby examples; the cut loaded for the right seed and nothing left loaded for the next job; resume; analysis with missing jobs; filed answers of runs 28 and 29 reproduced. Not checked: real GPU memory and speed, how many of the new questions the model gets right, whether the untouched
model knows the fresh facts, IFEval's scorer on this machine (it ran on Kaggle in runs 26 to 29).
