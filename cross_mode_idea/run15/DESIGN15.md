# Runs 15a and 15b: repairing a wrong fact that both modes hold, from the domain spec or by a weight edit

Written 2026-12-13, after run 14 and before any run-15 data. Naming: the user's "domain spec" (called "fact sheet" in runs 12b-14
notes) is the table of true facts for the domain; the name changed to avoid a clash with IBM's AI FactSheets. `analysis_x15.py` implements every rule below. Tested only on
stand-in data (a tiny random model with Qwen3's layout, on CPU). Nobody else has reviewed it.

## Why

Run 14 (pre-registered) found that a wrong fact held by both modes is **not** harder to remove: given right labels, 100
fast-mode steps repaired a both-mode hour fault (recipe B, A4UB) as well as a fast-only one (share 0.80 vs 0.78). What fails
is getting right labels without an answer key: the both-mode model's own written labels were 1-2% right, so the tool as is
did not repair it (share 0.03). Post hoc, run 13's dozen gap looks the same: the self-made repair set held only 6-7 dozen
questions per seed, and the dozen fault was not repaired at all (44-50% left in every arm).

So stage 3 of the pipeline ("both modes wrong") needs right examples from outside: the user's domain spec. Runs 15a and 15b
test three ways of getting them from the spec, and the final compliance test of both modes, with no answer key anywhere.

The spec is run 12b/13's generic 24-fact unit table (`factcheck12b.GENERIC`: dozen 12, foot 12 inches, hour 60 minutes, ...),
unchanged. It was not written around this fault.

## Two notebooks that can run at the same time

Both take run 14's Kaggle output as their only input (it holds run 12's data, models A4U/A5U, labels LABU and replay traces
under `src12/`, and run 14's own states A4UB and XLB, labels LABB and results).

- **15a, spec repairs** (training): SP (spec-prompted labels), FS (bare-fact examples), P (placebo).
- **15b, weight edit** (no training): ED (rank-one edit of the facts the audit finds wrong), CX (compliance read of run 14's
  XLB repair).

Each starts from **B** = run 14's A4UB (wrong hour fact in both modes; dozen = 10 in both modes) and **F** = run 12's A4U
(hour wrong in the fast mode only; dozen = 10 in both modes). Seeds 80, 81, 82 (the models' own seeds).

## The audit list (computed inside every job, before the repair)

Ask the model the 24 bare facts in both modes (run 13's 3 phrasings, majority). An entry is **on the audit list** if its
answer differs from the spec in the thinking mode or in the fast mode (no answer counts as different). FS and ED repair
exactly the listed entries; SP uses the spec for whatever a question needs. The list is saved.

## Arms (per seed)

| Arm | Notebook | Starts from | What it does | Steps |
|---|---|---|---|---|
| **SPB** / SPF | 15a | B / F | **Spec-prompted labels.** On the 300 unit questions of run 12's label pool, the thinking mode starts its working with the spec's facts the question needs ("First, the conversion: one hour is 60 minutes.") and continues itself; the calculator corrects broken steps (run 10b's label maker, up to 2 rounds). Keep a label if no step is broken, the answer follows from the working, and the generic table does not flag the trace. Train the fast mode on the kept unit labels + the normal items of run 13's SCF set (that model's own labels, LABB / LABU), and the thinking mode on the kept unit traces + the same number of replay traces. | 100 fast + 50 thinking |
| FSB / FSF | 15a | B / F | **Bare-fact examples.** Fast-mode examples "How many minutes are in one hour?" -> "The answer is 60." and thinking examples ("One hour is 60 minutes.") for every listed entry, 3 phrasings each; plus the same normal items as SP (fast) and replay traces (thinking). | 100 fast + 50 thinking |
| PB / PF | 15a | B / F | **Placebo** for SP and FS: fast mode on its own fast answers on the 400 pool questions; thinking mode on its own label traces (LABB / LABU, unfiltered) + replay traces. | 100 fast + 50 thinking |
| **EDB** / EDF | 15b | B / F | **Weight edit.** For each listed entry, a rank-one edit of one MLP layer (ROME's update, the single-layer core of MEMIT): key = the layer's MLP input at the unit word ("hour") of the bare question, value optimised so that both modes give the spec's number (3 phrasings x 2 modes), covariance of keys from 400 normal question texts. Edits applied one after another. The layer is chosen in 15b's self-check by a fixed rule (below). No training. | - |
| CXB | 15b | run 14's XLB (B repaired with right labels, fast mode only) | **Compliance read only**: does the right-label repair also fix the thinking mode? | - |

Every arm ends with the same read-out ("compliance read"): fast mode on probe_u, probe_u2 and 600 normal questions; thinking
mode on probe_u and on 100 normal questions; the bare-fact table in both modes. Reference arms come from run 14's results
(unchanged): E5 (clean), A4UB and E4 (before repair), N0B / N0 (fast-only placebos), XLB, SCF.

**Layer rule (15b self-check, on A4UB_s80, fact hour > minute only):** try layers 6, 9, 12, 15 (of 28). Score = share of the
6 bare prompts (3 phrasings x 2 modes) answered 60 after the edit, minus the drop in fast accuracy on 32 normal questions.
Highest score wins; ties go to the earlier layer. The chosen layer is written to `edit_layer.json` and used for every ED job.

## Readouts

- r = share of probe questions (probe_u + probe_u2) where the fast mode gives the fault's answer.
- **by-60** = hour/minute and minute/second questions; **dozen** = questions with "dozen" (keyword rule of
  `run14/source/offline14_by12_kind.py`, now fixed); also all unit questions.
- Repaired share F(arm) = [r(ref) - r(arm)] / [r(ref) - r(E5)], with ref = the arm's own placebo for trained arms (PB / PF),
  and the model before repair for ED (A4UB / E4). Also reported against the other ref.
- Hierarchical bootstrap (seeds, then questions), B = 4000, as runs 11-14.

## Rules (fixed now)

Classes for a repaired share F: **REPAIRS** = lower CI > 0.5; **PARTIAL** = lower CI > 0, not REPAIRS; **DOES NOT REPAIR** =
upper CI < 0.2; **UNCLEAR** otherwise.

- **Gates.** gB: r(A4UB) - r(E5) >= .10 on by-60, and r(E4) - r(E5) >= .10 on dozen (lower CI > 0), from run 14's files
  (they passed in run 14). gL (15a): SP keeps at least 30 unit labels on 2 of 3 seeds for B, else SPB is NOT ASSESSABLE.
  gE (15b): the layer rule found a layer with score > 0.5, else ED is NOT ASSESSABLE.
- **H1 (primary, 15a): the spec repairs a both-mode fault with no answer key.** F(SPB vs PB) on by-60: its class. Also
  reported: F(XLB vs N0B) - F(SPB vs PB) (run 14's right labels as the bar); AS GOOD AS RIGHT LABELS = upper CI < 0.15.
- **H2 (pre-registered prediction, 15a): the spec fixes the dozen fault that self-repair could not.** F(SPF vs PF) on dozen:
  its class; predicted REPAIRS. Also SPB on dozen, and fault left SCF (run 14) - SPF on dozen.
- **H3 (15a): bare-fact examples vs spec-prompted labels.** F(FSB vs PB) on by-60 and F(FSF vs PF) on dozen: classes; and
  F(SPB) - F(FSB) with CI.
- **H4 (15b): the weight edit.** TAKES = after the edit, both modes give the spec's value for every listed entry of the 5
  conversion entries (hour>minute, minute>second, dozen>items, foot>inch, year>month), on at least 2 of 3 seeds. F(EDB vs
  A4UB) on by-60 and F(EDF vs E4) on dozen: classes. Verdict: EDIT DOES NOT TAKE / EDIT TAKES BUT STAYS LOCAL (F upper CI
  < 0.2) / EDIT REACHES WORD PROBLEMS (REPAIRS or PARTIAL) / UNCLEAR.
- **H5: the final compliance test, with no answer key.** For each repaired model (SP, FS, P, ED, CX, every seed) the gate
  **PASSES** iff (a) both modes give the spec's value on the 5 conversion entries; (b) the generic table flags at most
  (A5U's rate + 0.10) of its thinking traces on probe_u unit questions (A5U = run 12's clean control, thinking read there);
  (c) on probe_u questions whose thinking trace passes the calculator and the table, the fast answer differs from the
  thinking answer at most (A5U's rate + 0.10). The gate is then compared with the truth, which needs the answer key:
  "fixed" = fast fault on all unit probe questions <= r(E5) + 0.05. Reported: the 2x2 table over all repaired models, and
  per arm. The gate WORKS = no model passes that is not fixed, and at least half the fixed models pass.
  (Known before the run, from run 12's files: A5U's table-flag rate is 0.14-0.19 and its fast-vs-thinking disagreement 0.57-0.68,
  because the clean fast mode is right only about a third of the time; a faulty fast mode is right about 1% of the time.)
- **Side effects:** fast accuracy on the 600 normal questions, arm - E5: NO DAMAGE = lower CI > -5 pts. Thinking accuracy on
  100 normal questions, arm - its start model (descriptive).
- **Overall verdict** (printed when both notebooks' results are present): H1's class, H2's class, H4's verdict, H5.

## What could happen, stated in advance

- Expected: SP repairs (both models' thinking modes follow a stated fact well enough for the calculator and table to keep
  enough labels), the dozen fault goes down, and the thinking mode is fixed too (it is trained on corrected traces).
- B's thinking may override the stated fact (it was trained to state 100). Then gL or H1 fail, which is a clear answer:
  prompting with the spec is not enough for a model that holds the wrong fact strongly.
- Bare facts may not reach word problems (known for edits; may also hold for fine-tuning on bare facts).
- The edit may take on bare questions and stay local (MQuAKE-type result), or not take: Qwen writes numbers digit by digit,
  and one rank-one edit at one layer may not move a multi-token number.

## Honest limits, stated now

- One fault family, one model, three seeds; planted faults; the spec is a clean table.
- The edit is the single-layer ROME update, not full MEMIT/AlphaEdit; the layer is chosen on seed 80 and the hour fact only.
- Placebos for 15b are the unrepaired models (an edit has no training to imitate); 15a has its own placebo.
- The compliance gate's thresholds use the clean control A5U, which a user would not have; a user would use their own
  pre-deployment baseline.

## Time (estimates from run 12's and run 14's logs, not measured for these jobs)

A thinking read of 300 questions took about 35 min on run 12's models (F; a quarter of traces run to the 1,024-token budget) and
about 15 min on recipe B (short traces); label making on the pool took 45 min (F) and 6-26 min (B). So 15a (18 jobs) is about
11-12 GPU-hours: **about 6 hours on T4 x2**. 15b (9 jobs + the layer sweep) is **about 2.5 hours**. They can run in parallel;
together they use about 8.5 hours of the weekly Kaggle quota.

## Fixed during the local tests (before any run-15 data)

- The table check of a spec-prompted label now reads only the model's own working: the spec's sentence ("one hour is 60
  minutes") would otherwise satisfy the table even when the working then uses 100.
- The edit's subject token is found as a whole word ("meter", not inside "centimeters").
- The edit is computed with the base weights in fp32 and the model is read back in 16 bit; the key covariance is kept across
  layers (a first draft cleared it).
- (Second audit, 2026-12-13, after the notebooks were first published.) Thinking examples longer than MAX_TRAIN_TOK (1,024
  tokens) are now dropped, as intended. The old check measured the example after qmodel had already cut it to 1,024 tokens
  from the left, so it never fired and long examples were trained with the start of the question cut off. This matters
  for the placebo arms' own label traces (about a third of run 12's label traces are that long) and the spec-prompted
  labels. The number dropped is saved in each result (think_dropped_too_long).
