# CODI cross-mode / REVERT

Last updated: 2026-12-22

## Purpose
A course research project aimed at a paper: when can a model's thinking mode repair its fast (no-thinking) mode? The method is REVERT. This file says where the
truth is kept and which rules hold; how to do the work is left to your judgement.

## Where things are
- **What REVERT is, its results with limits, what may not be claimed:** `cross_mode_idea/docs/revert_definition.md`. Read it before writing any claim; change it
  there first.
- **Every run in one line, and the current state:** `cross_mode_idea/CLAUDE.md`. Details: `cross_mode_idea/runN/CLAUDE.md`, then its `report_*`, `recheck*`, `offline_*`.
- **What is next:** `cross_mode_idea/docs/roadmap_after_course.md`. **Known mistakes:** `cross_mode_idea/docs/oversights_2026-12-22.md`, `meaning_check_2026-12-23.md` next to it.
- **How a run is done:** `workflow/WORKFLOW.md`. **Lessons every new design must answer:** `workflow/CARRY_FORWARD.md`.
- Notebooks (100-400 KB of JSON) and `docs/archive/` are poor reading: use `source/`, the reports, or grep. The archive is history, never the current state.

## Rules
- **Evidence or "not checked".** A number comes from a raw file or a named report, a citation from a page that was opened, "it works" from a command that ran.
  Never invent any of them.
- **Rules before data.** Question, arms and verdict thresholds are written and frozen before a run's data exists. Anything decided later is labelled post hoc.
- **Finished runs are not edited.** Corrections are new files plus a note (`workflow/WORKFLOW.md`). Hooks and CI refuse edits under a `Protect:` line; only the repo
  owner can approve one.
- **Recount from raw.** No result is filed or claimed until its headline numbers were recomputed from the raw answers with separate code, and cut answers were looked for
  (`python3 tools/check_cuts.py <results.zip>`).
- **Fair comparisons.** Matching numbers are not enough: both sides get the same questions and enough room to answer.
- **Nothing gets lost between runs.** A new design answers every line of `workflow/CARRY_FORWARD.md`; a new lesson is added there with the finding.
- **Research only in this repo.** Others read it. Ratings, acceptance odds, course and instructor matters, and anything personal stay in chat or private
  notes, out of files, commits and PRs.
- **The submitted report and slides are the students' own writing.** Give numbers, tables, figures, checks and outlines, not prose for submission.
- **One story.** Work serves the question above; name a side path as one instead of following it.
- **Plain and honest.** Short answers in everyday words, limits next to results, no overselling. If an ask is not the right move, say so and say what is.

## Practical
- Compute is free Kaggle (T4 x2, about 30 h a week). The user runs the notebooks; Claude builds and analyses them. Kaggle traps: end of `workflow/CARRY_FORWARD.md`.
- Several sessions often work at once. Pull before you start, keep changes to shared files (indexes, definition, roadmap) small, and merge rather than overwrite.
- Work on a branch, open a PR to `main`, say in plain words what changed and why. `python3 tools/check_context.py` runs in the commit hook and in CI.
- A fresh clone needs `git config core.hooksPath tools/githooks` once (Claude sessions in a trusted folder do it at start).

## Files
- `cross_mode_idea/`: the research
- `workflow/`: how runs are done, lessons, templates, notes of past tasks
- `tools/`: checks and hooks
- `README.md`: overview for people
