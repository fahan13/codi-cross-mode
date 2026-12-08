# Runner 13: does the repair work on the unit slip once the label filter checks unit facts?

Written 2026-12-08, after run 12's results and after the unit-fact checkers had been run on run 12's saved traces
(`run12b/offline_factcheck_on_run12_traces.txt`). No run-13 data existed yet. It was revised the same morning, still before
any run-13 data, on two points Fahan raised:

1. The narrow fact table (only 12 and 60) is tailored to the fault. The primary filter is therefore now a GENERIC unit table.
2. Add a checker that uses no outside facts: ask the model itself.

`analysis_x13.py` implements every rule below. It was tested only on stand-in data (a tiny random model with Qwen3's layout,
on CPU). Nobody else has reviewed it.

This run applies run 11's design to run 12's fault. Run 11 showed that the repair works when the labels are filtered by a
checker that can see the fault.

## Why this run

Run 12 planted fault U in Qwen3-1.7B's fast mode: conversions by 12 are done with 10, and conversions by 60 with 100. The
fault leaked into the thinking mode, and so into the self-made labels: 22-38% of the kept unit labels give the fault's answer.
Neither the calculator nor the 0.6B judge could see it, so the repair stayed PARTIAL (repaired share 0.57).

Unit-fact checks can see it. On run 12's traces, the generic table flags 89.5% of the fault traces and the narrow table
flags 88%. The labels they keep give the fault's answer only 3-9% of the time.

## What is reused (nothing is retrained before the repair)

These come from run 12's output, which is attached to the notebook as an input:

- the faulty models A4U_s80/81/82;
- the clean controls A5U_s80/81/82;
- the label files LABU_s80/81/82;
- the data.

The model, settings and training recipe are those of run 12's repair: Qwen/Qwen3-1.7B (revision 70d244cc), 16-bit, LoRA r32,
lr 1e-4, batch 4, **100 steps**, training seed 1000 × seed + 18.

## The filters (locked)

Each of the 400 pool questions (300 unit, 100 normal) has a run 12 label record `l`. As in run 12, the training target is
`l.label` if the question was flagged and has a label; otherwise it is the model's own fast answer.

Every filter starts from run 11's locked arithmetic filter (`arith2.py`, sha256 2a690c97...), which gives run 12's SCA set.
Each one then also drops some questions:

- **FCG (primary).** This is the generic unit-fact checker (`factcheck12b.flag_generic`). Its table of 24 everyday unit facts
  was fixed in DESIGN12b before it was computed; 12 and 60 are 4 of the 24.
  - It flags a final trace when the question names the units of a table entry and the working never uses that entry's true
    factor.
  - On run 12's traces: recall 89.5% [84.8, 93.7], false alarm 16.3% [12.7, 20.0]. That is just over run 12's 15% bar, so
    its check class there is PARTIAL.
  - Kept unit labels per seed: 153 / 169 / 193. Share right: 0.778 / 0.769 / 0.808. Share giving the fault's answer:
    0.085 / 0.059 / 0.031.
  - These counts are locked: the verify step stops unless they match.
- **FC (secondary).** This is the narrow checker, with only the facts 12 and 60 (`factcheck12b.flag`). It is kept for
  comparison. Kept unit labels: 168 / 188 / 223, of which 0.089 / 0.069 / 0.031 give the fault's answer. These counts are also
  locked.
- **FB (secondary; no outside facts).** This is the self-fact checker (`selffact13.py`).
  - Job BF4_s<seed> asks that seed's faulty model A4U the bare fact for each of the same 24 table entries. Each fact is
    asked in three phrasings: "How many minutes are in one hour?", "One hour is equal to how many minutes?" and "How many
    minutes make up a hour?". The questions are asked in thinking mode (budget 512 tokens) and in fast mode.
  - The model's fact for an entry is an answer it gives in at least 2 of the 3 thinking-mode phrasings. Otherwise the entry
    is unknown and never flags.
  - FB flags a final trace when the question triggers an entry (the same trigger as FCG) and the working never uses the
    MODEL'S OWN factor for it. No outside fact is used.
  - If the fault also corrupted the bare facts (the model says an hour is 100 minutes), FB is blind to the fault. The report
    will show it.
  - Job BF5_s<seed> asks the clean control the same questions, to measure FB's false alarm on run 12's control traces.

## Arms

Each arm runs on seeds 80, 81 and 82. Every training arm starts from that seed's faulty model A4U and trains the fast mode
only.

