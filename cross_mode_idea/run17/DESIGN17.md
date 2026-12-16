# Run 17 (G1): the frozen REVERT tool on the three known faults, with fresh training seeds

Written 2026-12-16, after run 16 and before any run-17 data. Fahan agreed to the council's plan (`docs/next_steps_2026-12-16.md`,
step 1) the same day. `analysis_x17.py` implements every rule below. Tested only on stand-in data (a tiny random model with
Qwen3's layout, on CPU). Nobody else has reviewed it.

## Why

Runs 11-16 showed each part of the pipeline in its own notebook, with recipes partly chosen after seeing data (run 16's step 1
was picked from run 15a's post hoc result). Before any blind test (G3, step 2 of the plan), the parts must become **one tool with
one code path**, frozen, driven only by a domain spec file, and shown to reproduce the earlier results on fresh training seeds.
This run is that check. It is a pilot for G3, **not** evidence that the tool is general: the three faults here shaped the code.

## The tool (`source/revert.py`)

Input: a hybrid model, a **domain spec file** (`spec_units24.json`: the generic 24-entry everyday unit table of runs 12b-16, written
to a file; the self-check confirms it is identical), and a pool of 400 domain questions **without answers**. No answer key is used.

1. **Audit.** Both modes answer every spec fact (3 phrasings each, majority; run 14's bare-fact read). A = facts either mode gets
   wrong; A_w = facts the written (thinking) mode gets wrong.
2. **Route.** If A_w is not empty, the model cannot make right examples for those facts itself: **two-step** (step 1, then step 2).
   Otherwise **self-repair** (step 2 only).
3. **Step 1: the spec repairs the written mode.** Run 15a's FS recipe unchanged: bare-fact examples of every fact in A (3 phrasings,
   both modes), the normal questions of the SCF set of the model's own labels (fast mode), as many replayed correct thinking traces
   as fact examples; 100 fast + 50 thinking steps, lr 1e-4.
4. **Step 2: the written mode repairs the fast mode.** Run 16's TS recipe unchanged: the written mode labels the pool (run 10b's
   label maker; the calculator corrects broken steps, 2 rounds), run 13's SCF filter (locked calculator `arith2.py` + the spec's
   table), the fast mode is retrained on the kept questions, 100 steps, lr 1e-4.
5. **Gate G17** (below).

Training seeds are new: step 1 uses 1000 x seed + 61, step 2 uses 1000 x seed + 62 (runs 15a/16 used +32 and +18).
The spec's own sentence is never a training target, so the "spec line" problem of run 15a (SP arm) does not arise.

## Cases (the tool does not know which fault a model has)

| Case | Start model (planted earlier, reused) | Fault | Seeds | Questions (pool / probes / normal) |
|---|---|---|---|---|
| **P** | run 10b's A4P | decimal slip (x% read as x/10), fast mode only | 70, 71, 72 | run 10b's: 300 percentage + 100 normal / probe_p 200 + probe_p2 600 / 100 + 500 |
| **F** | run 12's A4U | hour = 100 min in the fast mode only; dozen = 10 in both modes | 80, 81, 82 | run 12's: 300 unit + 100 normal / probe_u 200 + probe_u2 400 / 100 + 500 |
| **B** | run 14's A4UB | hour and dozen wrong in both modes | 80, 81, 82 | as F |

"Fresh seeds" means fresh **training** seeds for every step of the repair; the planted models and the question sets are the same
as before (planting is not the method under test; re-planting would cost about 4 GPU-hours).

**Labels reused, disclosed:** where the route is self-repair, step 2 labels with the start model, which is exactly what run 10b's
label job did on the same model with the same code (greedy decoding), so the saved labels (`LABP`) are used instead of a
40-minute rerun. Step 1's normal questions likewise come from the start model's own saved labels (`LABU`, `LABB`, `LABP`). After
step 1 the model has changed, so step 2's labels are always made fresh.

## Jobs (24)

