# cross_mode_idea/run21c

Last updated: 2026-12-21
Protect: read-only

## Purpose
Head-to-head for "why REVERT, can't you just script it?": the fast mode trained on script labels (the answer key sheet +
formula gives on templated items) next to REVERT, placebo, sheet in prompt and unchecked labels, on run 20b's items and
seeds, plus a read on MedCalc-Bench MME questions. One table and one chart.

## Status
DONE 2026-12-20, filed: pre-registered verdict SCRIPT BETTER. Right share on the 660 faulty-fact questions: script labels 0.470,
REVERT (20b's) 0.352, unchecked labels 0.468, placebo 0.129, untouched 0.118, sheet in prompt 0.094 (cut at 16 tokens, not a fair read); REVERT - script -0.118
[-0.158, -0.078]. Recheck from raw files matches. The retrained TOOL (MedCalc read) skipped step 1 by a code bug, caught by the
pre-registered check: its MedCalc value is void (offline_tool_retrain_bug.txt). MedCalc MME: untouched 0.103, script 0.115.
Run 20c's gate: KEY pooled F 0.703 >= 0.60 -> GO.

## Files
- `DESIGN21c.md`: pre-registered design (arms, outside questions, table, the one comparison, limits, cost)
- `FREEZE.txt`: hash of the frozen files
- `run21c_results.zip`: Kaggle output (no states)
- `report_x21c.txt`, `summary_x21c.json`, `head_to_head_21c.png`: pre-registered analysis output
- `recheck_from_raw_files.txt`: own-code recheck of the verdict
- `offline_right_share21c.txt`, `offline_right_share21c.png`: descriptive % right per arm and fact (run20b/offline_right_share.py)
- `offline_tool_retrain_bug.txt`: why the retrained TOOL differs (step 1 skipped by a job_list patch); MedCalc REVERT value void
- `run21c_runner.ipynb`: Kaggle notebook (built by source/build_nb21c.py)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN21c note.
