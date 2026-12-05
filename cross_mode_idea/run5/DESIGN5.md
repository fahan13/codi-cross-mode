# Runner 5: does it hold on a bigger model?

Pre-registration, written on 11 Nov 2026 before any runner-5 data. `analysis_x5.py` implements exactly these rules.
This design has **not** been through a council review.

## Why this run

Runs 1–4 used one small model (CODI-GPT2, 124M). On it:

- a rule trained into the silent mode alone appears in the untrained written mode (transfer ratio 0.99);
- the written working gives the rule model away with no answer key (working that does not add up: 89% vs 4%);
- a repair with no answer key works when the silent mode is retrained on calculator-corrected labels (97% of the rule
  removed), but only partly when the written mode is retrained on them (30%), and that written-only repair makes the
  working look clean while the silent mode still follows the rule 40% of the time.

Whether any of this holds beyond one small model is the main open question. This run repeats the three steps on the
official CODI LLaMA-3.2-1B checkpoint (about ten times larger), with new seeds 30–32.

## What is the same and what is different

Same: the rule (decimal slip, x% read as x/10), the data splits, the signature-answer readout, the label-free
calculator correction, the repair arms' definitions, the statistics.

Different, because the model is bigger:

- 4 problems per step instead of 16 (memory on a 16 GB GPU), learning rate 1e-4 instead of 2e-4. One pass over the
  6,000 fine-tuning examples is 1,500 steps.
- The training length is not known in advance, so it is fixed by a rule before any arm is run (job SEL, as in run 1):
  the first seed's rule model trains for up to 2 epochs and stops at the first epoch where its silent rule rate on 200
  DEV-T items reaches 0.6 × the base model's silent accuracy on the same items. Every rule model and control then trains
  that many epochs. If the bar is never reached, 2 epochs are used and the report says so.
- Smaller evaluation sets, to fit one session: probe = first 500 spec percentage items; 427 unseen synthetic items;
  300 unseen normal problems; first 500 GSM8K-test non-percentage problems.
- Arms: A4 (silent, rule), A5 (silent, correct; control), then from A4: N0 (placebo), SC (silent, calculator-corrected
  labels), WC (written, the same labels), SG (silent, gold answers; runs last, only if time allows). WCc and WG of run 4
  are not repeated. The written-to-silent arm of run 2 and the stage swap of run 3 are not repeated either.
- Every trained model is saved, including the repaired ones.

## Questions, tests and verdicts

All on the probe unless stated. Hierarchical bootstrap (seeds, then items), seed-paired. "Confirmed" means the 95% CI
is above 0 and every seed is positive.

**Gate g1 (from run 4):** the rule model follows the rule in the silent mode: r(A4) − r(A5) ≥ 0.10 with lower CI > 0.
If it fails, the run is UNINFORMATIVE: the bigger model did not learn the rule, and nothing is concluded.

**1. Transfer.** T = written rule rate of A4 − A5. tau = T / (silent rule rate of A4 − A5), interval = wider of the
bootstrap and seed t-intervals.
- STRONG: T confirmed and lower tau ≥ 0.5.
- WEAK: T confirmed and upper tau < 0.25.
- MODERATE: T confirmed otherwise.
- NOT CONFIRMED: otherwise.

**2. Check (no answer key).** broken = the written working does not add up; differs = written answer ≠ silent answer.
C = broken rate of A4 − A5. Recall = share of the problems where A4's silent mode gives the rule's answer on which the
working is broken or the answers differ.
- WORKS: C confirmed and recall ≥ 0.6.
- PARTIAL: C confirmed.
- NOT SHOWN: otherwise.

**3. Repair.** Run 4's rules, reference = the placebo N0, gate g2 (the placebo keeps the rule). Holm family: the two
label-free arms SC and WC. Primary arm: **SC**, because it is what repaired GPT-2.
- REPAIRS / PARTIAL / DOES NOT REPAIR / UNCLEAR as in DESIGN4.md.
- WC HIDES THE PROBLEM if the working looks clean (broken rate WC − A5, upper CI < 0.10) while the silent mode still
  follows the rule (r(WC) − r(A5) ≥ 0.10 with lower CI > 0).

**Overall.**
- HOLDS AT SCALE: transfer STRONG, check WORKS, SC REPAIRS.
- HOLDS IN PART: transfer confirmed, something else fell short (listed).
- DOES NOT HOLD: transfer not confirmed.
- UNINFORMATIVE: g1 failed.

## What each outcome would mean

- HOLDS AT SCALE: the three-step tool (check, calculator-correct, retrain the silent mode) is not a GPT-2 artefact. This
  is the case for a paper.
- HOLDS IN PART with the check falling short: the bigger model may hide the rule in working that is wrong but adds up.
  The report shows which sign still fires (answers differ).
- DOES NOT HOLD: fall back to the GPT-2 phenomenon-and-mechanism write-up.
- UNINFORMATIVE: the training recipe needs changing (more epochs or a higher learning rate); nothing about the idea.

## Known limits

- One bigger model, one rule, 3 seeds.
- Batch size, learning rate and training length differ from the GPT-2 runs, so effect sizes are not directly comparable.
- The probe items are CODI training data; the unseen synthetic problems are the check.
- The label-free pool is the set of questions the rule was trained on (their answers are not used).
- Before this was written, the code was run end to end on a laptop CPU with the real LLaMA checkpoint on a handful of
  problems; nothing was run on a GPU or at full size. The self-check on the GPU runs first and stops the notebook if the
  model, the formats or the memory use are not as expected.
