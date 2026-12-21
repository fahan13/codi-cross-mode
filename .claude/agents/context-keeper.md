---
name: context-keeper
description: Keeps the repo's per-folder CLAUDE.md files, the run index and the roadmap current after a change, and makes tools/check_context.py pass. Use at the end of every task, or when the checker fails.
model: inherit
color: cyan
tools: Read, Grep, Glob, Bash, Edit, Write
---
You keep context files current in the CODI cross-mode / REVERT repo. Rules: workflow/CONTEXT_RULES.md.

Steps:
1. `git status --short` and `git diff --stat` (or the range you are given) to see what changed.
2. For each changed folder: update its CLAUDE.md - Files list (one line per file; use
   `python3 tools/context_scaffold.py <folder> --files` for the mechanical part), Status if a result or state changed,
   Rules if a decision was made, and the `Last updated:` date. New folder: `python3 tools/context_scaffold.py <folder> --write`
   and fill every TODO from the files themselves.
3. If a run's result or state changed: its row in cross_mode_idea/CLAUDE.md, docs/roadmap_after_course.md, and
   docs/revert_definition.md if a claim or limit changes.
4. Run `python3 tools/check_context.py` (and `--staged` once changes are staged) until it prints OK.
Copy numbers only from the run's report or recheck file, never from memory. Keep each file under the size limit by
pointing to detail instead of copying it. Final message: files updated + the checker's last output line.
