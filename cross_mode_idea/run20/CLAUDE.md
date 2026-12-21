# cross_mode_idea/run20

Last updated: 2026-12-21
Protect: read-only

## Purpose
Natural dose/unit fault SCREEN: does the untouched Qwen3-1.7B get facts on a frozen official dose sheet (CDC 2022 MME
factors, lab SI factors, mg/mcg, kg/lb) wrong on its own? Phase 1 of the natural dose-fault audit; phase 2 (REVERT vs
placebo vs spec-in-prompt) gets DESIGN20b.md after the screen. Idea and panels: workflow/tasks/2026-12-19-natural-dose-audit/.

## Status
DONE 2026-12-20 (Kaggle run of the re-frozen notebook, 2 x T4, ~47 min). Pre-registered verdict **GO, AUDIT CHANGE NEEDED**: 11
fast-faulty facts (2 BARE: hydromorphone, fentanyl patch; 9 MISUSE: g>mg control, calcium, 7 MME drugs); routes: g>mg self-repair,
the other 10 two-step (thinking mode also wrong). Main fault: the fast mode gives the input dose unchanged as the MME ("none"
family). THINK-only faulty: glucose, triglycerides. Prefill-only: g>mg, methadone. MedCalc side probe: MME 1/20 right FAST,
2/20 THINK. Recheck from raw files: recheck_from_raw_files.txt. Phase 2 = ../run20b/ (done: REPAIR FAILS), ../run20c/ (REPAIR FAILS), ../run20d/ (REPAIR WORKS on fresh facts).
POST HOC (audit 2026-12-21): the screen flags only answers on a pre-listed wrong value; 4 of the 7 unflagged facts are also right at most
2 times in 20 (glucose, cholesterol, triglycerides, creatinine). MISUSE does not mean the bare fact is known: 7 of the 9 are 0/5 on it.

## Files
- `DESIGN20.md`: pre-registered screen design: sheet, bank, fault rules, verdict words (fixed before any run-20 data)
- `FREEZE.txt`: hash of the frozen files and the bank (nothing frozen may change after the run starts)
- `screen20_runner.ipynb`: Kaggle notebook (built by source/build_nb20.py; Fahan runs it)
- `report_x20.txt`: the analysis report printed on Kaggle (the pre-registered verdict and per-fact table)
- `summary_x20.json`: machine-readable summary written by the analysis
- `screen20_results.zip`: raw results zip from Kaggle (rows, logs, config)
- `recheck_from_raw_files.txt`: own-code recheck from the raw rows (source/recheck20.py) and the supervisor's reading
- `source/`: code of this run (sheet, bank maker, screen engine, analysis, notebook builder, local tests); see source/CLAUDE.md

## Rules
- After FREEZE.txt is written, nothing it lists may change. Post hoc analyses go in new offline_*.txt files.
