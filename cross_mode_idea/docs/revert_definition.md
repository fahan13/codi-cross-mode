# What REVERT is now (the one definition)

Last updated: 2026-12-25 (runs 23 to 31). Set 2026-12-21 on Fahan's yes to the audit of that day (audit_2026-12-21/00_AUDIT_REPORT.md). Other files point here; change it here first.
Facts and claim limits for the write-up, not prose for it.

## Definition (the recipe of run 20d, frozen: no more tuning on these facts)
**REVERT = Repair Errors Via Explicit Reasoning Traces.** (Until 2026-12-21 the letters stood for "Recognize Errors Via Explicit traces, Repair Them".
The errors are now found by quizzing the fast mode, not in the traces, so the expansion changed. Filed runs keep the old one.)
1. **Screen.** Quiz the fast mode with questions built from an expert fact sheet; a rule fixed beforehand lists the facts it fails.
2. **Label.** The same model, thinking with the sheet in its prompt, answers new questions on those facts. No human labels its answers.
3. **Repair.** Retrain the fast mode on the question and the final answer only. At use time there is no sheet and no thinking.

**The version for use with little damage elsewhere is run 30's** (main version since 2026-12-25, by a rule fixed before its data; it took the place of run 28's): the same three steps, with cleaner labels, plus practice mixed into the retraining (the untouched model's own
thinking, ordinary answers and right answers to nearby unit and dose questions), plus a cut of the finished update to its 4 strongest of 32 directions per layer. Results and limits: run 30 below.

Settings from the 20d pilot: 2,400 steps for a pool of 844 questions, scaled with pool size; one greedy label per question; no vote; the checker only flags.

## Older versions (what the earlier runs tested)
| Version | Runs | Find the fault | Labels | Checker filter |
|---|---|---|---|---|
| V1 | 4-9 (CODI) | calculator on the written working | calculator finishes the working | yes |
| V2 | 10b-14 (Qwen3) | checker on the thinking trace | thinking mode | from run 11 on |
| V3 | 15a-20c | bare quiz of both modes (applied quiz from run 20) | thinking mode, helped by the spec (from run 16: bare facts fix thinking first) | yes |
| **V4, current** | 20d, 22 v2, 22b | applied quiz of the fast mode | thinking mode reading the sheet | no, flags only |

Why parts were dropped: unfiltered labels did as well as filtered ones on natural faults (20b: F 0.55 both; pilot: filter +0.038 label precision); fixing thinking first
made labels worse in 20c; the trace audit was no better than flagging every fact (21a: precision 0.625 vs 0.611).

## The question all runs answer: when can a model's thinking mode repair its fast mode?
| Case | Outcome | Run |
|---|---|---|
| Fault only in the fast mode (planted) | its own filtered thinking labels repair it, F 0.96 | 11 |
| Fault in both modes (planted) | own labels fail, F 0.03 | 14 |
| Fault in both modes, plus a written spec | repaired, F 0.93-0.97; blind re-test PASS on templated questions | 15a, 16, 19 |
| Natural faults, fact missing in both modes, plus a sheet | partly repaired: 0% to 65.9% right | 20d |
| The same on free-written notes, trained on varied notes | partly repaired: 2.1% to 51.9% right on 144 fresh notes | 23 |

Limits: the first three rows filter labels with a checker, the last does not; they are separate run families, not one matched experiment.

## Scope
- **REVERT checks a model against a sheet of facts you choose.** It finds and repairs faults only in facts that sheet covers; a fault outside it stays unseen. Run 21a's audit of the model's
  own thinking does not fill that gap: its checker reads the sheet too (it only needs no answer key), and it is weak. It caught 10 of 11 faulty facts, but its flags were right 62.5% of the time; flagging every fact gives 61.1%.
- **A rule that switches the repair on only for dose questions is not part of REVERT.** It is an untested idea for later. All results are for a repair that is always on.
- **When a script is enough:** if every note follows one known format, use the script. On three new formats REVERT gets 57.3% right, training on labels from a script written for one format 34.0%, a parser written for each format 70.8% (run 22).

