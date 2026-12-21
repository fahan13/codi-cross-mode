# workflow

Last updated: 2026-12-21

## Purpose
How work is done in this repo: roles, the task loop, playbooks for runs / fixes / research / audits, swarm rules,
and the rules for folder context files. The agent definitions themselves live in `.claude/agents/`.

## Status
Set up 2026-12-19 and tried once end to end (tester + council Skeptic dry run found real problems, fixed the same day);
agents now confirmed to load by name (tester smoke test).
2026-12-19 later: WORKFLOW.md step 2 = path navigation (skip when the file is known; depth-first along the path); panels scaled to the stakes.
Evidence (25 tests, blocked commits, 4 green CI runs, dry run, and what is NOT yet verified): VERIFICATION.md.
2026-12-20: WORKFLOW.md section "What stays out of the repo" added (ratings, odds, DCW/course/instructor talk go to chat or
memory); critic and supervisor agents and step 10 follow it.
2026-12-21: CONTEXT_RULES.md R7 example no longer names earlier_idea_answer_selection (folder removed as unused).
2026-12-21, after the full audit: the old handover is archived; WORKFLOW.md, CONTEXT_RULES.md and the context-keeper agent now point to the run index, the
roadmap and docs/revert_definition.md instead.

## Files
- `WORKFLOW.md`: roles (supervisor = Fahan's single contact, teaches stuck workers), optional council / 16-minds panels per gate, the 7-step loop, playbooks A-E, swarm rules
- `CONTEXT_RULES.md`: format and update rules for every folder's CLAUDE.md (what tools/check_context.py enforces)
- `VERIFICATION.md`: what was tested to show the setup works, with commands and outputs
- `templates/`: task brief, worker report, run design and folder CLAUDE.md templates
- `tasks/`: one folder per task (brief, worker reports, summary)

## Agents in .claude/agents/ (no CLAUDE.md allowed there)
- `supervisor.md`: main-session agent (`claude --agent supervisor`); the default session follows the same rules from the root CLAUDE.md
- `researcher.md`, `coder.md`, `tester.md`, `critic.md`, `context-keeper.md`: workers, started with the Agent tool by name
- `.claude/settings.json`: SessionStart hook (points git at tools/githooks, prints the context check) and PreToolUse
  hook tools/guard_protected.py (blocks edits of existing files in done / frozen runs); both run only in a trusted workspace

## Rules
- A change to any file in `.claude/` is recorded here (the checker treats `.claude/` as owned by this folder).
