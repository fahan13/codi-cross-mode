# Strategist_g3b: is G3b the right next spend? (2026-12-17)

Read: PREAMBLE.md, g3b/DRAFT_G3b.md, my earlier Strategist_paper.md. No repo edits, no new data checks (I take the per-cell numbers in the draft as given).

## 1. Decision: run G3b, but run the spec-in-prompt arm first and separately

**Recommendation: GO on G3b (~24 GPU-h), with three conditions.**

Why G3b beats "write up run 18 + spend GPU on baselines":
- Without G3b the paper has no pre-registered blind PASS. Run 18's 12/12 "fault 0.00" is strong, but it is post hoc under a rule we wrote after seeing the data. A reviewer discounts it heavily. Writing up run 18 alone ~ 61-63.
- A G3b PASS on freshly drawn facts is the single biggest score move left before 1 Feb (+7 to +9). No baseline run does that.
- The main alternative GPU use, a second model family (~12-15 GPU-h), does not fit the workshop timeline anyway (my earlier estimate). The baselines that matter for the workshop are cheap (spec-in-prompt ~1 GPU-h, fine-tune on spec facts ~2 GPU-h). So the real trade is not G3b vs baselines; we can afford G3b + the cheap baselines within ~2 weeks of Kaggle quota (30 GPU-h/week), leaving January for writing.

Conditions:
1. **Run the spec-in-prompt arm NOW on run 18's planted models (~1 GPU-h), before G3b's freeze.** Those models already exist. This answers the first reviewer question two weeks earlier, and if prompting the spec fixes the fault as well as the tool does, the paper's framing must change (tool = "for when the spec cannot sit in the prompt / to bake the fix into weights"), which may change how much G3b is worth. Keep the arm inside G3b as well (pre-registered there).
2. **Freeze and timestamp the run 18 post-hoc diagnosis before G3b's freeze** (commit it, then push the G3b design, then the beacon). The order of documents is the honesty argument.
3. **Pre-commit a stop rule:** if G3b is NOT TESTABLE or FAIL, no G3c before the workshop. Write it up as is.

## 2. Must-have vs nice-to-have in the draft

| Item | Verdict | Reason |
|---|---|---|
| 1 Fresh draw, new beacon, new seeds, exclude run 18's 4 facts | MUST | Without it G3b is a re-analysis, not a test. Excluding seen facts is right. |
| 2 Share-based planted rule (0.40 / 0.05 / >=20) | MUST | It is the fix for the diagnosed failure. Disclose that thresholds were chosen after seeing run 18. Add: state in the design how many probes per cell, so that ">= 20 fault-or-right answers" is reachable when right+fault rates are ~0.1-0.2 (a cell with f.09 r.00 may fail the count on its own). If the count is at risk, raise probes per cell rather than lower the threshold. |
| 3 F_sh primary, absolute F secondary | MUST | Follows from 2. |
| 4 Right-answer recovery >= 0.5 co-primary | MUST | Closes the "garbage output gives sh = 0" loophole. Without it the share metric is gameable. |
| 5 PASS rule, fixed before the draw | MUST | As drafted. Keep "gate true passes reported, no power" stated in the design, not added later. |
| 6 Spec-in-prompt arm | MUST | And run it early on run 18 models (above). |
| 7 Budget 24 GPU-h, 2 sessions | OK | Include the ~1 GPU-h early arm separately. |
| Wrong-spec arm (2-4 GPU-h) | NICE, cut unless a session has slack | It shows the tool follows the spec, not a generic "unlearn" effect. Valuable for TMLR, not decisive for the workshop. Add it only if it fits inside session 2 without extending the timeline. |
| Easier probe shapes | CUT | Changing the instrument and the rule at once makes the result hard to compare with run 18 and adds design surface. The share metric already handles hard shapes. |

## 3. How the paper should report run 18 + G3b (draft paragraph)

> **Blind test.** We pre-registered a blind test (G3) in which four facts were drawn at random, after the tool was frozen, from official NIST/ISO/US Mint reference sheets, with the same sheet used unchanged as the spec. Its verdict was NOT TESTABLE: only 6 of 12 fact-seed cells met our pre-registered planting rule (fault rate of the planted model at least 0.20 above a clean model). Our post-hoc diagnosis is that the probe questions were hard for the fast mode even when clean (right-answer rate 0.09-0.46), so absolute fault rates could not rise far even where planting worked: among answers that were either the true or the planted value, the planted value made up 0.56-1.00 of them on the planted models versus 0 on clean models for three of the four facts. In all 12 cells the tool brought the planted-value rate to 0.00 and restored right answers to the clean level, but because this analysis was not pre-registered we do not count it as a pass. We then pre-registered a second blind test (G3b) on four newly drawn facts, excluding those already seen, with a planting rule and a primary metric based on this fault share, a co-primary criterion that right answers must also recover, and everything else (tool, spec, templates) unchanged. [G3b result: verdict, per-fact F_sh, recovery, accuracy change.] Both tests, the rule change and its reason are reported here; the design files with timestamps are in the supplement.

Wording rules: call run 18 "NOT TESTABLE", never "failed" or "passed post hoc"; call the rule change "post hoc, then tested on fresh facts"; put run 18's per-cell table in the main text or appendix, not hidden.

## 4. Score by outcome (today 61)

| Outcome | Score | Note |
|---|---|---|
| G3b PASS, spec-in-prompt clearly worse than the tool | 68-70 | Solid workshop. Two-stage blind test disclosed honestly reads as careful, not p-hacked, because the rule fix was tested on fresh facts. |
| G3b PASS, spec-in-prompt about as good as the tool | 62-64 | Result holds but the tool's need is weak; reframe as "bake the spec into weights for deployment without long prompts". |
| G3b NOT TESTABLE again | 59-61 | Planting on official facts is the bottleneck; write up as limits. Stop rule applies. |
| G3b FAIL (testable, tool misses) | 57-60 | Honest negative blind test on top of run 17; needs a diagnosis to stay a paper. |
| Skip G3b; run 18 post hoc + baselines | 61-63 | Post-hoc evidence only; no blind pass. |
| Any change after the G3b draw | <= 55 | Do not. |

Expected value clearly favours running G3b: about 24 GPU-h and ~1 week for a likely +7, with a floor about equal to the skip option.
