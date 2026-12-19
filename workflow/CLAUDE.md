# workflow

Last updated: 2026-12-19

## Purpose
How work is done in this repo: roles, the task loop, playbooks for runs / fixes / research / audits, swarm rules,
and the rules for folder context files. The agent definitions themselves live in `.claude/agents/`.

## Status
Set up 2026-12-19. Verification evidence (checker tests, hook demo, CI run, live agent dry run): VERIFICATION.md.

## Files
- `WORKFLOW.md`: roles, optional council / 16-minds panels per gate, the 7-step loop, playbooks A-E, swarm rules
- `CONTEXT_RULES.md`: format and update rules for every folder's CLAUDE.md (what tools/check_context.py enforces)
- `VERIFICATION.md`: what was tested to show the setup works, with commands and outputs
- `templates/`: task brief, worker report, run design and folder CLAUDE.md templates
- `tasks/`: one folder per task (brief, worker reports, summary)

## Agents in .claude/agents/ (no CLAUDE.md allowed there)
- `supervisor.md`: main-session agent (`claude --agent supervisor`); the default session follows the same rules from the root CLAUDE.md
- `researcher.md`, `coder.md`, `tester.md`, `critic.md`, `context-keeper.md`: workers, started with the Agent tool by name
- `.claude/settings.json`: SessionStart hook that points git at tools/githooks (so commits run the context check)

## Rules
- A change to any file in `.claude/` is recorded here (the checker treats `.claude/` as owned by this folder).
