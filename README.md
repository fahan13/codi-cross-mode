# CODI cross-mode: checking and fixing a hidden reasoning mode through the written one

ATML course project (Fall 2026), aiming at a paper. CODI-style models can solve a problem in a **written mode**
(visible working) or a **hidden mode** (latent thoughts), with shared weights. A fault planted in the hidden mode
shows up in the written working, where a calculator can catch it, and the written working can produce labels to
repair the hidden mode without an answer key.

**Start here:** [`cross_mode_idea/CLAUDE_HANDOVER.md`](cross_mode_idea/CLAUDE_HANDOVER.md) (current state, results
table, what is pending, lessons). Full numbers: `cross_mode_idea/record/00_project_record.pdf`.

## Layout

- `cross_mode_idea/runN/`: one folder per run (design file, runner notebook, results zip, report, recheck,
  `offline_*.txt` analyses, `source/` code).
- `cross_mode_idea/record/`: project record and per-run PDFs; sources and builder in `record/build/`.
- `cross_mode_idea/docs/`: surveys and notes between runs (e.g. `checker_survey_2026-12.md`, checkers for wrong-fact faults).
- `cross_mode_idea/proposal/`, `reports/`, `check_v0/`: proposals, earlier reports, first check prototype.
- `earlier_idea_answer_selection/`: an older, dropped idea.

The single-zip bundle (`CODI_cross_mode_bundle.zip`) is not committed; rebuild it with
`record/build/make_record.py --zip`. Trained model states live on Kaggle.
