# tools

Last updated: 2026-12-22

## Purpose
Checks that hold the repo's rules so nobody has to remember them. Not research code. Standard library only.

## Files
- `check_cuts.py`: finds answers cut off by a token limit in a results zip or folder; run it on every rehearsal and every result
- `check_context.py`: small CLAUDE.md files, no stale entries, finished runs unchanged and rechecked, new designs answer workflow/CARRY_FORWARD.md. The rules are written
  out at the top of the script; add a test when you change one
- `guard_protected.py`: Claude Code hook: stops Edit/Write on an existing file of a protected run before it happens
- `context_scaffold.py`: drafts a folder's CLAUDE.md; also shows which files are byte copies of an earlier run's ("same as")
- `test_check_context.py`, `test_check_cuts.py`: tests, run in CI (`.github/workflows/context-check.yml`)
- `githooks/`: the pre-commit hook; enable with `git config core.hooksPath tools/githooks`
