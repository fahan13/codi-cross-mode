# CODI cross-mode / REVERT: when can a model's thinking mode repair its fast mode?

ATML course project (Fall 2026), aiming at a paper. Some models can answer in two ways with the same weights: a **thinking mode** (visible working) and a
**fast mode** (a direct answer, or hidden thoughts in CODI models). The fast mode gets some facts wrong and nobody can see why.

**REVERT** (Repair Errors Via Explicit Reasoning Traces), as it stands after run 20d:
1. quiz the fast mode with questions built from an expert fact sheet and list the facts it fails;
2. let the same model, thinking with that sheet in its prompt, answer new questions on those facts;
3. retrain the fast mode on those answers.

Main result so far (run 20d, Qwen3-1.7B, 6 fresh dose and lab facts): fast answers go from 0% to 65.9% right, against 0.1% for a placebo and 78.4% for labels
from a script. It is one small model, and pasting the sheet into the prompt is a real rival: at the same speed REVERT is more accurate (65.9% against 32.5% with
the right line looked up), but with room for a short written working that lookup reaches 85.6% at about 7 times the time (run 24). Trained on
free-written notes, REVERT gets 51.9% of 144 fresh notes right (untouched 2.1%, thinking with the sheet 44.4% or 56.9% depending on its token budget, no clear winner), but the
repaired model is damaged: it mostly answers without finishing its thinking (run 23) and loses much of its normal fast answers (run 26). Runs 25 to 31 ask whether
the repair can be had with little damage elsewhere. Mixing in practice on what the model must not lose keeps the repair (60.4% of the fresh notes) and shows little damage on five of eight tests
(maths, instructions, thinking), but short unit questions that were not practised still get worse (96.7% to 82.5% and 49.5% to 38.7%) and one test is unclear, so the verdict is OPEN (run 28). Weakening
a finished repair without more training leaves run 23's repair badly damaged. For run 28's (keeping only the strongest part of the update) all eight tests then show little damage, but the repair drops to 55.3%, so the
preset rule still says NOT ACHIEVED, and one unit fact (litres to gallons) stays broken (run 29). The final version does both, with wider practice and everything fixed beforehand (run 30): 57.2% of the fresh notes right and little damage on all ten tests, which meets the preset rule. "Little" means average
losses of 10 or 15 points are ruled out: converting glucose and calcium from mg/dL to mmol/L is still mostly broken, notes with new dose patterns stay at 20.8%, and eight of the ten tests were known before. More training answers from longer thinking (run 31, built on run 28) lift the 144 notes to 69.7%, but not a second set of 96 notes, and damage questions about the same drugs more. Runs 1-19 developed the idea on
faults we planted, with a checker that filtered the labels; the current version no longer uses that checker.

**Scope:** REVERT checks a model against a sheet of facts you choose; it does not see faults outside that sheet.

**Start here:** [`cross_mode_idea/docs/revert_definition.md`](cross_mode_idea/docs/revert_definition.md) (definition, results with limits), then
[`cross_mode_idea/CLAUDE.md`](cross_mode_idea/CLAUDE.md) (one line per run). Numbers: `cross_mode_idea/record/00_project_record.pdf` and each run's `report_*.txt`.

## Layout

- `cross_mode_idea/runN/`: one folder per run (design file, runner notebook, results zip, report, recheck,
  `offline_*.txt` analyses, `source/` code).
- `cross_mode_idea/record/`: project record and per-run PDFs; sources and builder in `record/build/`.
- `cross_mode_idea/docs/`: definition, audits, roadmap, paper list and notes between runs; `archive/` = old state files.
- `cross_mode_idea/proposal/`, `reports/`, `check_v0/`: proposals, earlier reports, first check prototype.

The single-zip bundle (`CODI_cross_mode_bundle.zip`) is not committed; rebuild it with
`record/build/make_record.py --zip`. Trained model states live on Kaggle.
