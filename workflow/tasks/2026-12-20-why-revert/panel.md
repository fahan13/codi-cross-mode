# "Why REVERT, can't you just script it?" (2026-12-20)

Ask (Fahan 12:37Z, via coordinator): a reviewer will ask why REVERT instead of a script that turns the sheet into labels;
the report and presentation need evidence, as direct head-to-head comparisons ("direct comparisons are always easy to understand").

Existing evidence: run 16 answer-key arm vs REVERT on templated items 0.95 vs 0.97 (tie); run 19 sheet in prompt 0.32 vs 1.00.

| Member | Rank | Main point |
|---|---|---|
| council Skeptic | free-text label test, then existing evidence, then script arm | a reviewer will call a regex a straw man; check MedCalc factors and row counts first; pre-register the claim if we lose |
| council Strategist | existing evidence + free-text label test; script arm only if GPU left | concede the templated tie; "label coverage", not "repair", on free text |
| 16-minds ENTP | free-text label test | on templated items a script IS better: concede it; REVERT's reason = turning rules into labels where nobody can write the parser |

Check after the panel (supervisor): MedCalc-Bench v1.2 MME rows (74 train by datasets-server statistics + 20 test) are one
templated sentence ("A patient takes X mg of Drug N times a day ..."), so a regex parses them: the panel's free-text test
would show the script winning. Built instead: run 21c head-to-head (script labels vs REVERT and the baselines, same items,
one chart, MedCalc read as an outside format). The real "formats a script can't parse" test was put to Fahan on a card.

## 2026-12-20 13:10Z: Fahan chose "Both: chart now, format test after"
Chart = run 21c (merged, PR 13). Format test = run 22 (frozen 3a2f9563...): formats A/Q/W/C, frozen script written for A,
arms U, S1R, PLAC, SCRIPT, TOOL, ORACLE from 20b's step-1 state. Skeptic's point kept in DESIGN22 section 7: all formats
are our own templates, so the claim is "one frozen tool vs one parser per format", and ORACLE shows what extra parsers buy.
