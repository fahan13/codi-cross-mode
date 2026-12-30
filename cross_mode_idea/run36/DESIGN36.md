# Run 36: does keeping only what both modes agree on repair facts with less damage? Design, fixed before any run-36 data (2026-12-29)

## Why this run
Repairing the fast mode with bare answers also teaches the habit of answering with a bare number, and the habit spreads (runs 23, 26, 28). Practice questions stop it only where someone knew what to practise (C15). Run 25 showed that mixing in thinking examples of *other* questions does not save the fast mode.
Idea: teach the same facts in both modes and apply only the part of the update that both lessons ask for. Both need the fact; only the fast lesson wants the bare answer.
**What is known already.** Keeping what several gradients agree on is published (AND-mask arXiv 2009.00329; Invariant Gradient Alignment 2606.05025, LoRA, four subjects as the sides). We found no paper that uses the two modes of one model as the sides. Never "first".

## Question
In Qwen3-1.7B, on opioid dose facts, does the agreed part of a fast and a thinking lesson damage ordinary questions less than plainly adding the two lessons, at the same repair, and does the second lesson have to be a *reasoning* lesson?
Expected before the data (a judgement): works 15%, partly 25%, does not work or open 60%.

## Data
1,136 dose questions (616 free notes, 520 short ones) that the untouched model answered in thinking mode with the fact sheet (runs 22 and 23), kept when finished, passed by the checker and ending on the label. 79.1% of the note labels are right; none was corrected. No practice questions, no replay and none of the bare maths answers of runs 22 to 26 (C14).
- **Fast lesson:** question -> "The answer is X."
- **Thinking lesson:** question without the sheet -> the model's own reasoning. A fixed rule (`make_data36.py`) takes out sentences that point to the sheet and states the fact plainly once (median 8.6% of the text removed). No loss on a final answer.
- **Second fast lesson** (control): the same question, "Reply with the result only." -> "X MME".

## Arms: same questions, order, random start, number of steps and distance moved per step
| arm | the update of each step | role |
|---|---|---|
| **AGREE** | fast and thinking lesson: where both point the same way the smaller of the two, elsewhere nothing | treatment |
| SUM | the mean of the same two | the main rival |
| FAST2 | AGREE's rule on two fast lessons | is a reasoning lesson needed as the second one? |
| RAND | the mean, thinned out by AGREE's own shares, moved to other places of the same matrix (one shift for the whole training) | does agreement matter, or only a sparser update? |
| FAST | fast lesson only (ordinary Adam, as earlier repairs) | described: today's repair without practice |
| U | untouched | - |
| SUM, FAST2, RAND at 0.75 and 0.5 strength | the finished adapters turned down | the cheapest way to trade repair for less damage |

Each lesson has its own Adam; the rule compares the two *proposed steps*, brought to the same size, which smooths over about ten batches. The result is brought to the size of the fast lesson's step, so no version moves less *per step*; the net distance can still differ and is reported with the verdict. 2,000 steps, 4 questions in the fast lesson, 2 of the same 4 in the thinking lesson, LoRA rank 32, rate 1e-4, seeds 201, 202, 203.

## Measures
Fast mode, the model's own words, 512 tokens, nothing written for it; every version the same prompts.
- **Repair:** 304 dose notes (144 + 96 known sets, 64 with dose patterns never trained), all notes weighing the same.
- **Ordinary questions:** school maths 200, other sheet facts 200, everyday unit facts 120, the same drugs without a conversion 96, more unit facts 120; the mean of the five shares.
- **Thinking:** 100 school maths questions, 2,048 + 512 tokens (AGREE, SUM, FAST2, U).
Interval: 95%, 10,000 redraws of the questions inside each set, seeds averaged first. **Shown** = the interval is above 0 *and* all seeds point the same way.

## Verdict rules (fixed now, `analysis_x36.verdict`)
Test conditions: **A** SUM repairs by 20 points or more over U, shown. **B** SUM damages ordinary questions by 10 points or more, shown.
Not A: NOT TESTABLE. Not B: PLAIN SUM IS ENOUGH (the agreement step is not needed).
1. AGREE's ordinary score is at least 5 points above SUM's **at the same repair**, shown.
2. The same against FAST2, shown (any size). 3. The same against RAND, shown (any size).
   *At the same repair:* the rival may be turned down (straight lines between strengths 1, 0.75, 0.5, 0) and counts with its best ordinary score among all strengths whose repair is within 2 points of AGREE's or higher. If it never repairs that much, among those within 2 points of its own strongest repair.
4. AGREE repairs by 20 points or more over U, shown. 5. AGREE's repair: a loss of more than 10 points against SUM, FAST2 and RAND is ruled out for each.
6. Thinking maths: no loss against SUM shown, and at most 10 points. 7. Every rival was also read turned down.

