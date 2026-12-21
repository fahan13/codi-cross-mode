# cross_mode_idea

Last updated: 2026-12-21

## Purpose
The research: a fault planted in a model's hidden (fast / latent) mode shows up in its written mode, where a cheap
checker catches it, and the written mode then makes labels that repair the hidden mode with no answer key.
Method name: REVERT (Recognize Errors Via Explicit traces, Repair Them). The fact list it checks against = "domain spec".

## Status
Runs 1-19 done (run 19 = G3b blind re-run: PASS, filed 2026-12-19). Run 20 (natural dose-fault screen) done 2026-12-20: GO, AUDIT CHANGE NEEDED (11 fast-faulty facts); run 20b (phase 2) done 2026-12-20: REPAIR FAILS (near miss); run 21a: WRITTEN-MODE AUDIT WEAK; run 21c: SCRIPT BETTER; run 20c: REPAIR FAILS; run 20d (new attempt at Fahan's ask, verdict on fresh facts): pilot done 2026-12-21 (CEILING GO: 2400 steps, sheet-reading labels 92% right, no vote, checker flags only); main run done 2026-12-21: REPAIR WORKS on 6 fresh facts; run 22 v2 done 2026-12-21: REVERT REACHES FORMATS THE SCRIPT CANNOT; run 22b done 2026-12-21 (held-out notes: BEATS FAST + SHEET; vs placebo UNCLEAR).
Latest review (2026-12-19, after run 19): run 19 = templated-only PASS; docs/review_after_run19_2026-12-19.md. Story so far, one line per run:

| Run | Model | Verdict (full numbers: record/00_project_record.pdf) |
|---|---|---|
| 1-3 | GPT-2 CODI | hidden-mode habit transfers to the written mode; it lives in how the question is read |
| 4 | GPT-2 | label-free repair of the hidden mode 57 -> 1.8%; written-only repair hides the fault |
| 5-6 | LLaMA-1B | replicates; better labels (calculator finishes the working) 64 -> 3.2% |
| 7 | LLaMA-1B | frozen method confirmed on new seeds and a second rule (share 0.96 / 0.99) |
| 8 | LLaMA-1B | different fault kind (subtraction as addition): holds in part (share 0.56) |
| 9 | LLaMA-1B | repair on natural (unplanted) errors: no effect |
| 10 / 10b | Qwen3-1.7B | 10 not assessable (setup broke thinking); 10b leak + check hold, repair partial |
| 11 | Qwen3-1.7B | checker-filtered labels: FILTERED REPAIR WORKS (share 0.96) |
| 12 / 12b | Qwen3 | calculator-blind unit fault: strong leak, no judge model (up to 4B) sees it |
| 13 | Qwen3 | fact-table filter repairs (0.63) but no better than calculator alone |
| 14 | Qwen3 | both-mode fault not harder; the model just cannot make right examples |
| 15a / 15b | Qwen3 | spec-prompted labels repair a both-mode fault (0.93); ROME edit stays local |
| 16 | Qwen3 | two-step repair (spec fixes thinking, thinking fixes fast): 0.97 |
| 17 | Qwen3 | G1 PASS: frozen REVERT tool repairs all 3 known faults on fresh seeds |
| 18 | Qwen3 | G3 blind test: NOT TESTABLE (planting rule miscalibrated); exploratory |
| 19 | Qwen3 | G3b blind re-run: PASS (3 testable drawn facts, F_sh 1.00, recovery 1.44); spec in prompt does not match (0.32) |
| 20 | Qwen3 (untouched) | natural dose/unit fault screen: GO, AUDIT CHANGE NEEDED: 11 facts fast-faulty (fast mode gives the mg dose as the MME), 10 also wrong in thinking |
| 20b | Qwen3 (untouched) | phase 2: REPAIR FAILS (near miss): REVERT F 0.55 (needed 0.6), recovery +0.31 (needed +0.36); fault share 1.00 -> ~0.3 on most MME facts, not methadone/fentanyl; = unchecked labels 0.55 > sheet in prompt 0.28 |
| 20c | Qwen3 (untouched) | the one follow-up (2 diagnosed fixes, new seeds; gate opened): REPAIR FAILS again: F 0.49, % right untouched 12.4% -> REVERT 34.0% (20b 35.2%); fix to the checker worked, fix to step 1 made labels worse; last attempt |
| 20d | Qwen3 (untouched) | new attempt (pilot: 2400 steps, sheet-reading labels): REPAIR WORKS on 6 fresh screened facts (F 0.92; % right untouched 0.0, placebo 0.1, REVERT 65.9, script labels 78.4) |
| 21a | Qwen3 (untouched) | written-mode audit, no answer key: WEAK: finds 10/11 fast faults (bare quiz 2/11) but precision 0.625 (needed 0.8; flag-all 0.61) |
| 21b | Qwen3 (untouched) | wrong-sheet arm: frozen 2026-12-20; NOT RUN (gate: 20b did not give REPAIR WORKS); folder removed 2026-12-21 as unused (git history, commit 44f88b2) |
| 21c | Qwen3 (untouched) | head-to-head: SCRIPT BETTER: % right on faulty-fact questions script labels 47.0%, unchecked labels 46.8%, REVERT 35.2%, placebo 12.9%, untouched 11.8% (REVERT - script -0.118 [-0.158, -0.078]); 20c gate opens (KEY F 0.70) |
| 22 | Qwen3 (untouched) | format test for 'why not a script?': frozen script (written for 20b's wording) vs REVERT, placebo and a parser for every format, on dose questions in 4 formats (shorthand, number words, tablet notes): frozen 2026-12-20; re-frozen 2026-12-21 with the 20d pilot's settings (run22v2; v1 notebook removed as unused after the pilot's CEILING GO); v2 done 2026-12-21: REVERT REACHES FORMATS THE SCRIPT CANNOT (new formats Q+W+C: REVERT 0.573, script 0.340, placebo 0.052, parser for every format 0.708; REVERT - script +0.233 [0.149, 0.313]) |
| 22b | Qwen3 (untouched) | reviewer baselines on 22 v2's labels: fast/thinking + sheet, script as calculator, 96 held-out notes, every read timed: done: notes REVERT 0.19, fast+sheet 0.01 (BEATS), placebo 0.03 (UNCLEAR), thinking+sheet 0.55 at 119x time |
| 23 | Qwen3 (untouched) | REVERT trained on ~1,600 teacher-labelled notes, read on 144 fresh notes; re-frozen as v2 before data; waiting for Kaggle |
| 24 | Qwen3 (untouched) | fair reads of the sheet in the prompt vs REVERT's filed answers; no training; frozen, waiting for Kaggle |

## Files
- `run1/` ... `run19/` (incl. `run2/` `run3/` `run4/` `run5/` `run6/` `run7/` `run8/` `run9/` `run10/` `run10b/` `run11/`
  `run12/` `run12b/` `run13/` `run14/` `run15/` `run16/` `run17/` `run18/` `run19/` `run20/` `run20b/` `run20c/` `run20d/` `run21a/` `run21c/` `run22/` `run22b/` `run23/` `run24/`): one folder per run, each with its own CLAUDE.md
- `practicality/`: practical uses of REVERT and real-world pack ideas (dose sheet, MedCalc plan); ideas, not results
- `docs/`: notes between runs (surveys, audits, council decisions, next-step plans, paper outline)
- `record/`: full project record PDF (runs 1-19) + per-run PDFs; sources and builder in `record/build/`
- `proposal/`: course proposals (v2 current)
- Removed 2026-12-21 as unused (git history): run21b (never run), run 22's v1 notebook, run 2's first design draft and unrun notebook edit, the superseded v1 2-page proposal and v2 results report
- `reports/`: earlier results reports (historical)
- `check_v0/`: first check prototype (historical)
- `CLAUDE_HANDOVER.md`: long-form state, results table, pending items, lessons, log (80 KB: grep for the section you need)

## Rules
- A new run = a new `runN/` folder made from workflow/templates/ (DESIGN, CLAUDE.md). Never edit a done run's results or code.
- When a run comes back: add its row above, update its runN/CLAUDE.md, CLAUDE_HANDOVER.md (top line + log) and the record.
- Kaggle: notebook source must stay under 1 MB (never embed data); never rely on file-listing order; local tests use a
  tiny CPU stand-in (Hugging Face is not reachable from the cloud container).
