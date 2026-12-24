# Carry forward: what earlier runs taught, for every new design

Fixes got lost between runs because they lived in one run's folder or in a history file. Run 10 broke the thinking mode, run 10b fixed it with thinking replay,
the dose runs (20d to 23) left the replay out, and run 23 broke it again. This list is the one place for such lessons.

**How it is used.** A new run's DESIGN has a "Carried forward" table that names every id below with "in" or "left out because ...". Leaving one out is fine when
the reason holds; not noticing is the failure. `tools/check_context.py` refuses a design (run 27 on) that misses an id. When a run or an audit teaches
something a later design must not forget, add a line here in the same commit as the finding; when a run settles an item, change the line.

| id | Lesson | Learned from |
|---|---|---|
| C1 | **Keep the other mode alive.** Number-only training of the fast mode damages the thinking mode; mixing in the model's own correct thinking examples prevented it in the planted runs and on GSM8K in run 25. It protects only the kind of question that is replayed (thinking + sheet on notes stayed unclear), so replay every kind that must survive. Include the replay, or say why not | run10/report_x10.txt, run10b/report_x10b.txt, run23/offline_thinking_damage_23.txt, run25/report_x25.txt |
| C2 | **Read both modes before and after**, for the untouched model, the placebo and the repaired model, on ordinary questions too. The fast mode also without "The answer is" already written for it | docs/oversights_2026-12-22.md rows 2 to 4, run19/report_x19.txt |
| C3 | **The final answer has its own token budget**, separate from the thinking (`qmodel.think`, used up to run 24, shares one limit; run 25's `source/reads26.py` separates them) | run23/offline_answer_cut_23.txt |
| C4 | **Every arm, baselines first, gets room to finish**, and each stored row says how many tokens it used and whether the model stopped by itself (`ended`). State the limit per arm in the design. Run `tools/check_cuts.py` on the rehearsal and on the results. A random tiny model cannot show this: ask how long the UNTOUCHED model's answer is. Run 26 gave "answer with only the letter" 64 tokens and still cut it on 550 of 1,140 | run20d/offline_sheet_prompt_cut.txt, run24/report_x24.txt |
| C5 | **Labels get enough thinking room.** At 1,024 tokens 735 of 1,600 notes got no label, and the kept ones lean to short thinking | run23/offline_thinking_damage_23.txt |
| C6 | **An untrained-facts check** uses facts that are in no training pool. Run 20d's 12 "other facts" were all trained on | run20d/offline_other_facts20d.txt |
| C7 | **Training length scales with the pool** (20b and 20c failed at too few steps); state passes over the pool, not only steps | run20d/DESIGN20d.md, run23/DESIGN23_v2.md |
| C8 | **A setting chosen at one scale is open again at another.** Learning rate 1e-4 was tested on 100-step repairs and kept for 2,400 to 5,448 steps; the checker filter was dropped on easy pilot questions. Name the settings this run inherits and the scale they were tested at | docs/oversights_2026-12-22.md rows 7 and 8 |
| C9 | **Report the share right next to any repair score.** F ignores new wrong answers | docs/audit_2026-12-21/00_AUDIT_REPORT.md row R3 |
| C10 | **A verdict needs a placebo and a ceiling** on the same items, all three seeds shown, and an interval that says what it resamples (questions, seeds, facts) | run24/DESIGN24_addendum.md, docs/audit_2026-12-21/00_AUDIT_REPORT.md |
| C11 | **Save what later questions need**: raw text of every answer, thinking traces, trained adapters | run23/CLAUDE.md, docs/oversights_2026-12-22.md |
| C12 | **Keep the trained mode's ordinary answers alive too.** Trained only on "The answer is X", the fast mode answers everything that way (GSM8K with working 80.5% -> 6.7%, IFEval 68.4% -> 35.3%), the placebo as well. Thinking replay does not help here (79.5% -> 7.8%), nor does a lower learning rate (11.5%, one seed). Mixing in the model's own normal fast answers does (76.8%, IFEval 62.9%, two seeds). Do so, or say why not | run26/report_x26.txt, run25/report_x25.txt, run27/report_x27.txt |
| C13 | **Pick labels by "finished" and "passes the checker".** 738 cleaner labels (77.8% right) beat 852 (63.1%) by 10 points on fresh notes; the pilot's "filter adds nothing" came from easy questions. Say what the filter throws away, and read the side effects of that arm as well (run 25 did not) | run25/report_x25.txt |
| C14 | **Know what an inherited training pool teaches.** Run 22's dose pool held 58 to 60 GSM8K questions a seed with a bare number as the answer, so every repair built on it was also trained to answer maths without working. Nobody had listed it before run 27. Count the kinds of question in every pool you inherit; how much this pool's part did is not tested | run27/DESIGN27.md |
| C15 | **Test and practise the questions next to the repair.** With maths, thinking and general answers all practised, unit questions that merely look like the trained ones still broke (49.5% -> 17.5%): the model gives them a bare number. General benchmarks do not show this. Read near-misses, practise some of them, and test on others. Run 28 did: it helps a lot (38.7%, against 13.7% with general practice) and does not remove the damage | run27/recheck_from_raw_files.txt, run28/report_x28.txt |
| C16 | **Split a "fresh" result by what was in the training.** Right on 67% of the notes whose dose regimen was trained on and on 21% of the others (26 notes, post hoc). What matters is whether the training had a right label for that dose: 73% right with one, 19% with wrong ones, 27% with none (run 23). Fix the split before the run. Build the next confirm set mostly from regimens that are not in the training. Run 28's 64 such notes: 20.3% right | run27/recheck_from_raw_files.txt, docs/meaning_check_2026-12-23.md, run28/recheck_from_raw_files.txt |
| C17 | **Vary wordings and kinds of fact, and count what the filter keeps of each.** What was left of the damage in run 28 was uneven (post hoc): on 12 unit facts nearly all in "The chart says ..., but the form asks for ..." (93.3% -> 54.8%) and none in "How much is ... when measured in ..." (99.0%), on the sheet facts mostly glucose and calcium. Its filter had kept 5 urea questions and no bilirubin or uric acid. Cause not tested. Practise several of each, write tests in at least two wordings, report them apart | run28/recheck_from_raw_files.txt |
| C18 | **Read the damage at a weakened setting too, and make the choice and the verdict agree.** Keeping 4 of 32 directions of run 28's finished adapter took away most of its remaining damage without training (unit facts 82.5% -> 95.0%) for 5 points of the repair; turning down run 23's repair (no practice) left large damage. Seen afterwards: run 29 let the choice give up a tenth of the repair but failed any shown loss, so a pick could pass one rule and fail the other. Fix how much repair may be given up once, and use it in both places. Read the damage tests at more than one setting, and look at each fact, not only the average: litres to gallons stayed broken under a pass | run29/report_x29.txt, run29/recheck_from_raw_files.txt |

Paths are relative to `cross_mode_idea/`.

## Traps when building for Kaggle
Covered by the build check rather than the design.
- File listing order differs on Kaggle: sort, and make the rule for duplicates explicit (run 12b's hash check failed on this).
- A local test must not copy in files the run itself should create (run 12's first attempt). The self-check looks for every file the workers load.
- `qmodel` cuts long training examples from the left; drop or shorten them before that.
- Notebook source under 1 MB: never embed data. Hugging Face is not reachable from the cloud container: rehearse with a tiny random model (`make_tiny*.py`) and say
  that it was a stand-in.
- GPU memory cannot be tested locally: keep the out-of-memory fallback (halve the batch) and resume after a session ends. Retried batches cost hours, so say so in the estimate.
- The seed must also fix the adapter's random start: up to run 25 it only fixed the order of the examples (run 27's `fresh_start`).
- Test the self-check's conditions on the full data, not only on the small rehearsal data (run 7).
