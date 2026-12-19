# Summary: natural dose-fault audit (run 20), phase 1 = screen

Idea panel: council Skeptic, Alchemist, Strategist; 16-minds ENTP -> idea_locked.md. Sources: researcher-1.md (CDC 2022 MME via
NJ DHS copy, CDC 2016 fact sheet, Merck + Labcorp SI tables, NIST HB44; MedCalc v1.2 sha re-checked by supervisor via the HF API:
915b1aad...). G-design: critic (NOT READY, 3 blockers) + Prover (9 ambiguities) -> all folded into DESIGN20.md section 5.
G-build: tester-1 (analysis: 1 blocker restated dose read as a fault, bold answers, ranges, fractions, units, rounding, duplicates),
tester-2 (bank: methadone stale target, top tier, plausible ranges, source values), tester-3 (notebook: resume config guard, batch
size, worker count, MedCalc duplicates, doc drift) -> all fixed before the freeze.
Verified by supervisor: pilot numbers re-read from run19 results/SCREEN.json; tester-1 B1 re-run after the fix (parse -> 0.2 MME);
FAST prompt ending printed with the stand-in tokenizer; freeze hash in FREEZE.txt = notebook FREEZE_EXPECTED.
Decision: screen frozen (FREEZE.txt). Fahan runs screen20_runner.ipynb on Kaggle (T4 x2, Internet ON, ~45-75 min).
Open: phase 2 design (DESIGN20b.md) after the screen; the go rule counts FAST faults only (THINK-only reported), as agreed.

## Phase 2 pre-built (2026-12-19 evening, Fahan asked while the screen ran)
run20b/: DESIGN20b.md (panel: Skeptic + ISTJ, panel-20b.md), new items (held out by number tuples), decimal-aware checker,
screen reader + per-fact router, jobs U/LAB/S1/PLAC/TOOL/UNF x 3 seeds, analysis with min(U, PLAC) floor and clustered bootstrap.
G-build tester-20b.md: 2 blockers + 4 major, all fixed; recheck20b.py (tester's own code) matches. Frozen 0444ba15...; notebook
runs only on the screen's GO.
