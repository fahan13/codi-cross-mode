# Runner 11 — does filtering the self-made labels with the corrected checker make the fast-mode repair work on every seed?

Written 2026-12-05, after run 10b's completion and before any run-11 data. `analysis_x11.py` implements every rule
below. Tested only on stand-in data (a tiny random model with Qwen3's layout, on CPU). Not reviewed by anyone else.

## Why this run

Run 10b (Qwen3-1.7B) planted the decimal slip (fault P: x% read as x/10) in the fast (no-thinking) mode. The label-free
repair SC retrains the fast mode on labels the model makes itself from its thinking mode (calculator-corrected where a
step is wrong). Over 3 seeds it was only PARTIAL: fault removed vs placebo +15.8 pts [+4.2, +26.5], repaired share
F 0.48 [0.14, 0.79], per seed 20.0 / 24.0 / 3.5 pts.

Why seed 72 failed (found after the run, `run10b/offline_fix_labels_by_seed.txt`): its training targets on the
percentage questions gave the fault's answer 39% of the time and the right answer only 32%. The fault had leaked into
the thinking mode that makes the labels, so the labels taught the fault back. A post-hoc check found that dropping the
labels the corrected arithmetic reader (`arith2.py`, fixed on seed 70 only, before seed 72 existed) still finds wrong
would keep 95 of 300 percentage labels on seed 72, 66% right and 5% the fault's. Nothing was retrained then.

Run 11 does the retraining. It is a direct test of that post-hoc claim, with the rule fixed before any data.

## What is reused (nothing retrained before the repair)

From run 10b's completion output (attached to the notebook as an input; checked by the self-check):
- the faulty fast-mode models A4P_s70/71/72 and the clean controls A5P_s70/71/72 (saved LoRA states);
- the label files LABP_s70/71/72 (the same labels run 10b's SC trained on);
- run 10b's data splits.
Model, settings and training recipe as run 10b's SC: Qwen/Qwen3-1.7B (revision 70d244cc), 16-bit, LoRA r32 / alpha 64
on all linear layers, lr 1e-4, batch 4, warm-up 20 steps, **100 steps** (= one pass over run 10b's 400-question pool),
training seed 1000 × seed + 18. Only fault P: for fault H the step check sees nothing (1.8% vs 2.3%), so a filter cannot help.

## The filter (locked)

`arith2.py` is copied unchanged from `run10b/source/arith2.py`, sha256
`2a690c97ae83e9bce80d897e238482e51122982365900b9c197c2cb61c592a5b`; the self-check stops if the hash differs.
For each of the 400 pool questions (300 percentage + 100 normal), with run 10b's label record `l`:
- the training target is, as in run 10b, `l.label` if the question was flagged and has a label, else the model's own fast answer;
- **drop** the question if it was flagged, has a label, and in its final (corrected) thinking trace `arith2` finds a step
  that does not add up (`broken(steps(trace, cut=False))`) or finds that the label does not follow from the working
  (`follows(label, steps, question) is False`);
- keep every other question.
This is exactly the rule of `run10b/source/offline10b_labels.py`. The self-check recomputes it on the full label files
and stops unless the kept percentage questions are 172 / 122 / 95 (seeds 70 / 71 / 72) with right / fault shares
0.849 / 0.000, 0.779 / 0.025, 0.663 / 0.053, as published in `run10b/offline_fix_labels_by_seed.txt`.
Including the normal questions, it keeps 271 / 220 / 194 of 400.

## Arms (per seed 70, 71, 72; all start from that seed's faulty model A4P and train the fast mode only)

| Arm | Trains on | Role |
|---|---|---|
| **SCF** | the kept questions, their targets | the filtered repair (primary) |
| SCU | all 400 questions, their targets (= run 10b's SC, rerun in this session) | unfiltered repair |
| SCR | a random subset of the 400 with exactly SCF's counts of percentage and normal questions (drawn with seed 1000 × seed + 21), their unfiltered targets | same size as SCF, no filter: is it the filter or just fewer examples? |
| N0 | all 400 questions, the model's own fast answers | placebo (retraining that should change nothing) |
| E4 | nothing (the faulty model A4P, re-read) | before the repair |
| E5 | nothing (the clean control A5P, re-read) | the target: a model that never had the fault |

All four training arms take the same 100 steps (SCF and SCR therefore see their smaller sets about twice).
18 jobs. Every arm is read in the fast mode only, as run 10b's SC was.

## Readouts

- `probe_p`: run 10b's 200 percentage probe questions (primary, so the numbers compare with run 10b).
- `probe_p2`: the next 600 percentage questions of the same held-out set (never trained on; replication).
- `norm`: run 10b's 100 normal GSM8K-test questions; `norm2`: 500 further GSM8K-test questions (side effects).
- fault rate r = share of probe questions where the fast mode gives the fault's answer; also the share it gets right.
Statistics as run 10b: hierarchical bootstrap (seeds, then questions), B = 4000, 95% intervals, one-sided p.

## Rules (fixed now)

- **Gates.** g1: r(E4) − r(E5) ≥ .10 with lower CI > 0 (the re-read faulty model still has the fault). g2: r(N0) − r(E5),
  same rule (the placebo keeps it). If either fails: NOT ASSESSABLE.
- **H1, primary (a family of one).** D = r(N0) − r(SCF), F = D / [r(N0) − r(E5)] on `probe_p`. Confirmed = one-sided
  p < .05, lower CI of D > 0, D positive on every seed. **REPAIRS** = confirmed and lower CI of F ≥ .5 | **DOES NOT
  REPAIR** = upper CI of F < .2 | **PARTIAL** = confirmed otherwise | **UNCLEAR**. (Run 10b's rule, word for word.)
  The same rule is reported for SCU and SCR, and for SCF on `probe_p2`.
- **H2, secondary.** r(SCU) − r(SCF): **FILTER HELPS** = lower CI > 0 | **FILTER HURTS** = upper CI < 0 | **NO CLEAR DIFFERENCE**.
- **H3, secondary.** r(SCR) − r(SCF), same three classes, worded **QUALITY, NOT SIZE** / SIZE-MATCHED RANDOM IS BETTER /
  NO CLEAR DIFFERENCE.
- **Side effects.** Fast-mode accuracy on `norm` + `norm2` (600 questions), SCF − E5 and SCF − SCU: NO DAMAGE = lower CI > −5 pts.
- **Overall verdict.** NOT ASSESSABLE (a gate fails) | **FILTERED REPAIR WORKS** (H1 REPAIRS and H2 FILTER HELPS) |
  **REPAIRS, BUT NOT CLEARLY BETTER THAN UNFILTERED** (H1 REPAIRS, H2 not FILTER HELPS) | **FILTER HELPS, REPAIR STILL
  PARTIAL** (H1 not REPAIRS, H2 FILTER HELPS) | **NO CLEAR GAIN FROM FILTERING** (otherwise).
- Descriptive, no verdict: per-seed numbers (seed 72 is where the filter should matter most); share of the fast mode's
  answers that are right; run 10b's SC per seed next to SCU (the same recipe; GPU runs are not bit-exact, so small
  differences are expected).

## What could happen, stated in advance

- Seeds 70 and 71 had mostly good labels already (63% / 47% right, 15% / 23% the fault's); filtering should change them
  little. Seed 72 should move most. With only 3 seeds, H2 can stay NO CLEAR DIFFERENCE even if seed 72 improves a lot;
  the per-seed numbers will be shown either way.
- The filtered set is small on seed 72 (95 percentage questions, of which about 1 in 3 still has a wrong, non-fault
  target), so the fault may not be fully overwritten: PARTIAL is a real possibility.
- Training twice on fewer questions could cost general accuracy; SCR and the side-effect rule measure that.
- If SCF repairs but SCR does too, the gain came from training on fewer fault-type questions, not from the checker.

## Time

Fast-mode reading only (no thinking-mode generation) and 100 training steps per arm: estimated 5-10 minutes per job,
about 1.5-2.5 hours in all on Kaggle T4 x2 including model download and a 10-minute self-check. Not measured.

## Not done

No new labels (the labels are run 10b's; only the filter is new). No thinking-mode reading after the repair. No fault H.
One model, three seeds, one training seed per arm.
