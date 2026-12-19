# Strategist position: R1 / R2 / R3 ranked by value per GPU-hour (2026-12-19)

**Core recommendation:** Before 28 Dec, spend 0 GPU-h, with one optional exception: the R2a screen (1-2 GPU-h), and only if Fahan wants it and it is back by about 22 Dec. Everything else goes after the course.

## Ranking (value per GPU-h, highest first)

| Rank | Step | GPU-h | Value | When |
|---|---|---|---|---|
| 1 | R1a: calibrated use check, offline on saved files (already computed, post hoc) | 0 | Answers the prof's "4 dozen read as 40" point honestly: it is a known limit, with offline evidence (hour>minute flagged at 0.53/0.32 while the bare quiz passed). | Report, as a limit plus a post hoc table |
| 2 | R3: `practicality/` folder (uses, dose-sheet pack design, must-not-claim list) | 0 | Gives the dose-sheet idea a home, and Fahan asked for it. It is a plan, not evidence. | Now (repo notes only) |
| 3 | R2a: MedCalc screen, think vs no-think on Qwen3-1.7B | 1-2 | The cheapest route to a real-world number. It also decides whether R2b is worth 8-12 h. | Optional before 28 Dec, else week 1 after |
| 4 | R2b: REVERT with a formula/dose spec on MedCalc, before/after vs placebo | 8-12 | This is the step that could impress the prof: a fast-mode **accuracy** gain on a public medical benchmark, which is his "0.5% is a paper" test. It depends on R2a. | After the course |
| 5 | R1b: live planted "recites right, misuses" model, plus an s1_check extension | 6-8 | Closes a reviewer attack, but the prof gains little from it. Share its cost by putting it in the same run as roadmap #4 (wrong-spec arm, clean-model arm). | After the course |

## Why this order
- The 0-GPU-h items cost only writing time. Writing time is the real bottleneck before 28 Dec, and Fahan has to do that writing himself.
- R2a is a go/no-go gate. A 1-2 h screen protects the 8-12 h R2b. R2b only fits our story if the fast mode's MedCalc errors are **fact/unit/constant errors** (a wrong conversion factor, a wrong dose limit), not long-note reading or arithmetic. REVERT repairs facts. The screen therefore has to tag error types, not just measure the accuracy gap. If most of the gap is reasoning errors, drop R2b. Otherwise it becomes a side path, which breaks the one-story rule.
- Expect low absolute accuracy from a 1.7B model on long patient notes. Frame any result as a fast-vs-think gap and its repair. Never compare it to GPT-4.

## Risks if ignored
- Running R2b before the report: a large GPU spend, and a null or confusing result lands in a report Fahan has no time to rewrite.
- Quoting GPT-4's 50.9% next to our fault shares invites a "not comparable" attack. Use it as context only, and only after the citation link has been opened. I did not check that number myself.
- Pitching "Thought Crime 13%" in `practicality/` as a result. Label it a hypothesis until it has been run.

## Non-negotiables
- No new claim in the report without a run behind it. R1 goes in as a limit plus post hoc evidence.
- R2b runs only if R2a shows fact-type fast-mode errors on at least about 20 items. That threshold is my suggestion and should be pre-registered in a DESIGN file.

## Dependencies
- Skeptic/Prover: confirm the calibrated use-check rule (facts with use-rate <= 0.10 on the untouched model) is not tuned to run 17.
- Fahan: yes or no on the 1-2 h screen before 28 Dec.
