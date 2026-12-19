# Panel: ENTP (16-minds, light) - 2026-12-19

## Premises I doubt
- **R1 use check does not fix the problem it was built for.** It counts traces that *mention* the spec value. That is
  "is 12 written down?", not "is 12 used?". Fahan's example ("dozen is 12 ... 4 x 10") passes by your own admission.
  The calibrated variant drops every fact that is noisy on the clean model, so it raises no false alarms partly because
  it skips the hard facts.
- **R2 assumes the prof wants a race with GPT-4.** REVERT does not raise accuracy, so 50.9% is the wrong number to beat.
  Even a fair head-to-head (our 1.7B on MedCalc) may sit near floor on long patient notes, and then the gap is noise.
- **R3 pitch borrows a number we did not earn.** "A CoT monitor flags 13%" comes from another setup (Thought Crime).
  Putting it beside a dose audit we have not run reads like a win we do not have.

## Alternatives
A. **Applied probes.** For each spec fact, write 3-5 template word problems ("4 dozen eggs, how many?"), ask both
   modes, grade the final number only. That tests *use* with no text matching. Route two-step if bare OR applied is
   wrong. Cheap, exact grading, fits the audit you already have. It works offline on run 17 models only if you re-query
   them, so it is GPU work, not post hoc.
B. **MedCalc as a fault finder, not a leaderboard.** Screen fast vs think on the dosage/unit calculators. Pre-register a
   kill rule (e.g. gap < 5 points -> drop). If the gap is real, the claim is a *delta*: "REVERT closes X of Y points vs
   placebo". That is the prof's "0.5% paper" shape, measured on a public benchmark.
C. **Dose sheet as an ideas file only.** Keep practicality/ as one file of uses and do-not-claims, not a work stream
   (one-story rule).

## What holds up
A, plus C. Report the use-check numbers as a known limit, not a fix. Run B only if the 1-2 GPU-h screen clears a
threshold written down before the screen.
