# cross_mode_idea/run22b

Last updated: 2026-12-22
Protect: frozen

## Purpose
The outside reviewer's missing baselines for "why REVERT?", on run 22 v2's own labels: fast + sheet in prompt, thinking,
thinking + sheet (REVERT's teacher), the script as a calculator, and a read of every arm on 96 free-written notes no method trained
on; every read timed so accuracy and time per answer stand in one table (Fahan's ask).

## Status
FROZEN 2026-12-21 (FREEZE.txt) before any data. DONE 2026-12-21 (Kaggle ~1.3 h), rechecked from raw rows (matches).
RESULT on the 96 held-out notes: H1 UNCLEAR (REVERT - placebo +0.160 [0.104, 0.219]: above 0, below the 0.20 bar);
H2 REVERT BEATS FAST + SHEET (+0.181 [0.125, 0.236]). Share right on notes: untouched 0.00, fast + sheet 0.01, thinking 0.02,
placebo 0.03, script labels 0.06, REVERT 0.19, parser 0.25, thinking + sheet 0.55. Run 22 new formats: REVERT 0.53, thinking +
sheet 0.88. Time per answer (notes): REVERT 0.07 s, thinking + sheet 8.3 s (119x). REVERT carries only partly to free-written notes.
Thinking + sheet is a capped read: 43 of 96 traces did not finish in 1,024 tokens (finished ones 40/53 right).
LIMIT (post hoc, 2026-12-21, ../run20d/offline_sheet_prompt_cut.txt): 45 of the 96 fast + sheet answers were cut at 16 tokens before a
number, so H2 holds only under that cap. Run 24 read it fairly: whole sheet with working 21.9% against REVERT 19.1% (UNCLEAR), so do not claim H2 without the cap. Training on notes instead of templates: run 23.

## Files
- `DESIGN22b.md`: pre-registered design (why, notes, arms, verdicts, table, cost, limits)
- `NOTES_FREEZE.txt`: the 96 notes' hash, frozen before any model read them
- `FREEZE.txt`: frozen files' hash and the two pre-freeze fixes from the tester
- `run22b_runner.ipynb`: Kaggle notebook (built by source/build_nb22b.py)
- `run22b_results.zip`, `report_x22b.txt`, `summary_x22b.json`, `baselines_22b.png`: Kaggle output, report, chart (accuracy + seconds per answer)
- `recheck_from_raw_files.txt`: Claude's own-code recheck (source/recheck22b.py), with post hoc notes
- `source/`: code, notes, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN22b note.
- Numbers for the write-up come only from the filed results (report_x22b.txt once run, rechecked from raw rows).
