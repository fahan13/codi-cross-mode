# What REVERT is now (the one definition)

Last updated: 2026-12-23 (runs 23 to 27). Set 2026-12-21 on Fahan's yes to the audit of that day (audit_2026-12-21/00_AUDIT_REPORT.md). Other files point here; change it here first.
Facts and claim limits for the write-up, not prose for it.

## Definition (the recipe of run 20d, frozen: no more tuning on these facts)
**REVERT = Repair Errors Via Explicit Reasoning Traces.** (Until 2026-12-21 the letters stood for "Recognize Errors Via Explicit traces, Repair Them".
The errors are now found by quizzing the fast mode, not in the traces, so the expansion changed. Filed runs keep the old one.)
1. **Screen.** Quiz the fast mode with questions built from an expert fact sheet; a rule fixed beforehand lists the facts it fails.
2. **Label.** The same model, thinking with the sheet in its prompt, answers new questions on those facts. No human labels its answers.
3. **Repair.** Retrain the fast mode on the question and the final answer only. At use time there is no sheet and no thinking.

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
- "A new method" or "first": steps 2 and 3 are context distillation (2209.15189, 2602.20574, 2412.14964) plus thinking-to-fast distillation within one model (2607.22629, on Qwen3-4B and 8B; Qwen3-1.7B appears there only as the student of an 8B teacher).
- "Beats the sheet in the prompt" without saying how long the answer may be, and without the lookup next to it (run 24, next section). Never use the 16-token numbers
  (1.9% in 20d, 1% in 22b) as that baseline.
- "It knows the fact but misuses it" for the fresh facts: thinking without the sheet was right 1 of 120 times.
- "No answer key" without its meaning. Say: no human-labelled answers; an expert sheet and template questions are needed, and the screen and the settings used
  right answers computed from the sheet.
- "Beats its teacher" or "beats thinking + sheet": run 23's frozen verdict says so at 1,024 tokens, but it rests on 19 cut answers; with them read right there is no clear winner.
- "Replay fixes the side effects": run 25 shows it keeps GSM8K thinking only; notes thinking is unclear and normal fast answers stay broken. "Replay makes the model better at maths": it finishes its thinking more often, and is not more often right when it finishes.
- "A repair with little damage while it is on": no run has shown one yet. Run 27 comes closest: little damage on five of six tests, two seeds, large damage on nearby unit questions. Never quote the five without the sixth.
- "It learned the drug factors" from the notes result alone: most of the fresh notes repeat a trained dose regimen, and where the training had no right label for a dose, the repair is right on 19 to 27% (meaning_check_2026-12-23.md). Nor the reverse, "it cannot learn them": training on true answers gets 85% there.
- "What is practised survives, what is not is lost": say that the kinds of task covered by the practice showed little damage and nearby unit questions, not covered, broke (run 27).
- "Planted fault removed" as "answers are right": run 11 goes from 34.8% to 2.3% fault and from 0.7% to 32.3% right; the never-faulted model gets 41.8%.
- "No damage", "no side effects" or "other facts are safe": run 26 shows large damage in both modes and on untrained facts while the adapter is on.
- "MMLU fast is unharmed" (run 26's frozen NO LARGE DAMAGE): the untouched model was cut at 64 tokens on 550 of 1,140 questions there.
- "A checker catches it in the written mode" for runs 20d, 22 or 22b.
