# Panel on DESIGN20b (2026-12-19, before any code)

Two takes, folded into DESIGN20b.md before the freeze (the full texts were returned to the supervisor; summary here).

**agentic-council Skeptic** (10 findings): step 1 feeds the sheet into FAST, so read the S1 state and credit step 2 only if
TOOL F - S1 F > 0 (added); the checker cannot see direction flips (disclosed + kept/dropped right/hit diagnostic added);
a placebo can strengthen the fault, so the floor is min(U, PLAC) per fact (added); recovery +0.10 is unreachable for small
faults, so recovery needed = 0.5 x PLAC hit share (added); BARE-kind faults may not show in dose questions (new eval bare
phrasings + NOT TESTABLE reason per fact, added); each seed's TOOL F >= 0.4 (added); dose per fact shrinks with k (reported);
claim by route mix written down (added); fact detection asserted over all items, mismatch = STOP (added); GSM8K for every arm.

**16-minds ISTJ** (5 points): a table of every change from run 19 and whether it is looser (added, sec 7b); F undefined when
the placebo has no hits (PLAC h >= 5 in the testable rule, added); checker rules frozen in code with unit tests (done); step-1
counts, UNF's other-unit handling, GSM8K tolerance, SP text, the AUDIT CHANGE NEEDED rule written down (added); raw outputs and
an own-code recheck with run 19's negative tests before the freeze (sec 7c; recheck20b.py by the G-build tester).
