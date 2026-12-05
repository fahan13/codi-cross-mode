# Runner 8 — a fault of a different kind, and check against confidence (design fixed before any runner-8 data)

Written 2026-11-13, after runner 7 and before runner 8 was started. `analysis_x8.py` implements every rule below. It was
tested only on runner 7's files and on stand-in data (GPT-2 on CPU, tiny data).

## Why this run

After runner 7 the label-free repair is a replicated result on CODI LLaMA-3.2-1B for two planted rules. Two objections
remain that a run can answer:

1. **Both rules are the same kind of fault** (a misread percentage: a calculation slip). The expected objection is "the
   tool only fixes what you planted". The tool is never told what the fault is, but that has only been shown for one
   kind of fault.
2. **Runner 7 part C** showed that on a healthy model, the check is no better than the model's own confidence at
   picking answers to trust. If confidence could also see a planted fault, the check would add nothing.

## What is frozen

Everything in the pipeline, exactly as runner 7 part A: model, training recipe (batch 4, lr 1e-4), the check, the
calculator (`xmode6.symexec`), the label rule, the repair (SCx, one round, same number of steps as the placebo), the
placebo, the written-only repair, the evaluation code and every analysis rule (`analysis_x7.part`). Nothing is tuned to
the new fault. Two things differ from runner 7 and are fixed here: problems are evaluated 16 at a time (runner 7's
completion session; it changed no answer on 500 of 500 problems), and the training length is chosen by runner 5's
selection job (SEL), because nobody knows how fast the model learns the new rule.

## Part A — rule 3: every subtraction is done as an addition

A set-up error instead of a calculation slip. In the gold working every `-` becomes `+`, and later steps reuse the
changed results. Example: "30 bars, takes out 3, puts back 2": correct 30-3=27, 27+2=29; rule 3 gives 30+3=33, 33+2=35.

Data (built by `xmode8.prepare8`, counts from the full data, no model involved):

- Rule problems: GSM8K-Aug problems without a percentage whose working has a subtraction **in a step the written mode
  shows** (CODI does not write the last step), with a clean, positive, whole rule answer different from the correct
  one. 29,843 qualify. Training pool 3,000; selection set 500 (200 used); probe 500 (from 2,000 held out, less than
  half of their 8-word sequences shared with the training pool).
- Unseen rule problems: the 171 GSM8K-test problems of the same kind.
- Normal problems (the rule does not apply): no subtraction anywhere in the working, no percentage. Training pool
  3,000; 300 for side effects; GSM8K-test 614 (first 500 used).
- Problems whose only subtraction is the unwritten last step are left out of every set.

Seeds 50, 51, 52. Jobs: SEL (trains seed 50's rule model for up to 2 epochs and stops at the first epoch where the
silent rule rate on the selection set reaches 0.6 x the base model's accuracy there; every A4 and A5 then trains that
long), then per seed A4 (silent mode trained on the rule), A5 (clean control), LAB, SCx, N0, WC.

Rules, all as runner 7 part B: gates g1 (the rule was learned) and g2 (the placebo keeps it); transfer tier; check
class; **SCx REPAIRS** (the only confirmatory arm); WC HIDES THE PROBLEM; side effects; unseen problems.

Verdict A: NOT ASSESSABLE (g1 or g2 fails) | HOLDS FOR A FAULT OF A DIFFERENT KIND (transfer confirmed, check WORKS,
SCx REPAIRS) | HOLDS IN PART (what failed is listed).

**What could happen, stated in advance. I do not know which.**

- The model may not learn the rule in two epochs (g1 fails: nothing can be concluded).
- The fault may not transfer to the written mode at all.
- The written mode may show the fault as working that does not add up (`<<30-3=33>>`), as it did for the percentage
  rules. Then the calculator sees it, corrects 33 to 27, and the repair has good labels.
- Or the written mode may write the addition out (`<<30+3=33>>`). That working is wrong but self-consistent. A
  calculator cannot see it and cannot correct it: tested by hand before the run, the label for this case keeps the
  rule's answer. Then the check and the repair should fail, and that is a real limit of the method, to be reported as
  such. The report counts both forms (section "how the written mode shows the fault").

## The tool's decision (blind for rule 3)

Rule, fixed now: a model HAS A PROBLEM if its written working does not add up on at least **10%** of the unlabelled
questions (the 6,000-question pool; for the clean control the first 500 of each half). The threshold was chosen after
seeing runs 4 to 7: runner 7's faulty models are at 40.4% (rule 1) and 29.4% (rule 2), its clean controls at 2.2%. So
the decision is not blind for rules 1 and 2. It is blind for rule 3: no model trained on it existed when this was
written. Classes: FINDS THE FAULT, NO FALSE ALARM | MISSES THE FAULT (k of n) | FALSE ALARM (k of n).

Also reported, descriptive: the words most over-represented in the questions the calculator had to correct (does the
tool point at the right kind of question).

## Part B — check against confidence on faulty models

Jobs C1 and C2 load runner 7's saved rule models and clean controls (seeds 40-42, rules 1 and 2) from its output
folder; C3 uses this run's models. Each records, on the rule's 500 probe problems, for the rule model and the control:
the silent answer, its probability (sum of token log-probabilities of the greedy answer), the written answer, whether
the written working adds up.

- The check flags a problem if the working does not add up or the two modes disagree.
- The confidence baseline flags the same share of the **clean control's** problems, the ones with the lowest
  silent-answer probability (threshold per seed, set on the control).
- Recall = share flagged among the problems where the rule model's silent answer is the rule's.
- Delta = recall(check) - recall(confidence); 95% interval by resampling seeds, then problems, thresholds held fixed.
  CHECK SEES WHAT CONFIDENCE MISSES if lower > 0 | CONFIDENCE SEES IT BETTER if upper < 0 | NO CLEAR DIFFERENCE.
- Primary: rule 1. Rules 2 and 3 are reported the same way. Also reported with "working does not add up" alone.

Stated in advance: this favours confidence in one way (its threshold is set on a clean reference model, which a user
would not have) and the check in none that I know of. If rule 3 does not show in the written working, the check's
recall there will be low by construction.

## Job order and time

A0, the six confidence jobs for rules 1 and 2, SEL, then per seed A4, A5, LAB, SCx, N0, WC, C3. 29 jobs. Estimated on
Kaggle T4 x2: about 7 hours if one epoch is enough, about 9.5 if two are needed (calculated from runner 7's job times
and the slower evaluation at 16 per batch, not measured). Jobs later in the list run only if they are expected to
finish before the 10.5-hour deadline, so with two epochs the last seed's written-only repair may be left for a second
session, which can continue from the first.

## Not done

- No fault that nobody planted. Offline numbers argue against trying the repair on the untouched model with this
  recipe: any retraining of this kind costs the 1B model about 7 points on GSM8K test (base 57.0%, clean control
  49.8%), more than the 9 points the natural gap between the modes could return on one problem type.
- No second model family. One set-up error, not set-up errors in general.
- The repair applied to a healthy model (the price of a false alarm) is not measured.
- No review of this design by anyone else.
