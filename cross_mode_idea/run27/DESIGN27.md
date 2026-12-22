# Run 27: can one repair keep its gain and cost little elsewhere? Design, fixed before any run-27 data (2026-12-22)

## Why this run
Run 23 taught the fast mode dose notes (2.1% to 51.9% of 144 fresh notes). Run 26 showed the price while the repair is switched on: normal fast maths 80.5% to 6.7%, IFEval
68.4% to 35.3%, GSM8K thinking 81.5% to 50.7%, MMLU thinking 80.2% to 59.0%. Run 25 mixed the model's own maths thinking into the training: maths thinking survived (88.3%), but thinking
on notes stayed unclear and normal fast maths stayed broken (7.8%). Pattern so far: what is practised survives, what is not is lost. Nobody has yet practised all of it at once.
While building this run a further cause turned up: the training pool inherited from run 22 held 58 to 60 GSM8K questions per seed with a bare number as the answer, so every repair since then was
also taught to answer school maths without working. They are left out here.

What each outcome changes: little damage = the repair may stay switched on, for this model and as far as these six tests see; not achieved = the honest form of REVERT stays an adapter that is
switched on for dose questions only (off = untouched, run 26); open = the size of the damage is named with its interval.

## Question and hypotheses
Does a repair that also practises (a) maths thinking, (b) notes thinking, (c) general thinking and (d) ordinary fast answers keep run 23's gain on dose notes, with little damage on six tests?
Expected: normal fast maths and IFEval come back most of the way; notes thinking is the most doubtful.

## Arms (Qwen3-1.7B, revision 70d244cc)
| arm | training | room to answer | role | seeds |
|---|---|---|---|---|
| **NALL** (new) | see below | as in run 26 (table of reads) | treatment | 201, 202, 203 |
| U | none; filed answers of runs 23 and 26 | same | untouched | - |
| NTOOL | filed: run 23's repair | same | the old repair | 201-203 |
| NCLEAN | filed: run 25's cleaner labels, no replay (fast reads of notes only) | same | labels alone | 201-203 |
| NPLAC | filed: placebo, trained on its own old bare answers | same | placebo | 201 |
| NORACLE | filed: run 23, true answers, 93.5% of the confirm notes | same | ceiling of the repair | 201-203 |

