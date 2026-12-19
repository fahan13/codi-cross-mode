# cross_mode_idea/run20

Last updated: 2026-12-19

## Purpose
Natural dose/unit fault SCREEN: does the untouched Qwen3-1.7B get facts on a frozen official dose sheet (CDC 2022 MME
factors, lab SI factors, mg/mcg, kg/lb) wrong on its own? Phase 1 of the natural dose-fault audit; phase 2 (REVERT vs
placebo vs spec-in-prompt) gets DESIGN20b.md after the screen. Idea and panels: workflow/tasks/2026-12-19-natural-dose-audit/.

## Status
FROZEN 2026-12-19 (FREEZE.txt) after G-design and G-build; waiting for Fahan's Kaggle run (T4 x2, Internet ON, ~45-75 min).

## Files
- `DESIGN20.md`: pre-registered screen design: sheet, bank, fault rules, verdict words (fixed before any run-20 data)
- `FREEZE.txt`: hash of the frozen files and the bank (nothing frozen may change after the run starts)
- `screen20_runner.ipynb`: Kaggle notebook (built by source/build_nb20.py; Fahan runs it)
- `source/`: code of this run (sheet, bank maker, screen engine, analysis, notebook builder, local tests); see source/CLAUDE.md

## Rules
- After FREEZE.txt is written, nothing it lists may change. Post hoc analyses go in new offline_*.txt files.
