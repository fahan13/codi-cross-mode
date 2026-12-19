# cross_mode_idea/run11/source

Last updated: 2026-12-19

## Purpose
Code of run11: engine, pre-registered analysis, notebook builder, local CPU tests. 'same as ...' = unchanged copy of an earlier run's file.

## Status
Frozen with run11 (done). New work copies files into the next run's source/, never edits these.

## Files
- `analysis_x11.py`: pre-registered analysis for runner 11 (rules in DESIGN11.md, fixed before any runner-11 data).
- `arith2.py`: same as run10b/source/arith2.py (byte-identical copy)
- `build_nb11.py`: assemble xmode11_runner.ipynb. The engine cells (codi_v2 ... xmode10b, analysis_x, the library pin) are
- `drive11.py`: local CPU test of runner 11. Executes the notebook's own cells in order (cell 2, the library pin, is skipped;
- `local_test_report_tiny_standin.txt`: local CPU stand-in test log (what was tested before Kaggle)
- `make_states.py`: LoRA states of the tiny stand-in model, in place of run 10b's A4P / A5P states (local code test only)
- `make_tiny.py`: a tiny random model with Qwen3's layout and a home-made byte-level BPE tokenizer (Hugging Face is not reachable here)
- `recheck11.py`: independent recomputation of run 11's headline numbers from the raw per-question files. Shares no code with
- `test_analysis11.py`: the analysis rules on made-up results with known answers (no model). Uses run 10b's real data files.
- `xmode11.py`: runner 11: the fast-mode repair of run 10b (fault P, Qwen3-1.7B) with its self-made labels filtered by the

## Rules
- Never edit a done run's code. Copy into the next runN/source/ and note 'same as' or what changed.
