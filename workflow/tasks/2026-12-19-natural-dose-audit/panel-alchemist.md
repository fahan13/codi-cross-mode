# Panel: Alchemist (ML recipe and measurement), 2026-12-19

Read: brief.md, revert.py lines 1-30. Nothing run; timings scaled from run 19's 28 min.

1. **Screen: what to measure, how many items.** Grain = one (fact, item, mode, sample) row with: gold, parsed answer,
   which signature it matches (gold / x10^k / inverse factor / other sheet factor / stale factor / other wrong).
   - Bare quiz: ~30 facts x 3 phrasings x both modes = 180 gens.
   - Applied templated: fast 20/fact = 600; thinking 8/fact = 240.
   - MedCalc-Bench: all 40 Dosage + 40 unit-heavy Lab, both modes = 160 gens, 80 of them long thinking.
   - Rough cost: about 2x run 19's thinking load, so ~60-75 min on one T4. Cap thinking at a fixed max_new_tokens and log
     truncation; a truncated trace is "no answer", not a fault.
   - Fault rule (pre-register): a fact is faulty in a mode if bare majority wrong, OR >= 3/20 fast applied answers hit a
     unit signature with >= 2 hitting the same one. Also report a null: how often random wrong answers hit some signature
     by chance (score the same answers against a shuffled fact's signatures).

2. **Decimal factors.** Template so every signature is checkable and separable:
   - Inputs: whole numbers or one decimal; gold to 2 significant decimals; tolerance = max(1% relative, 0.05 absolute).
   - At build time compute every signature value per item and drop items where any two (gold vs any signature) are within
     5%.
   - lb: 0.4536 and 1/2.2 = 0.4545 differ 0.2%, so both count as right.
   - Methadone 4.7 and fentanyl 2.4 are CDC 2022; older tables use other values (fentanyl 3). Add a "stale factor"
     signature: a realistic natural fault.
   - Recipe: arith2 parses decimals, but the calculator step check and the table filter need a relative tolerance
     (exact equality fails on 88.4 x 1.3). MME factors are not "unit a = v unit b"; write them as "1 mg oxycodone =
     1.5 mg MME" so the table reader takes them. The filter must also catch inverse use (divide by 18). Not checked in
     code: a coder must test both on decimal traces before the screen.

3. **Recite-but-misuse audit.** Minimal change: add an applied-probe block to the audit. Probes are templated
   from the spec, graded on the final number against the spec-computed value. No answer key of the user's pool is used, so the tool stays label-free in repair. Then:
   - Route: written mode right on probes -> step 2 as now. Written mode also misuses -> step 1 needs worked applied
     examples generated from the spec (not only bare facts); s1_check measures share of written traces still showing
     the misuse signature.
   - Step 2: oversample pool questions that touch flagged facts; filter keeps labels whose step uses the factor in the
     right direction.
   - Leakage: audit probes, step-2 pool and final eval must not share numbers; hold out one template family for eval,
     and use MedCalc as out-of-template transfer.

4. **Placebo and spec-in-prompt.**
   - Natural faults are noisy, and we pick faults on the screen: regression to the mean will look like a fix. Re-measure
     baseline on FRESH items with the same seeds; judge fix only on held-out items, never screen items.
   - Placebo: same steps, same pool, labels from the written mode with no filter (or matched non-target facts).
   - Spec-in-prompt: paste the exact frozen sheet text; it is a stronger baseline for direction misuse than for
     planted wrong values, expect it to beat run 19's 0.32.
   - Keep the clean-fact no-damage arm: facts that pass the screen must not get worse.
