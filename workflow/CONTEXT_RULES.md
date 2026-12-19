# Rules for folder context files (CLAUDE.md)

Why: Claude Code loads the root CLAUDE.md at start and a folder's CLAUDE.md when it touches a file in that folder.
Short, current folder files let an agent work in one folder without reading the 35 KB handover or whole notebooks.

## Format (checked by tools/check_context.py)
```
# <folder path>
Last updated: YYYY-MM-DD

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
- R6 a commit that changes a folder also changes that folder's CLAUDE.md.

## When to update (R6), and what to write
| Change | Update |
|---|---|
| file added / removed / renamed | its line in `## Files` |
| a run's result comes back | run folder Status, the run index row in `cross_mode_idea/CLAUDE.md`, handover top line + log |
| a run is frozen | Status says FROZEN and what may not change |
| code change in `runN/source/` | `runN/source/CLAUDE.md` line of that file (+ Status if behaviour changed) |
| a decision or new rule for the folder | `## Rules` |
| any of the above | `Last updated:` date |

Escape hatch for changes that truly need no context update (a typo, a regenerated PDF with the same content):
commit-message line `Context-Skip: <folder> <reason>` (CI reads it) or `CONTEXT_SKIP=<folder> git commit ...`
(local hook). Use it rarely; the reason is visible in history.

## Writing style
Plain words, one line per file, no adjectives. Say what a file IS and what it is FOR. Numbers only when they are the
verdict (copy them from the report, never from memory). A new folder starts from
`python3 tools/context_scaffold.py <folder> --write`, which fills `## Files` mechanically (header comments, "same as"
copies of earlier runs) and leaves TODO lines to fill by hand.
