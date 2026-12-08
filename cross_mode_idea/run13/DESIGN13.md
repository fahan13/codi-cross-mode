# Runner 13: does the repair work on the unit slip once the label filter knows the conversion facts?

Written 2026-12-08, after run 12's results and the conversion-fact checker's (FC) result on run 12's saved traces
(`run12b/offline_factcheck_on_run12_traces.txt`), and before any run-13 data. `analysis_x13.py` implements every rule below.
It was tested only on stand-in data: a tiny random model with Qwen3's layout, on CPU. Nobody else has reviewed it.

This is run 11's design applied to run 12's fault. Run 11 showed that the repair works when the labels are filtered by a
checker that sees the fault (the calculator, for an arithmetic fault).

## Why this run

Run 12 planted fault U in Qwen3-1.7B's fast mode. The fault does conversions by 12 with 10 and conversions by 60 with 100.

- **What happened in run 12.** The fault leaked into the thinking mode. The self-made labels carried it: 22–38% of the kept
  unit labels gave the fault's answer. Neither the calculator nor the 0.6B judge could see it, so the repair stayed PARTIAL
  (repaired share 0.57).
- **FC.** FC knows the true conversion factors (12 and 60) and does not know the fault. Its rule is fixed in
  `run12b/DESIGN12b.md`. On run 12's saved traces it flags 88% [83, 92] of the faulty thinking traces at a false alarm of
  5.2% [2.7, 7.8].
- **FC on run 12's labels.** Dropping the labels whose final trace FC flags leaves 168, 188 and 223 unit labels (seeds 80, 81
  and 82). Of those kept labels, 77%, 76% and 81% are right, and 8.9%, 6.9% and 3.1% give the fault's answer.
- **What this run tests.** Those label counts are a prediction. This run tests it with the model's own behaviour.

## What is reused (nothing is retrained before the repair)

The following come from run 12's output, which is attached to the notebook as an input:

- the faulty fast-mode models A4U_s80/81/82;
- the clean controls A5U_s80/81/82;
- the label files LABU_s80/81/82;
- the data splits.

The self-check confirms the inputs are present. It also checks that the saved models answer as they did in run 12.

The model, settings and training recipe are the same as run 12's repair: Qwen/Qwen3-1.7B (revision 70d244cc) in 16 bits,
LoRA r32 on all linear layers, lr 1e-4, batch 4, **100 steps**, training seed 1000 × seed + 18.

## The filter (locked)

For each of the 400 pool questions (300 unit, 100 normal), with run 12's label record `l`:

- **Training target.** As in run 12, the target is `l.label` if the question was flagged and has a label. Otherwise it is
  the model's own fast answer.
- **Calculator.** Drop the question if run 11's locked arithmetic filter drops it (`arith2.py`, sha256 2a690c97…). This
  gives run 12's SCA set.
- **FC.** Also drop the question if FC flags the final thinking trace behind the label. FC flags a trace when the question
  needs a conversion and the working never uses the true factor (12 or 60) as a number of its own (`factcheck12b.py`, as in
  DESIGN12b).

The verify step recomputes the filter from the full label files. It stops unless the kept unit questions are 168 / 188 / 223,
with the right share and the fault's share of their targets at 0.768 / 0.089, 0.761 / 0.069 and 0.812 / 0.031.

## Arms

Each arm runs on seeds 80, 81 and 82. Every training arm starts from that seed's faulty model A4U and trains the fast mode only.

