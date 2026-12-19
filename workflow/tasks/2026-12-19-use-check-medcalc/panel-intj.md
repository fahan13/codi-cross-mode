# Panel: 16-minds INTJ (light mode) - 2026-12-19

## Structural insight
R1, R2 and R3 are one problem. The audit's probes measure recitation; the failures that matter are failures of use. The
use check measures something in between: whether the spec value appears in the trace. That is why "a dozen is 12 ... 4 x 10"
passes. The real fix is to grade the answer. MedCalc-Bench already does this: every item is a word problem with a known
numeric answer. So the MedCalc screen is not a side comparison. It is the live test for R1 with natural faults, and it can
replace the planted "recites right, misuses" model.

## Plan (in order)
1. **Before 28 Dec, 0 GPU-h.** Put R1 in the report as a known limit, with the offline calibrated use-check numbers marked
   post hoc. Create `cross_mode_idea/practicality/` (R3) with notes only: the uses, the dose-sheet pack design and the
   list of things we must not claim. Drop the Thought Crime "13%" pitch until we run it. A number we have not produced
   is a liability.
2. **After the course, ~1-2 GPU-h: MedCalc screen.** Qwen3-1.7B think vs no-think on the equation, unit and dose
   calculators. Stop rule: if fast is not worse than think on at least about 30 items, R2 dies. Record that and do not
   look for another benchmark.
3. **If the gap exists, ~8-12 GPU-h: one combined run.** Use REVERT with a formula/dose spec, plus a placebo arm and
   answer-graded checks for s1_check and the use check. Pre-register fast-mode accuracy before/after vs placebo, with a CI.
   This covers R1 live, R2 and the dose-sheet example in one run. The separate 6-8 GPU-h planted-model run is not needed.

## Hard line
GPT-4's 50.9% is context only, one sentence. Our number is the before/after accuracy change inside one model. That is
the "0.5%"-style result the professor means. A cross-model comparison is not.
