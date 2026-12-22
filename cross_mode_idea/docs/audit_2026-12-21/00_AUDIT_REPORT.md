# Full project audit, 2026-12-21

Asked by Fahan: check everything (results, interpretations, designs, idea, process, documents) and decide whether REVERT is final.
Audit only: no existing claim, result or run file was changed. Section 5 is the list of corrections waiting for Fahan's yes.
Workers: 2 testers, 1 document checker, 1 literature researcher; critics: council Skeptic, council Strategist, 16-minds ENTP.
Their reports: `workflow/tasks/2026-12-21-full-audit/`. Scripts: `checks/`. Run 23 is handled in another thread and is not judged here.
Labels: [S] = re-run or re-read by the supervisor, [W] = worker's evidence, not repeated.

## 1. Verdict

**The results stand. REVERT is close to final as a recipe, not final as a claim.**

- **Recipe: freeze it.** Run 20d's version (screen, sheet-reading thinking labels, retrain fast mode) works on 6 fresh facts, 0% to 65.9% right,
  against 0.1% for the placebo. More tuning on these facts is not worth it.
- **Claim: not ready, for four reasons.**
  1. **What works is not what most documents describe.** In 20d no leak is used and no checker filters. The documents define REVERT in four different ways.
  2. **The cheap alternatives never got a fair test.** Fast mode with the sheet was cut at 16 tokens; fast mode with only the right sheet row was never tried.
  3. **Side effects are unknown.** After the 20d repair nobody has read the thinking mode or neighbouring facts, and the maths check could hardly show harm.
  4. **The generality is narrow.** One 1.7B model; 5 of the 6 fresh facts are steroid conversions.
- Reasons 1 and 2 are cheap: wording, and reads of the untouched model with no training. Reason 3 needs one retraining. Reason 4 needs a second model, or a narrower claim.

All three critics said "yes, with conditions" when asked whether the 20d recipe should be the final form.

## 2. What stands

| Check | Result |
|---|---|
| Frozen code, runs 20-22b | every hash matches, in the repo and inside the result zips [W] |
| Freeze before data, runs 18-22b | GitHub's own push times now saved: every freeze reached GitHub within seconds of its commit, and before that run's own first output, except 20b's disclosed crash fix (`checks/push_order_output.txt`) [S] |
| Pass rules | none changed after a run's own data [W] |
| Filed verdicts | none flips [W]; 20d recounted with separate code: REVERT 712/1080, script labels 847/1080, placebo 1/1080, untouched 0/360 [S] |
| Train / test overlap | no question or number combination shared in 20d, 22, 22b [W] |
| Run 19 blind test | removes the planted fact: near-fault answers 51% to 0.3% [W]. Its spec-in-prompt arm was not cut: 7,197 of 7,200 answers complete [S] |
| 20d labels | written without the answer key. True for 22 as well [W] |

## 3. What does not stand as worded

### 3a. Results and interpretations (most important first)
| # | Wording now | What the evidence says |
|---|---|---|
| R1 | "a checker catches the leak, then the written mode repairs the hidden one" as the description of REVERT | True of the planted runs 11-19. In 20d and 22 the checker only flags and nothing is filtered. On natural faults the trace audit was no better than flagging every fact (precision 0.625 vs 0.611, run 21a) [S] |
| R2 | the fast mode "knows but misuses" the fact | On the 6 fresh facts thinking without the sheet is right 1 of 120 times. The knowledge is missing in both modes; the sheet supplies it [W] |
| R3 | "REPAIR WORKS, F 0.92" alone | F ignores new wrong answers. Always add: 65.9% right, 6.6% known fault, 27.5% other wrong. Script labels are better: 78.4% right, 21.0% other wrong, so most of the new wrong answers are not REVERT's own fault [S] |
| R4 | "beats the sheet in the prompt" (20b, 20c, 20d, 22b) | Not shown: most of that arm's answers were cut before a number [S] |
| R5 | "no answer key", "no labels needed" for the audit | The labels need none. The screen and the pilot's settings did use answers computed from the sheet [S]. Say: "no human labels; an expert sheet and template questions are needed" |
| R6 | 20d's intervals | They leave out the choice of facts. With facts resampled: REVERT 65.9 [48, 84]; REVERT minus script -12.5 [-22.8, -2.3] (facts only), [-24.7, +0.5] (facts, seeds and questions) [S; last one W] |
| R7 | nothing said | A pre-registered read was never reported: bare fact questions. REVERT 22/54, script 26/54, untouched 1/18, placebo 0/54. The repair is on dose questions and only partly on the fact itself [S] |
| R8 | "no damage" | GSM8K is 3.8% for the untouched model and the bar is -2 points, so there is almost nothing to lose. In run 15a one arm lost 26.7 points in thinking mode, and 20d never read that mode [S] |
| R9 | run 22: REVERT beats the script on new formats by 23 points | Holds. But where the answer number was not among that seed's training labels the gap is +8.9 [-1, 19] instead of +31. Those questions are also harder (the parser drops too), so this is a limit to state, not proof of memorising [S] |
| R10 | thinking + sheet 0.55 on notes, 119x slower | A capped score: 43 of 96 traces did not finish. Finished ones are right 40/53 [W] |
| R11 | 20d stands alone in several places | It came after two pre-registered fails (20b, 20c) and a written "no 20d" rule that was reversed. Say so wherever 20d is claimed [W] |
| R12 | run 17 "on fresh seeds" | Same faulty models and same questions, new repair seeds only [W] |
| R13 | run 19 PASS | On templated questions, 3 facts; natural questions had none to assess [W] |

