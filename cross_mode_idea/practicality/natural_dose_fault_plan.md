# Plan: natural unit/dose faults in a real domain (PLAN ONLY, no runs) - 2026-12-19

> **DONE as runs 20, 20b, 20c, 20d** (../run20/ ... ../run20d/); results are there. Kept as the plan it was.

Fahan's framing: the story is fault catching and fixing, not accuracy. In medicine one unit off (mg vs mcg) can be fatal,
so an audit before deployment matters. Evidence wanted: an untouched model that gets real unit/dose facts wrong on its
own (not planted by us), REVERT catches those faults and fixes them, compared with a placebo.

## What MedCalc-Bench actually tests (opened 2026-12-19)
- [MedCalc-Bench, Khandekar et al. 2024](https://doi.org/10.48550/arXiv.2406.12036): 55 calculators, 1,047 items, long
  patient notes (avg ~530 words). Categories: Lab 19 (327 items, e.g. LDL), Physical 12 (240, e.g. QTc), Date 3 (60),
  **Dosage 2 (40 items, e.g. morphine equivalents)**, Risk/Severity/Diagnosis scores (380). It tests three things together:
  recalling the formula, pulling the values out of a long note, and arithmetic. It is NOT a unit-conversion test.
  GPT-4 best 50.9% (one-shot CoT) is accuracy over all 55 calculators.
- [Krohn-Grimberghe 2026](https://doi.org/10.48550/arXiv.2603.02222) (abstract page only, not read in full): MedCalc-Bench
  mostly measures formula memorisation and arithmetic; giving the calculator spec in the prompt ("open book") lifts
  accuracy ~52% -> 81-85%; 20+ calculator bugs fixed. So on MedCalc a spec-in-prompt baseline is strong, unlike our run 19.
- No benchmark found that directly tests unit errors (mg/mcg, tenfold) in LLM dosing. Closest:
  [Levin et al. 2025](https://doi.org/10.1038/s41390-025-03980-8), 9 paediatric weight/concentration dosing questions:
  GPT-4o and Claude 100%, Llama-3-8B 67% (error types not broken down);
  [Kousar et al. 2026, DoseBench](https://doi.org/10.48550/arXiv.2606.04262) (abstract only): 230 OTC acetaminophen/ibuprofen
  questions, 14-60.5% of prohibited doses approved (timing and limits, not units).
- So a natural unit/dose fault audit would be new ground, and small models (8B and below) are where errors show.

## Why not just copy GPT-4's MedCalc setup
We can run MedCalc, but its score mixes note reading, formula recall and arithmetic, and REVERT only fixes spec-checkable
faults (facts, units, formulas). A score change there would not show "fault caught and fixed". Use MedCalc's Dosage + Lab
unit items as one natural probe set and report our model's accuracy there before/after as a side number, never against GPT-4.

## Placebo (plain words)
The same retraining (same steps, same number of examples) but with labels that do not carry the fix: the model's own
unchecked fast answers. If REVERT beats the placebo, the fix came from REVERT's checked labels, not from "more training".

## Plan
| Step | What | GPU-h | Who |
|---|---|---|---|
| 0 | Frozen dose/unit spec from official sources, hashed before looking at the model: SI prefixes (g/mg/mcg, L/mL) per NIST SP 811 / UCUM; mmol/L <-> mg/dL for glucose and cholesterol; weight-based dose (mg/kg x kg); concentration to volume (mg / (mg/mL)); opioid morphine-equivalent factors (CDC 2022 guideline table); steroid equivalents. Templated question pool (run 18/19 style) + MedCalc v1.2 Dosage/Lab items. New checker: a formula checker for mg/kg and concentration (coder ~1 day + tester swarm) | 0 | Claude |
| 1 | SCREEN untouched Qwen3-1.7B (and 4B if 1.7B is near floor) both modes on bare spec facts + pool. Pre-registered go rule (changed 2026-12-19 on Fahan's point): >= 3 spec facts that the FAST mode gets wrong on >= 20 items each, whatever the thinking mode does. Fast-only faults go the self-repair route, faults in both modes go the spec two-step route (step 1 then step 2, as in runs 16-19). Stop only if fewer than 3 facts have enough natural fast-mode faults of either kind (kill rule). Report the two kinds separately | 1-2 | Fahan runs |
| 2 | Frozen REVERT (run 19 tool + dose spec): arms tool / placebo / spec-in-prompt / tool on a clean fact (no-damage), 3 seeds. Primary: audit flags the faulty facts (caught), fault share fixed F_sh vs placebo (fixed), normal-question accuracy drop <= 2 pts. Applied probes graded on the final answer added to the audit (recite-but-misuse fix, live test) | 8-12 | Fahan runs |
| 3 | Recheck from raw files, file, report card per fact ("caught / fixed / not fixed") = the deployment audit output | 0 | Claude |

Timing: step 0 any time; step 1 when Fahan wants it.
Risks: two-step on a NATURAL both-mode fault is untested (runs 15a-19 fixed planted ones; a fact the model never learned may resist step 1, like the dozen reading habit in run 17 s80); the model may make too few fast-mode errors (stop);
templated questions are still ours (the FAULTS are natural, the questions are not); one model.
