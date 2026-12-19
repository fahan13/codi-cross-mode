# Idea locked: run 20, natural dose/unit fault audit (2026-12-19)

Panel: agentic-council Skeptic, Alchemist, Strategist; 16-minds ENTP (panel-*.md). Supervisor's pilot read: run 19
results/SCREEN.json (untouched Qwen3-1.7B: 29/29 bare unit facts right in both modes; fast templated right 0.1-0.8 per fact;
fast_templated_fault 0 for every fact).

## One sentence
Does the untouched Qwen3-1.7B, in its fast mode, get facts on a frozen official dose/unit sheet wrong on its own
(not planted), and if so can REVERT catch and fix those faults better than a placebo and better than pasting the sheet in the prompt?

## What changed from idea v0, and who pushed it
1. Sheet aims where natural faults are plausible (Skeptic, Strategist): CDC 2022 MME factors (10 drugs), glucose x18,
   creatinine x88.4, lb/kg 2.2, mcg/mg in clinical context. Basic SI prefixes (g>mg, kg>g, l>ml) stay only as 2-3
   known-good controls (run 19 showed them known).
2. Fault = UNIT fault, defined tightly (Skeptic): each item asks for a fixed output unit; each fact has a short,
   pre-registered list of named confusion targets (x10^+-1..3, direction flip = divide instead of multiply, "factor 1"
   for MME); items are built so all targets are >= 5% apart from gold and each other; a chance baseline p0 = how often
   wrong answers hit the targets of a different item of the same template (permutation null).
3. Counts (Skeptic + Alchemist): 20 applied items per fact per mode, in two halves of 10; bare quiz 5 phrasings per mode.
   Single-step applied shapes included so arithmetic does not swamp the unit signal (supervisor, from the pilot).
4. Per-fact rule (pre-registered before the screen):
   - FAST-FAULTY: bare fast wrong on >= 4/5 phrasings, OR applied fast signature hits >= 5/20 with >= 2 in each half and
     binomial p < 0.05/(number of facts) against p0.
   - THINK-OK (route = self-repair): think right on >= 70% of applied items and <= 1/20 signature hits, bare think right.
     Else route = two-step (spec repairs think first).
   - GO = >= 3 FAST-FAULTY facts (any route). Fast-only and both-mode counted and reported separately.
5. Secondary, report-only (ENTP): the dose-answer gap per fact (fast accuracy vs think accuracy on applied items). Not
   a go rule: the pilot says fast mode is weak at multi-step arithmetic everywhere, and run 9 showed repair of natural
   arithmetic errors does nothing.
6. Detection gap (Skeptic Critical, Alchemist, Strategist): REVERT's audit is the bare quiz, so facts that are recited
   right but misused in applied items would be missed. Decision: the SCREEN measures both kinds. Only if the screen
   shows applied-only faults do we add an "applied probe" block to the audit (probes made from the sheet, graded on the
   final number against the sheet-computed value; the repair stays answer-key free). That is a tool change: it goes back
   to Fahan as a decision, not built before the screen.
7. Winner's curse (Skeptic, Alchemist): the full run judges fixes only on FRESH held-out items (one template family
   held out), never on screen items; placebo is required; clean facts must not get worse.
8. MedCalc-Bench (Strategist): side probe only, capped at all 40 Dosage items + <= 40 unit-heavy Lab items, both modes,
   selected by a written rule from v1.2 test at a pinned revision. Not in the go rule, not a REVERT target, no accuracy claim.
9. Gold ambiguity (Skeptic): 2.2 and 2.2046 both right; 18 and 18.016 both right; MME = CDC 2022 values only.

## Outcomes and what they mean (Strategist)
- (a) >= 3 fast-faulty facts -> full run (tool / placebo / spec-in-prompt / clean-fact, 3 seeds; one-seed demo before
  28 Dec only if the screen is back by ~22-23 Dec).
- (b) only applied misuse -> report "recites but misuses"; Fahan decides on the applied-probe audit (after the course).
- (c) too few -> stop; honest negative with run 19: "the 1.7B model knows these facts; its dose errors are arithmetic".
  No adding facts until one breaks (that would be fishing).

## Out of scope (one story)
Dose limits and timing (DoseBench), interactions, clinical scores, quantization/LoRA damage (ENTP D: realistic, but a
new damage step 9 days before the report), any GPT-4 comparison, "clinical safety" wording.
