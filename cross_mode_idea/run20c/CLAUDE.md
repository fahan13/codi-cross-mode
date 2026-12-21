# cross_mode_idea/run20c

Last updated: 2026-12-20
Protect: frozen

## Purpose
The one follow-up after run 20b's REPAIR FAILS (20b stays a fail): REVERT with two fixes found in 20b's raw files (step 1
shows the working; checker rule r5 rejects a label that is just the sheet factor), new seeds 204-206 and new eval draws,
run 20b's arms, analysis and bars. Gated on run 21c's answer-key arm (KEY pooled F >= 0.60). Its "no 20d" rule was reversed
the same day at Fahan's ask (../run20d/DESIGN20d.md).

## Status
DONE 2026-12-20, filed: pre-registered verdict REPAIR FAILS (gate opened: 21c KEY F 0.703). TOOL pooled F 0.49 (20b 0.55; needed
0.6), recovery +0.22 (needed +0.34); unchecked labels F 0.44; checker adds nothing (+0.055, 2.5% -0.05); learnable-only F 0.47.
% right on the faulty-fact questions: untouched 12.4%, REVERT 34.0% (20b 35.2%), unchecked 33.8%. FIX B worked (0 factor labels
kept); FIX A backfired (right step-1 labels 1107 -> 729; offline_fixA_backfired.txt). Recheck matches. Undertrained like 20b (see its CLAUDE.md).

## Files
- `DESIGN20c.md`: pre-registered design (why, gate, the two fixes, primary = 20b's analysis, secondaries, limits, cost)
- `diagnosis_20b_post_hoc.txt`: the post hoc look at 20b's raw files that found the fixes (scripts in source/diag/)
- `run20c_results.zip`, `report_x20c.txt`, `summary_x20c.json`: Kaggle output and pre-registered analysis
- `recheck_from_raw_files.txt`: own-code recheck (run20b/source/recheck20b.py on 20c's output)
- `offline_right_share20c.txt`, `offline_right_share20c.png`: descriptive % right per arm and fact
- `offline_fixA_backfired.txt`: post hoc: why FIX A made step-1 labels worse
- `FREEZE.txt`: hash of the frozen files
- `run20c_runner.ipynb`: Kaggle notebook (built by source/build_nb20c.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN20c note.
