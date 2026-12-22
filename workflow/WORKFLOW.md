# How work is done here

Use your own judgement on how: which files to read, whether to plan, whether to use helpers, how to split and order the work. This page only fixes what the
research needs in order to be believed, and what has gone wrong before.

## A run, from question to filed result
A run costs hours of a weekly GPU allowance and cannot be redone on the same fresh questions, so these four points hold for every run.

1. **Design before data.** `runN/DESIGN*.md` from `templates/RUN_DESIGN.md`: the question, arms, measures, verdict rules with thresholds, what each outcome
   would mean, and the "Carried forward" table (every id of `CARRY_FORWARD.md`). Ask of each comparison: would I accept it if it had come out the other way?
   Same questions, room to answer, a baseline set up as well as its supporters would.
2. **Outside eyes before the GPU.** Someone who did not write it attacks the design and the code: the `critic` and `tester` agents, or any other reviewer. Fix or
   answer what they find in the design. Rehearse the whole notebook on CPU with the tiny model and run `tools/check_cuts.py` on its output.
3. **Freeze, then run.** Hash the frozen files in `FREEZE.txt` and push before the notebook starts. The user runs it on Kaggle; give the steps, what to attach,
   a time estimate and what to send back. After the freeze, changes are a dated correction note written before any data, or a new run.
4. **Recount before believing.** Recompute the headline numbers from the raw rows with code that does not import the run's analysis (`recheck*.txt`), run
   `check_cuts.py` on the zip, and read some raw answers of every arm. A surprising win is checked harder than a loss.

Then file it in one commit: results, report and recheck in the run folder; the run's CLAUDE.md with result, limits and `Protect: read-only`; its row in
`cross_mode_idea/CLAUDE.md`; `docs/revert_definition.md` if a claim or limit changes; `docs/roadmap_after_course.md`; new lessons in `CARRY_FORWARD.md`;
a plain example in `docs/explainer_examples.md`.

## Fixing something in a finished run
Finished and frozen runs keep their files. A bug found later gets a new `offline_*.txt` in that run (marked post hoc: what is wrong, which numbers change, the
command), a line in its CLAUDE.md, and the corrected claim in `docs/revert_definition.md`. Then look for the same bug in the other runs: shared code is copied
from run to run, so it is rarely alone.

## Literature, audits, write-up
- Papers: cite only what was opened, with the link; add what matters to `docs/key_papers.md`. Say what a paper shows and what is inferred.
- Audits go to `docs/audit_<date>/`, starting from `00_AUDIT_REPORT.md`.
- Report and slide prose for submission is the students' own writing. Claude supplies numbers, tables, figures, checks and outlines.

## Helpers
Two agents are defined because their value is independence, not extra hands: `critic` (argues against a design, result or claim) and `tester` (tries to break code,
recounts results without seeing the analysis). Give them the question and the files, not your conclusion. Check what they report before acting on it.
Other reviewers (council or personality panels, if installed) are welcome where a second opinion could change a decision; say who weighed in.

Notes worth keeping from a larger piece of work (a review, an independent recount) go in `workflow/tasks/<date>-<slug>/`. Small work needs no folder.