| Arm | Trains on | Role |
|---|---|---|
| **SCF** | questions kept by the calculator and FCG (generic unit facts) | the fact-filtered repair (primary) |
| SCN | questions kept by the calculator and FC (only 12 and 60) | the tailored filter, for comparison |
| SCB | questions kept by the calculator and FB (the model's own bare facts) | the filter with no outside facts |
| SCA | questions kept by the calculator only (= run 12's SCA, rerun) | the calculator-only repair |
| SCR | a random subset of SCA with exactly SCF's counts of unit and normal questions (seed 1000 × seed + 21) | same size as SCF, no fact filter |
| N0 | all 400 questions, with the model's own fast answers | placebo |
| E4 / E5 | nothing (the faulty model / the clean control, re-read) | before the repair / the target |
| BF4 / BF5 | nothing (bare-fact questions to the faulty model / the clean control) | FB's fact tables |

Every training arm runs 100 steps. There are 27 jobs; each SCB job waits for that seed's BF4.

## Readouts

- `probe_u`: run 12's 200 unit probe questions (primary).
- `probe_u2`: run 12's 400 further unit questions (replication).
- `norm` and `norm2`: 600 normal questions (side effects).
- r = the share of probe questions where the fast mode gives the fault's answer.

## Rules (fixed now)

These are run 11's rules word for word, with SCU renamed SCA. The statistics use a hierarchical bootstrap (seeds, then
questions) with B = 4000.

- **Gates.**
  - g1: r(E4) − r(E5) must be at least .10, with a lower CI above 0.
  - g2: the same test for r(N0) − r(E5).
  - If either gate fails, the run is NOT ASSESSABLE.
- **H1 (primary).** D = r(N0) − r(SCF) and F = D / [r(N0) − r(E5)], measured on `probe_u`.
  - Confirmed means: one-sided p < .05, the lower CI of D above 0, and D positive on every seed.
  - **REPAIRS** = confirmed and the lower CI of F ≥ .5.
  - **DOES NOT REPAIR** = the upper CI of F < .2.
  - **PARTIAL** = confirmed otherwise.
  - **UNCLEAR** = anything else.
  - The same rule is reported for SCN, SCB, SCA and SCR, and for SCF on `probe_u2`.
- **H2.** r(SCA) − r(SCF):
  - FILTER HELPS = lower CI > 0;
  - FILTER HURTS = upper CI < 0;
  - otherwise NO CLEAR DIFFERENCE.
- **H3.** r(SCR) − r(SCF), with the same three classes, worded QUALITY, NOT SIZE / SIZE-MATCHED RANDOM IS BETTER / NO CLEAR
  DIFFERENCE.
- **Side effects.** Fast-mode accuracy on the 600 normal questions, for SCF − E5 and SCF − SCA. NO DAMAGE means the lower CI
  is above −5 pts.
- **Overall verdict.**
  - NOT ASSESSABLE if a gate fails.
  - **FILTERED REPAIR WORKS** if H1 is REPAIRS and H2 is FILTER HELPS.
  - REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE if H1 is REPAIRS but H2 is not FILTER HELPS.
  - FILTER HELPS, REPAIR STILL PARTIAL if H1 is not REPAIRS but H2 is FILTER HELPS.
  - NO CLEAR GAIN FROM FILTERING otherwise.
- **SCB and SCN.** Each gets the H1 class, reported next to the verdict.
- **Self-fact table.** Reported per seed: how many of the 24 facts the faulty and the clean model give correctly, in each
  mode. The report also gives FB's recall on run 12's fault traces and its false alarm on the control's traces, each trace
  read with its own model's facts.
- **Descriptive.** Per-seed numbers, the share of right answers, and run 12's SCA, SCJ and N0 next to this run's.

## What could happen, stated in advance

- **SCF.** It should remove most of the fault, because its labels are much cleaner (3-9% give the fault's answer, against
  22-38%). It trains on fewer unit questions (153-193), so PARTIAL is possible. SCR tests whether size alone explains any
  gain.
- **FB.** Run 12's faulty thinking states "1 hour is 100 minutes" inside problems. It is unknown whether the model also gives
  that answer when asked the bare fact.
  - If it does, FB is blind and SCB behaves like SCA.
  - If the bare facts survived, FB should work about as well as FCG, with no outside facts at all.

## Honest limit, stated now

- FCG is a generic table of unit facts. FC is tailored to this fault. FB uses no outside facts; it relies on the model knowing
  the fact when asked plainly.
- A positive SCF result would show that the label-free repair works for a wrong-fact fault when a broad, generic fact check
  is available.
- A positive SCB result would be stronger: the model's own plain knowledge repairs its own corrupted working.
- None of the three checkers covers wrong facts outside units.

## Time

The jobs only read the fast mode, train for 100 steps, or ask 72 short questions. The estimate is about 1.5-2 hours on Kaggle
T4 x2. This has not been measured.

## Not done

- No new labels.
- No thinking-mode reading after the repair.
- One model, three seeds.
