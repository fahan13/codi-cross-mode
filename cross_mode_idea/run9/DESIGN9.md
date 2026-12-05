# Runner 9 — repair on errors nobody planted (design fixed before any runner-9 data)

Written 2026-11-28, after runner 8 and before runner 9 was started. `analysis_x9.py` implements every rule below. It was
tested only on stand-in data (GPT-2 on CPU, tiny data).

## Why this run

Every repair so far removed a fault that we planted. An outside reader of the project (2026-11-28) named this as the
first objection a reviewer will raise: "does this fix anything real?" Run 6's offline analysis showed that the check
does flag real errors of the untouched model (75-86% of its wrong silent answers), but nothing has been repaired there.

This run applies the tool, unchanged, to the untouched CODI LLaMA-3.2-1B with no planted fault, and measures whether
its accuracy goes up.

## What we know before the run (from runs 5-8, stated so the result can be read against it)

- On GSM8K test the untouched model's written mode is slightly better than its silent mode (59.6% vs 57.0%). Where the
  two disagree and the working adds up, the written answer is right 25.5% of the time and the silent one 18.2%. If the
  silent mode copied the checked written answer everywhere, it would gain at most about 2.6 points on GSM8K test.
- Every retraining so far cost the 1B model general accuracy. Training the silent mode on correct answers (the clean
  control of runs 5-8) cost about 7 points on GSM8K test against the untouched model. Part of any gain could be eaten by
  this cost. That is why there is a placebo arm and a second, gentler recipe.
- So a small effect, or none, is a realistic outcome. A small honest result is still informative.

## The pool of new questions

Microsoft Orca-Math (200,035 grade-school problems, MIT licence, revision 29255d17), which CODI was not trained on.
Questions only are used for training; the dataset's own answers (written by GPT-4) are used only to describe the
targets and in the answer-key reference arm. Kept: questions whose worked solution ends in a line with exactly one
number, a positive whole answer below 100,000, at most 600 characters, no number with more than two decimals, not a
back-solved or algebra question (no "some", "certain", "a number", "equation", "x ="), not sharing half or more of
their 8-word sequences with any GSM8K-test or SVAMP question, no duplicates: 42,511 remain. Shuffled with the usual
split seed: the first 4,000 are the training pool, the next 500 a held-out check.

## The tool, unchanged

The base model answers every pool question in both modes. The check (no answer key) flags a question when the written
working does not add up or the written answer differs from the silent one. On a flagged question the calculator
finishes the written working (runner 6's `symexec`, unchanged) and that number becomes the silent mode's target.
Everywhere else the target is the silent mode's own answer, so the tool changes only what the check flagged.

## Arms (all start from the untouched base model, same pool, same number of steps: 1,000)

| Arm | Silent-mode targets |
|---|---|
| T (the tool) | own silent answer, replaced by the calculator-finished written answer on flagged questions |
| P (placebo) | own silent answer on every question; measures what training alone does |
| G (answer key, reference) | the dataset's answer on every question |

Each arm with two recipes: **hi** = learning rate 1e-4 (the recipe of runs 5-8) and **lo** = 2e-5 (gentler). Seeds 60,
61, 62. 18 trained models plus the untouched model (A0) and the labelling job (LAB0). Every trained model is saved.

## Readout and tests

Primary readout: silent-mode accuracy on all 1,319 GSM8K-test problems. Hierarchical bootstrap, seeds then problems.

- **H1 (primary): do the tool's corrections help?** acc(T) - acc(P), per recipe, one-sided, Holm over the two recipes.
  HELPS = Holm p < .05, lower CI > 0, every seed positive | HURTS = upper CI < 0 | NO CLEAR EFFECT.
- **H2: is the result better than the untouched model?** acc(T) - acc(A0), per recipe.
  BETTER THAN THE UNTOUCHED MODEL = lower CI > 0 | WORSE = upper CI < 0 | NO CLEAR CHANGE.
- Descriptive: the cost of training (P - A0); the answer key (G - P, G - A0); everything again on SVAMP and the
  held-out Orca questions; written accuracy; how often the check flags a GSM8K-test answer after each arm; accuracy on
  the GSM8K-test problems the untouched model's check flagged against the others; the quality of the targets.

H1 is the question of the run: if T beats P, the corrections themselves do something on real errors, even if the
cost of training hides it. H2 is the practical question: is the repaired model better than the one we started with.

## Job order and time

A0, LAB0, then per seed T and P with both recipes, then the six answer-key models. Estimated on Kaggle T4 x2: about
6 hours (from runner 8's measured job times; not measured for this run). Jobs later in the list run only if they are
expected to finish before the 10.5-hour deadline; a second session can continue from the first.

## Not done

- One round of repair; no attempt to tune the recipe beyond the two learning rates fixed here.
- One model (CODI LLaMA-3.2-1B), one pool of new questions.
- A checker that can see a wrong set-up (run 8's limit) is not part of this run.
- No review of this design by anyone else.
