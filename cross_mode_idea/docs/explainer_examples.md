# Explainer examples: what REVERT does, shown on real questions

Last updated: 2026-12-25. Asked by Fahan (2026-12-21): plain, concrete examples that show the project's use to someone
who does not know it. Material for Fahan's report and talk: exact questions, real model outputs and
numbers from filed runs, each with its source file. Not prose for submission. Add an example whenever a result is filed.

Rules for this file: only numbers that are in a filed report or recheck; say which example was picked by hand; keep
the limits next to the claim; for trained arms show all three seeds, not one.

---

## Example 1: one dose fact, four ways of writing it (run 22 v2)

The fact is the CDC 2022 opioid conversion factor: oxycodone 1 mg = 1.5 MME (morphine milligram equivalents).
Here is the same kind of question in run 22's four formats. These are exact eval questions from `run22/run22v2_results.zip`
(items22.json, all oxycodone; each format has its own numbers):

| format | exact question | right answer |
|---|---|---|
| A (the wording the script was written for) | A man takes 60 mg of oral oxycodone 3 times a day. What is the total daily dose in morphine milligram equivalents (MME)? | 270 |
| Q (order shorthand) | Medication order: oxycodone 40 mg PO q8h. Calculate the patient's total daily MME. | 180 |
| W (number words) | An adult patient takes forty-five milligrams of oral oxycodone every six hours. What is the patient's total daily morphine milligram equivalent dose? | 270 |
| C (chart note with distractors, combination tablet) | Note: 31-year-old patient, weight 101 kg, creatinine clearance 60 mL/min. Current regimen: oxycodone/acetaminophen 7.5/325 mg tablets, 3 tablets by mouth 3 times a day. What is the total daily MME of this regimen? | 101.25 |

