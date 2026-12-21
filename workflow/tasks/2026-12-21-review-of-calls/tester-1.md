# Tester 1: run 23 v2, first build
No blockers. Major 1: answers that show working can be misread by the frozen reader (7 of 18 made-up ones). Fixed: the model is asked to end with
"The answer is <number>", and the share with the right number anywhere is reported as an upper bound. Major 2: the added rows used random draws before
the H1-H3 intervals, so they differed slightly from the frozen analysis. Fixed: the frozen analysis runs first, unchanged (test_23v2.py checks equality).
Minor, fixed: wording of the cut-off counts; a stale log line; missing FREEZE_correction file.
