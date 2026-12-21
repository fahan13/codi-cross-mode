# Run 23 — close REVERT's gap to thinking + sheet on free-written notes, at fast-mode cost (pre-registered)

Written 2026-12-21, before any model read the run 23 notes (NOTES_FREEZE.txt, 14:54Z).

## 1. Why
Run 22b on 96 free-written dose notes: REVERT (fast mode trained on thinking-mode labels) 0.19 right at 0.07 s per answer;
REVERT's own teacher, thinking + sheet in the prompt, 0.55 at 8.3 s (119x slower). Even the fast mode trained on TRUE answers
for run 22's four templates reached only 0.25, so the gap is mostly what the fast mode was trained on (4 templates), not label
quality. Fahan's goal: get the silent fast mode (no scratchpad: a fast mode that writes working is a written-mode variant)
as close as possible to thinking + sheet while it keeps fast-mode cost. Plan: let the teacher label ~1,600 varied notes once,
train the fast mode on them, and read every method on a fresh frozen confirm set. Prior art for the recipe: context
distillation (Snell et al. 2022, arXiv 2209.15189), distilling System 2 into System 1 (Yu et al. 2024, 2407.06023),
distilling step-by-step (Hsieh et al. 2023, 2305.02301). What is ours: the teacher is the same model's written mode plus a
domain sheet, and the use is audit-and-repair of the fast mode's own faults.

## 2. Notes (frozen, NOTES_FREEZE.txt)
- TRAINING: 1,600 notes (200 per drug, 25 styles), made by randomized template/fragment generators. Gold answers are used only
  by the ORACLE arm and to score label accuracy; REVERT never sees them.
- CONFIRM (primary read): 144 hand-written notes (18 per drug, 18 per style), 4 styles held out of training. Read once, by this
  notebook; nothing is picked on it.
- DEV: run 22b's 96 notes (already read in run 22b). Used only for the capacity gate and as a secondary read.
- Answer = daily opioid mg (mg per unit x units per dose x doses per day) x the frozen CDC 2022 factor, computed in code.
  Scoring = run 20's frozen reader (analysis_x20.classify, "right").

## 3. Arms (Qwen3-1.7B, same LoRA settings as runs 20b-22b; seeds 201-203)
Inference on the untouched model (no training):
- U: fast mode. UFS: fast mode with the sheet in the prompt. UTS: thinking + sheet in the prompt (REVERT's teacher, budget 1024,
  greedy), read on the confirm set only (its dev value is run 22b's).
Trained fast arms (prefilled "The answer is", no working), each from the untouched model:
- V2TOOL: REVERT exactly as run 22 v2 (v2 pool and labels, 899 steps) = the "before" point.
- NTOOL: REVERT on notes. Training set = the KEPT training notes with the teacher's label + the v2 pool with v2's teacher labels.
  KEEP rule (fixed now): the teacher's thinking closed inside the budget AND its answer parsed. No checker filter, no gold.
- NPLAC: placebo on notes. Same kept notes as NTOOL (minus any whose untouched fast answer does not parse); labels = the
  untouched fast mode's own answers (v2 pool: v2's placebo labels).
- NORACLE: ceiling. All 1,600 training notes + the v2 pool, true answers (a perfect parser for every note).
All notes arms train 2400 steps (the 20d pilot's pick), batch 4, lr 1e-4. Labels are made once (job LAB23, split into two
shards) and reused by the 3 seeds.

## 4. Capacity gate (automatic)
NORACLE seed 201 runs first. If its share right on the DEV notes is <= 0.30, a 1.7B fast mode cannot learn this silently even
from perfect labels: CAPACITY STOP. The teacher labelling (LAB23a/b) and the remaining notes arms are skipped (written as
skipped; FORCE_GATE in config overrides, logged). U, UFS, UTS and V2TOOL still run (cheap; they make the cost chart).
The gate is lenient on purpose: 95 of 96 dev regimens also occur in the training notes.

## 5. Verdicts (confirm set; share right averaged over seeds per note; 95% CI = bootstrap over notes, B 4000, seed 2323)
- H1 (does training on notes help?), d = NTOOL - V2TOOL:
  NARROWS THE GAP if d >= 0.10 and CI low > 0; NO GAIN if CI high <= 0.05; else UNCLEAR.
- H2 (how close to thinking + sheet?), g = UTS - NTOOL, closed share c = (NTOOL - V2TOOL) / (UTS - V2TOOL). In this order:
  BEATS THINKING + SHEET if CI high of g < 0; MATCHES if CI of g within [-0.10, 0.10]; COMES CLOSE if c >= 0.5 and CI high of
  g <= 0.15; else GAP REMAINS (g and c reported).
- H3 (are the teacher's labels the reason, not more training?), NTOOL - NPLAC:
  LABELS CARRY if >= 0.20 and CI low > 0; NO if CI high <= 0.05; else UNCLEAR.
- Damage (descriptive): GSM8K fast-mode share, NTOOL vs U (no damage if not more than 0.02 below).
- Not assessable if fewer than 2 seeds of NTOOL, or the gate stopped the run.

## 6. The one chart and table
Share right on the confirm notes (y) against seconds per answer on a T4 (x, log scale), one point per method, 95% CI bars.
One-off costs beside it: the teacher's labelling minutes for 1,600 notes and training minutes per arm; break-even = labelling
seconds / (UTS seconds per answer - NTOOL seconds per answer) answers. Table: confirm, held-out styles, shared styles, dev,
run 22 new formats (Q+W+C), GSM8K, seconds and tokens per answer, per seed. Label accuracy: share of kept notes, kept labels'
precision against the true answers, placebo labels' precision.

## 7. Limits (to be said with the result)
Notes are Claude-written (not real patient text); training notes come from generators (some sentence repeats); 131 of 144
confirm regimens also occur in training (standard doses repeat) and 14 confirm notes share an 8-word run with a training note;
one model; the teacher is right on only part of the notes, so REVERT on notes is bounded by its labels; UTS is greedy at
budget 1024; timing is at batch 16 on one T4.

## 8. Run
Attach the FINISHED run 22b version (its items, v2 labels and results are reused). T4 x2, Internet ON. ~7.5-8 GPU-h, ~4-4.5 h
wall (estimate from run 22b's timings: each teacher shard ~115 min). A CAPACITY STOP ends it after ~1 h, on purpose.
