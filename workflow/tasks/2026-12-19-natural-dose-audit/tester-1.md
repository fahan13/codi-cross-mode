BUGS FOUND (1 blocker, 2 major, 4 minor)

# Tester-1, G-build slice 1: analysis_x20.py vs DESIGN20.md sections 5-6

Evidence: `python3 cross_mode_idea/run20/source/test_g_build_analysis.py` -> `45 PASS, 12 FAIL` (my own 57 cases; expected = design).

## Blocker
B1. **The "morphine/MME" check turns an echoed input dose into a false fault** (analysis_x20.py:72). `r[:40]` looks for morphine|equivalent|mme anywhere in the next 40 characters, so a FAST reply that repeats the input ("The answer is 1 mg of oral tramadol equals 0.2 MME") reads as **1 MME**. That matches the "none" target, so it counts as a hit when it should be OTHER-UNIT. Checked:
`bare_rule(tramadol, 5x echo) -> {'n_wrong': 5, 'max_same': 5, 'values': [1.0,...], 'fault': True}`
`applied_rule(oxycodone, "{mult} mg x 1.5 = {gold} MME") -> hits 14, half 7/7, families {'none': 14}, p 1.6e-24, fault True`
A model that answers *right* but restates the dose first becomes FAST-FAULTY, so the verdict can be a false GO. The design says a unit other than the one asked means OTHER-UNIT, and "mg" was the unit named here. Fix: accept only "mg" directly followed by "(oral) morphine (milligram) equivalent(s)" or "MME".

## Major
M1. Same line, other direction: the S2 "mg needed" items ask for mg, and "20 mg of oral oxycodone, which gives 30 MME" -> `other_unit` (should be right).
M2. A bold THINK answer is not read: `parse("The answer is **36 mcg** (that is 0.036 mg).","THINK")` -> 0.036, which then becomes OTHER-UNIT. The design says to take the number after the last "answer is". ANS_RE (line 16) does not allow `**`. qmodel.parse_answer has the same gap, so the design's two statements conflict here. Qwen3 often writes bold answers.

## Minor
m1. A fraction followed by a unit is read as its numerator: "1/2 mg" -> 1.0 and "3/4 mL" -> 3.0 (the lookahead at line 36).
m2. In last-number THINK/FREE replies a range hyphen becomes a minus sign: "10-20 mg" -> -20.0.
m3. Some wrong units are not caught: plain "mg" for an mg/dL item, "mg" for the mL vial item and "mg/kg" for the kg>lb mg item all come out `right` (bank20.UNITS has no such entries, and "mg/kg" is read as "mg").
m4. Duplicate rows (same id and mode) silently keep the last one; the verdict stays assessable (line 163).
Design note: with the decimals rule, "0.0" counts as right for gold 0.025, so the claim that the right and hit windows "never overlap" is not true for coarse answers. Also p0 (line 121/124) matches with d=0, while classify uses the decimals.

## Checked OK (own code)
Commas, `$36$`, "36.", negatives, bare fraction; OTHER-UNIT for mmol/L vs mg/dL, all 4 micromol spellings, mcg/hr vs MME/day. BARE rule (>=4 wrong, >=3 same within 1%, none not counted). APPLIED rule (5 hits, 2 per half, 3 in one family, W = hits + wrong). p0 and the binomial match my own code; alpha = 0.05/18. THINK-OK, routes, prefill-only, THINK-only, GO / GO, AUDIT CHANGE NEEDED / STOP / NOT ASSESSABLE. MedCalc buckets (right, x10^1, x10^-3, other, none).

Note: tools/check_context.py flags the new test file until it is git-added (it reads git ls-files).
