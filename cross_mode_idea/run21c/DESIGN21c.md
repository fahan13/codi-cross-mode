# DESIGN21c: head-to-head. REVERT vs script labels and the other baselines on the same items

Pre-registered and frozen 2026-12-20 (UTC), before any run-20b result existed.

## 1. Why this run exists
Fahan expects the professor to ask: "Why REVERT? Can't you just write a script that turns the sheet into labels and train the
fast mode on them?" Fahan asked for a direct head-to-head comparison that is easy to show. The panel was council Skeptic and
Strategist plus 16-minds ENTP (workflow/tasks/2026-12-20-why-revert/panel.md).

Honest prior: on templated questions the sheet plus a formula IS the answer key. In run 16, answer-key labels tied REVERT
(0.95 vs 0.97). So this run measures whether REVERT matches what a script gets, without anyone writing the script. It does not
claim that REVERT beats a script on these questions.

## 2. Arms (run 20b's items, pools, seeds 201-203; 20b's steps, lr and batch)
| arm | what the fast mode is trained on | source |
|---|---|---|
| untouched (U) | nothing | 20b |
| sheet in prompt (SP) | nothing; the sheet is pasted before each question | 20b |
| placebo (PLAC) | its own fast answers on the pool | 20b |
| unchecked labels (UNF) | every thinking label, no checker | 20b |
| REVERT (TOOL) | checked thinking labels (after step 1 for two-step facts) | 20b |
| script labels (KEY) | the answer key for EVERY pool item (fact items: the sheet's gold; GSM8K items: the dataset answer), from the untouched model, training seed 1000 x seed + 4 | new |

- **KEY is the best any script can do here.** Every pool question is templated, so a correct parser plus the sheet produces
  exactly these labels. We use the generator's stored golds instead of writing a parser that would reproduce them.
- **TOOL is retrained here.** This is 20b's own job (same code, labels, step-1 state and seed), so it can also be read on the
  outside questions, because 20b did not keep its trained adapters.
- **Sanity check:** the retrained TOOL's right share on the faulty facts must be within 0.10 of 20b's TOOL. If it is not,
  the MedCalc row of REVERT is flagged.

## 3. Outside questions (MedCalc-Bench v1.2, pinned revision 915b1aad...)
- Every "Morphine Milligram Equivalents" row in the test and train files, with drugs on the sheet (screen 20's rule drops
  buccal fentanyl and buprenorphine).
- There are 94 MME rows before the drop. Their notes are another group's multi-drug template ("A patient takes 30 mg of
  Methadone 3 times a day and ..."), which is NOT free text.
- They test whether each arm's fix carries over to an outside question format. A fast answer counts as right if it falls in
  MedCalc's [lower, upper] limits.
- Arms read on them: U and SP (job UMC), REVERT (retrained TOOL) and KEY. PLAC and UNF are not read: their adapters were not
  kept.

## 4. Head-to-head table (the figure for the report; descriptive)
- **Columns, per arm, on the same items:**
  - right share and fault-hit share on the eval applied items of the screen's fast-faulty facts;
  - right share on the other facts' items (collateral);
  - GSM8K right share;
  - MedCalc MME right share.
- **Per-seed values** are given for the first column.
- **Chart:** `head_to_head_21c.png` draws the faulty-facts, GSM8K and MedCalc columns.

## 5. Pre-registered comparison (one)
d = REVERT's right share minus KEY's right share, on the fast-faulty facts' eval applied items. Seeds are averaged per item,
and the bootstrap is clustered by number tuple (B = 4000, seed 2021).

| verdict | rule |
|---|---|
| REVERT MATCHES THE SCRIPT | 95% CI inside [-0.10, +0.10] |
| SCRIPT BETTER | not MATCHES, and the CI upper end < 0 |
| REVERT BETTER | not MATCHES, and the CI lower end > 0 |
| UNCLEAR | otherwise |
| NOT ASSESSABLE | fewer than 2 seeds with both arms |

There is no gate: it runs whatever 20b's verdict was. If REVERT fails, KEY shows whether the labels or the training recipe
is the problem.

## 6. What it cannot say
- **It cannot show REVERT beats a script.** Every question here can be parsed by a script, MedCalc's included.
- **REVERT's real case must come from formats a script cannot parse.** That needs a format test that this run does not do:
  a pool with question formats the script was not written for, measuring who still makes right labels. It is planned
  separately. REVERT's other cases are the readable written evidence (21a) and the one tool across formats.
- **KEY starts from the untouched model without step 1.** That is what a script user would do.
- One model, 3 seeds.

## 7. Run and cost
- Kaggle: import `run21c_runner.ipynb`, then Add Input -> Your Work -> the FINISHED run 20b version. Use T4 x2 and Internet
  ON, then Save & Run All.
- Jobs: UMC, then KEY and TOOL per seed.
- Estimate (a guess from 20b attempt 1's 13-minute U read): about 25 min per KEY or TOOL job. That is about 2.5-3 GPU-h,
  roughly 1.5 h wall on two GPUs.
- It can run alongside or after 21b. Resume: attach the stopped 21c version as well.