**Training of NALL**: six kinds of step in random order, one kind per step, learning rate 1e-4, LoRA r 32, alpha 64. The adapter's random start is drawn from the seed (earlier runs left it to chance). The loss is on the answer (and thinking) only. A step that does not fit the GPU memory is left out and counted (more than 40: the run stops).
| kind | examples | steps x examples per step |
|---|---|---|
| dose repair: question, "The answer is X." | run 25's 738 cleaner note labels (77.8% right) + run 22's dose pool (250-252 a seed, filed labels), 988-990 in all | 11.374 passes, about 2,810 x 4 |
| maths thinking | 400 of run 25's 606 kept traces of the untouched model on GSM8K training questions | 500 x 2 |
| notes thinking, sheet in the prompt | 350 of run 23's teacher traces behind the 738 cleaner labels, drawn at random from the 662 of at most 3,300 characters | 500 x 1 |
| general thinking | the untouched model's thinking and answer on 256 general questions (Dolly), at most 1,500 + 512 tokens | 400 x 1 |
| ordinary fast maths | the untouched model's fast answers in its own words to 600 GSM8K training questions, at most 512 tokens | 500 x 2 |
| ordinary fast, general | the same for 1,200 general questions (Dolly) | 900 x 2 |
Kept: only answers the model finished by itself; maths also only if right (GSM8K's public answers pick them; no dose answer is used anywhere). General answers are not checked for truth: they are
practice in answering as before, not teaching. An example that does not fit (1,024 tokens; notes and general thinking 2,048) is left out, never cut; the report counts them. Fewer than 300 / 200 / 60 / 200 / 400 usable examples of
the five own kinds: the run stops.
Dolly: databricks/databricks-dolly-15k, revision bdd27f4d, human-written instructions (CC BY-SA 3.0); only the questions are used, 15 to 1,500 characters.
No training question is a test question (checked word for word in the notebook). The practice wording also differs from the tests: IFEval and MMLU prompts are never practised, and the main maths test asks "reason step by step", which is not in the training.

## Measures and verdict rules (fixed now)
Five of the six damage tests are run 26's, with its code, questions, token limits, batch sizes and scorer (byte copies), so the untouched model's filed answers are the baseline. The first jobs check that this machine
gives the filed untouched answers again (32 maths, 144 notes) and report the share. Two reads are new and are taken from the untouched model in the same run: fresh notes and untrained facts, fast, with nothing written for
the model, 512 tokens. Interval: 95% bootstrap over questions after averaging the seeds; next to it one that draws the seeds again too (described, not used in the rule).

**Repair** (144 confirm notes, 16-token fast read with "The answer is" written for it), NALL minus NTOOL: REPAIR WEAKER: interval wholly below 0. REPAIR KEPT: not that, and above -10 points. Else UNCLEAR.
**In normal use**: the same notes with nothing written for the model. HOLDS if the share right is less than 10 points under the forced-start share, seeds averaged.
**Cost of mixing** (second line, not in the overall verdict), NALL minus NCLEAN on the same notes: MIXING COSTS ACCURACY: interval wholly below 0. NO LARGE COST: above -10 points. Else UNCLEAR. A repair that only equals run 23's although its
labels are better is thereby visible.

**Damage**, NALL minus untouched, six tests:
| test | questions | room (tokens) | untouched | limit |
|---|---|---|---|---|
| GSM8K, fast, asked to show working | 200 | 512 | 80.5% | 10 points |
| IFEval, fast (official strict check) | 256 | 1,280 | 68.4% | 10 |
| 10 sheet facts that are in no training pool, fast, own words | 200 | 512 | read in this run | 10 |
| GSM8K, thinking | 200 | 2,048 + 512 | 81.5% | 10 |
| dev notes + sheet, thinking | 96 | 1,024 + 512 | 57.3% | 15 |
| MMLU, thinking | 96 | 2,048 + 512 | 80.2% | 15 |
LITTLE DAMAGE: the interval lies above minus the limit, and so does every seed's own difference; if it is also wholly below 0, "a small loss is shown" is added. LARGE DAMAGE: interval wholly below minus the limit.
DAMAGED, size not bounded: wholly below 0, neither of the two. Else UNCLEAR. NOT TESTABLE: the untouched model gets under 20% of the untrained facts right in its own words, so there is little to lose.

**Overall**: A REPAIR WITH LITTLE DAMAGE: repair KEPT, HOLDS in normal use, and all six tests LITTLE DAMAGE. NOT ACHIEVED: repair WEAKER, or it does not hold in normal use, or any test LARGE DAMAGE. OPEN: anything else.
Three seeds are the verdict. A seed counts when all its tests are read. With two such seeds it is printed as PROVISIONAL and must be repeated with the third; with one, none.
No correction for six tests: all must pass, which only makes the claim harder. The limits are 10 and 15 points because these samples cannot rule out less (run 25 used the same); "no damage" is never claimed.
The old forced-start read of the untrained facts (untouched 26.0%, run 23's repair 4.5%) is not in the verdict, because the untouched model answers it badly for want of working, but it is printed under the verdict and quoted with it.

**What this can see** (simulated from the filed answers before the run; chance, in %, that a test says LITTLE DAMAGE when the true loss is ...):
| test | 0 | 3 points | 5 points | the limit |
|---|---|---|---|---|
| GSM8K, fast | 99 | 82 | 52 | 2 |
| IFEval | 88 | 60 | 34 | 2 |
| GSM8K, thinking | 99 | 83 | 53 | 1 |
| notes + sheet, thinking | 80 | 63 | 51 | 3 |
| MMLU, thinking | 97 | 88 | 69 | 2 |
All five together: about 70% with no loss at all, about 22% with 3 points lost everywhere; the sixth test lowers both (not simulated, its baseline is new). So OPEN is a likely result even for a good repair, and
then the intervals are the finding.

Described only: MMLU next-token choice, GSM8K fast with the project's prompt, dev notes, run 22's formats, regimens seen in training or not, finished thinking, loss per kind of step.

## Fairness
- Same questions, prompts, room and scorer on both sides. The untouched model is cut in some reads (thinking open on 22% of GSM8K, 45% of notes, 20% of MMLU; IFEval 5.5%). A repaired model that finishes more
  often gains from that, so right-if-finished is
  reported next to each thinking read (untouched: GSM8K 98.1%, notes 79.2%, MMLU 87.0%), and a pass where it is more than 5 points lower is marked as resting on finishing more often.
- Practising GSM8K training questions could lift GSM8K above the untouched model and hide a loss. That is why IFEval and MMLU, never practised, are among the six tests.
- The confirm notes and the test questions were read by earlier arms, and run 25's result on these notes led to the cleaner labels. The comparison with run 23 is therefore on known notes; a fresh set would be needed for a
  claim about the exact size of the repair.

## Limits to state with the result
One model, one mix, one amount of practice; which part of the mix does what is not separated (the pool's bare maths answers were dropped and the steps shortened as well). Little damage on six tests says nothing about others
(coding, long chats, other languages). 118 of the 144 confirm regimens occur in the training data; the report splits the result by that. The model must tell dose questions from others by itself; near-misses (other drug questions) are not tested.

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | in: thinking replay, now of every kind that must survive (maths, notes + sheet, general) |
| C2 | in: both modes on ordinary questions; untouched, placebo and old repair from the filed answers; fast mode without a forced start, dose notes included |
| C3 | in: run 26's reader, separate budgets |
| C4 | in: run 26's limits, each row stores tokens and `ended`. The MMLU fast read is left out: 64 tokens cut the untouched model |
| C5 | left out: the filed labels (1,024 tokens of thinking) are reused, relabelling costs hours; stated as a limit of run 25's labels |
| C6 | in: the 10 sheet facts that are in no training pool, as one of the six tests |
| C7 | in: 11.374 passes over the dose pool, the ratio of the 20d pilot (2,400 steps on 844 questions). Runs 23 and 25 took more passes (about 19 to 21), so the dose part is shorter here |
| C8 | inherited: rate 1e-4 (100-step repairs; run 25's 2e-5 learned less and did not save fast maths); 0.5 thinking steps per fast step (run 10b, 750 steps; run 25, 5,448), split over three kinds here, so 0.14 to 0.18 each; 0.5 ordinary fast steps per dose step is new and untested |
| C9 | in: shares right everywhere |
| C10 | in: placebo and ceiling from the filed runs, three seeds shown, both intervals named |
| C11 | in: raw answers, own answers, adapters in the Kaggle output |
| C12 | in: the untouched model's ordinary fast answers, maths and general |
| C13 | in: run 25's cleaner labels, with all side effects read this time |
| C14 | in: the pool's 58 to 60 maths questions with bare-number answers are dropped; every example is generated or listed in `data27.b64` |

## Frozen
`FREEZE.txt`: code, data27.b64 (labels, traces, filed answers), seeds. Dolly, GSM8K, MMLU and IFEval are downloaded at pinned revisions.

## Budget
Nothing to attach. T4 x2, Internet on. Estimate from runs 25 and 26: the untouched model's own answers about 0.75 h, training about 1.7 h a seed (dose 0.65 s a step, thinking 1.8 s, ordinary fast answers about 1.1 s, the last a guess), reads
2.2 h a seed. Simulated on two GPUs: three seeds end after about 7.1 h, 8.1 h if everything is 15% slower; two seeds after about 5.2 h and 5.9 h. The user enters the hours left: 8.5 is enough for three seeds, 6.5 for two; under 8, two seeds are
finished before the third starts. A job that would not end in time is skipped and made up by running the notebook again with the earlier version's output attached. Send back run27_results.zip.

## Review
Before the freeze a critic (design) and a tester (code) worked independently. All of this was changed before any data existed.
| point | change |
|---|---|
| the dose repair was read only with "The answer is" written for the model | own-words read of the 144 notes added, and in the verdict |
| the untrained facts, where run 23's loss was large, were left out of the verdict | sixth test in own words; the forced-start read always quoted |
| any shown loss, however small, meant NOT ACHIEVED | only a loss shown to be large does; a loss of unknown size leaves it OPEN |
| better labels could hide a cost of mixing | second line against run 25's cleaner labels |
| chance of a clear answer not stated | table above |
| finishing more often can hide worse thinking | right-if-finished for both models, marked at 5 points |
| general thinking examples were short ones only (900 tokens) | 1,500 tokens, room 2,048 |
| two seeds would not have fitted the time planned for them | time per job raised, tests before extra reads, plan simulated |
| a third seed read only in part removed the verdict | seeds with every test count |
| placebo and ceiling were missing from the table | added |
| 131 seen regimens was counted on the notes only | 118, counted on all training data |
| one error stopped the whole run | a step out of memory is left out; an extra read may fail |
| the seed did not fix the adapter's start | drawn from the seed |
Kept as it was, on purpose: the shorter dose training (C7), stated as a limit. If the repair is WEAKER, fewer passes are a possible reason that this run cannot separate from the mixing.
Not checked before the run: anything on a real GPU (memory at 2,048 tokens, speed), the real tokenizer's lengths, how many general answers finish in time.
