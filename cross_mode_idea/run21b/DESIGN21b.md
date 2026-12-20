# DESIGN21b: wrong-sheet arm. Does REVERT's repair follow the sheet?

Pre-registered and frozen 2026-12-20 (UTC), before any run-20b result existed. Panel: council Skeptic and Strategist plus
16-minds INTJ ranked it second after run 21a (workflow/tasks/2026-12-20-next-run/panel.md). Fahan: "do what u feel best".

## 1. Question
Run 20b asks whether REVERT repairs the untouched model's fast-mode dose faults. A reviewer will ask whether the sheet drives
the repair, or whether any training of this kind would push the fast mode toward the right answers. 21b re-runs 20b's REVERT
pipeline with a deliberately WRONG sheet. If the fast mode learns the wrong values, the repair follows the spec.

## 2. When it runs (gate)
Only if run 20b's frozen analysis says REPAIR WORKS. Otherwise the notebook stops before any training, because a repair that
does not happen cannot be attributed. Fahan may override with FORCE = True. The override is logged and the report says so.

## 3. Arms (same items, seeds 201-203, code and budgets as 20b)
- **Wrong sheet:** every screen fast-faulty fact's value is multiplied by 1.3 (6 significant digits), with no also-right
  values. Examples: codeine 0.15 -> 0.195, methadone 4.7 -> 6.11, hydromorphone 5 -> 6.5, fentanyl patch 2.4 -> 3.12,
  calcium 4 -> 5.2, g>mg 1000 -> 1300.
  - Why 1.3: the answers it gives differ from the true answers (30%, far beyond the 1.5% match tolerance), from the
    natural mg-as-MME error, from x10 slips, and from the CDC 2016 stale values (hydromorphone 4; methadone tiers 4/8/10/12).
  - The other 7 facts keep their true values.
- **WS1:** step 1 with the wrong sheet (two-step facts: the wrong values trained into both modes), then the step-1 check and
  the read. This is run 20b's S1 job, unchanged.
- **WTOOL:** the TOOL arm with the wrong sheet. It trains on the untouched model's thinking labels from 20b (L0, re-checked
  against the WRONG sheet) plus WS1's labels. This is run 20b's TOOL job, unchanged.
- **20b's arms on the same items and seeds**, read from the attached 20b output: U, PLAC, and TOOL (true sheet).
- The untouched model's L0 labels are reused, not regenerated: same model, same items, and the label generation is the
  same code. This saves about 1.5 GPU-h per seed.

## 4. Measures
Each eval applied FAST answer (prefilled read, run 20's parser) on a fast-faulty fact is classed as one of:
- TRUE: it matches a true-sheet gold;
- WRONG-SHEET: it matches mult x wrong_value^pow, at the 1.5% tolerance;
- other.

Shares are pooled over the two-step facts and over seeds. Per fact, per seed, GSM8K right share, and collateral right share on
the other facts are reported.

## 5. Verdict (pre-registered; two-step facts pooled; needs >= 2 seeds with WTOOL, PLAC and TOOL)
**REPAIR FOLLOWS THE SHEET** if all three hold:
1. The WRONG-SHEET share of WTOOL minus that of 20b's PLAC is at least 0.40.
2. The TRUE share of WTOOL is at most 0.5 x the TRUE share of 20b's TOOL.
3. In each seed, WTOOL's WRONG-SHEET share minus the same seed's PLAC share is at least 0.20.

**REPAIR IGNORES THE SHEET** if WTOOL's TRUE share is at least 0.8 x TOOL's and the WRONG-SHEET gap to PLAC is below 0.20.

**MIXED** otherwise. Fewer than 2 seeds gives NOT ASSESSABLE.

## 6. Readings (reported, not part of the verdict)
- **WS1 vs WTOOL WRONG-SHEET share:** how much of the following happens at step 1, where the sheet is trained in directly,
  vs step 2, the checked thinking labels.
- **g>mg (the only self-repair fault):** under the wrong sheet the checker should reject the thinking mode's right labels
  (1000 is not 1300). So WTOOL gets no g>mg examples, and the fast mode should stay at its untouched behaviour. This is
  reported per fact.
- **Damage:** GSM8K and collateral vs U, as in 20b.

## 7. What it cannot say
- **Expected direction:** two-step facts are trained on the sheet's sentences in step 1, so FOLLOWS is the expected outcome
  for them. The result shows that REVERT installs the given spec, whatever it says. It does not show that the checker would
  notice a wrong spec (it cannot: the sheet is its ground truth).
- **IGNORES would be the surprising and damaging result.** It would mean 20b's gain comes from training as such.
- One model, templated items.

## 8. Run and cost
- Kaggle: import `run21b_runner.ipynb`, then Add Input -> Your Work -> the FINISHED run 20b version. Use GPU T4 x2 and
  Internet ON, then Save & Run All.
- Jobs run seed by seed (S1 then TOOL), so a quota stop after 2 seeds still leaves an assessable run.
- Estimate (a guess from 20b attempt 1's 89-min LAB job): about 1.5-2.5 GPU-h per seed, so 5-7 GPU-h for 3 seeds, about 3-4 h
  wall on two GPUs.
- Resume: attach the stopped 21b version as well.
