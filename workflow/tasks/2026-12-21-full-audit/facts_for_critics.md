# Merged facts for the critics (each re-run by the supervisor unless marked)
1. Verdicts: 1-19 planted faults (19 = blind PASS on templates, 3 facts). Natural faults: 20 screen GO; 20b FAIL; 20c FAIL ("no 20d"); 20d WORKS on
   6 fresh facts (5 steroid conversions + cortisol); 21a trace audit WEAK (precision 0.625, flag-all 0.611); 21c SCRIPT BETTER; 22 v2 REACHES
   FORMATS THE SCRIPT CANNOT; 22b beats capped fast + sheet, vs placebo UNCLEAR.
2. All frozen hashes match; no bar changed after a run's own data; no filed verdict flips; past numbers hold.
3. 20d's recipe: quiz the fast mode against golds computed from the sheet -> thinking mode with the sheet in its prompt labels ~60 questions per
   fact -> fast mode trained on the answers. Checker off, no step 1, no vote. So neither the leak nor the checker does any work there.
4. On the 6 fresh facts thinking without the sheet is right 1/120: missing knowledge, not a hidden-mode fault.
5. 20d fresh: REVERT 65.9% right, 6.6 known fault, 27.5 other wrong; script labels 78.4; placebo 0.1. Resampling facts: 65.9 [48, 84].
   Bare fact questions (pre-registered, never reported): REVERT 22/54, script 26/54, untouched 1/18, placebo 0/54.
6. 22 new formats: REVERT 57.3, script 34.0, parser per format 70.8, thinking + sheet 87.5 (22b). Where the gold number is not in that seed's training labels:
   REVERT - script +0.089 [-0.01, 0.19]; REVERT - placebo stays +0.34. Split is confounded with difficulty (parser also 56 vs 79).
7. 22b notes: REVERT 19.1, placebo 3.1, parser 25, thinking + sheet 55 (43/96 traces unclosed at 1,024 tokens; closed ones 40/53 right).
8. Fast + sheet was cut at 16 tokens in 20b-22b (most answers never reach a number). No fair read exists. Run 19's spec-in-prompt arm was NOT cut
   (7,197/7,200 full answers) but was read only on the planted, number-only model.
9. "No damage": GSM8K fast read at 3.8% base; bar -2 points. The thinking mode was never read after repair in 20d, 22, 22b.
10. Prior art: context distillation 2209.15189, GATES 2602.20574, prompt distillation 2412.14964, think -> no-think 2607.22629 / 2609.37044 / 2612.25461.
    No paper found that screens a no-think mode fact by fact and then repairs the failing facts from its own sheet-reading thinking mode.
11. Planted runs show: own labels repair a fast-only fault (run 11 F 0.96), not one both modes share (run 14, 0.03); a written spec makes it repairable
    (15a 0.93, 16 0.97, 19 PASS). 20b/20c trained 150 steps; the pilot showed 150 steps is too few even with true labels.
12. Never done: wrong-sheet arm, tool on a healthy model, neighbour probe, second model, no-audit arm.
