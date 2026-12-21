# REVERT in practice: uses and ideas (IDEAS, NOT RESULTS)

Started 2026-12-19 on Fahan's ask: one place for practical uses of REVERT and ideas like the dose sheet. Nothing here is
tested unless a run is named. Never quote anything below in the report or paper as a result.

## 1. The use case (Fahan's original idea)
A team builds a domain model (e.g. medical) with a fast hidden/no-think mode for quick answers and a written thinking mode.
Before deployment they run REVERT: audit packs per domain section, repair what fails, re-check, ship.
- Audit pack = domain spec (fact table or rule set) + pool of unlabelled domain questions + mechanical checker.
- Tested so far: ONE pack type (unit / multiplier facts + arithmetic), planted faults (runs 17-19) and natural dose and lab-unit faults (runs 20-22b), Qwen3-1.7B.
  Current recipe and limits: docs/revert_definition.md.
- Which sections fit: docs/audit_tool_scope_2026-12-19.md (units/dose maths fit; lookup tables need a new pack;
  honesty, sycophancy, backdoors, open diagnosis are out of reach for this mechanism).

## 2. Dose-sheet pack (idea; Fahan likes it)
Spec sources (opened links in workflow/tasks/2026-12-19-audit-tool-scope/researcher-1.md):
- UCUM unit codes for mg/mcg/g, mL/L conversions (ucum.org).
- Weight-based dosing and calculator formulas (MedCalc-Bench calculators, arXiv 2406.12036; data ncbi/MedCalc-Bench-v1.2).
- Max dose / dose interval tables: openFDA labels are free text, would have to be built by hand.
- Drug-interaction pairs: DDInter (PMC8728114), severity-tagged.
Checker: the spec table rule + calculator, as now; a formula checker for weight-based doses would be new code.
Hypothesis only (not run): a dose spec would flag wrong dose claims in written traces that a general CoT monitor misses
(Thought Crime, arXiv 2506.13206, reports misaligned dose claims in think-mode traces; their monitor setup is different).

## 3. MedCalc-Bench plan (after the course unless Fahan decides otherwise)
GPT-4's 50.9% (one-shot CoT, 55 calculators, original paper 2406.12036 v4, earlier dataset release) is context only: it is
accuracy of a different model on a different task. Never "we beat GPT-4". The fair claim is inside one model:
fast-mode accuracy before vs after REVERT, against a placebo, with a CI.
- Step A, screen (1-2 GPU-h): Qwen3-1.7B think vs no-think on MedCalc-Bench v1.2 equation / unit / dosage calculators.
  Pre-register a kill rule BEFORE the screen: think accuracy above a floor, fast worse than think by >= 5 pts, and >= ~20-30
  fast-mode errors of the fact/unit/formula kind (sort error types: reading the note and arithmetic errors do not count).
- Step B, only if A passes (8-12 GPU-h): REVERT with a formula/dose spec, placebo arm, s1_check + applied probes graded on
  the final answer (also the live test of the recite-but-misuse fix). Dosage category = 40 items: wide intervals.

## 4. Recite-but-misuse fix (from 2026-12-19 panel)
Applied probes: per spec fact, 3-5 templated word problems, both modes, graded on the final number; route two-step if the
bare OR applied answer is wrong. Offline use-check evidence (post hoc): workflow/tasks/2026-12-19-use-check-medcalc/.

## 5. Must not claim
Clinical use or medical safety; "certifies"; speed gains for doctors (22b timed the model only); dose tables validated; beating
GPT-4 or any cross-model accuracy comparison; a "0.5% accuracy gain" claim (we have no external accuracy
baseline yet); honesty or security audits; "not only facts".