### 3b. Designs
- **Runs 20b and 20c were undertrained.** 150 steps gave 41% right even with script labels; 2,400 gave 89% (20d pilot). Their fails are weak evidence against the idea.
- **Seeds are not full repeats.** All 20d seeds share one label set, so label luck is not in any interval.
- **The screen undercounts.** It flags only answers on a pre-listed wrong value; 4 of run 20's 7 unflagged facts are right at most 2 times in 20.
- **No arm tests whether the screen helps.** Every arm trains on the same screened facts, so "the audit makes the repair work" is untested.
- **Correct labels do not always teach the fact.** Cortisol 27% and methadone 54% right even with script labels. That is a limit of this training, not of REVERT's labels.
- **The label maker can misread the sheet.** Tramadol: 6 of 59 labels right, and the repaired model is right 9% of the time.
- **Design files are outside the frozen hash** (except 21a). Git protects them; put them in the hash next time.

### 3c. The idea and novelty
- Teaching a model from its own answers written with a document in the prompt is published: context distillation
  ([2209.15189](https://arxiv.org/abs/2209.15189)), GATES ([2602.20574](https://arxiv.org/abs/2602.20574)), prompt distillation ([2412.14964](https://arxiv.org/abs/2412.14964), opened [S]).
- Thinking mode teaching the no-thinking mode is published, on our model family ([2607.22629](https://arxiv.org/abs/2607.22629), opened [S]).
  Corrected 2026-12-22: it uses Qwen3-4B and 8B; Qwen3-1.7B is there only as the student of an 8B teacher.
- No paper found that screens a fast mode fact by fact and repairs the failing facts from the model's own sheet-reading thinking. About six searches, so not proof.
- So do not claim a new method. The project's own finding is the answer to one question: **when can a model's thinking mode repair its fast mode?**

| Case | Outcome | Run |
|---|---|---|
| Fault only in fast mode (planted) | its own thinking labels repair it, F 0.96 | 11 |
| Fault in both modes (planted) | own labels fail, F 0.03 | 14 |
| Fault in both modes, plus a written spec | repaired, F 0.93-0.97; blind re-test PASS | 15a, 16, 19 |
| Natural faults, fact missing in both modes, plus a sheet | partly repaired, 0% to 65.9% right | 20d |

  This keeps the planted and natural runs in one story, and every row is already measured. Limits: the planted runs filtered the labels with a
  checker and the natural run did not, and the planted rows are three run families, not one matched experiment.
- **An unused lead (post hoc) [S]:** on a few natural facts untouched thinking is good without a sheet while fast mode fails (calcium: 73% right on 20b's pool vs 0% fast on
  20d's questions; magnesium in the 20d screen: 16/20 vs 0/20). These are natural examples of row 1, the original idea. A test would need fresh facts chosen by a rule fixed beforehand.

### 3d. Process
- Good: freezing, independent rechecks, own mistakes filed openly, stop rules.
- To fix: caps and training length went unchecked for four runs. Before any freeze, print for each arm the share of cut answers and the number of passes over the data.
- To fix: too many files describe the current state, and they drift apart. The handover and the record stop before run 20d.
- To fix: adapters are not saved, so a new read of a repaired model means retraining. Save them.
- Four "before any data" timing sentences are wrong as written (20b, 21a, 21c / 22 v1, 22 v2). No sign that anything was read early [W].

## 4. Is what we have what we should have?
Mostly, with one gap that matters: **the comparison table is missing the rows a reader will ask for first.** Next, in this order:
1. **Fair reads of the untouched model, no training.** On 20d's 360 fresh questions and 22b's 96 notes: fast + sheet with room to write; fast + only the right row;
   thinking + sheet with a larger budget. Report % right, tokens and seconds. Write down beforehand what each outcome means:
   - Fast + right row as good as REVERT and as quick: a lookup is the better tool where the row can be found; the paper is then the question in 3c, not a tool.
   - Good only after writing working: the trade is time, and REVERT has its niche.
   - Still poor: REVERT has a strong case.
2. **One 20d retraining with adapters saved.** Then read thinking mode, neighbouring facts, and normal maths with room to answer.
3. **One arm with soft labels** (matching the teacher's probabilities, as in 2412.14964): the closest published rival.
4. **A second hybrid model**, or write every claim as "Qwen3-1.7B".

Step 1 should come before more GPU time on notes, because its result decides what the notes run has to beat.
Less urgent: the wrong-sheet arm (tramadol already acts as one: wrong labels gave wrong answers) and a no-screen arm (needed only if the screen is claimed as a contribution).
Stop: tuning the recipe on these facts, and new run families that do not fill one of the four gaps.

## 5. Proposed corrections (nothing applied; needs Fahan's yes)
Full list with old text, evidence and new text: `workflow/tasks/2026-12-21-full-audit/docs-1.md` (8 blockers, 24 major, 12 minor).
1. **One definition of REVERT, in one place** (`cross_mode_idea/CLAUDE.md:6-8`), used everywhere else:
   "1. Screen: quiz the fast mode with questions built from a fact sheet and list the facts it fails. 2. Label: the same model, thinking with the sheet in
   its prompt, answers new unlabelled questions on those facts. 3. Repair: retrain the fast mode on those answers. The checker filter and the
   fix-thinking-first step belong to runs 11-20c and were dropped in 20d."
   The letters can stay if the name becomes "Repair Errors Via Explicit Reasoning Traces": the errors are now found by quizzing, not in the traces.
2. **First-read files:** root `README.md:4-9`, root `CLAUDE.md:11`, `cross_mode_idea/CLAUDE.md:6-14, 33-40`: definition, limits R3, R4, R11, and where runs 20-22b are reported.
3. **`docs/paper_outline_pipeline.md`:** mark superseded (written for the old method); start a new outline around the table in 3c.
4. **`CLAUDE_HANDOVER.md`:** archive it and let `cross_mode_idea/CLAUDE.md` be the one state file.
5. **Claims:** `docs/reviewer_points_2026-12-21.md:42` (R5), `docs/explainer_examples.md:86, 95, 99` and Example 5 (R3, R11), `docs/novelty_mix_and_match_2026-12-19.md:35`.
6. **`docs/key_papers.md`:** add 2602.20574, 2412.14964, 2607.22629 at the top; 2601.19897, 2604.01951, 2608.11660, 2506.10943 below; correct line 35.
7. **New post hoc notes** in the 20d and 22 run folders for R6, R7 and R9.
8. **`Protect: read-only`** in run20, run20b, run20d and run21c: these done runs are not guarded today.
9. **`record/`:** add runs 20-22b, or say on page 1 that it stops at run 19.
10. **Research-only rule:** the lines listed in docs-1 section 7.

## 6. Points the reviewers pushed too far
- "27.5% other wrong shows the repair breaks things": script labels give 21.0%, and the untouched model 31.1%.
- "Run 22 is memorising": the same question across seeds shows no clear effect (+5.4 points [-12, 23]).
- "All natural faults are missing knowledge": not calcium, nor grams to milligrams.
- "20b and 20c show the idea fails": they were undertrained.

## 7. Not checked
- No model was run here; every point about a fair baseline is a gap, not a result.
- Headline numbers of runs 4-17 were not recomputed (the 2026-12-17 audit did about 150). Runs 12b and 15b were not re-examined for new flaws.
- Literature outside arXiv; the papers marked [W] in the researcher's report were not re-opened by the supervisor.
- Every sentence of the handover, the older surveys and the per-run PDFs. Kaggle's own version times.
