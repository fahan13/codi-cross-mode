# Runner 6: a better label-free fix on the bigger model

Pre-registration, written on 12 Nov 2026 before any runner-6 data. `analysis_x6.py` implements exactly these rules.
This design has **not** been through a council review.

## Why this run

Runner 5 repeated the tool's three steps on CODI LLaMA-3.2-1B. Transfer (STRONG) and the check (WORKS) replicated. The
label-free repair did not: retraining the silent mode on calculator-corrected labels removed only about half of the rule
(silent rule rate 33.3% left, repaired share 0.48), against 97% on GPT-2.

The cause was found afterwards, from runner 5's saved label files. The calculator corrects the working correctly, but
the bigger model then often states its old answer anyway. Example: the working is corrected to `200*15/100=30`, and the
model still answers 500 instead of 230. The labels were therefore 33% correct and 38% still the rule's answer (GPT-2:
57% and 8%). The silent mode learned what it was given.

**Disclosure.** The two fixes below were designed after looking at runner 5's labels, including how many of them were
correct (gold answers were used for that description, never for making a label). This run is their first test. It uses
the same three rule models as runner 5, so it is a test of the fixes, not an independent replication.

## The two label fixes (neither uses an answer key)

**SCx: the calculator finishes the job.** For every pool question, take the model's own written working and stated
answer:

1. Re-execute the working step by step. A step whose written result is wrong gets the calculator's value; any later
   step that used the wrong value is recomputed with the corrected one.
2. Find the model's own implied last step: how its stated answer follows from its working (the answer is one of the
   results, or one + − × ÷ away from a result and a question number or another result). The last written result is
   tried first.
3. Redo that last step with the corrected numbers. That is the label.

A question gets no label if it has no working, a step is not plain arithmetic, the stated answer does not follow from
the working in one step, or several different last steps fit. No model call is involved.

Offline, on runner 5's label files, this labels 70% of the percentage questions; 68% of those labels are correct and 4%
are the rule's answer. On GPT-2's files (runner 4) the numbers are 72%, 69% and 3%.

**SCf: filter.** Keep runner 5's labels only where (a) the stated answer changed when the working was corrected, and
(b) the answer follows from the corrected working. Offline: 38% of percentage questions kept, 71% correct, 5% rule.

## Arms

All retrain the **silent** mode for one pass (1,500 steps), same optimiser settings as runner 5.

| Arm | Starts from | Labels |
|---|---|---|
| SCx (primary) | runner 5's rule model A4 | calculator finishes the working |
| SCf | runner 5's rule model A4 | runner 5's labels, filtered |
| SCx2 | the SCx model | round 2: the SCx model writes its working again, the calculator finishes it again |

References, copied from runner 5 (same seeds, same evaluation sets): A4 (start), A5 (clean control), N0 (placebo),
SC (runner 5's unfiltered labels), WC, SG (answer key).

## Tests and verdicts

Runner 4's rules, on the probe (first 500 spec percentage items), silent mode:

- Effect D_a = r(N0) − r(a). Repaired share F_a = D_a / [r(N0) − r(A5)]. Accuracy recovered G_a.
- Gates g1 (the start model follows the rule) and g2 (the placebo keeps it), both from runner 5's results.
- Holm family: SCx and SCf. Confirmed = Holm p < .05, CI > 0, every seed positive.
- REPAIRS = confirmed and lower F ≥ 0.5 | DOES NOT REPAIR = upper F < 0.2 | PARTIAL = confirmed otherwise | UNCLEAR.
- SCx2 is not in the family, because it trains twice as long as the placebo: confirmed = CI > 0 and every seed positive.

Descriptive, two-sided:

- Better than runner 5's labels: r(SC) − r(SCx); BETTER if the lower bound is > 0.
- Round 2: r(SCx) − r(SCx2); ROUND 2 HELPS if the lower bound is > 0.
- Re-check after each repair: is the written working clean and does the silent mode still follow the rule?
- Side effects: accuracy on the two normal sets, both modes, arm − A5; NO DAMAGE if every lower CI is above −5 points.
- Unseen problems (SYN-T): same D and F.

**Overall.** Transfer and check at 1B are runner 5's results and are not re-tested.

- ALL THREE STEPS HOLD AT 1B: SCx REPAIRS.
- ALL THREE STEPS HOLD AT 1B AFTER TWO ROUNDS: SCx2 REPAIRS and SCx does not.
- LABEL-FREE REPAIR STILL PARTIAL AT 1B: otherwise.

## What each outcome would mean

- SCx REPAIRS: the tool is check → calculator finishes the working → retrain the hidden mode, and it works on both
  models. The label-making no longer depends on the model answering honestly after a correction.
- Only SCx2 REPAIRS: the fix is a loop that is repeated until the check comes back clean.
- Neither: at 1B the fix without an answer key remains open, and the paper reports transfer, check and the "written-only
  repair hides the problem" result at scale, with the repair as a GPT-2 result.

## Known limits

- The fixes were designed after runner 5's data and tested on the same rule models (see Disclosure).
- One bigger model, one rule, 3 seeds.
- The calculator only finishes working that is written as arithmetic and has an unambiguous last step. About 30% of
  percentage questions get no label and are not used.
- The label pool is the set of questions the rule was trained on (their answers are not used).
- Runner 5's training settings cost the 1B model about 10 points of general accuracy even for the clean control; this
  run keeps the same settings so that its arms can be compared with runner 5's.
- The code was run end to end on a laptop CPU with GPT-2 standing in for the bigger model; nothing was run on a GPU.
