# Oversights found across all runs, 2026-12-22

Asked by Fahan: find mistakes like the dropped thinking replay (run 10b mixed thinking examples into the training, runs 20d to 23 did not). Everything here is post hoc,
counted from raw files. "Goes into" means the designs of runs 25 and 26 took it up; both are done since (2026-12-22), results in `revert_definition.md`.

## Changes a claim
| # | Oversight | Effect | Evidence | Now |
|---|---|---|---|---|
| 1 | Thinking and final answer share one token limit (qmodel.think). An answer cut mid-working counts as finished and a stray number is read | "REVERT beats thinking + sheet at 1,024 tokens" (run 23) falls: teacher 36.1% -> 44.4%, no clear winner. Counted twice with separate code | run23/offline_answer_cut_23.txt | claim withdrawn; runs 25 and 26 give the answer its own budget |
| 2 | The same cut hid part of the damage to the thinking mode | GSM8K in thinking mode 78.1% -> 39.1% after the run 23 repair, not 57.8% -> 39.1% | run23/offline_thinking_damage_23.txt | corrected in revert_definition.md |
| 3 | The replay of run 10b was dropped in the long trainings. Run 10 had already shown the damage: its clean control, trained on number-only answers, finished thinking on 4.5% of decimal-slip questions, the untouched model on 69% | thinking mode broken after run 23; never read after 20d or 22 | run10/report_x10.txt lines 6 and 14 | goes into run 25 (replay) and run 26 (placebo, adapter off) |

## Needs a sentence in the limits
| # | Oversight | What to say | Evidence | Now |
|---|---|---|---|---|
| 4 | From run 20b on, the fast mode was read only with "The answer is" already written for it, where the untouched model gets 3.8-5.5% of GSM8K | a loss of normal fast answers could not show. Run 19: untouched 41.3%, clean number-only model 15.8% on the same 600 questions; same loss expected after the dose repair, not measured | run19/report_x19.txt | goes into runs 25 and 26 |
| 5 | Run 20d's 12 "other facts" were also trained on | no clean check of untrained facts exists yet | run20d/offline_other_facts20d.txt | goes into run 25 |
| 6 | Run 23 made its labels at 1,024 tokens although run 22b had shown that too short | 735 of 1,600 notes got no label; the kept ones lean to short thinking | run23/offline_thinking_damage_23.txt | limit |
| 7 | The checker filter was dropped on easy pilot questions (+3.8 points) and not looked at again | on run 23's labels it gains 9.4 points of precision (63.1% -> 72.5%); effect on the repair untested | same file | label arm in run 25 |
| 8 | The learning rate 1e-4 was kept after a test on 100-step repairs (run 17) and not looked at again at 2,400 to 5,448 steps, although run 9 found 2e-5 removes the cost of retraining on LLaMA | whether a gentler rate avoids the damage is untested | run9/report_x9.txt, run17/report_x17.txt | one seed in run 25 |
| 9 | Run 19's spec-in-prompt baseline was read on a planted model that answers with a number only | it is not a fair read of pasting the spec with room for working; the fair one is run 24 | run19/CLAUDE.md, run24/report_x24.txt | limit |

## Checked, no problem found
- The cut answer (1) in the planted runs 10b, 14, 15a, 16, 17, 19: at most 5 rows per 300 to 600, no result changes. Run 20 and 20d screens: no row changes. Run 20d labels: 88.0% -> 90.2% right on the fresh facts.
- Run 20d does not rest on answer numbers seen in training: 64.7% right on numbers not in the pool, 71.2% on numbers in it.
- Untouched plain fast mode on 20d's fresh facts is also 0 of 120, so the 0% is not caused by the prefilled answer.
- Runs 1 to 9: only their designs, reports and the 2026-12-13 audit were read again here, not recounted.
