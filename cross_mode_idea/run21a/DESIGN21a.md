# DESIGN21a: label-free written-mode audit, read from run 20b's stored labels (0 GPU-h)

Pre-registered 2026-12-20 (UTC), before any complete run-20b label file existed (attempt 1 crashed; nothing of it was
analysed). Frozen in FREEZE.txt. Panel: council Skeptic and Strategist plus 16-minds INTJ all ranked this first
(workflow/tasks/2026-12-20-next-run/panel.md).

## 1. Question
REVERT's audit so far is a bare-fact quiz of both modes. It never uses the written mode, and run 20's screen showed it
cannot see misuse faults (9 of 11). Can the WRITTEN mode itself (its labels plus the frozen checker, with no answer key)
find which facts the untouched model's fast mode gets wrong?

## 2. Data (no new model runs)
- Run 20b's output folder: `items20b.json` and `labels/L0_s{201,202,203}.json`. For every pool item, L0 holds:
  - the untouched model's prefilled-FAST answer (`fast_text`);
  - its thinking trace and label;
  - the frozen checker's outcome (`ok`, re-applied by the corrected checker, DESIGN20b 9c).
- Only L0 is used. S1 labels, results and trained models are not used.
- Truth comes from run 20's filed screen, `run20/summary_x20.json`:
  - fast truth: the 11 `fast_faulty` facts, out of 18;
  - any-mode truth: those 11 plus facts with `think_faulty`, plus `think_only` (glucose, triglycerides), giving 13.
- The screen used its own frozen bank items. 20b's pools draw fresh number tuples from the same templates.

## 3. Equal items per fact
A 20b pool holds about 60 applied items for each screen-faulty fact and 12 for each other fact, so pool size would leak the
truth. For each seed and fact, the first 12 applied items in sha1("21a|" + id) order are used: 36 per fact pooled.

## 4. Item status (no answer key)
- **confirmed:** the checker passed the thinking label, and the fast answer parses (run 20's FAST parser) and matches the
  label (run 20's `match`, TOL_RIGHT 1.5%, or rounded to the fast answer's own decimals).
- **disagree:** the checker passed the label, but the fast answer differs or does not parse.
- **unverified:** the checker failed the label, or there is no label.

## 5. Flaggers (per fact, pooled over seeds)
- **W (primary):** flag when the confirmed share is below 0.5, i.e. the written mode cannot vouch for the fast answer on most
  items.
- **D (component):** flag when at least 25% of checker-passed labels disagree, given at least 6 passed labels.
- **K (component):** flag when at least half the labels fail the checker.

Note: K tests the checker, which reads the sheet. So the audit needs no answer key but is spec-based, the same as REVERT.

## 6. Verdict (pre-registered)
**WRITTEN-MODE AUDIT WORKS** if all three hold:
1. W finds at least 8 of the 11 fast-faulty facts.
2. W's precision against the fast truth is at least 0.80. Flag-all gives 11/18 = 0.61.
3. Each seed alone (12 items per fact) gives the same W flag as the pooled read on at least 15 of 18 facts, in at least 2 of
   3 seeds.

Otherwise the verdict is **WRITTEN-MODE AUDIT WEAK**, reported with the counts. Fewer than 2 seeds' L0 files gives **NOT
ASSESSABLE**.

Baselines reported alongside:
- flag-all: recall 11/11, precision 0.61;
- REVERT's old bare quiz: the screen's BARE facts, recall 2/11, precision 1.0;
- the planted-cell audit recall 5/9 (run 19) is context only, from a different setting.

## 7. Readings (reported, not part of the verdict)
- W, D and K are each scored against both the fast truth and the any-mode truth.
- **Expected false positives:** the 2 think-only facts (glucose, triglycerides) are expected to be W false positives
  against the fast truth. They are real faults of the written mode, which is why the any-mode score is reported too.
- **Routing:** for each W-flagged fast fault, the audit's route (unverified share at least 0.5 gives two-step, else
  self-repair) is compared with the screen's route (10 two-step, g>mg self-repair).
- **Item table:** truth group x audit status x the fast answer's class by the answer key (right / hit / wrong / none /
  other_unit), over the full pools. This shows how often a "confirmed" fast answer is in fact wrong (both modes wrong and the
  checker passed). The answer key is used ONLY here.

## 8. What it cannot say
- One model, templated items, and the faults the screen found on one 18-fact sheet.
- The truth comes from the same templates (different numbers).
- A WORKS verdict says the written mode plus checker can route the repair. It does not say the audit is free of the spec.

## 9. Run
`python source/analysis_x21a.py <run20b output folder> ../run20/summary_x20.json [out dir]` writes `report_x21a.txt` and
`summary_x21a.json`. CPU, seconds. It runs as soon as run20b_results.zip is back, before 20b's verdict is read.
