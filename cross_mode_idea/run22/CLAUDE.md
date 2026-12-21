# cross_mode_idea/run22

Last updated: 2026-12-21
Protect: frozen

## Purpose
Format test for "why REVERT, can't you just script it?": the same dose facts asked in four formats (A = 20b's wording,
Q = order shorthand "q8h", W = number words, C = tablet notes with distractors and "10/325 mg" combination tablets). From
the untouched model (v2; v1 was planned from run 20b's step-1 state), the fast mode is trained on frozen-script labels (written for format A), REVERT labels, its own
answers (placebo), or the true answer for every format (ceiling). One table and one chart.

## Status
DONE as v2 (result below). v1 was frozen 2026-12-20 (FREEZE.txt) and never run. RE-FROZEN 2026-12-21 (FREEZE_correction_2026-12-21.txt,
DESIGN22_v2.md): held for the run 20d pilot; run22v2_runner.ipynb takes the pilot's steps and label source, all else as frozen;
on CEILING STOP the original notebook stands. The run 20d pilot gave CEILING GO (2026-12-21), so v2 is the run;
the v1 notebook run22_runner.ipynb was removed 2026-12-21 as unused (git history, commit 44f88b2). v1's code stays: v2 imports it under its hash. No gate on 20b's verdict; needs the finished run 20b
version (with states/) attached on Kaggle. About 5 GPU-h for 3 seeds (guess), 2.5-3 h wall.
RESULT v2 (2026-12-21, rechecked from raw rows): REVERT REACHES FORMATS THE SCRIPT CANNOT (new formats Q+W+C: REVERT 0.573, script 0.340, placebo 0.052, parser for every format 0.708; REVERT - script +0.233 [0.149, 0.313]). Steps 899 for every trained arm; REVERT labels = sheet-reading tutor (right on A/Q/W ~99%, on C ~63%).
Limits: all four formats are our templates; the parser for every format still beats REVERT; 32 eval questions per format.
LIMIT (post hoc, offline_gold_in_training22.txt): where the right number is not among that seed's training answers, REVERT - script is +0.089
[-0.01, 0.19] instead of +0.31; the split is mixed up with difficulty. DESIGN22_v2 says "before the pilot made any data": wrong, pilot results existed.

## Files
- `DESIGN22.md`: pre-registered design (formats, frozen script and its pool table, arms, verdict, limits, cost)
- `FREEZE.txt`: hash of the frozen files
- `DESIGN22_v2.md`, `FREEZE_correction_2026-12-21.txt`: the re-freeze with the run 20d pilot's settings (what changed, new hash)
- `run22v2_runner.ipynb`: Kaggle notebook of the re-freeze (built by source/build_nb22v2.py; attach the pilot AND run 20b)
- `run22v2_results.zip`, `report_x22.txt`, `summary_x22.json`, `format_test_22.png`: v2's Kaggle output, report, chart
- `recheck_from_raw_files_v2.txt`: Claude's own-code recheck (source/recheck22v2.py)
- `offline_gold_in_training22.txt`: POST HOC: the margin split by whether the answer number was in training
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN22 note.
