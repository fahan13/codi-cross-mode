# cross_mode_idea/run19

Last updated: 2026-12-19
Protect: frozen

## Purpose
Dec 17-. G3b blind re-run after run 18: same frozen tool/spec as run 18's re-freeze (not the revert.py that ran in run 18), share-based PASS rule, run 18's facts excluded, beacon 2026-12-18T03:00Z, seeds 93-95.

## Status
Done 2026-12-19 (22/22 jobs). Pre-registered verdict **G3b PASS**: drawn g>mg, m>mm (fast-only), gal>qt, yard>foot (both modes);
9/12 cells planted, 3/4 facts testable (yard>foot not); pooled F_sh 1.00 [0.99, 1.00]; recovery 1.44 [0.81, 1.84]; fast accuracy
drop <= 0.4 pts. Secondary: spec pasted in the prompt does NOT match the tool (pooled F_sh 0.32). Recheck from raw files
(source/recheck19.py) matches. Templated questions only (natural: 0 assessed). The spec-in-prompt read used the planted number-only model; its answers were not cut. Stop rule: no G3c. Beacon value not checked online (host blocked in the container).

## Files
- `source/`: code of this run (engine, analysis, notebook builder, local tests); see source/CLAUDE.md
- `DESIGN19.md`: pre-registered design: hypotheses, arms, pass rules (fixed before the run)
- `FREEZE.txt`: hash of the frozen files (nothing frozen may change after the draw)
- `recheck_from_raw_files.txt`: own-code recheck of the results from raw files (freeze, draw, planting, F_sh, recovery, baseline, leakage)
- `report_x19.txt`: analysis report printed by the notebook (the pre-registered verdicts)
- `summary_x19.json`: machine-readable summary written by the analysis
- `xmode19_results.zip`: raw results zip downloaded from Kaggle (per-problem rows, logs)
- `xmode19_runner.ipynb`: Kaggle notebook (built by source/build_nb*.py; Fahan runs it)

## Rules
- FROZEN: do not edit anything in source/, DESIGN19.md or the notebook. The frozen file list is FROZEN + ENGINE_FROZEN in source/xmode19.py; their hash must stay 6294b650... (FREEZE.txt).
- Results filed 2026-12-19. Any later analysis = a NEW offline_*.txt here, labelled post hoc.
