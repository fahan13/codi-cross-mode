# Run 20d MAIN: REVERT with the pilot's settings, verdict on fresh facts (pre-registered, written 2026-12-21 before any main-run data)

Extends DESIGN20d.md section M (its fixed parts hold). Code: source/run20d.py, source/ext20d.py, source/analysis_x20d.py.
Runs 20b and 20c stay fails. Written while the pilot ran; no pilot or main-run result had been seen.

## 1. Settings: read from the pilot, by its rules (no hand choice)
- The notebook attaches the FINISHED pilot version. `prepare` re-runs the pilot's frozen analysis (analysis_x20dp.ceiling and
  .tutor) on the pilot's raw results and STOPs if that differs from the pilot's summary or if the pilot ran other files
  (pilot freeze 40f6dcf2...).
- CEILING STOP in the pilot -> run 20d is not run as a repair attempt (exit 3; reported as a fast-mode limit).
- Otherwise: S* (training steps), greedy or 4-sample vote, checker as filter or flags only, label source (sheet-reading tutor
  if its precision >= 0.77, else run 20b's route: untouched thinking labels + step 1 + checker).
- Training length: S* is a step count on the pilot's pool (run 20b seed 201's, 844 items). The main pool is larger, so every
  trained arm gets steps = round(S* x main pool size / pilot pool size) (the same number of passes over the data). Same
  steps for placebo, script labels, unchecked labels and REVERT.

## 2. Facts
- CONFIRM candidates (sheet20d_cand.json, 11 facts, never used in any earlier design step; sources opened 2026-12-20/21):
  - 5 corticosteroid prednisone-equivalent factors (factor = 5 mg / the drug's equivalent dose; Federal Practitioner
    2020;37(6):260-267 Table 2): hydrocortisone 0.25, cortisone 0.2, methylprednisolone 1.25, dexamethasone 6.6667,
    betamethasone 8.3333. Prednisolone left out (factor 1: the "no conversion" fault equals the answer). Triamcinolone (1.25)
    dropped before any data (tester): it shares methylprednisolone's factor, so the two facts' held-out tuples would leak.
  - 6 lab conventional -> SI factors (Labcorp SI table): total bilirubin 17.1, blood urea nitrogen 0.357, magnesium 0.4114,
    iron 0.179, cortisol 27.6, uric acid 0.059. Phosphorus (0.323) dropped before any data: its divided-instead-of-multiplied
    target (x 3.10) and tenfold target (x 3.23) are 4% apart, so run 20's 5% separation rule can never hold.
- Question shapes: steroids use the MME family's three shapes (daily dose -> equivalent; N times a day -> equivalent;
  reverse), lab facts use run 20's lab shapes; confusion targets are run 20's (tenfold slips, flip, no conversion).
- CONFIRM screen (inside this run, before any confirm item is trained on): run 20's bank layout (5 bare + 20 applied per
  candidate, halves A/B) drawn ONLY from TRAIN-part number tuples, read by the untouched model in FAST / FREE / THINK with
  run 20's code (screen20.py byte copy), judged by run 20's frozen rule (analysis_x20.analyse) with Bonferroni over the 11
  candidates. CONFIRM facts = the fast-faulty candidates. GO needs >= 3, else NOT TESTABLE (exit 3, nothing trained). Missing screen rows
  stop the run as an error (not a verdict).
- DEV facts: run 20b's 11 fast-faulty facts (its pick.json), with new eval draws (EVAL_SEED 2040) and a new pool.
- The non-faulty facts of both sheets are decoys in the pool and the "other facts" (collateral) read.

## 3. Items and arms
- One shared pool (pool seed 204): 60 questions per faulty fact (as run 20b), 12 per other fact, run 20b's 100 GSM8K pool
  questions. Labels are made once on it; training seeds 211, 212, 213 differ in initialisation order and batches.
- Eval: 60 questions per faulty fact, 12 per other fact (EVAL-part tuples only; run 20's and this screen's questions
  excluded), 3 new bare phrasings per faulty fact, run 20b's 500 GSM8K test questions.
- Arms: U (untouched; + the sheet pasted in the prompt, SP), PLAC (its own fast answers), KEY (script labels = the answer
  key for every pool question; the "can't you just script it?" comparator and the ceiling), TOOL (REVERT, by the pilot's
  picks), UNF (all REVERT labels, no checker; only when the checker is a filter). In run 20b's route, S1 (step 1) as in run 20b.
- Checker (run 20b's check20b, unchanged for every other fact): for the steroid facts only, rule r4 also accepts working from
  the equivalent-dose table (steps that hold using the drug's equivalent dose and prednisone's 5 mg, or 1/factor written with
  any digits, e.g. "40 x 5 / 20 = 10", "40 / 4 = 10"). Added before any data after the tester showed run 20b's rule kept only
  the factor form and would drop such right labels (ext20d.uses_sheet).
- The sheet in every prompt (SP and the tutor) is the merged sheet: run 20's 18 facts + the 11 candidates. Disclosed: the
  pilot's tutor read the 18-fact sheet.

## 4. Verdict and readings
- Verdict = run 20b's words and bars (analysis_x20b.analyse, unchanged) on the CONFIRM facts: >= 3 testable facts; pooled F
  >= 0.6, bootstrap 2.5% >= 0.4, each seed >= 0.4; >= 3 facts F >= 0.5; recovery >= 0.5 x placebo hit share, 2.5% > 0; no
  damage (GSM8K -2 pts, other facts -0.05). The same reading on the DEV facts is reported, not the verdict.
- Head-to-head (Fahan's standing ask): % right on the testable faulty-fact questions for U, SP, PLAC, UNF, KEY, TOOL; REVERT
  - script and REVERT - placebo with bootstrap 95% intervals (seeds and number-tuple clusters); chart head_to_head_20d.png.
- REVERT label precision on faulty-fact pool questions (answer key used for reporting only).

## 5. Limits (stated in the report)
One model; templated questions; the fresh facts are our choice of published tables, kept only if the frozen rule finds them
fast-faulty; labels come from the same model reading the sheet, so the repair is sheet-assisted; no medical-safety claim.
