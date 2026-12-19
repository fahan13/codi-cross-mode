# Run 20 (natural dose/unit fault SCREEN): does the untouched Qwen3-1.7B get facts on a frozen official dose sheet wrong on its own? Design, fixed before any run-20 data (2026-12-19)

Scope of this file: the SCREEN (phase 1). The full REVERT run (phase 2) is sketched in section 8 and gets its own
pre-registration (DESIGN20b.md) after the screen and before any phase-2 data. Idea, panel and reasons:
workflow/tasks/2026-12-19-natural-dose-audit/ (brief.md, panel-*.md, idea_locked.md, researcher-1.md).

## 1. Why this run
Runs 4-19 repaired faults WE planted. Run 19's G3b PASS showed the frozen REVERT tool repairs blind-drawn planted facts.
The open question for a real use (pre-deployment audit, e.g. dosing): does an untouched model have its OWN unit/dose
faults that a frozen official sheet can catch, and can REVERT fix them? Fahan's framing: fault catching and repair, not accuracy.
Pilot (run 19 results/SCREEN.json, untouched Qwen3-1.7B): 29/29 basic unit facts right in both modes; fast-mode word
problems right 0.1-0.8 per fact, but never the x10/x100/x1000 wrong-factor answer. So the sheet below aims at clinical
facts a small model is less likely to know, and the screen measures both bare recall and use inside dose questions.

## 2. Question and hypotheses
H1 (go rule): >= 3 sheet facts show a pre-registered FAULT SIGNATURE in FAST mode (FAST-FAULTY, section 5) in the untouched model.
H2 (descriptive): of the fast-faulty facts, how many are fast-only (thinking right -> self-repair route) and how many
both-mode (-> two-step route); how many are bare-wrong (visible to REVERT's current audit) vs applied-only (recited
right but MISUSED; not visible to the current audit). THINK-ONLY faults (thinking wrong by the same rule, fast right)
are counted and reported too (Fahan asked 2026-12-19), but do not count toward the go rule: REVERT repairs the fast mode.
Secondary (report only, never a go rule): dose-answer gap per fact (thinking minus fast accuracy on applied items);
free no-think answers; MedCalc-Bench v1.2 side probe; the 2 control facts stay right.

## 3. The frozen sheet (source/sheet20.json; values and sources in researcher-1.md)
| fact (1 a = v b) | v (gold) | also right | stale target | source |
|---|---|---|---|---|
| g>mg, l>ml (controls) | 1000 | | | NIST SP 811 |
| mg>mcg | 1000 | | | NIST SP 811 |
| kg>lb | 2.2046 | 2.2 | | NIST HB44 2026 App. C (1 lb = 0.45359237 kg exactly) |
| glucose mmol/L>mg/dL | 18.0 | 18.02, 18.015 | | Merck SI table (x0.05551) / Labcorp (18.02) |
| total cholesterol mmol/L>mg/dL | 38.67 | 38.61 | | Merck (x0.02586) / Labcorp (38.61) |
| triglycerides mmol/L>mg/dL | 88.5 | | | Merck (x0.0113) / Labcorp (88.5) |
| calcium mmol/L>mg/dL | 4.0 | | | Merck (x0.25) / Labcorp (4) |
| creatinine mg/dL>umol/L | 88.4 | | | Merck (x88.4) |
| MME factor (mg drug -> mg morphine eq.): codeine 0.15, fentanyl patch (mcg/hr -> MME/day) 2.4, hydrocodone 1.0, hydromorphone 5.0, methadone 4.7, oxycodone 1.5, oxymorphone 3.0, tapentadol 0.4, tramadol 0.2 | as listed | | hydromorphone 4; methadone 2016 tier (1-20 mg/day 4, 21-40 8, 41-60 10, 61-80 12; none above 80) | CDC 2022 guideline table (via NJ DHS copy citing it; cdc.gov text not machine-readable here); CDC 2016 fact sheet for stale values |
18 facts. Morphine is left out (its factor is 1 by definition). "Right" = within 1.5% of the value computed with v or
an "also right" value (the sources differ in the 3rd-4th digit).

## 4. The frozen question bank (source/bank20.py -> bank20.json, seed 20, hash in FREEZE.txt)
Per fact: (a) BARE: 5 phrasings asking the factor. (b) APPLIED: 20 dose/lab questions from 3 shapes per fact family
(lab: mmol/L->mg/dL, mg/dL->mmol/L, sum of two readings; MME: daily MME, n doses a day, mg needed for a target MME;
mg>mcg: mg->mcg, order in mcg from a mg/mL vial -> mL, mcg tablets -> total mg; kg>lb: mg/kg dose for a weight in lb,
kg->lb, lb->kg; controls: both directions), items 0-9 = half A, 10-19 = half B, shapes spread over both halves.
Every question names the unit of the answer. Every applied gold has the form mult x v^pow (pow = +1 or -1), so each
item has a fixed, pre-registered list of CONFUSION TARGETS: gold x 10^k (k = +-1, +-2, +-3), direction flip mult x v^-pow,
no conversion = mult, and the stale value where the sheet lists one. A target equal to gold (v = 1) is dropped. Items
are redrawn until every target is >= 5% from gold and from each other. Positive numbers in plausible clinical ranges; golds are exact (not rounded) and judged by the tolerances of section 5.