**WORKS in this test** = 1 to 7. **DOES NOT WORK** = a gain of 5 points in (1) is ruled out, or a repair loss of more than 10 points against SUM is shown, or a repair of 20 points is ruled out. **PARTLY** = 1 and 4 hold, others do not; they are named. **OPEN** = anything else. Two seeds: PROVISIONAL. One, or two halves run from different files: no verdict. The verdict is always quoted with AGREE's change in thinking maths against U.
Described only: every set apart, each fact, bare-number answers, FAST, the comparison at full strength, notes whose drug and daily total were in a training pair apart from the others, the forced-start read, how far the lessons agree, and whether AGREE still damages (10 points against U ruled out or not).

## What a result may be used for
WORKS supports exactly this: "In one small model and on one kind of fact, keeping only what a fast and a thinking lesson agree on left less damage to ordinary questions than adding the lessons, than agreeing within the fast mode, and than a random part of the same size, without a large loss of repair." Repair here is mostly on notes whose drug and daily total also occur in a training pair (141 of 144, 95 of 96, 29 of 64; no question is repeated).
It does **not** show: whether the thinking *mode* or simply a longer worked answer makes the second lesson useful (FAST2 differs in both); that thinking is unharmed (its change is quoted); that it beats practice questions (run 30) or GRASP and similar methods (not compared); that no damage is left; other models, facts or sizes; that it is new in the sense of "first". It is a first test of the idea. A DOES NOT WORK is about this rule in LoRA's own coordinates, not every way to measure agreement.

## Fairness
Same questions, prompts and room for all. Each rival is set up as its supporters would, with AGREE's own optimiser, and may be turned down as well. FAST2 sees 4 + 4 examples a step, the others 4 + 2. AGREE and SUM learn from longer texts than FAST2: that is the idea itself. The 5- and 10-point limits are taken from what earlier runs could tell apart, before any data.
Known sets: the notes and the unit questions were read in earlier runs, but no rule here was tuned on them. FAST is the only version close to an earlier recipe, with fewer steps (7 passes, runs 23 to 31: 11).

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | left out: no replay, because this run asks what the update does without any practice; thinking is read |
| C2 | in: both modes, untouched and every version; fast without "The answer is" |
| C3 | in: separate budgets (reads26) |
| C4 | in: 512 fast, 2,048 + 512 thinking, `ended` and tokens in every row |
| C5 | left out: filed traces are reused |
| C6 | in: facts, near and fresh are in no training pair |
| C7 | in: fast lesson 7 passes over 1,136 pairs, thinking lesson half as many; the same for all versions that have it |
| C8 | in: rate 1e-4 and rank 32 come from runs 23 to 31 at 2,400 to 5,448 steps; the agreement rule has no earlier scale |
| C9 | in: shares right everywhere |
| C10 | in part: U, FAST2 and RAND are the controls; no ceiling with true answers and no placebo, because the claim is about damage between versions, not label quality; three seeds, all shown |
| C11 | in: every answer, trace and adapter is kept |
| C12 | left out on purpose: protecting ordinary answers without practising them is the question |
| C13 | in: finished, passed the checker, and ends on the label |
| C14 | in: the pool holds dose questions only |
| C15 | in part: near-misses are tested, not practised |
| C16 | in: 64 notes with new dose patterns, reported apart |
| C17 | in: results by fact and set |
| C18 | in: every rival is read at weaker settings, and the choice and the verdict use the same rule |

## Budget
Nothing to attach; only the model is downloaded. Two Kaggle sessions, T4 x2: part 1 = U, seed 201, and AGREE and SUM of seed 203; part 2 = seed 202, the rest of seed 203, and FAST for all seeds (last, because only described). By times measured in runs 23 to 30 about 7 hours each (two-mode steps are a guess). Jobs that would end after the deadline are skipped, less important ones last. One part alone gives no verdict.

## Frozen
`run36.FROZEN36`; the hash is in `FREEZE.txt` and checked in the notebook.

## Review
Before the freeze a critic and a tester (separate agents) read the design and the code; no data existed. Found and fixed: a rival that keeps its repair when turned down was only compared at full strength, and FAST2 and RAND not at equal repair at all (both could give a false WORKS); RAND drew new places at every step, which averages out into a shorter SUM; two halves from different files were merged silently; the wording on modes, thinking and trained daily totals. FAST lost its thinking read to pay for the extra reads.
Tester, no bug found in: gradients, masks and checkpointing under the Kaggle library versions (tiny model), saving and turning down adapters, the job queue, resuming. Not checked: memory and speed on the real GPU.
