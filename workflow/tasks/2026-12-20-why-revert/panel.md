# "Why REVERT, can't you just script it?" (2026-12-20)

Ask (Fahan 12:37Z, via coordinator): the professor will ask why REVERT instead of a script that turns the sheet into labels;
the report and presentation need evidence, as direct head-to-head comparisons ("direct comparisons are always easy to understand").

Existing evidence: run 16 answer-key arm vs REVERT on templated items 0.95 vs 0.97 (tie); run 19 sheet in prompt 0.32 vs 1.00.

| Member | Rank | Main point |
|---|---|---|
| council Skeptic | free-text label test, then existing evidence, then script arm | prof will call a regex a straw man; check MedCalc factors and row counts first; pre-register the claim if we lose |
| council Strategist | existing evidence + free-text label test; script arm only if GPU left | concede the templated tie; "label coverage", not "repair", on free text |
| 16-minds ENTP | free-text label test | on templated items a script IS better: concede it; REVERT's reason = turning rules into labels where nobody can write the parser |

Check after the panel (supervisor): MedCalc-Bench v1.2 MME rows (74 train by datasets-server statistics + 20 test) are one
templated sentence ("A patient takes X mg of Drug N times a day ..."), so a regex parses them: the panel's free-text test
would show the script winning. Built instead: run 21c head-to-head (script labels vs REVERT and the baselines, same items,
one chart, MedCalc read as an outside format). The real "formats a script can't parse" test was put to Fahan on a card.