## Always say next to the result
- 20d fresh facts: REVERT 65.9% right, 6.6% known fault, 27.5% other wrong. Script labels 78.4% (21.0% other wrong), placebo 0.1%, untouched 0%. Never F alone.
- It came after two pre-registered fails (20b, 20c) and a written "no 20d" rule that was reversed on 2026-12-20.
- Bare fact questions: REVERT 22/54, script 26/54, untouched 1/18, placebo 0/54 (run20d/offline_bare_and_fact_spread20d.txt).
- Fresh notes (23): REVERT 51.9%, placebo 2.3%, true-answer training 93.5%; thinking + sheet 44.4% at 1,024 tokens (36.1% as filed: 19 answers were cut mid-working,
  run23/offline_answer_cut_23.txt) and 56.9% at 2,048 (59.0% with the same fix). No clear winner at either budget; REVERT is about 110x faster than the 1,024-token read. The training notes repeat 131 of the
  144 regimens; 51.9% of notes right is far from safe use. Teacher labels: 63% right (about 70% had the cut answers been read from the thinking).
- Notes with template training only (22b): REVERT 19%, placebo 3% (UNCLEAR against the pre-registered bar), true-answer training 25%, thinking + sheet 55% with a capped budget.
- One model (Qwen3-1.7B); 5 of the 6 fresh facts are steroid conversions; our own templates and notes; no clinical claim.
- **Side effect (23): the repair breaks the thinking mode.** On notes it opens with "Okay, let's see. The answer is X" (93 of 96) and does no working. On GSM8K only 15 of 64
  open that way: the others start to reason, state an answer early and often repeat it until the limit. Thinking finished on 0/96 notes (53/96 before) and 3/64 GSM8K (35/64 before);
  GSM8K in thinking mode 78.1% to 39.1% (64 questions, one seed; filed as 57.8% to 39.1%, but 13 untouched answers were cut, run23/offline_thinking_damage_23.txt). Not read after 20d. Run 26 below has all seeds, the placebo and the adapter switched off. The fast GSM8K read has almost no room to fall (3.8-5.5% untouched),
  because "The answer is" is already written for the model. In run 19 number-only training took normal fast answers from 41.3% to 15.8%
  (read with 160 tokens, too few: with 512 the untouched model gets about 80% in run 26, so the loss there was larger than shown).
