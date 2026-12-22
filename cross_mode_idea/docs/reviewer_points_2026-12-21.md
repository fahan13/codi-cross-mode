# Outside reviewer's points (2026-12-21): what we have, what to change, what run 22b adds

Notes for the write-up and talk: each point lists the facts, the filed file they come from, and what changes.
Numbers only from filed files. Fahan writes the report and slide prose; this file gives facts, tables and outlines only.
"22b" = run 22b, frozen 2026-12-21 (run22b/DESIGN22b.md), DONE 2026-12-21 (run22b/report_x22b.txt, rechecked). On the 96
held-out notes: REVERT 0.19, placebo 0.03 (H1 UNCLEAR: +0.16 [0.10, 0.22], bar 0.20), fast + sheet 0.01 (H2 REVERT BEATS
FAST + SHEET: +0.18 [0.13, 0.24]), thinking 0.02, thinking + sheet 0.55, script labels 0.06, parser 0.25. Seconds per answer:
REVERT 0.07, fast + sheet 0.28, thinking + sheet 8.3 (119x REVERT). On run 22's new formats thinking + sheet 0.88 vs REVERT 0.53.

**Correction 2026-12-21 (post hoc, run20d/offline_sheet_prompt_cut.txt):** the fast + sheet answers were capped at 16 tokens and many were cut
while explaining, before a number: 45/96 notes (22b), 126/128 run 22 questions, 852/1020 in 20d, 548/660 in 20b. So "REVERT beats
fast + sheet" holds only under that cap; do not write that the sheet in the prompt does not help until a longer read exists.
**Update 2026-12-22 (run 24, the longer read):** whole sheet with working 21.9% on the 96 notes against REVERT 19.1% (UNCLEAR); only the right line with working 45.8%.
REVERT's advantage over the sheet in the prompt is speed. What may be said: revert_definition.md.

## 1. Missing baselines: sheet in the prompt at inference (fast, and thinking)
- Have: fast + sheet in prompt (SP) on run 20b's questions: pooled F 0.28 vs REVERT 0.55. Recovery +0.014 vs REVERT +0.307
  (run20b/report_x20b.txt lines 8, 11). On 21c's old 150-step training: SP 9.4% right on faulty facts vs REVERT 35.2% (run21c).
- Have: thinking + sheet = REVERT's own teacher. Its labels were right on 202/220 = 0.918 (run 20d pilot, report_x20dp.txt).
  On run 22's formats, kept labels right: A 151/151, Q 160/160, W 150/151, C 110/148 (run22/report_x22.txt).
  So the teacher is the accuracy ceiling REVERT copies, and it is slow (point 9).
- Filled by 22b, with the 16-token cut above: fast + sheet, thinking, and thinking + sheet, all read on the SAME run 22 questions and on 96 new notes,
  with seconds per answer. Pre-registered H2: REVERT vs fast + sheet on the notes.