| Job | What | Read-out |
|---|---|---|
| **TB, TF** (x 3 seeds) | the tool | full: fast mode on probes + 600 normal, thinking mode on probe_u + 100 normal, spec facts both modes |
| **TP** (x 3) | the tool | full, on P's sets |
| **LB, LF, LP** (x 3) | step 2 again from the same post-step-1 model, same kept set, **lr 2e-5** | fast mode only |
| **N0P** (x 3) | P placebo: the fast mode retrained on its own fast answers (run 11's N0), 100 steps | full |
| **E5P** (x 3) | P clean control: run 10b's A5P, read only | full |

References already in the inputs: E5 (clean, run 14), PB / PF (placebo, run 15a), as in run 16.

## Readouts (as runs 11-16)

- Fault rate r = share of probe questions (both probe sets) where the fast mode gives the fault's answer. Kinds on U: **by-60**
  (hour/minute, minute/second), **dozen**, all unit. On P: all probe questions.
- Repaired share F(arm vs ref) = [r(ref) - r(arm)] / [r(ref) - r(clean)]; clean = E5 (U) or E5P (P). Hierarchical bootstrap
  (seeds, then questions), B = 4000. Classes: **REPAIRS** lower CI > 0.5; **PARTIAL** lower CI > 0; **DOES NOT REPAIR** upper
  CI < 0.2; **UNCLEAR** otherwise.
- Right-answer recovery = [right(arm) - right(ref)] / [right(clean) - right(ref)] on the fault's questions (the accuracy cost).

## Rules (fixed now)

- **H1 (primary): the frozen tool repairs every known fault.** Four tests, each predicted **REPAIRS**:
  P: F(TP vs N0P); B hour: F(TB vs PB, by-60); B dozen: F(TB vs PB, dozen); F hour: F(TF vs PF, by-60).
  **G1 PASS** iff all four are REPAIRS; otherwise **G1 FAIL** (each test's class printed).
  Secondary: F dozen F(TF vs PF, dozen), predicted PARTIAL or better (run 16 got 0.65 UNCLEAR because step 1 failed on one seed);
  all unit on B and F.
- **H2: the router.** Predicted routes: B two-step, F two-step (the written mode says dozen = 10), P self-repair (no spec fact wrong)
  on every seed: **ROUTER AS PREDICTED** or **NOT AS PREDICTED**. Printed first, since it decides what ran.
- **H3: right answers.** Right-answer recovery of T and L arms with CI, descriptive.
- **H4: the learning rate for G3.** **USE THE LOW LR IN G3** iff (i) all four primary tests are REPAIRS with the L arms, (ii) the
  mean right-answer recovery over LB, LF, LP is at least that of TB, TF, TP, and (iii) no damage (H5 rule) for LB, LF, LP.
  Otherwise **KEEP LR 1e-4 IN G3**.
- **H5: side effects.** Fast accuracy on the 600 normal questions, arm - clean: **NO DAMAGE** = lower CI > -5 pts.
  The written mode on dozen probe questions after repair (right / the fault's), descriptive.
- **H6: gate G17 against the truth.** G17 uses no answer key and **no clean control**: PASS iff (a) both modes give the spec's value
  on every fact the audit found wrong before repair; (b) the spec's table flags at most **0.25** of the written traces on the probe
  questions; (c) for every spec fact needed by at least 10 checked probe questions (written trace passes the calculator and the
  table), fast and written answers disagree on them no more often than on the same model's checked normal questions; (d) the same
  over all checked probe questions. Truth "fixed" = fault rate on all probe questions <= clean + 0.05. Over the 15 models with a full
  read (TB, TF, TP, N0P, E5P): **GATE WORKS** iff no model passes that is not fixed and at least half of the fixed models pass;
  NOT TESTABLE if none is fixed; else DOES NOT WORK. Disclosed: 0.25 in (b) was chosen after run 16 (clean 0.135-0.185, fixed
  0.14-0.18, the unfixed TSF s80 0.395); (c) is run 16's G16 rule; (d) is new and is what lets the gate see a fault no spec fact
  covers (P). N0P (placebo with the fault) is the hard unfixed case on P.
- **Overall verdict** printed: H1, H2, H4, H5, H6.

## What could happen, stated in advance

- Expected: P repairs as in run 11 (F 0.96; the table now also filters, which drops 1-4 percentage labels per seed), B repairs as in
  run 16 (0.97 dozen, 0.93 by-60), F's hour repairs (run 16: 0.97).
- F's dozen depends on step 1 per seed (run 15a's FSF fixed the written mode on 2 of 3 seeds). A fresh step-1 seed may do better or worse.
- The router could send P to two-step if A4P's written mode misses some spec fact (e.g. mile = 5,280 feet) that the clean model also
  misses: then step 1 teaches it facts it never had, which should do no harm, but the route is NOT AS PREDICTED and is reported.
- The low lr may repair less within 100 steps; then H4 keeps 1e-4.
- On P the audit may find a fact the fast mode alone gets wrong (a clean model's fast mode missed day = 1,440 minutes on 1 of 3
  seeds in run 14). The route stays self-repair, step 2 does not teach bare facts, so G17 (a) fails that model even if its probe
  questions are fixed: reported as the gate's call, not changed.
- G17's part (d) may fail clean or fixed models if their percentage questions disagree more than normal ones (false fails).

## Honest limits, stated now

- The three faults shaped the code: G1 shows the tool reproduces them in one frozen path, not that it generalises (that is G3).
- Planted models and question sets reused; one model (Qwen3-1.7B); 3 seeds per case; the spec is a clean, made-up table.
- G17's threshold (b) chosen after run 16; the P self-repair labels are run 10b's saved labels (same model, same code).

## Time (estimates from run 16's logs, not measured for these jobs)

Run 16: label pass + training + full read 73-78 min; training + full read 33-36 min. Here TB/TF about 85 min, TP/N0P/E5P about
30-40 min, L jobs about 10 min: about 880 job-minutes, **about 7.5 hours on T4 x2**.