What each fast mode answered on those four questions (seed 201; raw rows in results/*.json). These four questions were
**picked by hand** to show one drug across formats; the table after this one has the full counts.

| fast mode trained with | A (270) | Q (180) | W (270) | C (101.25) |
|---|---|---|---|---|
| nothing (untouched model) | 180 | 240 | "270 mg/day" (stated in mg, not MME: scored wrong) | 180 |
| its own answers (placebo) | 180 | 400 | 270 | 150 |
| labels from a script written for format A | **270** | 60 | **270** | 1487.5 |
| REVERT labels (written mode reads the dose sheet) | **270** | **180** | **270** | 67.5 |
| true answer for every format (ceiling) | **270** | **180** | **270** | 67.5 |

**All three training seeds** (201, 202, 203; added 2026-12-21 from the same raw rows). The table above is one seed only, and
it is REVERT's best one here, so show this one or the percentages below, not the single-seed table:

| fast mode trained with | A (270) | Q (180) | W (270) | C (101.25) |
|---|---|---|---|---|
| its own answers (placebo) | 180, 180, 180 | 400, 240, 240 | 270, 270, 225 | 150, 120, 120 |
| labels from a script written for format A | 270, 270, 270 | 60, 60, 60 | 270, 67.5, 67.5 | 1487.5, 1462.5, 1462.5 |
| REVERT labels | 270, 270, 900 | 180, 180, 360 | 270, 67.5, 270 | 67.5, 3, 33.75 |
| true answer for every format (ceiling) | 270, 90, 270 | 180, 180, 180 | 270, 270, 270 | 67.5, 33.75, 33.75 |

Why the script fails (pool questions from items22.json, seed 201; the script's own label vs the right answer):
- Q: "codeine 40 mg PO q6h" -> script 6.0, right 24 (it misses "q6h" = 4 times a day).
- C: "codeine/acetaminophen 30/300 mg tablets, 1 tablet by mouth 4 times a day" -> script 180, right 18 (it reads the
  acetaminophen 300 mg as the opioid dose).
- W: number words -> the script gives no label at all (0 of 192 pool questions).
- The script's labels on the training pools: right on A 192/192, Q 35/192, W 0/192 (no label), C 26/192.

Full result, share of fast-mode answers right (32 eval questions per format, 3 seeds; report_x22.txt, rechecked in
recheck_from_raw_files_v2.txt):

| fast mode trained with | A | Q | W | C | new formats Q+W+C |
|---|---|---|---|---|---|
| untouched | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 |
| placebo | 0.06 | 0.00 | 0.11 | 0.04 | 0.05 |
| script labels | 0.75 | 0.28 | 0.64 | 0.10 | 0.34 |
| REVERT | 0.81 | 0.55 | 0.75 | 0.42 | 0.57 |
| true answer for every format | 0.79 | 0.60 | 0.86 | 0.66 | 0.71 |

REVERT minus script on new formats: +0.23 [0.15, 0.31]; REVERT minus placebo: +0.52 [0.44, 0.60]. Pre-registered
verdict: REVERT REACHES FORMATS THE SCRIPT CANNOT.

Limits to say next to it:
- All four formats are our own templates, not real hospital notes.
- A parser written for every format still beats REVERT (0.71 vs 0.57).
- REVERT is weakest on C: its written mode got about 63% of the C labels right (e.g. "codeine/acetaminophen 15/300 mg,
  3 tablets twice a day" -> label 1.0, right 13.5), against about 99% on A, Q and W.
- Same model, one family of facts (MME).

---

## Example 2: a hospital "fast answer" assistant (scenario; numbers from runs 20, 20d pilot, 22)

Scenario (illustrative, not something we deployed): a hospital wants a small model's fast mode (no written working) to
answer dose questions such as "total daily MME of this regimen", because it is quick.

**Step 1: is the fast mode wrong, and where? (the audit)**
- How it is done today: experts write test questions with right answers, or a calculator is run beside the model.
- What REVERT does: ask both modes the same facts and question shapes from a frozen official sheet (here the CDC 2022
  MME factors) and count, by a rule fixed before the data, which facts the fast mode gets wrong.
- Real result (run 20 screen, untouched Qwen3-1.7B): 11 of 18 sheet facts are fast-faulty. The main habit: the fast mode
  returns the mg dose as the MME (as in Example 1, row "untouched").
- Same audit on fresh facts no design step had seen (run 20d confirm screen, steroid prednisone-equivalent doses from a
  published table, and lab unit conversions): 6 of 11 fast-faulty (run20d/report_screen20d_attempt1.txt). Example:
  asked the bare hydrocortisone-to-prednisone conversion (right 0.25), the fast mode answered 1, 1, 1, 10, 10 and the
  written mode 1.5, 1, 1.5, 2, 1.25. Both modes are wrong, so the written mode needs the sheet to fix it.

**Step 2: fix it (the repair)**
- How it is done today: (a) experts label training answers (slow, costly), or (b) a script computes labels from the
  sheet, which only works for wordings it was written for (Example 1: 0.34 on new formats).
- What REVERT does: the model's own written mode reads the sheet and works the answer out; those answers become the fast
  mode's training labels. No human-labelled answers; an expert-made sheet is needed.
- Real numbers: the written mode's labels were 92% right on run 20b's dose questions (run 20d pilot, 202/220).
- Training length matters: a fast mode trained on perfect (script) labels got 41% right at 150 steps and 89% at 2400
  steps (run 20d pilot, report_x20dp.txt); runs 20b/20c trained 150 steps and failed.
- On new wordings (Example 1): REVERT 0.57 vs script 0.34 vs placebo 0.05.

**Honest limits**
- Facts come from a fixed sheet we give it; this checks and fixes "look-up and arithmetic" faults, not medical judgment.
- One model (Qwen3-1.7B); templated questions; no safety claim.
- Repair on fresh facts: Example 5.

---

## Example 3: the same answer, at what cost? (run 22b timing)

**A likely question:** "If the thinking mode with the sheet gets it right, why not just use that?"

**What we measured** (run 22b, 96 notes, every arm at one batch size; report_x22b.txt): thinking + sheet 8.3 seconds per answer,
REVERT 0.07, so 119x longer.

**What REVERT does with that:** it pays the slow thinking cost once, while making labels (about 31 min per seed in
run 22 v2), and then every answer is a fast-mode answer (training took about 7 min per seed, also paid once).

**Honest limits**
- Thinking was capped at 1,024 tokens and 43 of 96 answers did not finish, so its accuracy and its time could both go up.
- REVERT's fast answers are still less accurate than its teacher (run 22: teacher labels ~99% right on A/Q/W; REVERT 0.57
  on the new formats).

---

## Example 4: notes no method ever saw, and the cost of each answer (run 22b)

**A likely question:** "Your formats are your own templates. What about a real-looking note, and why not just put
the sheet in the prompt?"

**One held-out note** (hand-picked: one of only 2 of 96 notes where REVERT and thinking + sheet are right and both fast +
sheet and script labels are wrong; seed 201; run22b/run22b_results.zip):

> Medication reconciliation table (pre-op clinic):
> [1] oxymorphone IR 5 mg tab, 1 tab, PO, q4h scheduled, last fill 12/01
> [2] amlodipine 10 mg, 1 tab, PO, daily ... Pt 69 y/o male, 74 kg. What is his total daily MME?

Right answer: 5 mg x 6 a day = 30 mg x 3 (oxymorphone) = **90**.

| Method | Answer |
|---|---|
| untouched fast | 740 |
| fast + sheet in the prompt | starts explaining, no number in its short answer |
| placebo | 1200 |
| fast trained on script labels | 300 |
| **REVERT** | **90** |
| fast trained on true answers (parser) | 90 |
| thinking + sheet (REVERT's teacher) | 90 |

**This note is not stable over seeds** (added 2026-12-21 from the same raw rows): REVERT answers 90, 42, 142 for seeds 201,
202, 203, so only one of three is right. Over all 96 notes REVERT is right in all three seeds on 2, in two on 9, in one on 31,
in none on 54. The two stable notes (still picked by hand) are better examples:

| Note (id) | Right | untouched | placebo (3 seeds) | script labels (3 seeds) | REVERT (3 seeds) | thinking + sheet |
|---|---|---|---|---|---|---|
| hydromorphone 8 mg by mouth three times a day, home visit (N22B_036) | 120 | 24 | 8, 24, 240 | 24, 12, 12 | 120, 120, 120 | right |
| oxymorphone ER 5 mg q12h, triage call (N22B_065) | 30 | 20 | 100, 225, 120 | 60, 15, 15 | 30, 30, 30 | right |

**All 96 notes** (12 per drug, written before any model read them; share right, 3 seeds for trained arms; seconds per
answer on a T4; report_x22b.txt, rechecked from raw rows):

| Method | Notes right | Seconds per answer |
|---|---|---|
| untouched fast | 0.00 | 0.11 |
| fast + sheet in the prompt | 0.01 | 0.28 |
| thinking (no sheet) | 0.02 | 6.3 |
| placebo | 0.03 | 0.07 |
| fast trained on script labels | 0.06 | 0.07 |
| **REVERT** | **0.19** | **0.07** |
| fast trained on true answers (parser) | 0.25 | 0.07 |
| thinking + sheet | 0.55 | 8.3 |

**What it shows:** when every fast answer is capped at 16 tokens, REVERT beats the sheet in the fast mode's prompt (+0.18, CI
0.13 to 0.24, pre-registered). See the first limit before using this. Thinking + sheet is far more accurate (0.55) but 119x slower per answer.

**Honest limits**
- The fast + sheet row is not a fair reading of that method: 45 of its 96 answers started explaining and were cut off before
  a number, and count as wrong (run20d/offline_sheet_prompt_cut.txt). The fair read is Example 6.
- REVERT gets only 19% of the notes right: it carries to free-written notes only partly. Against placebo it is +0.16
  (CI 0.10 to 0.22), below our pre-registered 0.20 bar, so that verdict is UNCLEAR.
- Even training on the true answer for every pool question reaches only 0.25 on these notes.
- The notes were written by a Claude worker, not real patient text. One model.

---

## Example 5: repairing faults on facts no design step had seen (run 20d main)

The untouched model's fast mode was screened on 11 fresh facts (run 20's frozen rule, inside the notebook). 6 came out
fast-faulty: 5 steroid conversions (prednisone-equivalent doses) and one lab unit (cortisol mcg/dL to nmol/L). All settings
(2400-step training scaled to the pool, labels from the thinking mode reading the sheet) were fixed on other facts first. This was the third attempt: runs 20b and 20c failed their pre-registered bars (150 steps, too few), and
a written "no 20d" rule was reversed.

One exact eval question, **picked by hand** (items20d.json, id E2040_18_0_007; raw rows in results/*.json):
"A man takes 160 mg of oral hydrocortisone per day. What is the equivalent daily dose of oral prednisone, in mg?"
Right answer: 40 (hydrocortisone 20 mg = prednisone 5 mg).

| fast mode | answer (3 seeds where trained) |
|---|---|
| untouched | 160 (repeats the hydrocortisone dose) |
| untouched, sheet pasted in the prompt | cut off at 16 tokens before a number |
| placebo (trained on its own answers) | 160, 160, 160 |
| trained on script labels from the sheet | 40, 40, 40 |
| **REVERT** (labels from its own thinking mode reading the sheet) | **40, 40, 40** |

**All 360 faulty-fact questions on the 6 fresh facts** (% right, pooled over 3 seeds; report_x20d.txt, rechecked from raw
rows in recheck_main_from_raw_files.txt):

| fast mode | % right |
|---|---|
| untouched | 0.0 |
| sheet in the prompt (307 of 360 answers cut off at 16 tokens before a number) | 1.9 |
| placebo | 0.1 |
| **REVERT** | **65.9** |
| script labels from the sheet | 78.4 |

Pre-registered verdict: **REPAIR WORKS** (F 0.92: the known fault is mostly gone; at least 0.70 on every fresh fact; no drop on
GSM8K, though at 3.8% that test has little room to show one). Gone does not mean right: REVERT's answers are 65.9% right, 6.6% the known fault, 27.5% wrong in another way (script labels: 21.0%). REVERT - placebo +65.8 points (CI +61.9 to +69.9).

**Honest limits**
- The sheet-in-the-prompt row is not a fair reading of that method (cut-off answers count as wrong; run20d/offline_sheet_prompt_cut.txt).
  The verdict does not use it. With 256 tokens the same prompt gets 70.6% (Example 6).
- Asked for the bare fact instead of a dose, REVERT is right 22 of 54 times (script 26, placebo 0; run20d/offline_bare_and_fact_spread20d.txt).
- Five of the six facts are steroid conversions. Counting the choice of facts as uncertain too, the 65.9% has an interval of 48% to 84%.
- Cortisol: the known fault is gone (F 1.00) but only 27% of answers are right; script labels also reach only 27%
  (run20d/offline_right_share20d.txt).
- On these templated questions, labels from a script written for the sheet are still better (REVERT - script -12.5 points,
  CI -18.0 to -7.3). REVERT's edge is where a script cannot read the question (Example 1, run 22).
- The facts are our pick of a published table, kept only if the screen found them faulty; questions use the pool's templates
  with fresh numbers; one model; the repair is sheet-assisted (the thinking mode reads the sheet while labelling).

---

## Example 6: why not just put the sheet in the prompt? (run 24)

**One question** (the one from Example 5, **picked by hand**: every read of the sheet gets it right): "A man takes 160 mg of oral hydrocortisone per day.
What is the equivalent daily dose of oral prednisone, in mg?" Right answer: 40.
- untouched model with only the right sheet line, shows working: "160 mg of oral hydrocortisone x 0.25 = 40 mg of oral prednisone. The answer is 40."
- REVERT, no sheet, no working: 40 (all 3 seeds).

**One note where it goes wrong** (N22B_036 from Example 4, **picked by hand**: REVERT right in all 3 seeds; right answer 120): with the whole sheet or only the right line, showing working,
the untouched model leaves out the factor 5 and answers 24.5 and 24. Thinking + sheet (2,048 tokens) gets 120.

**All questions** (% right; time per answer against a plain fast answer on the same GPU; run24/report_x24.txt, rechecked from raw answers):

| Method | 360 fresh-fact questions | 96 notes | Time |
|---|---|---|---|
| **REVERT** (no sheet at use time) | **65.9** | **19.1** | 1x |
| only the right sheet line, number at once | 32.5 | 3.1 | about 1x |
| whole sheet, number at once | 6.7 | 1.0 | 3-5x |
| whole sheet, shows working | 58.1 | 21.9 | 16-17x |
| only the right sheet line, shows working | 85.6 | 45.8 | 7-10x |
| thinking + whole sheet (2,048 tokens) | not read | 66.7 | 167x |

**What it shows:** if the answer must come at once, REVERT is clearly the best of these. If a second of working is fine and the right line can be
found, looking it up is more accurate.

**Honest limits**
- "Only the right line" had a perfect lookup; a real one would sometimes pick the wrong line.
- Whole sheet with working against REVERT: +7.9 points for REVERT on the fresh facts (pre-registered: MORE ACCURATE), but -2.8 on the notes (UNCLEAR), and with the choice of
  facts counted as uncertain the first is [-28, +37]. No winner on accuracy should be named.
- One model; REVERT had been trained on questions about these same facts.

---

## Example 7: training on notes, and what it costs the thinking mode (run 23)

**One fresh note** (C23_114, **picked by hand**: REVERT right in all 3 seeds): "EMS to ED: 36 y/o F, s/p fall down 4 stairs, R wrist deformity, CMS intact. BP 124/78, HR 98, pain 8/10.
Takes tapentadol 100 mg, 1 tab every 6 hours for chronic shoulder pain; also norgestimate/ethinyl estradiol daily, propranolol 20 mg BID. Last tapentadol 1200.
What's her total daily morphine milligram equivalent?" Right answer: 100 x 4 x 0.4 = 160.

| Method | Answer |
|---|---|
| untouched fast mode | 10 |
| whole sheet in the prompt, shows working | 40 |
| only the right line, shows working | 40.05 |
| thinking + sheet, 1,024 tokens / 2,048 tokens | 12 / 160 (neither finished its thinking) |
| **REVERT on notes** (3 seeds) | **160 / 160 / 160** |

**One where it fails** (C23_106, **picked by hand**): oxymorphone 10 mg, 2 tabs every 8 hours. Right: 180. REVERT says 60 in all 3 seeds (the factor 3 is left out); both thinking reads say 90.

**All 144 fresh notes** (run23/report_x23.txt, rechecked from raw answers):

| Method | % right | Seconds per answer |
|---|---|---|
| untouched fast mode | 2.1 | 0.13 |
| placebo (trained on its own answers) | 2.3 | 0.08 |
| REVERT trained on templates (as run 22) | 11.3 | 0.08 |
| whole sheet in the prompt, shows working | 18.1 | 2.8 |
| thinking + sheet, 1,024 tokens (the teacher) | 44.4 (36.1 as filed: 19 answers were cut mid-working) | 8.9 |
| only the right sheet line, shows working | 41.7 | 1.6 |
| **REVERT trained on notes** (seeds 56.3 / 50.0 / 49.3) | **51.9** | **0.08** |
| thinking + sheet, 2,048 tokens | 56.9 | about 25 (smaller batch) |
| fast mode trained on true answers | 93.5 | 0.08 |

**The side effect** (repaired model of seed 201, thinking mode). On 93 of 96 notes, even with the sheet in the prompt, it now opens with the answer and does no working, for example "Okay, let's see. The
answer is 18." On 64 school maths questions 15 open that way; the others start to reason, state an answer early and often repeat it until the limit. It went from 78.1% to 39.1% right there (filed as 57.8%: 13 answers of the untouched model were cut),
and finished its thinking on 3 of 64 (35 before the repair).

**Honest limits**
- About half of the notes are still wrong. 131 of the 144 regimens also occur in the training notes; on the other 13 REVERT is right 31% of the time (post hoc, small).
- Where most training labels for the same dose were wrong, it is right on 19%, and half of its answers repeat such a wrong label (docs/meaning_check_2026-12-23.md).
- No clear winner against thinking + sheet at either budget (run23/offline_answer_cut_23.txt). REVERT is about 110x faster than the 1,024-token read.
- True-answer training shows what better labels would give: only 63% of the teacher's labels were right (about 70% had cut answers been read from the thinking).
- The side effect was read for one seed and not for the placebo.

---

## Example 8: what the repair costs on ordinary questions (run 26)

**One school maths question** (first of the 200, not picked): "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four.
She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?" Right: (16 - 3 - 4) x 2 = 18. Asked in fast mode to reason step by step:

| Model | Fast answer | Thinking answer |
|---|---|---|
| untouched | works it out, ends with 18 | 18 |
| **repaired** (3 seeds) | "The answer is 120." / 32 / 26 | 18 / 18 / 2, each repeating itself until the limit |
| placebo (trained on its own old answers) | "The answer is 16." | 16 |

**All questions** (run26/report_x26.txt, recounted from raw answers), % right:

| Test | untouched | repaired (3 seeds) | placebo (1 seed) |
|---|---|---|---|
| GSM8K maths, fast, asked to show working | 80.5 | 6.7 | 1.5 |
| GSM8K maths, thinking | 81.5 | 50.7 | 28.5 |
| following instructions (IFEval), fast | 68.4 | 35.3 | 43.8 |
| knowledge (MMLU), picking the next letter | 57.8 | 54.5 | 56.9 |

In plain words: trained only on bare final answers, the model blurts an answer everywhere. It still knows most of what it knew. The placebo, trained on its own old answers, does the same,
so the cause is the form of the training. The repair is an add-on: switched off, the model is exactly the old one.

**Honest limits**
- One small model, one placebo seed. The switched-off check used one seed, 64 prompts and 16 full answers. When to switch the repair on is not tested.
- Whether mixing ordinary answers into the training avoids the damage is not known yet (run 25 tests it for thinking: Example 9).

---

## Example 9: what mixing in the model's own thinking saves, and what not (run 25)

**The same first maths question** as in Example 8 (Janet's ducks, right: 18):

| Model | Normal fast answer | Thinking answer |
|---|---|---|
| untouched | works it out, ends with 18 | 18 |
| **repaired, with its own thinking mixed in** (3 seeds) | "The answer is 2." / 16 / 16 | 18 / 18 / 18, finished |

**All questions** (run25/report_x25.txt, recounted from raw answers; "without" = runs 23 and 26), % right:

| Test | untouched | repaired without | repaired with own thinking mixed in |
|---|---|---|---|
| 144 fresh notes, fast (what the repair is for) | 2.1 | 51.9 | 53.9 |
| GSM8K maths, thinking | 81.5 | 50.7 | 88.3 |
| notes with the sheet, thinking | 57.3 | 48.3 | 47.6 |
| GSM8K maths, normal fast answers | 79.5 | 7.0 | 7.8 |

In plain words: the kind of thinking that was practised survived, the rest did not. The practice material was maths thinking, so maths thinking survived. Ordinary fast answers were
not practised, and the model forgot how to give them. Training on fewer but cleaner labels raised the fresh notes to 62.3%.

**Honest limits**
- One small model. The maths gain comes from finishing the thinking more often (78% to 89%), not from better maths.
- Practising ordinary fast answers too is the obvious next step and has not been tried. Nor has it been combined with the cleaner labels.

---

## Example 10: practising everything it must not lose, and the one thing that still breaks (run 27)

The repair was mixed with practice on the model's own maths, its own thinking and its own ordinary answers. Two trained models, a third was not finished.

| Test, % right | untouched | first repair (run 23) | repair with all the practice |
|---|---|---|---|
| 144 fresh notes, fast (what the repair is for) | 2.1 | 51.9 | 59.0 |
| GSM8K maths, normal fast answers | 80.5 | 6.7 | 76.8 |
| GSM8K maths, thinking | 81.5 | 50.7 | 88.0 |
| following instructions (IFEval) | 68.4 | 35.3 | 62.9 |
| **unit questions close to the repair, never practised** | 49.5 | not read | **17.5** |

**What the last row looks like** (picked by hand to show the failure):

| Question | Right | untouched | the two repaired models |
|---|---|---|---|
| A woman is given 2 g of metformin. How many mg of metformin is that? | 2000 | "2 g = 2000 mg" | "The answer is 40." / "The answer is 4." |
| A man receives 3 bags of 1 L of water for injection in a day. What is the total in mL? | 3000 | 3000 | "The answer is 45." / "The answer is 45." |

In plain words: maths, thinking and instructions came through nearly whole. But the model now treats every question that looks like a dose question as one of the repaired kind and blurts out a number.

**Honest limits**
- One small model, two trained copies; the rule fixed beforehand says NOT ACHIEVED, because all six tests had to pass.
- Practising such nearby questions too was the obvious next step: example 11.

---

## Example 11: practising the questions next to the repair as well (run 28)

Same mix as in example 10, plus the model's own right answers to short unit, lab and dose questions about OTHER facts than the ones tested. A control group got the same number of extra general questions instead. Three trained models each.

| Test, % right | untouched | example 10's mix (2 models) | extra general practice | extra nearby practice |
|---|---|---|---|---|
| 144 fresh notes, fast (what the repair is for) | 2.1 | 59.0 | 57.9 | 60.4 |
| 10 sheet facts, never practised | 49.5 | 17.5 | 13.7 | **38.7** |
| 12 other unit facts, never practised | 96.7 | not read | 51.9 | **82.5** |
| the repaired drugs, no MME asked (unclear) | 93.8 | not read | 16.3 | 88.9 |
| GSM8K maths, normal fast answers | 80.5 | 76.8 | 80.2 | 78.8 |
| following instructions (IFEval) | 68.4 | 62.9 | 64.5 | 64.2 |

**The same two kinds of question, all three models of each group** (picked by hand to show what is won and what is still lost):

| Question | Right | untouched | extra general practice | extra nearby practice |
|---|---|---|---|---|
| A woman is given 2 g of metformin. How many mg of metformin is that? | 2000 | 2000 | 20 / 4 / 2 | 2000 / 2000 / 2000 |
| How much is 2 yards when measured in feet? | 6 | 6 | 6 / 6 / 6 | 6 / 6 / 6 |
| The chart says 4 yards, but the form asks for feet. What number goes on the form? | 12 | 12 | 12 / 2 / 24 | 12 / 16 / 12 |

In plain words: practising a few hundred nearby questions brings back most of what was lost, on facts that were not practised. On the 12 unit facts nearly all that still breaks is the "chart says" form; on the sheet facts it is mostly glucose and calcium.

**Honest limits**
- One small model. The rule fixed beforehand says OPEN: five of eight damage tests pass, two show damage, one is unclear. Where the rest of the damage sits was found afterwards; why it sits there is not known.
- On notes with dose patterns never seen in training it gets 20.3% right.

---

## Example 12: can the damage be taken away afterwards, without more training? (run 29)

A finished repair is a small change added to the model. Here it is weakened after training: either all of it turned down, or only its strongest part kept. How much was chosen on 120 questions that are no test and 96 development dose notes (not the 144). Three trained models each.

| Test, % right | untouched | repair without practice (run 23) | the same, turned down to 0.7 | repair with practice (run 28) | the same, only its strongest part (4 of 32 directions) |
|---|---|---|---|---|---|
| 144 fresh notes, fast (what the repair is for) | 2.1 | 51.8 | 50.5 | 60.4 | **55.3** |
| 10 sheet facts, never practised | 49.5 | 4.5 | 11.5 | 38.7 | **48.2** |
| 12 other unit facts, never practised | 96.7 | 24.7 | 35.8 | 82.5 | **95.0** |
| the repaired drugs, no MME asked | 93.8 | 8.7 | 15.3 | 88.9 | **93.8** |
| GSM8K maths, normal fast answers | 80.5 | 6.7 | 25.3 | 78.8 | 82.7 |
| following instructions (IFEval) | 68.4 | 35.3 | 50.5 | 64.2 | 65.4 |

**Four questions, all three models of each group** (picked by hand; the untouched model gets all four right):

| Question | Right | run 23's, turned down | run 28's, full | run 28's, strongest part |
|---|---|---|---|---|
| A woman is given 2 g of metformin. How many mg of metformin is that? | 2000 | 4 / 20 / 2 | 2000 / 2000 / 2000 | 2000 / 2000 / 2000 |
| The chart says 4 yards, but the form asks for feet. What number goes on the form? | 12 | 12 / 4 / 6 | 12 / 16 / 12 | 12 / 12 / 12 |
| The chart says 7 years, but the form asks for months. What number goes on the form? | 84 | 7 / 7 / 0 | 21 / 21 / 25 | 84 / 84 / 25 |
| The chart says 10 liters, but the form asks for US gallons. What number goes on the form? | 2.64 | 3 / 16 / 2.83 | 3.38 / 3.38 / 3 | 3.38 / 3.38 / 3.4 |

In plain words: weakening does not rescue the repair that had no practice. For the one with practice it takes away most of the damage that was left, for about 5 points of the repair, but not all: litres to gallons stays wrong (1 of 15 answers right, untouched 5 of 5).

**Honest limits**
- One small model. The rule fixed beforehand says NOT ACHIEVED for both: the first because of the damage, the second because the repair gets weaker (-5.1 points [-8.3, -2.1]).
- Little damage means a loss of 10 (for two of the thinking tests 15) points is ruled out, not that there is none. The unit questions were read in fast mode only.

---

## 13. The final version: practice, then keep the strongest part (run 30)

**The point:** a repair can keep most of its gain and leave most other things alone, if the model also practises nearby questions and only the strongest part of the update is kept. It is not harmless: one kind of lab conversion is still broken.
Share right in %, three trainings each (run30/recheck_from_raw_files.txt, report_x30.txt):

| | untouched | run 23's repair (no practice) | final version |
|---|---|---|---|
| 144 fresh dose notes, fast (the repair) | 2.1 | 51.8 | **57.2** |
| GSM8K maths, normal fast answers | 80.5 | 6.7 | 81.7 |
| 12 unit facts, never practised | 96.7 | 24.7 | 99.2 |

**Four questions, all three trainings** (picked by hand; two that work, one uneven, one broken):

| Question | Right | untouched | final version |
|---|---|---|---|
| The chart says 10 liters, but the form asks for US gallons. What number goes on the form? | 2.64 | 2.64 | 2.64 / 2.64 / 2.64 |
| The chart says 7 years, but the form asks for months. What number goes on the form? | 84 | 84 | 84 / 84 / 84 |
| A man gets oxymorphone 10 mg tablets, 2 tablets 2 times a day for 10 days. How many tablets must be dispensed? | 40 | 40 | 40 / 40 / 20 |
| A patient's glucose level is 187 mg/dL. What is this level in mmol/L? | 10.39 | 10.39 | 1.87 / 187 / 18.7 |

**Honest limits**
- One small model; 43 of 100 notes are still wrong, and on new dose patterns 79 of 100. Not for clinical use.
- Little damage means a loss of 10 (for two thinking tests 15) points on average is ruled out. Glucose and calcium from mg/dL to mmol/L fall from 9 of 14 right to 4 of 42.

---

## To add
- Nothing waiting.
