# cross_mode_idea/run20b

Last updated: 2026-12-21
Protect: read-only

## Purpose
Phase 2 of the natural dose-fault audit: REVERT on the untouched Qwen3-1.7B's OWN fast-mode dose/unit faults found by run 20's
screen, vs a placebo, the sheet pasted in the prompt, and REVERT's labels without the checker; 3 seeds, fresh held-out items.

## Status
DONE 2026-12-20, filed: pre-registered verdict REPAIR FAILS (near miss). TOOL pooled F 0.55 (needed 0.6; seeds 0.67/0.41/0.64),
recovery +0.31 vs needed +0.36; parts 1, 3, 5 pass. Fault share on most MME facts 1.00 -> 0.2-0.5; methadone (F 0.11) and
fentanyl patch (0.19) barely move. Step 2 adds a lot (TOOL - S1 F +0.54); checker adds nothing (UNF 0.55); sheet in prompt
0.28 (548 of 660 of those answers were cut at 16 tokens: not a fair read (post hoc, ../run20d/offline_sheet_prompt_cut.txt)). No drop seen on GSM8K.
The 20d pilot later showed 150 steps is too few even with true labels (41% right vs 89% at 2,400), so this fail is weak evidence against the idea. Recheck from raw files matches (recheck_from_raw_files.txt; per-seed floor variant differs < 0.001, as
documented). Frozen 2026-12-19, crash fix re-frozen 2026-12-20 (FREEZE_correction_2026-12-20.txt), resumed on Kaggle.
Note 2026-12-20: DESIGN20b.md line 5 cites ../docs/rating_2026-12-19.md; that file is now
../docs/review_after_run19_2026-12-19.md (score parts cut, finding and fix numbers kept: "rating row N" = finding N).

## Files
- `DESIGN20b.md`: pre-registered design (arms, items, checker, measures, verdict, readings, changes from run 19)
- `FREEZE.txt`: hash of the first freeze (kept as the record)
- `FREEZE_correction_2026-12-20.txt`: the current frozen hash after the checker crash fix (why: DESIGN20b 9c)
- `run20b_results.zip`: Kaggle output (no step-1 states: they stay in the Kaggle version's output)
- `report_x20b.txt`, `summary_x20b.json`: pre-registered analysis output
- `offline_right_share.py`, `offline_right_share20b.txt`, `offline_right_share20b.png`: DESCRIPTIVE '% of dose questions right' per arm and fact with CIs (Fahan's plain view; post hoc, no verdict change). Untouched 11.8% -> REVERT 35.2% (placebo 12.9%, sheet in prompt 9.4%, unchecked labels 46.8%) on the 660 faulty-fact questions. Same script reads 20c and 21c outputs (adds the script arm)
- `recheck_from_raw_files.txt`: own-code recheck (source/recheck20b.py)
- `run20b_runner.ipynb`: Kaggle notebook (built by source/build_nb20b.py; Fahan runs it with the screen output attached)
- `source/`: code, tests and the notebook builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN20b 9c-style note. Post hoc analyses go in new offline_*.txt files.
