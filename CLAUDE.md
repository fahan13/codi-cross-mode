# CODI cross-mode / REVERT: repo rules for Claude

Last updated: 2026-12-22

## Purpose
ATML course project (Fall 2026), aimed at a paper: when can a model's thinking mode repair its fast (no-thinking) mode? Method: REVERT. Its one
definition, results with limits and do-not-claim list: cross_mode_idea/docs/revert_definition.md. This file is loaded first in every
session: it says how to find context cheaply and how work is done here. Research index: cross_mode_idea/CLAUDE.md.

## Status
- Planted faults (runs 1-19): repaired when the fault is only in the fast mode, or when a written spec is given; blind test PASS (19, templated questions).
- Natural dose faults: 20b and 20c REPAIR FAILS (too few training steps); 20d REPAIR WORKS on 6 fresh facts, 0% to 65.9% right (script labels 78.4%).
- 22 v2: REACHES FORMATS THE SCRIPT CANNOT (a parser per format is better). 22b, free-written notes: 19% right, vs placebo UNCLEAR; its "beats fast + sheet"
  holds only under a 16-token cap that cut 45 of 96 of that baseline's answers.
- 24, sheet in the prompt read fairly: at the speed of a fast answer REVERT is more accurate; looking up the right line with a short written working is more
  accurate than REVERT (85.6% / 45.8% against 65.9% / 19.1%) at 7-10x the time.
- 23, trained on ~1,600 teacher-labelled notes: 51.9% right on 144 fresh notes (11.3% with template training). No clear winner against thinking + sheet at
  1,024 tokens (36.1% as filed, 44.4% once cut answers are read right) or 2,048 (56.9%), at about 110x less time. Side effect: the repair damages the thinking mode (it mostly answers without finishing its thinking); run 25 (frozen, waiting for Kaggle) tests a fix.
- Full audit 2026-12-21: recipe frozen (cross_mode_idea/docs/audit_2026-12-21/); claims: cross_mode_idea/docs/revert_definition.md. Next steps: docs/roadmap_after_course.md there.
Agent workflow (this file, workflow/, .claude/agents/, tools/) added 2026-12-19.

## How to read context (token budget)
1. Read this file, then the CLAUDE.md of the folder you will work in. Each folder has one; they are short on purpose.
2. Open big files only when the folder CLAUDE.md says you need them. Never read a whole notebook (.ipynb, 100-400 KB) or
   results zip: build notebooks from `source/build_nb*.py`, read results through the run's report / recheck files.
3. `cross_mode_idea/docs/archive/` is old history (the former 80 KB handover): grep it for a run or topic; never take the current state from it.
4. Project memory (claude.ai) holds decisions and preferences; the repo holds everything else.

## How work is done: the workflow
Every request (new run, fix, research question, audit, write-up support) follows `workflow/WORKFLOW.md`
(small tasks take its light path: do it, show evidence, update context, commit):
- The main session is the **supervisor**: it writes a task brief in `workflow/tasks/<date>-<slug>/brief.md`, sends
  workers, checks their evidence, merges results, updates context files, commits.
- Workers are subagents in `.claude/agents/`: `researcher`, `coder`, `tester`, `critic`, `context-keeper`
  (start them with the Agent tool by name). Several of one kind run in parallel as a **swarm** on disjoint scopes.
- Optional review panels when the plugins are installed: agentic-council (Skeptic, Prover, Alchemist, Scout,
  Strategist, Craftsman) and 16-minds (INTJ, ENTP, ISTJ). Which panel at which gate: `workflow/WORKFLOW.md`.
- Gates: design review before building, tester swarm before Fahan runs anything on Kaggle, recheck from raw files
  (own code) before a result is filed.

## Hard rules
- **No evidence, no claim.** Every finding, bug or "it works" carries a command + its output, or file:line. The
  supervisor re-runs at least one piece of evidence per worker before accepting it. Say "not checked" when it is not.
- **Context files stay current.** A change in a folder updates that folder's CLAUDE.md in the same commit
  (`workflow/CONTEXT_RULES.md`). `python3 tools/check_context.py` must pass; the git pre-commit hook and GitHub
  Actions run it. New folder -> `python3 tools/context_scaffold.py <folder> --write`, then fill the TODO lines.
- **Pre-registration.** Hypotheses, arms and pass rules go in `runN/DESIGN*.md` before any data. Frozen files
  (FREEZE.txt) never change after a draw. Post hoc analyses are labelled post hoc (`offline_*.txt`).
- **Done runs are read-only, run 19 is frozen** (`Protect:` line in their CLAUDE.md). Fixes go in a new run or a NEW
  `offline_*.txt` plus a note in the run's CLAUDE.md; the edit guard, the git hook and CI refuse changes to existing files.
- **Research only in the repo.** Others will get access. Ratings, scores, odds, DCW / course / instructor
  talk and personal planning go to chat or project memory, never into a repo file, commit or PR (workflow/WORKFLOW.md).
- **Report and slide prose is Fahan's own writing.** Agents give
  numbers, tables, figures, checks and outlines; they never draft report or slide prose for submission.
- **Honest and plain.** Fahan wants plain language, short answers, honest verdicts, no overselling. Never invent a
  number, citation or result; a citation needs a link that was opened.
- **One story.** No side paths that do not serve the paper's story (Fahan's standing rule).
- Compute is free Kaggle (T4 x2, ~30 h/week). Fahan runs notebooks; Claude builds and analyses. Notebook < 1 MB.

## Files
- `cross_mode_idea/`: the research (runs, docs, record); start at its CLAUDE.md
- `workflow/`: how work is done (WORKFLOW.md, CONTEXT_RULES.md, templates, task folders)
- `tools/`: context checker, scaffold, git hook, their tests
- `README.md`: human-facing overview of the repo
- Removed 2026-12-21 as unused (git history keeps them): the older dropped idea (earlier_idea_answer_selection), run 21b, superseded drafts
- `.gitignore`: ignores caches, checkpoints and the rebuildable bundle zip
- (also `.claude/` = agent definitions + session hook, `.github/` = CI; described in workflow/ and tools/ CLAUDE.md)

## Git
- Work on the session's branch, open a PR to `main`. Commit messages say what changed and why, in plain words.
- First command in a fresh clone (the SessionStart hook does it for Claude sessions):
  `git config core.hooksPath tools/githooks` (Fahan's laptop clone needs this once too)
