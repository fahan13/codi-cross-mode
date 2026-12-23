# cross_mode_idea/run21a

Last updated: 2026-12-23
Protect: frozen

## Purpose
Label-free written-mode audit: can the untouched model's thinking labels plus the frozen checker (no answer key) find
which dose facts its fast mode gets wrong? Read from run 20b's stored L0 labels, scored against run 20's screen. 0 GPU-h.

## Status
DONE 2026-12-20 (run before 20b's verdict was read; freeze hash re-checked 30da5324...): WRITTEN-MODE AUDIT WEAK. W recall
10/11 (only g>mg missed), stable (18/18/17), but precision 0.625 (needed 0.80; flag-all 0.61): the untouched thinking
mode fails the checker on most lab facts too (cholesterol, creatinine), so W flags them. D (disagreement) recall 2/11. Routing
agrees with the screen 10/10. Bare quiz baseline 2/11. Panel (Skeptic, Strategist, INTJ): workflow/tasks/2026-12-20-next-run/panel.md.

## Files
- `DESIGN21a.md`: pre-registered design (item status, flaggers W/D/K, verdict, baselines, readings)
- `report_x21a.txt`, `summary_x21a.json`: the result (from run20b/run20b_results.zip)
- `offline_21a_truth_definition.txt`: POST HOC: against 'untouched fast right share < 0.5' instead of the screen's target-hit rule, W gives recall 14/14, precision 14/16 (0.875)
- `recheck_from_raw_files.txt`: own-code recount (2026-12-23): every number holds; also why precision is low (post hoc)
- `FREEZE.txt`: hash over the design, the analysis, its parser and the screen summary
- `source/`: the analysis, its test and the recount; see source/CLAUDE.md

## Rules
- Frozen: existing files never change; post hoc reads go in new offline_*.txt files; results are new files (report_x21a.txt).
