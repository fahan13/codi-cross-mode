# cross_mode_idea/run33

Last updated: 2026-12-30
Protect: frozen

## Purpose
Does run 32's combined version (another contributor's; labels computed by a program from three numbers the model reads, target = factor and short working), cut to the 4 strongest of 32 directions as in run 30, stay a clearly stronger repair than run 30 with little damage on run 30's ten tests and on 240 fresh glucose and calcium questions? No training.

## Status
FROZEN 2026-12-27 before any data; not run yet. Rules: `DESIGN33.md`; hash: `FREEZE.txt`. A full pass is not expected (about 1 in 100 if the fresh glucose and calcium questions behave as the old ones).

## How to run
`run33_runner.ipynb` on Kaggle, T4 x2, Internet on, about 7 h. Attach run 32's finished output (needed: only copy of the adapters) and run 30's (wanted). Send back `run33_results.zip`.

## When the results come
Recount from raw with separate code, run `tools/check_cuts.py`, read the CAUTION lines, quote the verdict with the broken groups and with what DESIGN33's limits say. Run 32 itself is not filed in this repo.

## Files
- `DESIGN33.md`, `FREEZE.txt`, `run33_runner.ipynb`
- `DESIGN33_note_2026-12-30.md`: written before any data: which tests are known by now from another contributor's reading, and lesson C19
- `source/run33.py` (jobs), `source/analysis_x33.py` (rules, report), `source/data33.json` (questions, prompts, filed right/wrong of runs 30 and 32) made by `source/make_data33.py`, `source/build_nb33.py`, `source/test_33.py`, `source/drive33.py` (CPU rehearsal); the rest of `source/` are run 30's files, byte for byte