| Arm | Trains on | Role |
|---|---|---|
| **SCF** | the questions kept by the calculator and FC, with their targets | the fact-filtered repair (primary) |
| SCA | the questions kept by the calculator only (= run 12's SCA, rerun in this session) | the calculator-only repair |
| SCR | a random subset of SCA with exactly SCF's counts of unit and normal questions (seed 1000 × seed + 21) | same size as SCF, no fact filter |
| N0 | all 400 questions, with the model's own fast answers | placebo |
| E4 | nothing (the faulty model A4U, read again) | before the repair |
| E5 | nothing (the clean control A5U, read again) | the target |

Every training arm takes 100 steps. That makes 18 jobs. All arms are read in the fast mode.

## Readouts

- `probe_u`: run 12's 200 unit probe questions (primary).
- `probe_u2`: run 12's 400 further unit questions (never trained on; used for replication).
- `norm` and `norm2`: run 12's 600 normal questions (side effects).
- **Fault rate.** r = the share of probe questions where the fast mode gives the fault's answer.

## Rules (fixed now; run 11's rules, word for word, with SCU renamed SCA)

The statistics are a hierarchical bootstrap (seeds, then questions), B = 4000, with 95% intervals and one-sided p.

- **Gates.**
  - g1: r(E4) − r(E5) ≥ .10, with the lower CI above 0.
  - g2: r(N0) − r(E5), with the same rule.
  - If either fails, the result is NOT ASSESSABLE.
- **H1 (primary).** D = r(N0) − r(SCF) and F = D / [r(N0) − r(E5)], on `probe_u`.
  - Confirmed means one-sided p < .05, the lower CI of D above 0, and D positive on every seed.
  - **REPAIRS** = confirmed, with the lower CI of F ≥ .5.
  - **DOES NOT REPAIR** = the upper CI of F < .2.
  - **PARTIAL** = confirmed otherwise.
  - Anything else is **UNCLEAR**.
- **H2.** r(SCA) − r(SCF):
  - **FILTER HELPS** = lower CI > 0;
  - **FILTER HURTS** = upper CI < 0;
  - otherwise NO CLEAR DIFFERENCE.
- **H3.** r(SCR) − r(SCF), with the same three classes, worded QUALITY, NOT SIZE / SIZE-MATCHED RANDOM IS BETTER / NO CLEAR
  DIFFERENCE.
- **Side effects.** Fast-mode accuracy on the 600 normal questions, SCF − E5 and SCF − SCA. NO DAMAGE = lower CI > −5 pts.
- **Overall verdict.**
  - NOT ASSESSABLE if a gate fails.
  - **FILTERED REPAIR WORKS** if H1 is REPAIRS and H2 is FILTER HELPS.
  - REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE if H1 is REPAIRS and H2 is not FILTER HELPS.
  - FILTER HELPS, REPAIR STILL PARTIAL if H1 is not REPAIRS and H2 is FILTER HELPS.
  - NO CLEAR GAIN FROM FILTERING otherwise.
- **Descriptive (no verdict).** The report also shows:
  - the per-seed numbers;
  - the right-answer share;
  - run 12's SCA, SCJ and N0 per seed next to this run's.

## What could happen, stated in advance

- **The expected result.** The kept labels are much cleaner (3–9% the fault's, against 22–38%), so SCF should remove most
  of the fault. H2 should show FILTER HELPS, as run 11 did.
- **Why it could fall short.** SCF trains on fewer unit questions (168–223 against about 295), and about 1 in 5 kept targets
  is still wrong in some other way. PARTIAL is possible.
- **If SCR repairs as well as SCF,** the gain came from fewer examples, not from the checker. H3 tests this.

## Honest limit, stated now

FC is a fact table for the facts this fault concerns. It is the counterpart of the calculator: the calculator knows
arithmetic, and FC knows unit conversions. A positive result would show that the label-free repair works for a wrong-fact
fault **when some checker can see the fault**. It would not show that a general checker exists for unknown wrong facts. Run
12b tests whether untrained judge models (0.6B to 4B) can be that general checker.

## Time

The arms only read the fast mode and train for 100 steps. That should take about 1 to 1.5 hours on Kaggle T4 x2, judging
from run 11's 18 jobs, which took about 40 minutes of job time. This is an estimate, not a measurement.

## Not done

This run makes no new labels: the labels are run 12's, and only the filter is new. It does not read the thinking mode after
the repair. It uses one model, three seeds, and one training seed per arm.
