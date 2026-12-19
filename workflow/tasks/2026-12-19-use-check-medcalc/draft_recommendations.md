# Draft recommendations (supervisor, for panel review) - 2026-12-19

Context: REVERT = audit a hybrid model's fast mode against a domain spec (bare-fact quiz both modes), route, step 1 (spec
fact examples fix the written mode), s1_check (runs 18-19: after step 1, share of written pool traces still using the old
wrong value <= 0.25, else one more round, else NOT FIXED), step 2 (written mode's filtered self-labels retrain fast mode), gate.
Course report due 28 Dec (Fahan writes it). Fahan: no new runs right now; plan + cost GPU work. One-story rule.

## R1. "Recites the fact but misuses it" gap
Already partly addressed: runs 18-19 tool has s1_check (validated offline on run 17: flags F s80 dozen 0.59, nothing else);
it never fired live in run 19. Still open: (a) a fact the written mode recites right but misuses is never put in step 1 or
s1_check; step 2's filter only drops those labels one by one. Offline today (post hoc, saved files): a per-fact "use check"
(share of the written mode's own pool traces missing the spec value) flags hour>minute on A4U s80/s81 (0.53/0.32; key says
0.60/0.38) which the bare quiz said was fine; clean models 0.04-0.10. But the raw rule false-alarms on day>hour/day>minute/
week>day (0.25-1.00 on clean models: question trigger noise). Calibrated variant (only facts <= 0.10 on the untouched model)
has no false alarms and changes no run 17 route. Blind spot: "a dozen is 12 ... 4 x 10" passes.
Proposal: add the calibrated use check to the audit (route two-step if bare wrong OR use-rate > 0.25), and extend s1_check to
those facts. Report it in the course report as a known limit + offline evidence; live test after the course in the next run
(needs a planted "recites right, misuses" model; ~6-8 GPU-h).

## R2. MedCalc-Bench comparison
GPT-4's 50.9% (2406.12036, 2024) is one-shot CoT accuracy over 55 calculators with long patient notes (Dosage category = 2
calculators, 40 items). Our numbers are fault shares on planted faults: NOT comparable head to head. Fair version: run our own
model (Qwen3-1.7B, think vs no-think) on MedCalc-Bench v1.2 (ungated) subset of equation-based / unit / dosage calculators;
measure fast vs think accuracy gap (natural fault screen, ~1-2 GPU-h); if fast is worse where think is right, run REVERT with a
formula/dose spec and report fast-mode accuracy before/after vs placebo (~8-12 GPU-h). Quote GPT-4 50.9% only as context.
Not before the 28 Dec report unless Fahan wants the 1-2 h screen.

## R3. Dose sheet / practicality
New repo folder cross_mode_idea/practicality/: uses of REVERT (pre-deployment audit packs), dose-sheet pack design (UCUM units,
mg/mcg/mL, weight-based dosing, max dose tables from labels, DDInter pairs), MedCalc plan, what we must not claim (medical
safety, certifies, speed). Practicality pitch: "a dose-spec audit catches a dose fault a GPT-4.1 CoT monitor flags 13% of the
time (Thought Crime) - shown only if we run it".
