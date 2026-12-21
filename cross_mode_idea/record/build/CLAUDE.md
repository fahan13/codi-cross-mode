# cross_mode_idea/record/build

Last updated: 2026-12-21

## Purpose
Sources and builder of the record PDFs.

## Status
Edit project_record.html / prior_work.html, then rebuild only the PDFs you need (full rebuild re-dates every PDF). Runs 18 and 19 added 2026-12-19 (sections 26-27, RUNS entries).
Runs 20-22b added 2026-12-21 (section 28), first-page box, audit corrections; `--only=20,20b` rebuilds just those per-run PDFs.

## Files
- `make_record.py`: build the project record PDFs and (optionally) the single bundle zip.
- `prior_work.html`: source of record/prior_work_review.pdf (section 0 = REVERT novelty check)
- `project_record.html`: source of record/00_project_record.pdf (all numbers, one section per run)

## Rules
- Update this file in the same commit as any change in this folder (tools/check_context.py enforces it).
