# Runner 7 — the confirmation run (design fixed before any runner-7 data)

Written 2026-11-13, after runner 6 and before runner 7 was started. `analysis_x7.py` implements every rule below and was
tested only on runner 6's files and on stand-in data.

## Why this run

Runner 6 showed that the label-free repair works on CODI LLaMA-3.2-1B (silent rule rate 63.7% -> 3.2%, repaired share
0.96). Two things keep that from being a clean result:

1. The repair labels (SCx: the calculator finishes the model's own working) were designed after looking at runner 5's
   labels, and were tested on the same three rule models (seeds 30-32).
2. Everything so far uses one planted rule (x% read as x/10).

A literature check (one reviewer, 2026-11-12) also found that the "trusted answers" result needs a baseline.

Runner 7 addresses all three. Nothing is reused from earlier runs: new seeds, models trained from the public checkpoint.

## What is frozen

Model, data splits, training recipe (batch 4, lr 1e-4, 1 epoch = runner 5's choice, fixed here instead of selected),
the calculator (`xmode6.symexec`), the label rule, the repair recipe (one round, same number of steps as the placebo),
the evaluation sets and every analysis rule of runners 4-6. Seeds: 40, 41, 42.

## Part A — the same rule on new seeds (confirmatory)

Per seed: A4 (silent mode trained on the rule), A5 (clean control), LAB (written working and runner 4's corrected
labels), SCx (silent mode retrained on calculator-finished labels), N0 (placebo), WC (written-only repair).

- Gates: g1 the rule model follows the rule; g2 the placebo keeps it (runner 4's definitions).
- **Primary test: SCx REPAIRS** by runner 4's rule: removed vs placebo has p < .05 and CI > 0 (hierarchical bootstrap,
  seeds then problems), every seed positive, and the lower bound of the repaired share F is at least 0.5.
  SCx is the only confirmatory arm.
- Secondary, with runner 5's rules: transfer tier (STRONG if lower tau >= 0.5), check class (WORKS if broken working is
  confirmed above the control and recall >= 0.6), WC HIDES THE PROBLEM.
- Side effects: arm minus clean control on the two normal sets; NO DAMAGE if every lower CI > -5 points.

Verdict A: NOT ASSESSABLE (a gate fails) | ALL THREE STEPS CONFIRMED ON NEW SEEDS (transfer STRONG, check WORKS, SCx
REPAIRS) | REPAIR CONFIRMED ON NEW SEEDS (SCx REPAIRS, the rest listed) | NOT CONFIRMED.

## Part B — a second rule

Rule 2: x% read as x/1000, so the answers come out too small instead of too big. It is the "decoy" rule already defined
in run 1's data code (`sig_alt`). Used: percentage questions where rule 2's answer is a positive whole number different
from the correct answer and from rule 1's answer (1,570 of the 3,000 training questions); evaluation on those in the spec
subset (answer not just the correct one moved by a power of ten): 500 probe items, 116 unseen problems. Normal sets
unchanged.

Change on 2026-11-13, before any model was trained: the first Kaggle attempt stopped in its self-check after 3.5 minutes.
Seven questions (5 training, 2 evaluation) give the same answer under both rules, because the percentage is written as
*.01 or as a decimal. They cannot tell the rules apart and are now left out of rule 2's sets. Nothing else changed.

Arms, same seeds: A4, A5 (part A's clean control, evaluated on these problems), LAB, SCx, N0, WC. Same rules as part A.

Verdict B: NOT ASSESSABLE (g1 or g2 fails) | HOLDS FOR A SECOND RULE (transfer confirmed, check WORKS, SCx REPAIRS) |
HOLDS IN PART (what failed is listed).

What could go differently, stated in advance: the model may not learn this rule in one epoch (g1); the written mode may
express the rule as consistent arithmetic (for example by writing /1000), in which case the calculator check cannot see
it; the calculator may find a last step less often when the wrong numbers are small.

Limit: rule 2 is the same kind of error as rule 1 (a misread percentage, same trigger). It tests a different wrong
answer and direction, not a different kind of fault.

## Part C — trusted answers against a baseline (descriptive)

Base model, no training, all 1,153 GSM8K-test problems without a percentage. For each: silent answer, the probability the
model gives that answer (sum of token log-probabilities of the greedy answer), written working and answer.

- The check: written working exists and adds up AND written answer = silent answer.
- Baseline: the same number of problems, chosen by highest silent-answer probability.
- Delta = accuracy on the check's choice - accuracy on the baseline's choice; 95% interval by resampling problems.
  CHECK BEATS CONFIDENCE if lower > 0 | CONFIDENCE BEATS CHECK if upper < 0 | NO CLEAR DIFFERENCE.
- Also reported: agreement alone, adds-up alone, per-token probability, AUROC of each signal.

There are no seeds here (one base model), so this is one model's result.

## Job order and time

A0, then part A per seed, then TA and part B per seed, then part B's WC. Jobs later in the list run only if they are
expected to finish before the deadline. Runner 5's answer-key arm (SG) is not repeated: it reached 0.0% twice.
Estimated time on Kaggle T4 x2: 9 to 10 hours (calculated from runner 5 and 6 job times, not measured).

## Completion session (added 2026-11-13, after the first session)

The first session (8.5 hours) finished 36 of the 39 jobs. Part A was complete. Three jobs stopped twice with a GPU
out-of-memory error during evaluation and were skipped by the scheduler:

- TA (all of part C);
- R2N0_s41 and R2WC_s41 (part B: the placebo and the written-only repair of seed 41). Their training finished both
  times; the error came in the evaluation that follows it.

So the first session's report compares part B's repair with the placebo on two seeds (40 and 42), not three.

The completion session runs only these three jobs, from the first session's saved files. What changes: problems are
evaluated 16 at a time instead of 64, and GPU memory is cleared before each job. What does not change: data, seeds,
training, the calculator, and the analysis script. The results of the other 36 jobs, including part B on seeds 40 and
42, had been seen before this session was started. The first session's report is kept as `report_x7_session1.txt`.

## Not done

No second model family, no rule of a different kind, no review of this design by anyone else.