## 2. Related work to cite (links opened 2026-12-21; all four arXiv records checked: title, authors, year match, DOIs 10.48550/arXiv.* resolve)
| Paper | What it does | How REVERT differs |
|---|---|---|
| Learning by Distilling Context, Snell, Klein, Zhong 2022, [2209.15189](https://www.alphaxiv.org/abs/2209.15189) | Same model: the teacher sees instructions + task and writes a scratch-pad and answer; the student learns the answer from the task alone | Our "sheet in the teacher's prompt, fast mode learns without it" is context distillation. The added parts: a fault audit picks WHICH facts to fix, and a pre-registered placebo + script + parser comparison |
| Distilling System 2 into System 1, Yu et al. 2024, [2407.06023](https://www.alphaxiv.org/abs/2407.06023) | System 2 outputs on unlabeled inputs, kept by self-consistency (majority vote), train the direct-answer mode | Same structure as our repair (docs/filtered_self_training_related_work.md). Ours targets audited faults of one model's fast mode. Vote was tested: +0.054 precision, below our 0.10 bar (pilot) |
| STaR, Zelikman et al. 2022, [2203.14465](https://www.alphaxiv.org/abs/2203.14465) | Keeps rationales that reach the known right answer; fine-tunes; repeats | STaR needs gold answers. REVERT's labels need none (the sheet + the teacher), and the parser arm (gold for every item) is STaR-like supervision as an upper bound |
| GATES: Self-Distillation under Privileged Context with Consensus Gating, Stein, Huang, Goldstein 2026, [2602.20574](https://www.alphaxiv.org/abs/2602.20574) | Closest prior art: self-distillation where the teacher has privileged context, with consensus gating | Read 2026-12-21: the teacher sees a document, the student does not; learns only where at least 4 of 8 teacher answers agree; full traces, 46 -> 62% in domain. Ours: final answers only, a fast mode, facts picked by a screen, and a vote that added +0.054 label precision |
- Change: do not claim "the fast mode learning from the thinking mode" as new. The training steps are published. The claim is the
  experiment and the answer to "when can thinking mode repair fast mode?" (revert_definition.md), with placebo and script controls.

## 3. Make the audit the headline, and define "10 of 11"
- Truth used in run 21a = the run 20 screen's fast-faulty list (11 of 18 facts). The written-mode audit W: recall 10/11,
  precision 0.625 (16 flagged). Flagging all 18 facts gets recall 11/11, precision 0.611. The old bare quiz: recall 2/11,
  precision 1.0 (run21a/report_x21a.txt lines 2-10).
- So the written-mode audit is about as good as flagging everything: do NOT present "10 of 11" as the audit result.
- The audit that works is the run 20 screen itself: the fast mode quizzed directly with applied questions, a pre-registered
  binomial rule per fact (p < 0.05/18), 11/18 fast-faulty, 2 bare + 9 misuse (run20/report; run20-dose-screen notes).
- Post hoc only (offline_21a_truth_definition.txt): with truth = "untouched fast right share < 0.5", W precision 0.875.
  Label it post hoc if used.
- Outline: audit = screen (finds faults; needs a sheet and template questions whose right answer is computed from it, no human labels); repair = REVERT (fixes them); the thinking read = optional evidence.

## 4. Seeds and "cherry-picked" worry
- Run 22 v2: 3 seeds (201-203), the same seeds and steps for every trained arm. REVERT per seed on new formats 0.58 / 0.63 / 0.51;
  script 0.35 / 0.33 / 0.33; placebo 0.06 / 0.06 / 0.03 (run22/report_x22.txt). The verdict rule was frozen before data
  (DESIGN22.md; re-freeze DESIGN22_v2.md, hash be6f3bca...).
- Show: per-seed dots on the chart, the CI (+0.233 [0.149, 0.313]), and the freeze date.
- Also show the failures beside it: 20b REPAIR FAILS (F 0.55 vs 0.60), 20c REPAIR FAILS, 21c SCRIPT BETTER at 150 steps.

## 5. "Untouched 0%" is it the format?
- Untouched answers on run 22: all 128 eval answers had a number. On format A, 21/32 gave the mg dose as the MME. So it is wrong
  values, not a failure to answer (checked from the raw rows, 2026-12-21). Placebo, trained on its own answers in the same
  read format, gets 0.05: the read format alone does not explain the gap.
- 22b: thinking without the sheet gets 0.02 of the notes right, so the model does not know the factors when it can think.

## 6. The script at 34% looks like a strawman
- True: the script was written for format A and fails by design on Q/W/C (pool: A 192/192, Q 35, W 0, C 26 right).
- Change: main comparisons = REVERT vs placebo (+0.521) and vs the parser for every format (0.708 vs 0.573: the parser still wins).
  The script row stays as "what a quick script gives on wordings it was not written for".
- 22b added: the script used directly as a calculator (no model) on the notes.

## 7. Leakage: formats held out from every method; templated "messy" wording
- True for run 22: every arm trains on pool questions in all four formats (other numbers). The 4 formats are our templates.
- 22b added: 96 free-written notes, 12 per drug, frozen before any model read them (run22b/NOTES_FREEZE.txt). No method trains on
  them. Tester: no note text, id or 8-word run in any training pool; golds 96/96 recomputed. Pre-registered H1 = REVERT vs placebo on them.
- Limit to state: the notes are written by a Claude worker, not real patient text. MIMIC needs credentialed access (not done).

## 8. Teacher accuracy, filtering, side effects
- Teacher accuracy: pilot 0.918 (202/220). Run 22 per format: about 99% on A/Q/W, 74% kept-right on C (110/148). 4-vote:
  +0.054; checker filter: +0.038, both below their bars, so no filter (pilot report).
- Side effects (fast read, 16 tokens, "The answer is"): GSM8K untouched 0.055, placebo 0.045, script 0.103, REVERT 0.128,
  parser 0.123 (run 22). In 20b: other sheet facts right share REVERT 0.337 vs untouched 0.274. No drop seen, but the test has almost no room to show one,
  and thinking mode was not read after the repair (read in run 23, 2026-12-22: the repair damages it; ../run23/recheck_from_raw_files.txt). The low GSM8K
  numbers are from the 16-token read, not the model's real GSM8K level.

## 9. Cost: the thinking + sheet route is slow, and REVERT moves the cost to training
- Have: run 20d screen on Kaggle T4 x2: the same 138 questions took FAST 0.2 min and THINK 12.6 min (Kaggle log of 20d
  attempt 1, lines 45 and 47; uploaded log in project files). That is about 60x, but at different batch sizes and budgets.
- REVERT's one-off costs in run 22 v2 (one T4 per job, results/*.json 'minutes'): labelling 30.5 / 30.7 / 32.5 min per seed
  (includes the placebo's pool read); training + reading each trained arm ~7 min. 22b reports both beside the table.
- 22b measured it (REVERT 0.07 s, thinking + sheet 8.3 s per note, 119x; thinking capped at 1,024 tokens): seconds and tokens per answer for every arm, every fast read at one batch size, in one table.
- Fahan: show this as a plus for REVERT in report and talk (2026-12-21).

## 10. Clinical framing
- MME is a risk measure (dose level for risk review), not a switching or conversion guide. Do not say "dose conversion".
- Methadone: the sheet uses the CDC 2022 factor 4.7 (linear). CDC 2016 tiers (4/8/10/12) are kept only as "stale" targets
  (run20/DESIGN20.md row 35).
- Fentanyl patch: factor 2.4 per mcg/hr. In runs 20/20b it is on the sheet; run 22 leaves it out (no oral mg dose: DESIGN22.md line 14).
- Buprenorphine: not on our sheet; MedCalc rows that mention it are flagged as off-sheet (DESIGN20.md line 96). Why: CDC's
  implementation guide for the 2022 guideline, MME caution 6: "Buprenorphine products approved for the treatment of pain are
  not included in the table", because of their partial mu-receptor agonist activity and ceiling effects; caution 7: the
  factors "should not be applied to dosage decisions related to the management of opioid use disorder"
  ([fhir.org/guides/cdc/opioid-cds/2022.1.1](https://fhir.org/guides/cdc/opioid-cds/2022.1.1/index.html#morphine-milligram-equivalent-mme-calculation-cautions), opened 2026-12-21).
  The same page lists methadone 4.7 and fentanyl transdermal 2.4 (mcg/hr), matching our sheet. Not checked: the same words in
  the MMWR text itself (cdc.gov's full text did not load whole here); cite the MMWR table after reading it.
- Say "far less expert labelling" (a one-page sheet), not "no expert labelling".

## 11. A second model or domain
- Not done: one model (Qwen3-1.7B), and one pack type (dose and unit facts). Run 20d tested 6 fresh facts (5 steroid
  prednisone-equivalents, cortisol) on the same model: 65.9% right. State it as a limit.

## What changes where
- Abstract/intro: the audit (run 20 screen) + the repair, not "the thinking mode reads the fast mode's faults".
- Results table: REVERT vs placebo, vs the parser, vs fast + sheet, vs thinking + sheet, with seconds per answer (22b).
- Limits: our templates and our notes, one model, no clinical claim.
