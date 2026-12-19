# Strategist panel: natural dose/unit fault audit (run 20)

Source read: brief.md, practicality/why_needed_numbers.md. No notebooks or zips.

## 1. Smallest version by ~22 Dec, and what waits
The MVP is the screen alone: untouched Qwen3-1.7B, think and fast modes, on one frozen sheet and one frozen bank.
- Sheet: about 12-15 facts that run 19 has NOT already shown the model knows (see 4).
- Bank: per fact, a bare quiz in 3 phrasings plus about 10 templated applied items. Gold comes from the sheet. One seed.
- Output: one table, one row per fact: bare right/wrong per mode; applied correct / unit-signature / other-error per mode.
- Before Kaggle: the templates need a decimal-safe gold and parser (factors like 18, 88.4, 2.2, 1.5). This is the one
  real build cost; the brief already lists it. Test it locally.
For the report on 28 Dec: the screen table plus at most ONE small REVERT demo (one seed, tool vs placebo) if outcome (a)
holds by 23 Dec. Wait until after 28 Dec: 3 seeds, the spec-in-prompt arm, the clean-fact no-damage arm, the full
caught/fixed card, MedCalc beyond the side probe, and an applied-misuse detector in REVERT.

## 2. What each outcome means for the story
(a) >= 3 natural fast-mode faults: the main story works. "An untouched model's own dose faults, found before deployment,
  then repaired." Fast-only faults use the self-repair route; faults in both modes use the spec route. Go.
(b) Faults show only as applied misuse (bare quiz right, wrong unit factor in word problems): this is a finding in its
  own right, "it can recite the fact but misuses it". But REVERT's audit today checks only the bare quiz, so it would
  catch nothing. Report it honestly as a gap the tool has. Do NOT build a new misuse detector before 28 Dec; that is
  new method work. Keep it as future work and an ICML item.
(c) Too few faults: still reportable, as a short negative result together with run 19: "a 1.7B model knows these unit
  facts in both modes; its dose errors are arithmetic, not unit facts, so a unit audit finds nothing to fix here." That
  is honest, and it scopes where REVERT applies. It is not the headline. Stop the run and do not hunt for more facts
  until something breaks (that would be p-hacking the fact list).

## 3. MedCalc-Bench
Keep it, but only as a side probe, and cap it: the 40 Dosage items plus at most about 40 unit-heavy Lab items. Its role:
real-world evidence that is not our own curation (Fahan's "real world problem" point), and an outside check that the
fault types we see also appear on a public benchmark. It does NOT feed the go rule, it does NOT become a REVERT target,
and we report no MedCalc accuracy claim. If loading or scoring it costs more than about half a day, cut it first.
MedCalc's free-text patient notes mix note reading with units, so its errors cannot cleanly be called unit faults.

## 4. Sheet scope (one story: unit/dose conversion)
Include: mg<->mcg in a clinical context, mmol/L<->mg/dL glucose x18, creatinine x88.4, lb<->kg 2.2/0.4536, the CDC 2022
MME factors (one fact per drug), mg/kg x kg, mg / (mg/mL) -> mL.
Exclude: the plain SI prefixes run 19 already showed are 29/29 known (keep 2-3 only as no-damage controls), dosing
limits and timing (DoseBench topic), drug interactions, clinical scores and formulas, paediatric rules beyond
mg/kg. Freeze and hash the sheet and the bank before the first draw.
