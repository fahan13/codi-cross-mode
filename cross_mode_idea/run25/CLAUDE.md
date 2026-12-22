# cross_mode_idea/run25

Last updated: 2026-12-22
Protect: frozen

## Purpose
Run 23's repair on notes again, with the untouched model's own thinking mixed into the training (run 10b's replay): does the thinking mode
survive, and what does it cost on the notes? Side arms: a gentler learning rate (one seed), and fewer but cleaner labels.

## Status
FROZEN 2026-12-22 before any data (FREEZE.txt). Waiting for the Kaggle run: nothing to attach, T4 x2, Internet on, about 10 h (estimate); returns run25_results.zip.
When it is back: recheck from raw answers with own code, set run 26's NTOOL thinking reads (same 200 GSM8K questions, same 96 notes) next to NREP, file, add an explainer example.

## Files
- `DESIGN25.md`: pre-registered design (arms, reads, verdict rules, limits)
- `FREEZE.txt`: frozen files' hash
- `run25_runner.ipynb`: Kaggle notebook (built by source/build_nb25.py)
- `source/`: code, packed run 23 data, tests, builder; see source/CLAUDE.md

## Rules
- After FREEZE.txt, nothing it lists changes, except by a dated FREEZE_correction_*.txt plus a DESIGN25 note.
