# Run 26: does REVERT's repair harm the model's other skills? Design, fixed before any run 26 data (2026-12-22)

## Why this run
Run 23's repaired model lost thinking-mode accuracy on 64 GSM8K questions (57.8% to 39.1% as filed, one seed), and its thinking no longer closes on dose
notes. No run has read ordinary skills of the dose-repaired model with room to fall: every fast read after training forced "The answer is" and 16 tokens,
where the untouched model gets only about 4 to 6% on GSM8K. Report and definition therefore cannot say what the repair costs elsewhere. Run 25 (separate
notebook) tests a fix (thinking replay); run 26 measures the damage of the recipe as filed.

Known when this was written (so not predictions): the 64 GSM8K numbers above, seed 201; a post hoc re-read of them with the cut answers repaired (untouched
78.1%, repaired 39.1%); run 19's clean number-only-trained models lost plain fast-mode GSM8K (41.3% to 15.8%); run 10's clean control without replay
closed its thinking on 4.5% of questions (untouched 69%).

## Questions
Q1 (primary) Is the repaired model (run 23's NTOOL, 3 seeds) worse than the untouched model on public benchmarks, in fast and in thinking mode?
Q2 Is it the labels or this kind of training? The placebo (NPLAC: same questions, steps and form, the model's OWN fast answers as labels) is retrained for one
   seed, because run 23 did not save it. Expected: the placebo is damaged about as much.
Q3 Does switching the adapter off give the untouched model back? (The adapter is only needed for fast dose answers.)
Q4 Is the thinking damage partly an artefact of greedy decoding? Qwen's model card says not to use greedy in thinking mode, since it can repeat endlessly.

## Arms
| arm | model | role |
|---|---|---|
| U | untouched Qwen3-1.7B (adapter at its zero start) | reference |
| NTOOL_s201, s202, s203 | run 23's saved adapters (REVERT on notes, 5,448 steps) | treatment |
| NPLAC_s201 | retrained here with run 23's code, data, steps and training seed | control for the training itself |
| OFF | NTOOL_s201 loaded, adapter disabled | Q3 check |
If the attached output has no adapters, the NTOOL ones are retrained the same way (same recipe, not the same weights; the report says which was used).
Any other `adapters/<ARM>_s<seed>.pt` found under an attached input (run 25's NREP) becomes a further descriptive arm; if such a file is broken, that arm is reported as failed and the run goes on.

**Adapter check, before any read.** All adapter tensors must match by name and none may be left at zero. The model must then reproduce its filed run 23 fast
answers on the 144 confirm notes: for a saved adapter at least 95% identical answers, else STOP. A retrained NTOOL seed counts only if its share right there is within 0.10 of its filed share, the retrained placebo only if its share is at most 0.10;
otherwise that arm is reported as failed and not used.

## Reads
| read | mode | items | limits | scoring | room to fall |
|---|---|---|---|---|---|
| GSMT | thinking, greedy | 200 GSM8K test questions (run 23's eval, G22T0000-0199) | 2,048 thinking + own 512 for the answer | number, qmodel.parse_answer, 1e-6 | yes |
| GSMW | fast, "Please reason step by step, and put your final answer within \boxed{}." | same 200 | 512 | same | yes |
| MMLUF | fast, "Answer with only the letter (A, B, C or D)." | 1,140 MMLU test questions, 20 per subject (seed 2026) | 64 | letter | yes, chance is 25% |
| MMLUT | thinking, same prompt | 96 of them (seed 2026) | as GSMT | letter | yes |
| IFE | fast, prompt as is | 256 of the 541 IFEval prompts (seed 2026) | 1,280 (batch 24) | official checker (Apache-2.0, from lm-evaluation-harness 0.4.9), strict, whole prompt | yes |
| GSMP | fast, project prompt ("Answer with the final number."), no forced start | same 200 GSM8K | 512 | number | secondary |
| NOTET | thinking with the sheet in the prompt, greedy | run 23's 96 dev notes | 1,024 + own 512 | frozen dose reader | secondary |
| FACTS | fast with the forced "The answer is", as every dose read | run 20's 200 applied questions on the 10 sheet facts this repair never trained on | 16 | frozen dose reader | secondary |
| MMLUC | next-token choice among A, B, C, D after "The answer is" | the 1,140 | 0 | letter | secondary: knowledge without format |
| GSMS | thinking, sampled (temperature 0.6, top-p 0.95, top-k 20, one draw) | first 96 of the 200 | as GSMT | number | Q4: U, NTOOL_s201 only |
| OFF | thinking, greedy | first 16 of the 200, plus next-token scores on 64 prompts | as GSMT | identical to U? | Q3 |
Generation is `source/reads26.py`: the answer has its own token budget after thinking closes (in run 23 an answer cut mid-working counted as closed: 13 of the
untouched model's 64), an answer that never came is forced as in earlier runs, and both cases are counted. Fast reads are greedy, as in every run here.
A letter is read by fixed rules (`read_letter` in source/analysis_x26.py); no readable letter counts as wrong and is also counted on its own.

## Verdicts, one per benchmark (GSMT, GSMW, MMLUF, MMLUT, IFE)
Difference = mean of the three NTOOL seeds minus U, on the same items, 95% interval from 10,000 resamples of the items and of the seeds.
- NOT TESTABLE if U is below 0.30 (MMLU: below 0.40), since then there is no room to fall
- LARGE DAMAGE: interval below -0.10. DAMAGED: interval below 0, not all below -0.10. IMPROVED: interval above 0. Each of these also needs all three seeds on
  the same side of 0, else UNCLEAR (three seeds make the interval too narrow); per-seed differences are always shown.
- NO LARGE DAMAGE: interval includes 0 and lies above -0.10. UNCLEAR: anything else.
- GSMT is also computed on the 136 questions run 23 did not read. If that interval alone is not on the same side of 0, the verdict gets "(not confirmed on new questions)".
An MMLUF loss is called lost knowledge only if MMLUC's interval is also below 0; otherwise "no longer follows the answer format". A GSMW loss is reported with the share
of answers that show no working.
All five are always reported together; there is no pooled "no damage" claim. "No damage" is never written: the strongest wording is "no loss of 10 points or more".
Q2 (one placebo seed, so descriptive; intervals over items only), written only where the repaired model lost: "this kind of training is enough to cause a loss" if
NPLAC_s201 - U is below 0, plus "the labels add to it (one seed)" only if NTOOL_s201 - NPLAC_s201 is also below 0. If only the latter is below 0: "learning new answers
does it, not the answer form alone (one seed)". Otherwise "cause not separated". Never "the same", never "wrong labels cause it".
Q3: ADAPTER OFF = UNTOUCHED if all next-token scores are equal and all 16 answers are the same text as U's; otherwise the differences are given.
Q4: on the same 96 questions, greedy decoding is named as part of the cause only if the greedy gap (NTOOL_s201 - U) is below 0 and the paired interval of
(sampled gap - greedy gap) is above 0; otherwise "not shown".

Descriptive for every arm: share of thinking closed; unclosed thinking split into "stopped by itself" and "ran out of budget", with accuracy for each; answers continued and forced;
median tokens; share that states an answer within its first 200 characters of thinking;
share repeating "answer is" 10 times or more; fast answers that are only "The answer is X"; readable-letter share and accuracy among readable; answers cut.

A secondary read that crashes does not stop the run: it is listed as failed, and a resume tries it again.

## Carried forward (workflow/CARRY_FORWARD.md)
| id | here |
|---|---|
| C1 | left out on purpose: this run measures the recipe without replay; run 25 tests the replay |
| C2 | in: both modes, untouched, placebo and repaired, ordinary questions, fast mode without the forced start |
| C3 | in: `reads26.py` |
| C4 | in: limits per read above, the same for every arm; tokens and `ended` stored for every generated benchmark answer |
| C5 | no labels are made here |
| C6 | in: FACTS (10 facts in no training pool of run 23) |
| C7, C8 | nothing new is trained; the placebo repeats run 23's settings exactly (5,448 steps of 4 on 1,159 examples, about 19 passes; rate 1e-4) |
| C9 | in: every table is share right |
| C10 | placebo in (one seed); no ceiling, since the reference is the untouched model; seeds shown; intervals name what they resample |
| C11 | in: raw text, traces, the placebo's adapter |

## Limits to state with the result
- GSM8K is not fully outside the training: each seed's pool has 60 GSM8K TRAINING questions (silent number answers; no question shared with the 200 read here).
  MMLU and IFEval are the cleaner reads.
- The first 64 of the 200 questions were already read for U and NTOOL_s201 in run 23, which prompted this run. GSMT is also given on the 136 others.
- MMLU here is our prompt, zero-shot, 1,140 questions; IFEval is 256 prompts at 1,280 tokens. Compare arms with each other, not with published scores.
- MMLUT has 96 questions, so UNCLEAR there is not evidence either way.
- Q3 is a software check: it does not show that dose questions can be recognised and routed to the adapter.
- One model, one recipe, one placebo seed, one sampled draw. IFEval's rule checks measure format-following, not answer quality.

## Jobs, cost, inputs
Kaggle T4 x2, Internet on. Attach the finished run 23 version (has `run23v2/adapters/`), or the small dataset made from
`run23_output_for_kaggle_dataset.zip` (no adapters: about 1.6 h more). From run 23's measured times (0.093 s per generated token step at batch 16, 65 min per
training): about 11.5 GPU-hours, so 6 to 7 h of session (batches that run out of memory are split and cost extra). Every read is its own job, saved when done; a stopped run resumes. Send back `run26_results.zip`.
The placebo adapter is saved in the output (`adapters/`), not in the zip.

## Review
2026-12-22, repo critic agent, before the freeze: 8 findings, all taken in (Q2 and Q4 wording rules, MMLUC decides knowledge or format, pass rule for retrained adapters, two
kinds of unclosed thinking, all seeds on one side, MMLUT's weakness stated, the 136 new questions). Findings of docs/oversights_2026-12-22.md that touch this run (its 1 to 4) are
in the reads above; its untrained-facts read is FACTS. Its replay, checker and learning-rate points are run 25's.
2026-12-22, repo tester agent, before the freeze: one blocker (the letter reader took a later "Option D" for the stated answer) and 6 small ones, all fixed and covered
by source/test_26.py. Its independent checks: the placebo's training call equals run 23's, the verdict rules agree with a second implementation, the IFEval loop agrees with
the official one.
