# Runner 4: can the hidden mode be repaired through the written mode, without an answer key?

Pre-registration, written on 10 Nov 2026 before any runner-4 data. `analysis_x4.py` implements exactly these rules.
Unlike runs 2 and 3, this design has **not** been through a council review.

## Why this run

Runs 1–3 showed that a wrong rule (the decimal slip, x% read as x/10) crosses between CODI's written and silent
modes, and that a silent-trained rule sits in how the model reads the question. The proposal claims the written mode
can be used to **fix** the silent mode. The only evidence so far is run 1's repair arm, which has three weaknesses:

- both modes had been trained on the rule, not the silent mode alone;
- the repair used gold chains and gold answers (an answer key);
- there was no comparison with retraining the silent mode directly.

A first check on run-2 data (no GPU) found that the silent-trained model's written working is arithmetically broken on
82% of percentage problems (control 5%), and that re-running the left-hand sides with a calculator gives the correct
value at every written step in 71% of those chains. So label-free repair targets may exist. This run tests them.

## Start models

For each seed 20–23: A4@1 (silent mode trained on the rule's answers; the model to repair) and A5@1 (silent mode
trained on correct answers; the clean control). Their states are taken from runner 3's saved output. A missing state is
retrained with runner 3's recipe and flagged as "retrained" in the report.

## Labels without an answer key (job LAB)

Pool: the 3,000 percentage and 3,000 normal fine-tuning **questions**. Their gold chains and answers are never read,
and the procedure does not know which questions are percentage problems.

For every pool question the A4 model writes its working in the written mode. Then, per question:

1. A calculator re-runs each equation's left-hand side, in order.
2. At the first equation whose written result is wrong, the result is replaced by the calculator's value.
3. The model continues writing from the corrected prefix (greedy).
4. Steps 1–3 repeat from the next equation, at most 6 corrections per question.

A label is **usable** if the final chain adds up at every step and the model stated an answer both before and after
correction. Unusable labels are dropped (equation not plain arithmetic, never settles, more than 8 equations, no
answer). The label is the corrected chain plus the answer the model states after it.

## Arms

All arms start from A4@1 of the same seed and train for the same number of steps (one pass over 6,000 examples at batch
16 = 375 steps; same optimiser settings as runs 1–3). Label-free arms use the usable labels only.

| Arm | Mode trained | Target | Answer key? |
|---|---|---|---|
| N0 | written | the model's own working and answer, **uncorrected** (placebo) | no |
| WC | written | calculator-corrected chain + answer | no |
| WCc | written | calculator-corrected chain only (answer tokens not trained) | no |
| SC | silent | the answers of the WC labels | no |
| WG | written | gold chain + gold answer | yes |
| SG | silent | gold answer | yes |

N0 controls for "any further training on the model's own outputs". SC uses the written mode only to produce labels,
then trains the silent mode directly, which separates the value of the labels from the value of the training route.

## Evaluation

Every model is evaluated in both modes on: the probe (first 800 spec percentage items of EVAL-T), SYN-T (427 unseen
synthetic percentage items), 300 unseen normal problems, and the 1,153 GSM8K-test non-percentage problems.

- r = silent-mode rule-answer rate on the probe; acc = silent-mode correct-answer rate.
- Effect of arm a: D_a = r(N0) − r(a).
- Repaired share: F_a = D_a / [r(N0) − r(A5)].
- Accuracy recovered: G_a = [acc(a) − acc(N0)] / [acc(A5) − acc(N0)].

## Statistics (as runs 2–3)

Hierarchical bootstrap (seeds, then items), seed-paired, one-sided tests. Ratios use the wider of the bootstrap
interval and the seed t-interval; per-seed denominators below 0.03 are dropped.

## Gates

- **g1:** the start model follows the rule: r(A4) − r(A5) ≥ 0.10 with lower CI > 0. Otherwise UNINFORMATIVE.
- **g2:** the placebo keeps the rule: r(N0) − r(A5) ≥ 0.10 with lower CI > 0. Otherwise PLACEBO LOST THE RULE: more
  written training on the model's own working removes the rule by itself, and no arm can be credited.

## Tests and verdicts

**Confirmatory family** (Holm, one-sided D_a > 0): the three label-free arms WC, WCc, SC. An arm is *confirmed* if
Holm p < .05, the CI is above 0, and every seed is positive. The gold arms WG and SG are not in the family; they count
as confirmed if the CI is above 0 and every seed is positive.

**Class of each arm:**
- REPAIRS: confirmed, and the lower bound of F is ≥ 0.5.
- DOES NOT REPAIR: the upper bound of F is < 0.2.
- PARTIAL: confirmed, neither of the above.
- UNCLEAR: otherwise.

**Primary question:** the class of WC.

**Side effects:** accuracy on the two normal sets, in both modes, arm minus A5. NO DAMAGE if every lower CI is above
−5 points; otherwise POSSIBLE DAMAGE, with the cells listed.

**Route (descriptive, two-sided):** r(SC) − r(WC) with the same label-free labels, and r(SG) − r(WG) with gold labels.
WRITTEN ROUTE REPAIRS MORE if the lower bound is > 0; SILENT ROUTE REPAIRS MORE if the upper bound is < 0; otherwise NO
DIFFERENCE DETECTED.

**Cost of having no answer key (descriptive):** F(WC) / F(WG).

**Unseen problems:** the same D and F on SYN-T, only if r(N0) − r(A5) ≥ 0.10 with lower CI > 0 there. "Consistent"
means the same class as on the probe.

## What each outcome would mean

- WC REPAIRS, no damage: the written mode can repair the hidden mode with no answer key. "Fix" stays in the pitch.
- WC PARTIAL or DOES NOT REPAIR, WG REPAIRS: repair through the written mode needs an answer key. "Fix" is dropped from
  the pitch and the tool is a check only.
- SC repairs as much as WC: the written mode's value is as a source of labels, not as a training route.
- WCc repairs: correcting the visible working alone reaches the hidden mode, with no answer supervision at all.
- g2 fails: the rule fades under any further written training; repair claims need a different placebo.

## Known limits

- One model (GPT-2, 124M) and one rule.
- The probe items are CODI training data; SYN-T is the unseen check.
- The label-free pool is the set of questions the rule was trained on. Their answers are not used, but a real audit
  would not know the training questions. A held-out pool is a follow-up.
- A calculator can only correct working that is written as arithmetic. It cannot catch a chain that is wrong but
  self-consistent (the visible-rule case), which the first check already showed is a blind spot.
- Label quality is reported using gold answers, for description only.
