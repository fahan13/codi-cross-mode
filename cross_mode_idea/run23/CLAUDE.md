# cross_mode_idea/run23

Last updated: 2026-12-22
Protect: frozen

## Purpose
Close REVERT's gap to thinking + sheet on free-written dose notes while the fast mode stays silent and fast: train on
~1,600 varied teacher-labelled notes instead of run 22's 4 templates; confirm on a fresh frozen note set. One chart:
share right against seconds per answer.

## Status
DONE 2026-12-22 (run 23 v2, hash 085adf06...; Kaggle, no resume), rechecked from raw answers (matches). 144 fresh notes, % right, seconds per answer:
- **REVERT on notes 51.9% (0.08 s)**; REVERT as in run 22 v2 11.3%; placebo 2.3%; untouched 2.1%; trained on true answers (ceiling) 93.5%
- thinking + sheet, the teacher: 36.1% at 1,024 tokens (8.9 s), 56.9% at 2,048 tokens
- sheet in the prompt, no thinking: whole sheet with working 18.1%, only the right line with working 41.7% (1.6 s), right line and number at once 4.2%
**H1 NARROWS THE GAP** (+40.5 points [33.1, 48.2]), **H2 BEATS THINKING + SHEET** (+15.7 [6.7, 24.8]) by the frozen reader; **not a claim**, see next line, **H3 LABELS CARRY** (+49.5 [42.8, 56.3]).
**Bug (offline_answer_cut_23.txt, post hoc): 19 of the teacher's answers were cut mid-working.** Read from their thinking, the teacher is at 44.4% and the lead shrinks to
7.4 points [-2.1, 16.9]: no clear winner. At 2,048 tokens (56.9%, re-read 59.0%) none either. Against the right line with working: unclear (+10.2, against its upper
bound +3.2 [-6.5, 13.2]); against the whole sheet with working REVERT is better by the pre-set rule.
**DAMAGE: after the repair the thinking mode rarely thinks a problem through** (answers at once on 93/96 notes, 15/64 GSM8K; thinking closed on 0/96 and 3/64; GSM8K in thinking mode 78.1% -> 39.1%, filed as 57.8% because 13 untouched answers were cut, offline_thinking_damage_23.txt; one seed, placebo not read).
Kept teacher labels: 852 of 1,600, 63% right (about 70% if read from the thinking). The adapters are in the Kaggle notebook's output only.

## Files
- `DESIGN23.md`: pre-registered design (arms, capacity gate, verdicts, chart, limits)
- `NOTES_FREEZE.txt`: hashes of the confirm and training notes, frozen before any model read them
- `DESIGN23_v2.md`: the only changes to the design (steps, extra reads, how they are read), written before any data
- `FREEZE.txt`: the first freeze's hash; `FREEZE_correction_2026-12-21.txt`: the hash that counts (v2)
- `run23v2_runner.ipynb`: the Kaggle notebook that was run (built by source/build_nb23v2.py)
- `run23_runner.ipynb`: superseded first notebook, never run, do not run
- `run23v2_results.zip`, `report_x23.txt`, `summary_x23.json`, `accuracy_vs_cost_23.png`: Kaggle output, report, chart
- `recheck_from_raw_files.txt`: own-code recheck (source/recheck23.py), post hoc looks, what to keep in mind
- `recheck_correction_2026-12-22.txt`: read with the recheck: exact wording of the side effect, GSM8K count by reader
- `offline_answer_cut_23.txt`: POST HOC, cut final answers in the thinking reads and labels; withdraws H2 as a claim
- `offline_thinking_damage_23.txt`: POST HOC, GSM8K thinking before and after with cut answers re-read; unfinished labels; what the unused checker filter would do
- `source/`: notes, code, tests, builder; see source/CLAUDE.md

## Rules
- The confirm notes are read once, by the frozen notebook; nothing is picked on them.
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN23 note.
