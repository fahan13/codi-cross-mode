# tools/githooks

Last updated: 2026-12-19

## Purpose
Git hooks for this repo. Enabled per clone with `git config core.hooksPath tools/githooks` (Claude sessions do it in
the SessionStart hook of .claude/settings.json).

## Files
- `pre-commit`: runs `python3 tools/check_context.py --staged`; blocks the commit if a changed folder's CLAUDE.md was
  not updated, a file is unlisted, or an existing file in a protected (done / frozen) run changed. One-off skip: `CONTEXT_SKIP=<folder> git commit ...`
