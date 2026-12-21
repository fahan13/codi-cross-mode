# Rules for folder context files (CLAUDE.md)

Why: Claude Code loads the root CLAUDE.md at start and a folder's CLAUDE.md when it touches a file in that folder.
Short, current folder files let an agent work in one folder without reading long history files or whole notebooks.

## Format (checked by tools/check_context.py)
```
# <folder path>
Last updated: YYYY-MM-DD
Protect: read-only|frozen   (optional: done runs read-only, frozen runs frozen)

## Purpose      what the folder is for (1-3 lines)
## Status       current state: result / pending / frozen (optional but expected for run folders)
## Files        every file as `name`: one line; every subfolder as `name/`: one line
## Rules        folder-specific rules (optional)
```
- R1 every tracked folder has one. Exceptions: `.claude/**` (described in workflow/CLAUDE.md; a CLAUDE.md there would
  be read as an agent), `.github/**` (described in tools/CLAUDE.md), `workflow/tasks/*/` (described in workflow/tasks/CLAUDE.md).
- R2 the header, the date line, `## Purpose`, `## Files`.
- R3 at most 90 lines and 7000 bytes (root: 200 lines, 14000 bytes). Detail goes into a normal file the CLAUDE.md points to.
- R4 every file and subfolder is listed. R5 nothing listed is missing (stale entries are errors).
- R6 a commit that changes a folder also makes a real (not whitespace-only) change to that folder's CLAUDE.md.
  Files inside `workflow/tasks/<task>/` are exempt (R4 already forces the task folder into workflow/tasks/CLAUDE.md).
- R7 a folder whose CLAUDE.md, or a parent's, has `Protect: read-only` or `Protect: frozen` takes NEW files only:
  changing, renaming or deleting an existing file there is refused (its CLAUDE.md itself stays editable). Protection
  is read from the version before the change, so deleting the Protect line does not lift it. Done runs = read-only,
  run 19 = frozen.
- The pre-commit hook reads CLAUDE.md files from the git index (what will be committed), not the working tree.

Where it is enforced: `tools/githooks/pre-commit` (R1-R7 on staged changes), GitHub Actions on every push and PR
(R1-R7 against the previous commit / PR base), and `tools/guard_protected.py`, a Claude Code PreToolUse hook that
blocks Edit/Write on existing files in protected folders before they happen. Project hooks run only in a trusted
workspace; where they do not run, the git hook still runs once `git config core.hooksPath tools/githooks` is set,
and CI always runs.

## When to update (R6), and what to write
| Change | Update |
|---|---|
| file added / removed / renamed | its line in `## Files` |
| a run's result comes back | run folder Status, the run index row in `cross_mode_idea/CLAUDE.md`, docs/roadmap_after_course.md, and docs/revert_definition.md if a claim or limit changes |
| a run is frozen | Status says FROZEN and what may not change |
| code change in `runN/source/` | `runN/source/CLAUDE.md` line of that file (+ Status if behaviour changed) |
| a decision or new rule for the folder | `## Rules` |
| any of the above | `Last updated:` date |

Escape hatch for changes that truly need no context update (a typo, a regenerated PDF with the same content):
commit-message line `Context-Skip: <folder> <reason>` (CI reads it; a line without a reason is ignored) or
`CONTEXT_SKIP=<folder> git commit ...` (local hook only; CI still needs the commit line, so the reason ends up in history).
Editing an existing file in a protected folder needs Fahan's approval and `Context-Allow-Edit: <folder> <reason>`
(CI) or `ALLOW_EDIT=<folder>` (local).

## Writing style
Plain words, one line per file, no adjectives. Say what a file IS and what it is FOR. Numbers only when they are the
verdict (copy them from the report, never from memory). A new folder starts from
`python3 tools/context_scaffold.py <folder> --write`, which fills `## Files` mechanically (header comments, "same as"
copies of earlier runs) and leaves TODO lines to fill by hand.