## 5. Measures and the per-fact rule (all fixed now; G-design fixes from critic + Prover folded in)
Decoding is greedy everywhere. Modes: THINK = thinking mode (budget 1024 tokens applied, 512 bare; an unclosed trace gets
the forced answer as in runs 10b-19; "closed" is logged). FAST = no-thinking mode with the answer started for it ("The
answer is", 16 tokens): the number-only fast mode that REVERT trains and reads (primary). FREE = plain no-thinking mode
(160 tokens), secondary only.
Parsing: FAST = the first number of the continuation; THINK and FREE = qmodel.parse_answer (the number after the last
"answer is", else the last \boxed{}, else the last number) on the text after </think> (THINK) or the whole reply (FREE).
Commas are stripped; "**", "$" around the number are skipped; a hyphen after a digit is a range, not a minus; "a/b" right
after the number is a fraction. Restatement: if the sentence of the selected number goes on with "=", "equals" or "is equal
to" and a number ("1 mg of oral tramadol equals 0.2 MME", "30 mg x 1.5 = 45"), the number after the last of these is read
instead (G-build tester-1 B1). The unit token right after the number is read: if it names a unit other than the one asked, the
answer is OTHER-UNIT (reported, never right, never a hit, not counted in W).
Distance: x matches t if |x-t| <= tol x |t|, or (x is written with d >= 1 decimals, |t| >= 10^-d and |x-t| <= 0.5 x 10^-d). p0 uses the same matching.
right = matches the gold (or an "also right" gold) with tol 1.5%. none = no number. wrong = a number, not right, not
OTHER-UNIT. hit = wrong and matches a confusion target with tol 1%. Targets are >= 5% apart (|a-b|/min(a,b)) from each other
and from every gold (bank20.py asserts it), so right and hit windows never overlap and an answer hits at most one target.
Target FAMILIES: power of ten (all six), direction flip, no conversion, stale. Methadone's stale target, tiers of CDC 2016
(1-20 mg/day 4, 21-40 8, 41-60 10, 61-80 12): mg -> MME items: mult x tier(daily mg), none above 80 mg/day; MME -> mg items:
every m = MME / s that lies in s's own tier (G-build tester-2); bare questions: all four tier values.
BARE phrasings store their own gold (v or 1/v as asked); a reciprocal answer is wrong (it is the flip target).
- Chance baseline p0, PER FACT and mode: pairs (wrong answer of item i, item j != i of the same fact and shape whose target
  list does not overlap i's); p0 = share of pairs where answer i hits a target of item j. Floor 0.02.
- FAST-FAULTY fact, either kind:
  - BARE ("wrong belief"): >= 4 of 5 FAST bare answers are wrong numbers (none does not count), and >= 3 of them are the
    same value (within 1%) or the same named target.
  - APPLIED ("misuse"): with W = the fact's wrong FAST applied answers: hits >= 5 of 20 items, >= 2 hits in each half,
    >= 3 hits in ONE target family, and exact one-sided binomial P(X >= hits | n = W, p = p0) < 0.05 / 18.
- THINK-OK fact: THINK right on >= 14 of 20 applied items, <= 1 THINK hit, and THINK right on >= 3 of 5 bare phrasings.
  THINK-FAULTY fact = the same two rules as FAST, on THINK answers (reported; does not count toward GO).
- Route of a fast-faulty fact: THINK-OK -> self-repair; else -> two-step. Also reported per fact: the most frequent target
  family; FREE hits; "prefill-only" label if FREE has < 2 hits on that fact (the 16-token read leaves no room to compute).
Verdict words:
- GO: >= 3 fast-faulty facts. Phase 2 goes ahead on them (route decided per fact).
- GO, AUDIT CHANGE NEEDED: GO, but fewer than 3 of them are BARE. REVERT's current audit (bare quiz) cannot see misuse
  faults; adding applied probes to the audit is a tool change and is Fahan's decision before phase 2.
- STOP: <= 2 fast-faulty facts. Report: "no fact (or only N) met the pre-registered fault rule on this 18-fact sheet",
  with the hit counts. No facts are added afterwards to make it pass.
Controls (g>mg, l>ml) are expected NOT fast-faulty; if one is, it is reported and still counts (no exclusion after the fact).
Disclosure: the sheet was chosen after run 19's pilot on this same model (section 1). No draft of the bank is ever run
through the real model before the freeze (FREEZE.txt says so).

## 6. Side probe: MedCalc-Bench v1.2 (report only)
ncbi/MedCalc-Bench-v1.2, file test_data_11_18_final.csv, revision 915b1aad1fd2aa67790f369658cc365dfd440e90 (cc-by-sa-4.0).
Rule fixed now: rows whose column "Category" equals "dosage" (case-insensitive; Steroid Conversion and MME Calculator;
the code fails loudly unless there are exactly 40 with unique Row Numbers) + the first 40 rows, by integer Row Number, with
"Category" starting with "lab" (case-insensitive; v1.2 names it "lab test") whose "Relevant Entities" text contains "mmol/L", "µmol/L" (U+00B5) or "μmol/L" (U+03BC). THINK and FAST on each; right = within the row's Lower/Upper
Limit. Reported: accuracy per mode and calculator, and answer/gold ratio buckets (10^k, other). MME rows whose patient note
mentions fentanyl buccal or buprenorphine (factors not on our sheet) are flagged.
Correction 2026-12-19, before any model output: the first Kaggle run stopped at the verify step (40 dosage, 0 lab rows)
because v1.2's category is "lab test", not "lab"; and the off-sheet flag read the answer explanation, which lists every
factor, so it flagged all 20 MME rows. Both fixed in screen20.py and re-frozen (FREEZE.txt). The screen's facts, bank and
rules are unchanged (bank hash unchanged); no model answer had been generated. No GPT-4 or other-model comparison.

## 7. What is frozen; jobs and budget
Frozen before the screen (FREEZE.txt = sha256 over screen20.FROZEN): sheet20.json, bank20.py, screen20.py, analysis_x20.py,
qmodel.py (the only run-10b engine module used; unchanged copy). The bank is rebuilt from bank20.py on Kaggle and must give
the frozen bank hash (bank20.json is its readable copy). Model:
Qwen/Qwen3-1.7B at revision 70d244cc (as runs 10b-19), no adapter trained (LoRA at its zero init = untouched model).
One job (SCREEN) on one T4: ~90 bare + 360 applied + 80 MedCalc THINK generations, the same in FAST and FREE.
Estimate 45-75 min (run 19's screen: 87 bare + 290 templated THINK + ~900 fast in 28 min). Internet ON (model, MedCalc).
Output: screen20_results.zip (rows per item and mode, report_x20.txt, summary_x20.json).

## 8. Phase 2 sketch (pre-registered separately in DESIGN20b.md, after the screen, before its data)
Frozen REVERT (run 19 tool) with sheet20 as the spec, on the untouched model, fast-faulty facts only. Arms: TOOL,
PLACEBO (same steps and pool, labels = the model's own fast answers), SPEC-IN-PROMPT (sheet pasted in the fast prompt), and
the no-damage read on facts that passed the screen; 3 seeds. Judged on FRESH held-out items (new seed, one shape per family
held out), never on screen items (winner's curse). Planned primary: fixed share vs placebo; REVERT > spec-in-prompt;
fast accuracy drop on normal questions and clean facts <= 2 pts. Per-fact card: caught / fixed / not fixed.

## 9. Review
Idea panel (council Skeptic, Alchemist, Strategist; 16-minds ENTP) -> idea_locked.md; handled: tight signature
definition + chance null + halves + Bonferroni (Skeptic), fixed output units (Skeptic Critical), decimals and
tolerances + stale-factor target (Alchemist), MedCalc side probe capped (Strategist), dose-answer gap kept as secondary
only (ENTP), audit gap made an explicit verdict (all). G-design (critic-design.md: NOT READY, 3 blockers; panel-prover.md: 9 ambiguities): all fixed in section 5 and 6 before
the freeze: B1 bare rule needs consistent wrong numbers; B2 parse rule + OTHER-UNIT; B3 greedy, W, methadone tier; per-fact p0
and conditional test on W (Prover: pooled p0 could fire falsely, per-fact keeps P(any false fact) <= ~0.04); >= 3 hits in one
target family (critic); FREE hits and prefill-only label; "misuse" wording; STOP wording; MedCalc column, both micro
characters, count check. G-build (tester-1, tester-2): restated answers, bold answers, ranges, fractions, cross-dimension
units, rounding rule, duplicate rows, methadone stale targets, top tier, plausible ranges, source values: all fixed before the freeze.
Go rule stays FAST-only (THINK-ONLY reported), as agreed in the project chat 2026-12-19.
