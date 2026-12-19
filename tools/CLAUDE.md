# tools

Last updated: 2026-12-19

## Purpose
Repo tooling that keeps the per-folder context files honest: the checker, the scaffold for new folders, the edit guard
for protected runs, the git pre-commit hook and the CI workflow that runs them. Not research code.

## Status
Working; tests in test_check_context.py pass locally and in GitHub Actions (evidence: workflow/VERIFICATION.md).

## Files
- `check_context.py`: enforces rules R1-R7 of workflow/CONTEXT_RULES.md; `--staged` (hook), `--diff BASE` (CI), `--protected PATH`
- `guard_protected.py`: Claude Code PreToolUse hook: blocks Edit/Write on an existing file in a `Protect:` folder (exit 2)
- `context_scaffold.py`: drafts a folder CLAUDE.md; Files list filled from header comments and "same as" copy detection
- `test_check_context.py`: unit tests of the checker and the hook on throw-away git repos
- `githooks/`: `pre-commit` runs `check_context.py --staged`; enable with `git config core.hooksPath tools/githooks`

## Also owned here
- `.github/workflows/context-check.yml`: CI on every push and PR: unit tests, static check, and on PRs the change check
  (R6, R7) against the PR base or the previous push (reads `Context-Skip:` / `Context-Allow-Edit:` lines with a reason)

## Rules
- Change the rules in check_context.py and workflow/CONTEXT_RULES.md together, and add a test for each new rule.
- Standard library only (CI and laptops have no extra packages).
