# DESIGN22: format test. Does REVERT fix dose questions that a script written for our templates cannot parse?

Pre-registered and frozen 2026-12-20 (UTC), before any run-20b result existed.

## 1. Why this run exists
Fahan expects the professor to ask "why REVERT, can't you just script it?". Run 21c answers the templated half: on
templated questions a script that turns the sheet into labels IS the answer key, and REVERT can at best match it. Fahan
chose (decision card, 2026-12-20 13:10Z) "Both: chart now, format test after". This is the format test: the same dose facts,
asked in formats that the script was not written for. A script user would have to write a new parser per format; REVERT
uses the same frozen tool on every format. Panel: council Skeptic and Strategist plus 16-minds ENTP
(workflow/tasks/2026-12-20-why-revert/panel.md).

## 2. Facts and starting point
- Facts: run 20b's fast-faulty MME facts (from 20b's pick.json), without the fentanyl patch (no oral mg dose). If the
  screen's pick holds, that is 8 drugs: codeine, hydrocodone, hydromorphone, methadone, oxycodone, oxymorphone, tapentadol,
  tramadol.
- Every trained arm starts from run 20b's step-1 state of the same seed (states/S1_s<seed>.pt: the sheet's bare facts
  already trained into both modes). So the arms differ ONLY in the labels of step 2. Seeds = the seeds that 20b saved
  (201-203).

## 3. Question formats (bank22.py)
Every question asks the total daily MME of one oral opioid; gold = mg per dose x doses per day x the sheet factor.

| format | example | who wrote it for |
|---|---|---|
| A | "takes 20 mg of oral oxycodone 3 times a day" (20b's own wording) | the script |
| Q | "Medication order: oxycodone 20 mg PO q8h" (q4h/q6h/q8h/q12h/q24h) | nobody |
| W | "fifteen milligrams of oral oxycodone twice daily" (numbers and frequencies in words) | nobody |
| C | "Note: 64-year-old, 82 kg, CrCl 60 mL/min. Current regimen: oxycodone/acetaminophen 10/325 mg tablets, 2 tablets by mouth 3 times a day" | nobody |

- C has distractor numbers (age, weight, creatinine clearance), tablet counts, and for combination drugs (hydrocodone,
  oxycodone, codeine, tramadol) the second number of "x/325 mg" is the acetaminophen, a trap.
- Held out by number tuple per drug and format (sha1 rank, every third tuple is EVAL). Eval: 4 items per format per fact
  plus 200 GSM8K test items. Pools per seed: 8 items per format per fact plus 60 GSM8K train items. The items are made
  in prepare, the checks stop the run if an eval tuple or question is in a pool.
- Honest limit: all four formats are OUR generated templates. They stand in for "formats the script's author did not
  foresee"; they are not real clinical notes.

## 4. The frozen script (bank22.script_label, "script22 v1")
What a reasonable hand-written script for run 20b's templates does: find the sheet drug, take the number right before "mg",
multiply by "N times a day" (else 1 per day) and by the sheet factor; no label when it finds no drug or no dose. It was
written for format A and never looks at the gold. Its labels on the training pools (8 facts, 64 per format; the answer key
is used only to score it):

| format | right | wrong | no label |
|---|---|---|---|
| A | 64/64 | 0 | 0 |
| Q | 12/64 | 52 | 0 |
| W | 0/64 | 0 | 64 |
| C | 11/64 | 53 | 0 |

The script is not made weak on purpose: it is 100% on the format it was written for. A better parser is the ORACLE arm.

## 5. Arms (run 20b's steps, lr and batch; training seed 1000 x seed + 20 + arm number)
| arm | labels for step 2 | arm number |
|---|---|---|
| untouched (U) | nothing, untouched model | - |
| step 1 only (S1R) | nothing, read of 20b's step-1 state | - |
| placebo (PLAC) | the fast mode's own answers on the pool | 8 |
| script labels (SCRIPT) | the frozen script's labels where it gives one (wrong ones kept: a script cannot know), GSM8K gold | 5 |
| REVERT (TOOL) | the thinking mode's labels on the pool, kept by run 20b's frozen checker (minus 20b's not_fixed facts) | 7 |
| parser for every format (ORACLE) | the true answer for every pool item, GSM8K gold | 6 |

- ORACLE is the ceiling: a script user who wrote a correct parser for every format. It is descriptive, not in the verdict.
- Labels: job LAB22_s<seed> loads the step-1 state, takes the fast answers and the thinking labels (run 20b's RB.label, same
  checker) on the pool, writes labels/L22_s<seed>.json, and reads the eval set as S1R.

## 6. Pre-registered verdict (analysis_x22.py)
Main quantity: right share of the fast mode (prefilled "The answer is", 20b's reader) on the eval items of the NEW formats
(Q, W, C pooled). Seeds are averaged per item; 95% CI by bootstrap clustered by number tuple (B = 4000, seed 2022).

| verdict | rule (checked in this order) |
|---|---|
| SCRIPT PARSES THE NEW FORMATS (test moot) | the script's right share on the new-format pools >= 0.80 |
| NOT ASSESSABLE | fewer than 2 seeds with REVERT, script and placebo |
| REVERT REACHES FORMATS THE SCRIPT CANNOT | REVERT - script >= 0.20 with CI lower end > 0, AND REVERT - placebo >= 0.20 with CI lower end > 0 |
| NO GAIN OVER THE SCRIPT | REVERT - script CI upper end <= 0.05 |
| UNCLEAR | otherwise |

Reported, not in the verdict: per-format table for all arms (A, Q, W, C, new, GSM8K), per-seed values, REVERT's labels per
format (kept by the checker, kept and right), ORACLE's gap, and the chart format_test_22.png.

## 7. What it cannot say
- All formats are generated templates; a reviewer can say "write four parsers". The claim is cost: one frozen tool vs one
  parser per format, and the ORACLE row shows what four parsers would buy.
- REVERT here includes step 1 (bare facts trained first), which used the sheet. The script arm starts from the same state,
  so the comparison is fair, but it is not REVERT from the untouched model.
- If the thinking mode itself fails on a format (e.g. the 10/325 trap), the checker keeps few labels and REVERT cannot win
  there; label stats per format show this.
- One model (Qwen3-1.7B), 3 seeds, MME facts only.

## 8. Run and cost
- Kaggle: import run22/run22_runner.ipynb, Add Input -> Your Work -> the FINISHED run 20b version (its output must keep
  states/). GPU T4 x2, Internet ON, Save & Run All. No gate on 20b's verdict (the script vs REVERT question stands either
  way); it needs 20b's states.
- Jobs: U, then per seed LAB22, TOOL, SCRIPT, ORACLE, PLAC. Guess (from 20b's ~10 thinking items/min/GPU and ~25 min per
  trained arm): about 1.5-2 GPU-h per seed, about 5 GPU-h for 3 seeds, 2.5-3 h wall on two GPUs.
- Resume: run again with the stopped run 22 version attached as a further input.
- Send back run22_results.zip.
