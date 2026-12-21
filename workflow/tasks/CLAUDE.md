# workflow/tasks

Last updated: 2026-12-21

## Purpose
One folder per task, named `<YYYY-MM-DD>-<slug>/`, holding `brief.md`, one report per worker
(`<role>[-n].md`) and the supervisor's `summary.md`. This is the audit trail of who checked what.

## Status
First task: the workflow setup itself (2026-12-19-workflow-setup/).

## Files
- `2026-12-19-run19-results/`: G-result for run 19 (G3b): recheck from raw files, verdict PASS filed, record PDF rebuilt
- `2026-12-19-workflow-setup/`: the setup of this workflow, including the live dry run of the agents
- `2026-12-19-use-check-medcalc/`: recite-but-misuse gap (offline use check), MedCalc-Bench plan, dose sheet; council + 16-minds panel
- `2026-12-19-audit-tool-scope/`: research task: pipeline as built + which audit sections REVERT fits (answer in cross_mode_idea/docs/audit_tool_scope_2026-12-19.md)
- `2026-12-19-natural-dose-audit/`: run 20 natural dose/unit fault audit: brief, panels, idea_locked.md, researcher/critic/Prover/tester reports, summary.md (screen frozen)
- `2026-12-21-full-audit/`: full project audit after run 22b: brief, two testers, document check, literature, summary.md (answer in cross_mode_idea/docs/audit_2026-12-21/)
- `2026-12-21-review-of-calls/`: review of the calls from run 20b to 23, run 23 re-frozen as v2, run 24 designed; two testers, summary.md
- `2026-12-20-why-revert/`: panel and MedCalc check for "why REVERT, not a script?" (head-to-head run 21c)
- `2026-12-20-next-run/`: panel choosing the run after 20b (written-mode audit 21a, then wrong-sheet 21b)
- `2026-12-19-review-after-run19/`: council review after run 19 (Skeptic, Scout, Alchemist, Strategist, INTJ, ISTJ): findings, weaknesses, fixes; answer in cross_mode_idea/docs/review_after_run19_2026-12-19.md
- `2026-12-19-novelty-check/`: research task: "mix and match" worry, novelty since 12-17, improvements (answer in cross_mode_idea/docs/novelty_mix_and_match_2026-12-19.md)

## Rules
- Task folders have no CLAUDE.md of their own; list each one here with one line.
- Never delete a task folder; mark superseded ones in their summary.md.
- No ratings, scores, odds or course/instructor strategy in task files (Fahan's rule 2026-12-20): those go to chat or project memory.
- Near the 90-line limit: move finished tasks into `archive-YYYY-MM/` and list the archive folder with one line.
