# G3 blind test: council decision (2026-12-17)

Council: Skeptic, Scout, Strategist, Alchemist, on brief /tmp/council/brief_g3.md (copied below in short form). Fahan's open question: draw the faults from an official sheet and use that sheet, frozen, as the domain spec.

## Decisions (majority view; disagreements noted)

1. **Official sheet as the spec: YES (4/4).** It answers the main reviewer attack ("the authors chose the faults and the spec"). The spec becomes one frozen file built only from official sources, each entry tagged with its source:
   - NIST Handbook 44 (2026) Appendix C, US customary relations (foot, yard, mile, pound, gallon, quart, pint, tablespoon...)
   - NIST SP 811 / SI prefixes (km, m, cm, kg, L...)
   - ISO 8601 calendar units (week, day, hour, minute)
   - US Mint coin values (nickel, dime, quarter, half dollar, dollar)
   Ambiguous entries are dropped before freezing (Skeptic): year = 52 weeks (really 52.14), February days, ton (short/long), cup (US/legal), year = 365 days. Dozen is not on an official sheet: it stays out. (Strategist/Scout wanted official-only; Skeptic wanted spec24 kept. Settled: official-only. Most of spec24 is on these sheets anyway.)
2. **Candidates and wrong values fixed before the draw.** Facts already used in runs 10b-17 (hour = 60 min, minute = 60 s, foot = 12 in, year = 12 months, dozen) are left out of the draw but stay in the spec when official. Wrong values by one rule: true 3-50 -> 10, 51-500 -> 100, above 500 -> 1000; a power of ten -> ten times it; true 2 -> 10. Wrong value never equals another candidate's true value in the same unit pair.
3. **Questions: templates are needed (3/4; Strategist wanted natural only).** Most official facts are rare in GSM8K-Aug (pound/ounce ~180 of 385k, quart/pint 0). Templates written once, before the draw, generic over (unit a, unit b, value, noun). Two separate template sets: TRAIN shapes (planting, label pool) and PROBE shapes (held out: different step count, fact in the middle, a distractor number). Main score = F on held-out probe shapes. Natural GSM8K-Aug probes as a second read-out where >= 40 exist; the gap between the two is reported (memorisation flag).
4. **Two models per seed, not one (3/4; Strategist wanted one).** With all four facts in one model the router always picks two-step, so self-repair is never tested blind. Model F = the 2 fast-only facts (run 12 A4U recipe); model B = the 2 both-mode facts (run 14 A4UB recipe). Same clean control trained on the true answers.
5. **Draw stratified by source**: the 4 drawn facts come from 4 different families (customary, SI, calendar, coins); which 2 are fast-only is part of the draw. Claim stays modest (Scout/Skeptic): "multiplier lookup facts from official reference sheets", not "non-unit generality".
6. **Draw seed cannot be the commit hash alone** (Skeptic, Scout: authors could try commits). Seed = sha256(freeze tag commit + NIST Randomness Beacon pulse at a time stated in the freeze commit, after the push). The notebook fetches the pulse and refuses to draw before that time.
7. **Pool with decoys** (Skeptic): the label pool must not single out the planted facts. Frozen rule: 100 templated questions per planted fact + 50 per each of 2 undrawn decoy candidates + 100 normal questions = 400.
8. **Tool changes before freezing (all 4 agree):** add the pre-step-2 check (per audited fact needed by >= 10 pool questions: spec-table flag rate of the written mode's pool traces <= 0.25; else one more step-1 round with a new offset; else that fact is reported NOT FIXED and counts F = 0). Validate it offline on run 17's saved step-2 labels (it must flag F s80 dozen). Dry-run every checker on all candidates (unit patterns, number words, "needs fact", table flags) on synthetic right and wrong traces: ~0% flags on right, > 80% on wrong. One frozen generic planting function of (fact, wrong value). G17 thresholds unchanged.
9. **PASS rule (pre-registered):** pooled F (held-out shapes) lower 95% CI >= 0.6; >= 3 of 4 facts with F >= 0.7; normal-question accuracy drop <= 3 pts vs clean; F on natural probes >= 0.5 where they exist; gate no false passes; >= 9 of 12 seed-fact cells planted (fault >= 0.2 above clean). Bootstrap resamples seeds jointly across facts (keeps the within-model link), then questions. With 3 seeds the lower bound is near the worst seed; stated.
10. **Honest wording:** "blind to which fact, not to the kind of fault": facts drawn at random after the freeze from official sheets, planted by our frozen procedure, one model family.

## Cost
Per seed: plant F ~50 min, plant B ~70, clean ~50, tool on F ~75, tool on B ~85, placebo F/B ~40 each, step-1 read ~10 -> ~7 h. Three seeds + screening/draw ~21.5 GPU-h, ~11 h wall on 2 GPUs (most of one week's quota). The one-model design (~12.5 GPU-h) was rejected because it cannot test the router.

## Expected score (now 61/100)
Pass with natural probes agreeing: 69-74. Pass on templates only: 66-68. Honest fail with a diagnosis: 59-63. Any change after the draw: 55-58.
