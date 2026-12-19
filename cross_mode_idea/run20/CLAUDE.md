# cross_mode_idea/run20

Last updated: 2026-12-19

## Purpose
Natural dose/unit fault SCREEN: does the untouched Qwen3-1.7B get facts on a frozen official dose sheet (CDC 2022 MME
factors, lab SI factors, mg/mcg, kg/lb) wrong on its own? Phase 1 of the natural dose-fault audit; phase 2 (REVERT vs
placebo vs spec-in-prompt) gets DESIGN20b.md after the screen. Idea and panels: workflow/tasks/2026-12-19-natural-dose-audit/.

## Status
Design written, G-design fixes folded in, code built and run locally on a CPU stand-in (2026-12-19). G-build testers 1-2 (analysis, bank) done and their bugs fixed; notebook slice (tester 3) next, then FREEZE.txt.

## Files
- `DESIGN20.md`: pre-registered screen design: sheet, bank, fault rules, verdict words (fixed before any run-20 data)
- `screen20_runner.ipynb`: Kaggle notebook (built by source/build_nb20.py; Fahan runs it)
- `source/`: code of this run (sheet, bank maker, screen engine, analysis, notebook builder, local tests); see source/CLAUDE.md

## Rules
- After FREEZE.txt is written, nothing it lists may change. Post hoc analyses go in new offline_*.txt files.
