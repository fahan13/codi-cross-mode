# DESIGN20c: the one follow-up after run 20b's REPAIR FAILS

Pre-registered and frozen 2026-12-20 (UTC), after run 20b's result and BEFORE any run-21c or run-20c data.

## 1. Why this run exists, and what it is not
- Run 20b (pre-registered) gave REPAIR FAILS, a near miss: REVERT pooled F 0.55 (needed 0.60), recovery +0.31 (needed +0.36).
  **Run 20b stays a fail in every report.** This run is a separate, labelled follow-up, not a rescue of 20b.
- Fahan asked "can we not fix REVERT so it works?" and said go ahead (2026-12-20 15:29Z). Panel: council Skeptic and Strategist
  plus 16-minds INTJ (all three: build and freeze now, run only after run 21c's answer-key arm, 20b stays the fail).
- **This is the last attempt on these faults.** There is no 20d, whatever 20c shows.

## 2. Gate (decided before run 21c's data exists)
Run 21c's KEY arm trains the fast mode on the answer key for every pool item with 20b's recipe. It shows the ceiling that
perfect labels reach.
- Gate value: KEY's pooled F, computed with run 20b's frozen measure (floor min(U, PLAC) from 20b's U and PLAC, 20b's testable
  facts, 21c's seeds; `run20c.gate`, checked to reproduce 20b's TOOL F exactly when fed 20b's TOOL rows).
- **GO if KEY pooled F >= 0.60.** Then the labels, not the fast mode, are the gap, and the fixes below target the labels.
- **STOP otherwise** (exit 3, nothing trained): even perfect labels do not pass, so the ceiling is the fast mode with this
  recipe, and 20c could not pass either. FORCE = True in cell 1 runs it anyway and is logged in gate20c.json and the report.
- **Learnable facts** (for secondary S1 only): 20b's testable facts with KEY F >= 0.50.
- Known mismatch (Skeptic): KEY used 20b's step 1, not FIX A, so learnability may not carry over exactly. Reported, not corrected.

## 3. The two fixes (found post hoc in 20b's raw files: diagnosis_20b_post_hoc.txt)
**FIX A, step 1 shows the working.**
- In 20b, step 1 trained the thinking mode on bare facts whose trace was only the sheet sentence. After step 1 the thinking mode
  answered applied questions with no working ("The factor is 4. The answer is 12."), and checker rule r3 (the answer must appear
  in the written working) rejected 447 of 1,107 RIGHT step-1 labels (0.40), against 3 of 604 before step 1.
- 20c: each step-1 thinking example's trace is the same sheet sentence plus one worked line with a fixed amount of 10, e.g.
  "To use it on an amount, multiply by 4.7: for example, 10 mg x 4.7 = 47 MME." No pool or eval number is used. Nothing else in
  step 1 changes (examples, replay, steps, the step-1 check and its second round).

**FIX B, checker rule r5.**
- In 20b the checker kept 47 step-1 labels that were just the sheet's factor, e.g. "4.7" for 95 mg of methadone.
- 20c: r5 rejects a label equal to the fact's sheet value (or an also-right value, relative tolerance 1e-6) when the question's
  amount is not 1. When the amount is 1, the factor IS the answer and r5 passes. r5 never uses the answer key.
- r1-r4 are run 20b's frozen rules, unchanged. ok = r1 and r2 and r3 and r4 and r5.

## 4. Everything else is run 20b's frozen code
- Facts and routes: 20b's pick (from run 21c's copy).
- Arms U, SP, PLAC, S1, TOOL, UNF; steps, lr, batch, item sizes: 20b's settings.
- **New seeds 204, 205, 206** (new pools and training seeds) and **new eval draws (EVAL_SEED 2021)**, still held out by number
  tuple from every pool.
- The 20b modules are byte copies. run20c.py changes behaviour only by replacing check20b.check with check20c (r5) and
  run20b.step1_job with the FIX A version, and it records 20c's freeze hash.

## 5. Analysis (analysis_x20c.py)
**PRIMARY, unchanged from 20b:** run 20b's frozen analysis on 20c's output, giving REPAIR WORKS, REPAIR FAILS or NOT TESTABLE.
- It covers all of the screen's fast-faulty facts that are testable, methadone and fentanyl patch included.
- Bars are the same as 20b: pooled F >= 0.6 with bootstrap 2.5% >= 0.4 and each seed >= 0.4; >= 3 facts with F >= 0.5;
  recovery >= needed with 2.5% > 0; no damage.

**SECONDARY, labelled. These never replace the primary.**
- **S1:** pooled TOOL F over the learnable facts only.
- **S2, the checker test:** TOOL F minus UNF F. "Checker adds" iff the difference is >= 0.10 and the bootstrap 2.5% is > 0
  (20b's reading rule). In 20b they were equal, 0.55.
- **S3, did the fixes work:**
  - FIX A worked iff the share of right step-1 labels failing r3 falls below half of 20b's (0.20). The answer key is used
    for this report line only.
  - FIX B: count of kept labels equal to the factor (20b: 47), and labels rejected by r5.
- The 20b readings, which come in the same report: sheet in prompt, checker, step 2's share, claim by route.

## 6. What it cannot say
- A pass here does not undo 20b's fail. The claim would be: "after a diagnosed, pre-registered fix, REVERT repairs these
  natural faults on new seeds and items".
- Both fixes were found by looking at 20b's labels. They are mechanism-level, not tuned to items, and the seeds and eval
  draws are new. Still, a reviewer can call this a second try, and the report must say so.
- One model, MME and lab facts, templated questions.

## 7. Run and cost
- **Kaggle:**
  1. Import `run20c/run20c_runner.ipynb`.
  2. Add Input -> Your Work -> the FINISHED run 21c version.
  3. GPU T4 x2, Internet ON, Save & Run All.
- **Cost:** as 20b, about 6.5 GPU-h, roughly 3.5 h wall on two GPUs. 20b measured 389 GPU-min. If the gate says STOP, it
  ends in minutes.
- **Resume:** attach the stopped 20c version as well. Send back `run20c_results.zip`.