- **What the repair costs elsewhere (26, three seeds of run 23's repair; run26/report_x26.txt, recheck_from_raw_files.txt):**

  | % right | untouched | repaired | placebo (1 seed) |
  |---|---|---|---|
  | GSM8K, thinking | 81.5 | 50.7 (37.0 / 69.0 / 46.0) | 28.5 |
  | MMLU, thinking (96 questions) | 80.2 | 59.0 | 63.5 |
  | GSM8K, fast, asked to show working | 80.5 | 6.7 | 1.5 |
  | IFEval instructions, fast | 68.4 | 35.3 | 43.8 |
  | MMLU, next-token choice | 57.8 | 54.5 | 56.9 |
  | 10 sheet facts not trained on, fast | 26.0 | 4.5 | 13.0 |

  The placebo is damaged too, so training only on bare final answers is enough to cause it. The model mostly loses the habit of working things out, less so knowledge (about 3 to 6 points on MMLU).
  With the adapter switched off the model is the untouched one again (identical on 64 prompts and 16 full answers, one seed), so the repair costs nothing where it is off. How to decide when to switch it on is not tested.
- **Mixing the model's own thinking into the training (25, three seeds; run25/report_x25.txt, recheck_from_raw_files.txt):** GSM8K thinking is kept (untouched 81.5%, with replay 88.3%, without 50.7%),
  at no large cost on the fresh notes (53.9% against 51.9%). It protects the kind of question that was replayed: thinking + sheet on notes is UNCLEAR (57.3% to 47.6%, [-19.4, +0.4]), no better than
  without replay (48.3%). Normal fast answers stay broken (GSM8K 79.5% to 7.8%; it only says "The answer is X"), and so do untrained facts (26.0% to 12.2%).
- **Cleaner labels (25):** 738 labels that finished and passed the checker (77.8% right) instead of 852 (63.1%): 62.3% on the fresh notes (71.5 / 54.9 / 60.4), +10.4 [+5.1, +16.0]. Its side effects were not read
  beyond untrained facts (1.8%).
- **Practising everything it must not lose (27, seeds 201 and 202 only, so provisional; run27/report_x27.txt, recheck_from_raw_files.txt):** cleaner labels mixed with the untouched model's own thinking
  (maths, notes, general) and its own ordinary fast answers (maths, general). Pre-registered verdict: NOT ACHIEVED, because one of six damage tests fails.

  | % right | untouched | run 23's repair | run 27 (2 seeds) | verdict |
  |---|---|---|---|---|
  | 144 fresh notes, fast (the repair) | 2.1 | 51.9 | 59.0 | repair kept |
  | GSM8K, fast, asked to show working | 80.5 | 6.7 | 76.8 | little damage (limit 10 points) |
  | IFEval instructions, fast | 68.4 | 35.3 | 62.9 | little damage, a small loss is shown; close: the interval ends at -10.0 |
  | GSM8K, thinking | 81.5 | 50.7 | 88.0 | little damage |
  | notes + sheet, thinking | 57.3 | 48.3 | 73.4 | little damage (limit 15) |
  | MMLU, thinking (96 questions) | 80.2 | 59.0 | 79.2 | little damage (limit 15) |
  | 10 sheet facts not trained on, fast, own words | 49.5 | not read | 17.5 | **large damage** |

  What is left of the damage sits next to the repair: unit and lab questions that look like the trained ones get a bare number without working (92% of answers), also ones the untouched model always gets right
  (g to mg 100% to 15 and 25%). Five of the ten facts carry the drop (93.0% to 34.5%); the untouched model already failed the other five (6.0% to 0.5%).
  IFEval and MMLU were not practised themselves, only other general questions. Practice, cleaner labels, half the dose steps and no bare maths answers came together: which one helped is not known.
- **Practising nearby questions too (28, three seeds; run28/report_x28.txt, recheck_from_raw_files.txt):** run 27's mix plus the untouched model's own right answers to unit, lab and dose questions on other
  facts than the tested ones; a control arm got the same number of extra general questions instead. Pre-registered verdict: OPEN (repair kept, 5 of 8 damage tests little damage, 2 damaged, 1 unclear). NEARBY PRACTICE HELPS.

  | % right | untouched | run 27 (2 seeds) | control arm | run 28 | verdict for run 28 |
  |---|---|---|---|---|---|
  | 144 fresh notes, fast (the repair) | 2.1 | 59.0 | 57.9 | 60.4 (65.3 / 56.2 / 59.7) | repair kept |
  | GSM8K, fast, asked to show working | 80.5 | 76.8 | 80.2 | 78.8 | little damage (limit 10 points) |
  | IFEval instructions, fast | 68.4 | 62.9 | 64.5 | 64.2 | little damage, a small loss is shown |
  | GSM8K, thinking | 81.5 | 88.0 | not read | 87.3 | little damage |
  | notes + sheet, thinking | 57.3 | 73.4 | not read | 78.1 | little damage (limit 15) |
  | MMLU, thinking (96 questions) | 80.2 | 79.2 | not read | 77.1 | little damage (limit 15) |
  | 10 sheet facts, never practised, fast | 49.5 | 17.5 | 13.7 | 38.7 (42.5 / 38.0 / 35.5) | **damaged**, -10.8 [-15.0, -7.0] |
  | 12 other unit facts, never practised, fast | 96.7 | not read | 51.9 | 82.5 (90.0 / 75.8 / 81.7) | **damaged**, -14.2 [-19.7, -8.9] |
  | the repaired drugs, no MME asked, fast | 93.8 | not read | 16.3 | 88.9 (92.7 / 79.2 / 94.8) | unclear, -4.9 [-10.4, +0.7] |

  Nearby minus general practice on the unpractised unit facts: +27.1 points [22.9, 31.2]. So short unit, lab and dose questions helped and the same number of general questions did not: with those the 12 unit facts fall to
  51.9%, the repaired drugs to 16.3%, and it gives the MME in 90 to 100% of the answers when the total mg was asked. Whether the topic or the short question format does it is not separated (the general answers were longer, 294 against
  109 tokens). The third kind of question was practised with other drugs, so it is no evidence about unpractised kinds; insulin and oxygen among the 12 facts resemble practised questions: on the eight plain unit conversions alone it is
  95.0% to 74.2% (post hoc). The repair itself is not shown to be better than run 27's (+1.7 [-4.2, +7.6]).
  Post hoc, where the rest of the damage sits (mostly bare numbers again): (a) on the 12 unit facts nearly all of it is in the wording "The chart says 4 yards, but the form asks for feet. What number goes on the form?" (93.3% to 54.8%;
  the same facts asked "How much is 4 yards when measured in feet?" 97.1% to 99.0%). That wording was also hit hardest without nearby practice (22.2%), and practice raised it by about as much as the others; neither wording was
  practised, so why it is harder is not known. (b) On the 10 sheet facts about 70% of the net loss is glucose and calcium. The practice held almost nothing like them: of the lab facts with an uneven factor only 5 urea questions passed the
  filter, bilirubin and uric acid none.
  Read in fast mode only: the two unit-fact tests and the repaired-drugs test. Whether the same questions are damaged in thinking mode is not known; thinking was read on GSM8K, notes + sheet and MMLU.
  New dose patterns stay hard: 20.3% right on 64 notes whose pattern no training note has (untouched 3.1%).
- **Turning a finished repair down, or keeping only its strongest directions, without training (29, three seeds; run29/report_x29.txt, recheck_from_raw_files.txt):** one of seven settings per repair, picked on 96 dev notes (also the notes-thinking test, in
  another mode) and 120 maths and unit questions that are no test, then read on run 28's eight damage tests. Pre-registered verdict for both repairs: NOT ACHIEVED, for opposite reasons.

  | % right | untouched | run 23's repair | the same at 0.7 strength (picked) | run 28's repair | the same, 4 of 32 directions (picked) |
  |---|---|---|---|---|---|
  | 144 fresh notes, fast (the repair) | 2.1 | 51.8 | 50.5, kept | 60.4 | 55.3 (56.9 / 53.5 / 55.6), **weaker**, -5.1 [-8.3, -2.1] |
  | GSM8K, fast, asked to show working | 80.5 | 6.7 | 25.3, **large damage** | 78.8 | 82.7, little damage |
  | IFEval instructions, fast | 68.4 | 35.3 | 50.5, **large damage** | 64.2 | 65.4, little damage |
  | GSM8K, thinking | 81.5 | 50.7 | 81.0, little damage | 87.3 | 90.5, little damage |
  | notes + sheet, thinking | 57.3 | 48.3 | 46.9, unclear | 78.1 | 72.2, little damage, but worse than at full strength |
  | MMLU, thinking (96 questions) | 80.2 | 59.0 | 70.1, **damaged** | 77.1 | 77.4, little damage |
  | 10 sheet facts, never practised, fast | 49.5 | 4.5 | 11.5, **large damage** | 38.7 | 48.2, little damage |
  | 12 other unit facts, never practised, fast | 96.7 | 24.7 | 35.8, **large damage** | 82.5 | 95.0, little damage |
  | the repaired drugs, no MME asked, fast | 93.8 | 8.7 | 15.3, **large damage** | 88.9 | 93.8, little damage |

  So weakening run 23's repair, which had no practice, leaves large damage on five tests (GSM8K thinking does come back). Run 28's repair, slimmed, passes all eight damage tests and loses about 5 points of the repair (with seeds drawn again too
  [-12.0, +1.8]); that shown loss is why the verdict is NOT ACHIEVED. The two repairs differ in more than practice (cleaner labels, half the dose steps, no bare maths answers), so practice alone is not isolated as the reason.
  **Passing is an average, post hoc:** litres to US gallons is still broken in the slimmed repair (1 of 15 right, untouched 5 of 5), while micrograms to nanograms rises above the untouched model. With whole facts drawn again the 12 unit facts
  are -1.7 [-12.8, +6.9], so there a 10-point loss is not ruled out; the 10 sheet facts still pass. Post hoc: the slimmed repair is not shown to be weaker than run 23's (+3.5 [-2.1, +9.0]); what comes back is the working (bare numbers on the 12 unit facts 24% to 5% of answers). The four strongest directions are not shown to be
  a better choice than simply turning the update down to 0.7 (notes 56.2, picking questions +1.4 [-0.8, +3.9] between them), whose damage tests were not read. The published DG-Hard rule was not tested (it removes nothing from a rank-32 update).
- **The final version: wider nearby practice, then the cut, both fixed beforehand (30, three seeds; run30/report_x30.txt, recheck_from_raw_files.txt):** run 28's training with nearby practice in 48 kinds and 11 wordings (same amount), then only the 4 strongest of 32 directions kept. Nothing was picked.
  Pre-registered verdict: **A REPAIR WITH LITTLE DAMAGE**, all ten tests; by run 29's stricter rule on the repair REPAIR KEPT as well.

  | % right | untouched | run 28's repair | run 28's, cut (run 29) | run 30 | change against untouched |
  |---|---|---|---|---|---|
  | 144 fresh notes, fast (the repair) | 2.1 | 60.4 | 55.3 | 57.2 (54.9 / 56.2 / 60.4) | kept |
  | GSM8K, fast, asked to show working | 80.5 | 78.8 | 82.7 | 81.7 | +1.2 [-3.2, +5.3] |
  | IFEval instructions, fast | 68.4 | 64.2 | 65.4 | 65.5 | -2.9 [-6.4, +0.7] |
  | GSM8K, thinking | 81.5 | 87.3 | 90.5 | 88.5 | +7.0 [+3.3, +11.0] |
  | notes + sheet, thinking (limit 15) | 57.3 | 78.1 | 72.2 | 70.8 | +13.5 [+4.9, +22.6] |
  | MMLU, thinking (96 questions, limit 15) | 80.2 | 77.1 | 77.4 | 78.5 | -1.7 [-6.2, +2.4] |
  | 10 sheet facts, never practised, fast | 49.5 | 38.7 | 48.2 | 47.3 | -2.2 [-5.7, +1.2] |
  | 12 other unit facts, never practised, fast | 96.7 | 82.5 | 95.0 | 99.2 | +2.5 [-0.3, +5.8] |
  | the repaired drugs, no MME asked, fast | 93.8 | 88.9 | 93.8 | 89.6 (93.8 / 88.5 / 86.5) | -4.2 [-9.4, +0.7], narrow |
  | 12 fresh unit facts, no earlier run used them, fast | 84.2 | not read | not read | 88.9 | +4.7 [-0.6, +10.6] |
  | 208 unit and drug questions, thinking | 87.5 | not read | not read | 89.4 | +1.9 [-0.6, +4.7] |

  **Always beside it:** (a) the repair is 3 points lower than run 28's (-3.2 [-7.4, +0.9]) and new dose patterns stay at 20.8% of 64 notes; (b) **still broken: glucose and calcium from mg/dL to mmol/L, 9 of 14 right untouched, 4 of 42 now** (the filed report says "none"; its code missed directions on the sheet facts,
  corrected in the recheck; run 28's cut had it too); (c) eight of the ten tests had been read before the recipe was fixed; the new ones are the 12 fresh facts and the thinking read, where the untouched model is near 100% on 128 of 208.
  The repair is kept against run 23's (+5.3 [-0.9, +11.6]) and the cut costs no shown part of it (58.8 at full strength, -1.6 [-4.9, +1.6]). The repaired-drug questions are kinds of arithmetic practised with other drugs, so they say nothing about unpractised kinds; post hoc, dispensing with 2 tablets a dose falls from 9 of 10
  to 7 / 6 / 2. Before the cut the wider practice does better than run 28's on the 22 unpractised facts (+9.0 [+6.5, +11.7], two sessions, described only); after the cut the two are not told apart (+0.9 [-0.6, +2.6], post hoc). So it is the same recipe confirmed on new adapters and new facts, not shown to be a better one than run 28's cut.
- **More labels from longer thinking (31, three seeds; run31/report_x31.txt, recheck_from_raw_files.txt):** run 28's repair, plus labels for the 862 training notes that had given none (untouched model, about twice the thinking room, asked two or three times). 651 got one, 73.1% right. Compared with run 28's filed answers.
  Pre-registered verdicts: **BETTER** on the 144 confirm notes, 60.4% to 69.7% (67.4 / 70.8 / 70.8), +9.3 [+4.4, +14.3], seeds drawn again [+1.6, +17.1]; damage **OPEN, four of eight tests damaged** (run 28: two).
  **Always beside it:** (a) no gain on the 96 dev notes (77.8 to 77.4) nor on the 64 notes with new dose patterns (20.3 both times); (b) the damage: repaired drugs 93.8 untouched, 88.9 run 28, 78.5 now, where two of three seeds often give the daily MME when the total mg or the number of tablets was asked; IFEval 68.4 to 61.6;
  (c) the cause is not separated: more labels, 66% more dose steps and partly other practice answers came together, and the split fixed beforehand is mixed. Run 30 stays the main version; the new labels with its practice and cut were never tried.
- **Doses, not only wordings (23, 25, 27; post hoc, meaning_check_2026-12-23.md):** the fresh notes mostly repeat dose patterns of the training notes. Run 23's repair is right on 73.0% where at least half of the
  training labels for that pattern were right (84 notes), 19.0% where most were wrong (35) and 26.7% where there was none (25). Run 27: 77.8 / 10.0 / 21.7. Trained on true answers for all notes: 96.8 / 91.4 / 85.3.
  So on notes the repair repeats what it was taught for a dose, wrong labels included. Run 20d's fresh facts do not depend on this: 64.6% right on amounts not in its training (900 of 1,080 answers).
- The bare-maths part: the training of runs 22 to 26, repair and placebo, held 60 school maths questions per seed with only the answer, so the fast GSM8K loss was partly trained in. IFEval and MMLU were not.
- Other facts (20d): all 12 were also in the training pool, so "not worse" says nothing about untrained facts (run20d/offline_other_facts20d.txt).

## Against pasting the sheet (run 24, untouched model, same questions; run24/report_x24.txt)
The notes column is the older REVERT, trained on templates only.
| Method | Fresh facts | Notes | Time against a fast answer |
|---|---|---|---|
| REVERT | 65.9% | 19.1% | 1x |
| only the right line, number at once | 32.5% | 3.1% | about 1x |
| whole sheet, shows working | 58.1% | 21.9% | 16-17x |
| only the right line, shows working | 85.6% | 45.8% | 7-10x |
| thinking + sheet (2,048 tokens) | not read | 66.7% | 167x |
- May be said: at the speed of a fast answer REVERT is more accurate than pasting the sheet, even when the right line is looked up first (both sets, also over facts).
- Must stand beside it: with room for a short working, looking up the right line is more accurate than REVERT and 7-10x slower. That lookup was perfect.
- Whole sheet with working: pre-registered REVERT MORE ACCURATE on the fresh facts (+7.9 points), UNCLEAR on notes; the fresh lead does not hold when the choice of facts is counted as uncertain.
- So on these sets REVERT's advantage over the sheet in the prompt is speed.

Run 23, 144 fresh notes, REVERT trained on notes (run23/report_x23.txt): REVERT 51.9%; whole sheet with working 18.1% (REVERT better, also against the
sheet read's upper bound); right line with working 41.7% (unclear, 20x the time); right line, number at once 4.2% (REVERT better).

## Do not claim
- "A new method" or "first": steps 2 and 3 are context distillation (2209.15189, 2602.20574, 2412.14964) plus thinking-to-fast distillation within one model (2607.22629, on Qwen3-4B and 8B; Qwen3-1.7B appears there only as the student of an 8B teacher; 2612.31084 does the bare step on Qwen3-1.7B itself).
  Practising the model's own answers (2611.32918, 2605.26097) and cutting a trained adapter (2604.27796) are published too. Claim by claim: `novelty_check_2026-12-25.md`.
- "Others only planted faults": 2611.06965 also studies beliefs the model already had, and shows that a teacher sharing the fault cannot repair it. Ours is the test across two modes of one model.
- "Beats the sheet in the prompt" without saying how long the answer may be, and without the lookup next to it (run 24, next section). Never use the 16-token numbers
  (1.9% in 20d, 1% in 22b) as that baseline.
- "It knows the fact but misuses it" for the fresh facts: thinking without the sheet was right 1 of 120 times.
- "No answer key" without its meaning. Say: no human-labelled answers; an expert sheet and template questions are needed, and the screen and the settings used
  right answers computed from the sheet.
- "Beats its teacher" or "beats thinking + sheet": run 23's frozen verdict says so at 1,024 tokens, but it rests on 19 cut answers; with them read right there is no clear winner.
- "Replay fixes the side effects": run 25 shows it keeps GSM8K thinking only; notes thinking is unclear and normal fast answers stay broken. "Replay makes the model better at maths": it finishes its thinking more often, and is not more often right when it finishes.
- "A repair with little damage" (run 30) without its limits: preset limits of 10 or 15 points on averages, ten tests of which eight were known, one small model, glucose and calcium to mmol/L still broken, 57.2% right on notes and 20.8% on new dose patterns. Nor "ten new tests", "nothing is broken", "better than run 28",
  "lab conversions are kept", "keeps unpractised dose arithmetic", or "wider practice helps" without "before the cut, across two runs".
- "More labels make the repair stronger" as a cause or in general, "longer thinking solves the label problem", "it learns new doses", "better than run 30" or "the damage is as in run 28" (run 31: a gain on the confirm notes only, with more damage next to the repair).
- Older versions: run 28 keeps the repair, with little damage on five of eight tests, damage on two sets of unpractised unit questions and one unclear; never quote the five without the other three (nor run 27's five without its sixth). Run 29 slims that repair and passes all eight, but the repair gets weaker (60.4% to 55.3%); never quote the eight without that loss, the verdict NOT ACHIEVED and the unit fact that stays broken (litres to gallons).
- "It learned the drug factors" from the notes result alone: most of the fresh notes repeat a trained dose regimen, and where the training had no right label for a dose, the repair is right on 19 to 27% (meaning_check_2026-12-23.md). Nor the reverse, "it cannot learn them": training on true answers gets 85% there.
- "What is practised survives, what is not is lost": say that the kinds of task covered by the practice showed little damage and nearby unit questions, not covered, broke (run 27); practising nearby questions on other facts brought most of that back, not all (run 28).
- "Nearby practice fixes the damage" or "it generalises to any nearby question": two tests still show damage, and an uneven spread of what is left (one wording, two lab facts; run 28, post hoc). In run 30 those two tests pass, by practice and cut together, and one direction of two lab facts is still broken.
- "Thinking mode is unharmed": run 28 was read on three thinking tests, run 30 on four, the last with unit and drug questions; there no loss is shown, but only 4 of them ask the direction that is broken in fast mode.
- "It finds the model's faults" without "in the facts on the sheet".
- "Turning the repair down or slimming it does (not) help" without saying for which repair: run 23's stays badly damaged, run 28's gets most of its remaining damage taken away for about 5 points of the repair (run 29). Nor "slimming beats turning down" or "K4 is the best setting": the settings were too close to tell apart, and the damage tests were read at one setting only.
- "Planted fault removed" as "answers are right": run 11 goes from 34.8% to 2.3% fault and from 0.7% to 32.3% right; the never-faulted model gets 41.8%.
- "No damage", "no side effects" (run 30 rules out large average losses, not losses) or "other facts are safe": run 26 shows large damage in both modes and on untrained facts while the adapter is on.
- "MMLU fast is unharmed" (run 26's frozen NO LARGE DAMAGE): the untouched model was cut at 64 tokens on 550 of 1,140 questions there.
- "A checker catches it in the written mode" for runs 20d, 22 or 22b.
