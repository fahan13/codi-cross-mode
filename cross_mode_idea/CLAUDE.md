# cross_mode_idea

Last updated: 2026-12-27

## Purpose
When can a model's thinking mode repair its fast mode? REVERT (Repair Errors Via Explicit Reasoning Traces), as in run 20d: (1) quiz the fast mode with
questions built from a fact sheet and list the facts it fails; (2) the same model, thinking with the sheet in its prompt, answers new questions on them;
(3) retrain the fast mode on those answers. No checker filter, no step that fixes thinking first: those belong to runs 11-20c.
**The one definition, limits and do-not-claim list: docs/revert_definition.md.**

## Status
Recipe frozen; claims up to run 31 set; main version: run 30. Next steps: docs/roadmap_after_course.md. Runs:

| Run | Model | Verdict (numbers: record/00_project_record.pdf; from run 20 also runN/report_*.txt and offline_*.txt) |
|---|---|---|
| 1-3 | GPT-2 CODI | hidden-mode habit transfers to the written mode; it lives in how the question is read |
| 4 | GPT-2 | label-free repair of the hidden mode 57 -> 1.8%; written-only repair hides the fault |
| 5-6 | LLaMA-1B | replicates; better labels (calculator finishes the working) 64 -> 3.2% |
| 7 | LLaMA-1B | frozen method confirmed on new seeds and a second rule (share 0.96 / 0.99) |
| 8 | LLaMA-1B | different fault kind (subtraction as addition): holds in part (share 0.56) |
| 9 | LLaMA-1B | repair on natural (unplanted) errors: no effect |
| 10 / 10b | Qwen3-1.7B | 10 not assessable (setup broke thinking); 10b leak + check hold, repair partial |
| 11 | Qwen3-1.7B | checker-filtered labels: WORKS (share 0.96) |
| 12 / 12b | Qwen3 | calculator-blind unit fault: strong leak, no judge model (up to 4B) sees it |
| 13 | Qwen3 | fact-table filter repairs (0.63) but no better than calculator alone |
| 14 | Qwen3 | both-mode fault not harder; the model just cannot make right examples |
| 15a / 15b | Qwen3 | spec-prompted labels repair a both-mode fault (0.93; one arm lost 26.7 points in thinking mode); ROME edit stays local |
| 16 | Qwen3 | two-step repair (spec, thinking, fast): 0.97 |
| 17 | Qwen3 | G1 PASS: frozen tool repairs all 3 known faults (same models and questions, new seeds) |
| 18 | Qwen3 | G3 blind test: NOT TESTABLE (planting rule miscalibrated) |
| 19 | Qwen3 | G3b blind re-run: PASS on templated questions (3 testable drawn facts, F_sh 1.00; natural not assessed); spec in prompt 0.32 |
| 20 | Qwen3 (untouched, as all below) | natural dose/unit fault screen: GO, AUDIT CHANGE NEEDED: 11 of 18 facts fast-faulty; thinking also mostly wrong on 8 |
| 20b | Qwen3 | REPAIR FAILS (near miss): F 0.55 (needed 0.6); unfiltered labels the same; 150 steps, later shown too few |
| 20c | Qwen3 | follow-up: REPAIR FAILS: F 0.49, 12.4% -> 34.0% right; its "no 20d" rule was reversed |
| 20d | Qwen3 | third attempt (2,400 steps, sheet labels): REPAIR WORKS on 6 fresh facts: % right untouched 0.0, placebo 0.1, REVERT 65.9 (27.5 other wrong), script labels 78.4 |
| 21a | Qwen3 | trace audit: WEAK: precision 0.625, flag-all 0.611 (recall 10/11) |
| 21b | Qwen3 | wrong-sheet arm: NOT RUN (gate); in git history (44f88b2) |
| 21c | Qwen3 | head-to-head at 150 steps: SCRIPT BETTER: script labels 47.0% right, REVERT 35.2%, placebo 12.9%, untouched 11.8% |
| 22 | Qwen3 | 4 question formats (v2): REVERT REACHES FORMATS THE SCRIPT CANNOT: new formats REVERT 0.573, script 0.340, placebo 0.052, parser per format 0.708 |
| 22b | Qwen3 | 96 free-written notes, timed: REVERT 0.19, placebo 0.03 (UNCLEAR), thinking + sheet 0.55 (capped) at 119x time; fast + sheet 0.01 but 45/96 cut at 16 tokens |
| 23 | Qwen3 (untouched) | trained on teacher-labelled notes, read on 144 fresh ones: REVERT 51.9% (placebo 2.3, true answers 93.5); no clear winner against thinking + sheet (44.4 at 1,024 tokens, post hoc fix, 56.9 at 2,048; frozen verdict BEATS not claimed); the repair damages the thinking mode |
| 24 | Qwen3 (untouched) | sheet in the prompt vs REVERT (65.9% fresh / 19.1% notes): REVERT wins at equal speed (right line, number at once: 32.5 / 3.1); whole sheet with working 58.1 / 21.9 (REVERT MORE ACCURATE / UNCLEAR); right line with working 85.6 / 45.8 beats REVERT at 7-10x the time |
| 25 | Qwen3 (untouched) | run 23's repair with the model's own thinking mixed in: thinking on GSM8K PREVENTED from breaking (81.5% untouched, 88.3% with replay, 50.7% without), on notes + sheet UNCLEAR (57.3% -> 47.6%), NO LARGE COST on fresh notes (53.9% against 51.9%); cleaner labels HELP (62.3%); normal fast answers still broken (GSM8K 79.5% -> 7.8%) |
| 26 | Qwen3 (untouched) | side effects: LARGE DAMAGE in thinking (GSM8K 81.5% -> 50.7%, MMLU 80.2% -> 59.0%) and in normal fast answers (GSM8K 80.5% -> 6.7%, IFEval 68.4% -> 35.3%); the placebo is damaged too; knowledge itself loses about 3 to 6 points; adapter off = untouched |
| 27 | Qwen3 (untouched) | one repair that also practises what it must not lose, 2 seeds: PROVISIONAL, NOT ACHIEVED: repair kept (59.0% on fresh notes), little damage on five tests, LARGE DAMAGE on nearby unit questions, not practised (49.5% -> 17.5%) |
| 28 | Qwen3 | run 27 + practice on nearby questions, 3 seeds: OPEN: repair kept (60.4%), of eight tests five little damage, one unclear, two damaged (unpractised unit questions 49.5% -> 38.7%, 96.7% -> 82.5%); NEARBY PRACTICE HELPS (+27 points) |
| 29 | saved repairs | weakened, 3 seeds: both NOT ACHIEVED: run 23's keeps LARGE DAMAGE; run 28's cut to 4 of 32 directions: little damage, but REPAIR WEAKER (60.4% -> 55.3%) |
| 30 | Qwen3 | run 28 with wider nearby practice, then cut to 4 directions, 3 seeds: A REPAIR WITH LITTLE DAMAGE, all ten tests; repair 57.2%; glucose, calcium to mmol/L still broken; main version |
| 31 | Qwen3 | run 28 + 651 labels: BETTER on confirm notes (69.7%), not on dev; OPEN, 4 of 8 tests damaged |
| 33 | saved repairs | run 32 (not filed), run 30's cut: FROZEN, not run |
| 34 | - | STOPPED, no data |

