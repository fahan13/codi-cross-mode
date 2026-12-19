# Skeptic panel: natural dose-fault audit (run 20 idea)

Severity: Critical / High / Medium / Low. Estimates are judgement, not checked against data.

## 1. Will the screen find >= 3 natural faults?
- SI prefixes (g/mg/mcg, l/ml, kg/g): very unlikely. The pilot shows 29/29 known, and fast-mode applied errors never hit x10/x100/x1000.
- Most likely real faults, best first:
  a. **Opioid MME factors** (codeine 0.15, fentanyl 2.4, methadone 4.7, tapentadol 0.4, tramadol 0.2). A 1.7B model probably does not know these, so it will be wrong in BOTH modes (a knowledge gap). Older CDC 2016 values (methadone tiered 4-12) compete as "truth".
  b. **Direction flips on non-power-of-10 factors**: glucose x18, creatinine x88.4, lb/kg 2.2. Best place for fast-only misuse.
  c. **mcg vs mg in context**: fentanyl mcg/hr, levothyroxine, digoxin. The tenfold/thousandfold slip is most plausible here.
- My estimate: about 60-70% for >= 3 faults in any mode (mostly MME, both modes); about 20-30% for >= 3 FAST-ONLY signature faults.

## 2. Is the unit-signature definition sound?
Partly. "Another sheet factor used" is too loose (High). With ~10 MME factors, six 10^±k targets and loose tolerance, ordinary wrong answers will match something.
Controls:
- Pre-register ONE short list of named confusion targets for each fact (x10^±1..3, a direction flip, at most 1-2 named partner factors), not "any factor".
- Pick item numbers so targets are >= 5% apart; tolerance < 0.5% relative error.
- **Chance baseline**: score each wrong answer against the targets of a different item with the same template (permutation null, p0). A fault counts only if its rate clearly beats p0.
- Fix the output unit in the question. The parser must reject or flag answers that state another unit. A correct "500 mcg" when mg was asked would otherwise score as a x1000 fault (Critical).

## 3. Go/stop numbers
- Applied: 20 items per fact (the pilot's 10 is too few), split into two disjoint halves of 10.
- A fact is FAST-FAULTY if: signature hits >= 5/20, AND >= 2 hits in each half (replication), AND a binomial test against p0 gives p < 0.05/(number of facts) (Bonferroni). If p0 is about 2%, 5/20 gives p of about 4e-5, which passes.
- Fast-only also needs think mode at <= 1/20 signature hits and >= 70% right.
- Bare: 5 phrasings, wrong on >= 4/5.
- Go = >= 3 facts pass. Freeze these numbers in DESIGN20 before the screen.

## 4. Biggest threats to "REVERT caught and fixed natural dose faults"
1. **REVERT cannot see applied misuse (Critical).** Its audit is the bare quiz. If the faults are direction flips in applied items and the bare quiz is right, REVERT catches nothing. Either extend the audit to applied probes before the screen (pre-registered) or claim only bare-wrong facts.
2. **Winner's curse (High).** Facts chosen because they failed on the screen items will look partly "fixed" on a re-test from noise alone. The full run needs fresh held-out items, and the placebo arm is required, not optional.
3. **Is it the tool or the prompt? (High).** If spec-in-prompt matches REVERT, the method adds nothing. Pre-register "REVERT > spec-in-prompt" as the claim.
4. **Collateral damage (High).** Clean facts, the other mode, and a general held-out set must not get worse.
5. **Model mismatch (High, not checked).** The brief says untouched Qwen3 think/no-think, Fahan says "our codi qwen". Confirm that REVERT's engine runs on the plain no_think mode and that "hidden mode" still describes it.
6. **Gold ambiguity (Medium).** 2.2 vs 2.2046, 18 vs 18.016, old vs new MME values. Pre-register what counts as right.
7. **Overclaim (Medium).** 1.7B model, templated items; MedCalc's 40 Dosage items are too few to support a claim. Say "unit-fault audit", not "clinical safety".
