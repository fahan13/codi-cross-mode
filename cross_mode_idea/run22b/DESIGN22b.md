# Run 22b: the missing baselines and a held-out set (pre-registered 2026-12-21, before any run 22b data)

## 1. Why
An outside reviewer read the run 22 example (2026-12-21) and asked for what run 22 does not have:
- the cheap alternatives at inference: **fast mode with the sheet in its prompt** (no training) and **thinking mode with the
  sheet** (the likely accuracy ceiling), with their cost;
- **formats held out from every method**: in run 22 every arm trains on pool questions of all four formats (other numbers);
- wording that **no template produced**.
Fahan chose this run on 2026-12-21 (decision card "Write-up fixes + small run 22b"). Fahan also asked that time per answer
stand next to accuracy for every arm, in one table.

## 2. Held-out notes (frozen before any model read them: NOTES_FREEZE.txt)
96 free-written clinical notes (discharge lists, handoffs, pharmacist consults, patient messages, triage, med-rec text...),
12 per drug for run 22's 8 MME drugs, each one scheduled opioid regimen with distractor numbers, ending in a daily-MME question.
Written by a Claude worker that was shown only the three run 22 template patterns to avoid; checked by Claude (bank22b.check:
the fact detector finds the right drug in every note, gold apart from the confusion targets, no note equals a run 22 question).
Answer = daily opioid mg (fields of the note) x the frozen sheet's CDC 2022 factor (methadone 4.7, linear). No method trains on
a note. Limit: these are our notes, not real patient text (real notes, e.g. MIMIC, need credentialed access).

## 3. Arms (Qwen3-1.7B, run 22 v2's settings; nothing relabelled)
Inference only, untouched model:
- U: fast (the prefilled read every run uses)
- UFS: fast + the sheet in the prompt (run 20b's sheet-in-prompt preamble)
- UT: thinking, no sheet (THINK_MAX budget)
- UTS: thinking + the sheet in the prompt (= REVERT's teacher, pilot20d.tutor, greedy)
- SCRIPT_INF: the frozen run 22 script used as a calculator at inference (no model)
Trained, retrained exactly as run 22 v2 (same items, labels L22_s*, steps, LR, batch, seeds 201-203, training seeds):
- PLAC (own fast answers), SCRIPT (frozen script labels), TOOL = REVERT (teacher labels), ORACLE (true answers = a parser for every format)
Every arm is read on run 22's eval (32 per format; GSM8K 200 for fast arms) and on the 96 notes. Thinking arms read dose items
only. Every read is timed (seconds per question at the batch size used, same T4 type) and its output tokens counted. Every fast read
uses one batch size (THINK_BATCH, the size run 22 v2's trained arms were read at); thinking reads use THINK_BATCH too; the
batch is shown in the table.

## 4. Pre-registered verdicts (primary set = the 96 notes; cluster = note; bootstrap 4000, seed 2222)
- H1 REVERT vs placebo: REVERT CARRIES TO UNSEEN NOTES if difference >= 0.20 and 95% CI low > 0; DOES NOT CARRY if CI high <= 0.05;
  else UNCLEAR.
- H2 REVERT vs fast + sheet in prompt, checked in this order: BEATS if CI low > 0; FAST + SHEET BETTER if CI high < 0; MATCHES if
  CI inside [-0.10, +0.10]; else UNCLEAR. (Order fixed 2026-12-21 before data after the tester found the first wording overlapped:
  a CI clear of zero decides in either direction, so a small loss is not called a tie.)
- Descriptive, no pass rule: REVERT vs thinking + sheet (accuracy gap and time ratio), vs thinking, vs script labels, vs parser,
  script as a calculator; the same differences on run 22's new formats (secondary).
- Reproduction check (not a gate): each retrained arm's share on run 22's new formats within 0.05 of run 22 v2's.

## 5. Table and chart
One table: every arm x {run 22 new formats, format A, notes, GSM8K, seconds per answer on the notes, tokens per answer, share of
thinking reads that closed inside the budget}.
Trained arms' read cost is the fast mode's; their one-off training minutes (this run) and REVERT's labelling minutes (run 22 v2's
LABV jobs) are reported beside it.
Chart baselines_22b.png: accuracy (new formats, notes) and seconds per answer (log scale).

## 6. Cost and run
About 2-2.5 GPU-h (12 trained jobs ~7-8 min; 2 thinking reads of 224 items ~20 min each; fast reads minutes), about 1.5 h on
T4 x2. Input: the FINISHED run 22 v2 version. Does not touch run 20d.

## 7. Limits stated up front
One model; our notes (not real EHR); the notes keep run 22's 8 drugs and one regimen per note; thinking time depends on
budget and batch; MME is a risk measure, not a switching guide.