## Files
- `run1/` `run2/` `run3/` `run4/` `run5/` `run6/` `run7/` `run8/` `run9/` `run10/` `run10b/` `run11/`
  `run12/` `run12b/` `run13/` `run14/` `run15/` `run16/` `run17/` `run18/` `run19/` `run20/` `run20b/` `run20c/` `run20d/` `run21a/` `run21c/` `run22/` `run22b/` `run23/` `run24/` `run25/` `run26/` `run27/` `run28/` `run29/` `run30/` `run31/` `run33/` `run34/`: each with its CLAUDE.md
- `practicality/`: ideas only
- `docs/`: revert_definition.md (read first), roadmap, audits, paper list, notes, archive
- `record/`: project record PDF (runs 1-22b) + per-run PDFs; sources in `record/build/`
- `proposal/` `reports/` `check_v0/`: historical

## Rules
- A new run = a new `runN/` folder; how: workflow/WORKFLOW.md, with every line of workflow/CARRY_FORWARD.md answered in its design. Never edit a done run.
- When a run comes back: add its row above, update its runN/CLAUDE.md, docs/roadmap_after_course.md, docs/revert_definition.md if a claim or limit changes, and the record.
- Kaggle: notebook source under 1 MB (never embed data); never rely on file-listing order; local tests use a tiny CPU stand-in.
