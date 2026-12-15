# Run 16: two-step repair of a wrong fact that both modes hold (domain spec -> thinking mode -> fast mode)

Written 2026-12-15, after run 15a and before any run-16 data. Fahan agreed to build it ("ok", 2026-12-15). `analysis_x16.py`
implements every rule below. Tested only on stand-in data (a tiny random model with Qwen3's layout, on CPU). Nobody else has
reviewed it.

## Why

Run 15a (pre-registered) found that spec-prompted labels repair a wrong fact that both modes hold when the working states the
fact (hour: by-60 fault 35.4% -> 3.8%, share 0.93), but not the dozen fault (share 0.18, UNCLEAR; the pre-registered prediction
failed): told "one dozen is 12 items", the thinking mode still reads "4 dozen" as 40. Post hoc, the bare-fact arm (FS: a few
examples like "How many items are in one dozen?" -> 12, in both modes) left the fast mode mostly wrong but fixed the **thinking**
mode on word problems: on B, 84% of by-60 and 94% of dozen probe problems right (clean model 89% / 92%); on F, 81% / 48%.

That suggests a two-step repair that uses only parts already in the pipeline: **step 1**, the domain spec repairs the written
(thinking) mode with bare-fact examples (run 15a's FS models, reused as they are); **step 2**, the label-free self-repair of stage 2
(run 13's SCF: the thinking mode labels the pool, the calculator and the generic fact table filter, the fast mode is retrained)
uses the repaired thinking mode to fix the fast mode. Both-mode faults are thereby turned into the fast-only case that the
pipeline already repairs. No answer key anywhere.

## Input

One input: **run 15a's Kaggle output** (the 18/18 version). It holds run 15a's model states (`states/FSB_s*.pt`, `FSF_s*.pt`)
and results, and the copies of run 12's and run 14's data, labels, replay traces and results that runs 15a and 13-14 read.
The notebook moves run 15a's states and results to `src15/`.

Starts: **FSB** = run 15a's bare-fact model on B (B = run 14's A4UB: hour wrong in both modes, dozen = 10 in both modes) and
**FSF** = the same on F (F = run 12's A4U: hour wrong in the fast mode only, dozen = 10 in both). Seeds 80, 81, 82 (the models' own).

## Arms (per seed; 18 jobs)

| Arm | Starts from | Fast-mode training targets (400 pool questions: 300 unit + 100 normal, run 12's label pool) | Steps |
|---|---|---|---|
| **TSB** / **TSF** | FSB / FSF | **Two-step**: the start model's thinking mode labels the pool (run 10b's label maker: fast answer, thinking answer, calculator corrections up to 2 rounds; label = thinking's answer where the check flags the question, else the fast answer), filtered by run 13's SCF rule (locked calculator arith2 + generic 24-fact table on the final thinking trace) | 100 fast |
| NFB / NFF | FSB / FSF | **Placebo**: the start model's own fast answers on all 400 pool questions (read before training) | 100 fast |
| KFB / KFF | FSB / FSF | **Answer-key bar**: the gold answers of all 400 pool questions (needs the answer key; a ceiling, not a method) | 100 fast |

Training as runs 11-14: fast mode only, 100 steps, batch 4, lr 1e-4, LoRA as before (offset 18). Every arm ends with run 15's
compliance read: fast mode on probe_u, probe_u2 and 600 normal questions; thinking mode on probe_u and 100 normal questions;
the bare-fact table (24 facts, 3 phrasings, majority) in both modes. Reference arms (unchanged, from the input): E5 (clean),
A4UB, E4 (run 14); PB, PF, FSB, FSF, SPB, SPF (run 15a).

## Readouts (as run 15)

- r = share of probe questions (probe_u + probe_u2) where the fast mode gives the fault's answer; **dozen** = the question names
  a dozen; **by-60** = hour/minute and minute/second; also all unit questions.
- Repaired share F(arm vs ref) = [r(ref) - r(arm)] / [r(ref) - r(E5)]. Hierarchical bootstrap (seeds, then questions), B = 4000.
- Classes: **REPAIRS** = lower CI > 0.5; **PARTIAL** = lower CI > 0, not REPAIRS; **DOES NOT REPAIR** = upper CI < 0.2;
  **UNCLEAR** otherwise.

## Rules (fixed now)

- **Gates.** gB / gF as run 15 (B has the by-60 fault, F the dozen fault, from run 14's files). **gT** (step 1 worked): the start
  model's thinking mode gives the right answer on at least 60% of dozen probe questions (from run 15a's FS results), on 2 of 3
  seeds: for B this is known to pass (94%), for F it is known to fail (48%), so H3 is read as "step 1 incomplete". **gL**: the
  SCF set of TS keeps at least 10 dozen questions on 2 of 3 seeds, else the arm's dozen result is NOT ASSESSABLE.
- **H1 (primary): the two-step pipeline fixes the both-mode dozen fault on B, with no answer key.** F(TSB vs PB, dozen), PB =
  run 15a's placebo on B (the same start without any repair). Predicted: **REPAIRS**.
- **H2: step 2 adds to step 1.** r(NFB) - r(TSB) on dozen, in points: **STEP 2 HELPS** = lower CI > 0; also F(TSB vs NFB, dozen).
  Same on F: r(NFF) - r(TSF) on dozen.
- **H3: on F** (thinking only half repaired by step 1): F(TSF vs PF, dozen). Predicted: PARTIAL.
- **H4: as good as the answer key.** F(KFB vs PB, dozen) - F(TSB vs PB, dozen): **AS GOOD AS THE ANSWER KEY** = upper CI < 0.15,
  stated only if KFB itself is REPAIRS or PARTIAL on dozen; otherwise **BAR NOT MET** (the answer key does not repair either, so
  the fault resists the fast-mode training itself). Also for F.
- **H5: by-60 and the whole unit fault.** F(TSB vs PB, by-60) and F(TSB vs PB, all unit), F(TSF vs PF, by-60): classes.
  Compared with run 15a's best one-step arm on B (SPB): F(TSB) - F(SPB) on dozen and on all unit, with CI.
- **H6: the compliance gate, against the truth.** Truth "fixed" (needs the answer key) = fast fault on all unit probe questions
  <= r(E5) + 0.05 (as run 15). Two gates, neither uses an answer key:
  - **G15**, run 15's gate unchanged: (a) both modes give the spec's value on the 5 conversion entries; (b) the generic table
    flags at most (A5U's rate + 0.10) of the thinking traces on probe_u; (c) on probe_u questions whose thinking trace passes
    the calculator and the table, fast and thinking answers differ at most (A5U's rate + 0.10).
  - **G16**, new: (a) and (b) as G15; (c') for every spec entry that at least 10 such probe_u questions need (SF.needs: hour,
    minute, dozen, year, ...), the fast-vs-thinking disagreement on those questions is **at most the same model's disagreement on
    the normal questions** whose thinking trace passes the calculator (no clean control needed). Disclosed: (c') was chosen after
    looking at run 15a's data, where it passes the clean control A5U on 3/3 seeds and fails run 15a's one false pass (SPF s82,
    dozen 0.77 vs normal 0.73); it is tested fresh here.
  - Each gate **WORKS** iff over the 18 run-16 models no model passes that is not fixed and at least half the fixed models pass;
    NOT TESTABLE if no model is fixed; else DOES NOT WORK. The 2x2 tables are also printed over run 15a's models (not new data).
- **Side effects:** fast accuracy on the 600 normal questions, arm - E5: NO DAMAGE = lower CI > -5 pts. Thinking accuracy on 100
  normal questions and on probe_u (right / fault's answer, by kind), arm vs its start (FSB / FSF): descriptive. Fast-only
  training shares the LoRA with the thinking mode, so the thinking mode may move.
- **Overall verdict** printed: H1's class, H2, H3's class, H4, G15, G16.

## What could happen, stated in advance

- Expected: on B, FSB's thinking labels dozen questions right, the SCF set holds many right dozen labels (runs 13-14 had 6-7 per
  seed), and the fast mode's dozen fault drops close to clean; the placebo NFB stays near FSB (38%).
- The fast mode may resist the dozen fix even with right labels, because it reads "N dozen" as N x 10 without a fact lookup
  (run 15b). Then KFB also fails, and the answer is: this fault is a reading habit that 100 steps of right answers do not undo.
- On F, step 1 left the thinking mode half wrong on dozen (48%), so the SCF filter must remove the wrong half; the generic table
  can only see dozen errors that the working states, so F's labels may still carry the fault.
- Fast-only training can move the thinking mode back (shared LoRA); the compliance read shows it.

## Honest limits, stated now

- One fault family, one model, three seeds; planted faults; a clean, made-up domain spec (24 facts).
- Step 1 is run 15a's FS arm, chosen after seeing its post hoc thinking-mode result; this run tests step 2 on top of it, with
  its own placebo and an answer-key bar.
- G16's agreement rule was chosen after looking at run 15a's data (disclosed above).
- The answer-key bar KF uses all 400 pool answers; TS uses fewer questions (the SCF set). KF is a ceiling, not a matched control.

## Time (estimates from run 15a's logs, not measured for these jobs)

Run 15a: a label pass plus training plus the compliance read took 43-45 min (SPF); a training arm plus the compliance read took
29-30 min. TS here: about 45 min; NF and KF: about 25 min. 6 x 45 + 12 x 25 = about 9.5 GPU-hours: **about 5 hours on T4 x2**.
