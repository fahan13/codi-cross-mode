# How work is done in this repo

Every request from Fahan (a new run, a fix, a research question, an audit, support for the write-up) runs through
the same loop. The main Claude session is the **supervisor**. Workers are subagents defined in `.claude/agents/`.

## 1. Roles

| Role | Agent file | Does | May edit |
|---|---|---|---|
| supervisor | main session (or `claude --agent supervisor`) | Fahan's single point of contact and boss of the work: judges whether an ask is the right move, briefs, splits work, sends workers, teaches stuck workers, checks evidence, decides, commits | everything |
| researcher | `.claude/agents/researcher.md` | literature, prior art, novelty, baselines, what reviewers will ask | its task file; `docs/` only if the brief asks |
| coder | `.claude/agents/coder.md` | builds a run's code, notebook builder, local CPU stand-in test; fixes bugs | the live `runN/`; new files only in protected (done / frozen) runs |
| tester | `.claude/agents/tester.md` | runs tests, hunts bugs, rechecks results from raw files with its own code | its task file, `runN/source/test_*.py`, `recheck*.py` |
| critic | `.claude/agents/critic.md` | red team: design, statistics, overclaiming, paper story | its task file |
| context-keeper | `.claude/agents/context-keeper.md` | brings every touched folder's CLAUDE.md, the run index, the roadmap and revert_definition.md up to date; runs the checker | `CLAUDE.md` files, those two docs |

Subagents cannot start other subagents, so only the supervisor fans out.

### Optional panels (installed plugins; use when present, else the local `critic`)
| Gate | Panel |
|---|---|
| design review of a new run | agentic-council `Skeptic` (design/stats), `Prover` (pass rules), `Alchemist` (ML recipe); 16-minds `ENTP` to attack the premise |
| novelty / related work | agentic-council `Scout` + local `researcher` |
| code audit before Kaggle | agentic-council `Craftsman` + tester swarm |
| paper story, what to run next | agentic-council `Strategist`; 16-minds `INTJ` (plan), `ISTJ` (evidence discipline) |
| LLM-judge / checker ideas | agentic-council `Oracle` |

**Scale panels to the stakes (Fahan, 2026-12-19: rules must save effort, not add it).** Mechanical steps (filing,
context updates, rebuilding a PDF, a one-line fix): no panel. Small choices (a framing, a plan for an idea, a go/no-go
rule): 1-2 critics or 2-4 short panel takes (council + 16-minds, <= 400 words each, run in parallel). Full council: only
a new run's design, a full project review, or a claim going outside the project. Fahan wants council and 16-minds views in decisions, so
name in the reply which agents weighed in.

This is how runs 4-19 were already reviewed (see `cross_mode_idea/docs/audit_2026-12-17/`); the workflow makes it routine.

## 2. The loop

**Light path (small tasks: a question, a one-file fix, a doc tweak):** no brief, no workers. The supervisor does it,
shows evidence, updates the touched folder's CLAUDE.md, commits. Use the full loop below when a task touches a run's
code or results, needs a gate, or needs more than one worker.

**Full loop:**

1. **Brief.** Supervisor makes `workflow/tasks/<YYYY-MM-DD>-<slug>/brief.md` from `templates/TASK_BRIEF.md`:
   goal in Fahan's words, scope, what done looks like, which gates apply, the folders involved.
2. **Load context cheaply (path navigation).** If the exact file is already known (named in the ask, a brief, or a
   CLAUDE.md you just read), open it directly and skip the rest of this step. Otherwise walk depth-first along the
   path to the target: root CLAUDE.md -> the CLAUDE.md of each folder on the path (e.g. cross_mode_idea/ -> runN/ ->
   runN/source/) -> only the files those point to. Go breadth-first (read sibling folders' CLAUDE.md, one level at a
   time) only when the target is unknown, and stop at the first folder whose Purpose matches. Never open a raw file
   (notebook, zip, archive, big report) that no CLAUDE.md points to; grep it for the section you need instead.
   Give workers the same rule plus the exact paths you already found, so they do not re-walk the tree.
3. **Fan out.** Send workers with the Agent tool. Each prompt names: the brief path, the worker's scope (files /
   question), and the output file `workflow/tasks/<task>/<role>[-n].md`. Use `templates/WORKER_REPORT.md`.
4. **Check evidence.** Supervisor reads each report and re-runs at least one piece of evidence per worker (a command,
   a file:line). Findings without evidence are dropped and listed as "not checked".
5. **Decide and act.** Supervisor merges, writes `summary.md` in the task folder (decision, what was verified, what is open).
6. **Update context.** context-keeper (or the supervisor) updates every touched folder's CLAUDE.md, the run index in
   `cross_mode_idea/CLAUDE.md`, and the roadmap when a run or decision changes. `python3 tools/check_context.py` passes.
7. **Commit and report.** One commit per logical step on the session branch; PR to main. Tell Fahan the result in plain words.

## 3. Playbooks

### A. New run (runN)
| Step | Who | Gate / output |
|---|---|---|
| 1 question + prior art | researcher (swarm of 2-3 if the question splits) | `docs/` note or task file with links |
| 2 DESIGN draft | supervisor, from `templates/RUN_DESIGN.md` | `runN/DESIGN*.md` |
| 3 design review | critic + design panel | **G-design**: all blocking issues fixed or answered in DESIGN |
| 4 build | coder | `runN/source/`, notebook builder, notebook, `local_test_report*.txt` |
| 5 bug hunt | tester swarm, one slice each (below) | **G-build**: every slice OK, or bugs fixed and re-tested |
| 6 freeze (if pre-registered draw) | supervisor | `FREEZE.txt` |
| 7 Kaggle | Fahan | results zip back |
| 8 recheck | tester, own code, from raw files | **G-result**: headline numbers match the notebook's report |
| 9 file | supervisor + context-keeper | report, recheck, record section, run index, roadmap, revert_definition.md, memory |
| 10 review / next | critic + Strategist | weaknesses, ranked next steps (any rating: chat or memory only) |

Tester swarm slices for G-build (pick the ones that apply; one tester each, run in parallel):
data prep and train/eval leakage; analysis code vs DESIGN rules (made-up cases with known answers); notebook build
(<1 MB, no embedded data, cells in order, inputs named right); resume / OOM / deadline handling; frozen-file hashes
and the draw; copied modules really unchanged (`tools/context_scaffold.py --files` shows "same as").

### B. Bug or fix
tester reproduces (command + output) -> coder fixes in the live run only (protected runs refuse edits) -> tester re-runs the
reproduction and the run's tests -> context update. If a done run was affected: a new `offline_*.txt` saying which
numbers change, never an edit of the old results.

### C. Research question
researcher swarm, one sub-question each, every claim with an opened link -> critic checks for overclaiming ->
supervisor writes the answer to `cross_mode_idea/docs/<topic>_<date>.md`.

### D. Audit
tester swarm (one per run or per code area) + critic/panel -> `cross_mode_idea/docs/audit_<date>/`, start file `00_AUDIT_REPORT.md`.

### E. Write-up support
Agents produce numbers, tables, figures, fact checks and outlines only. Fahan writes the report and slide text.

### What stays out of the repo (Fahan, 2026-12-20)
The repo holds project research only (runs, code, results, method docs, related work); others will get access.
Ratings, scores out of 100, selection or acceptance odds, DCW / course / instructor talk and personal
planning go to the chat reply or to project memory (claude.ai), never into a repo file, task folder, commit message or
PR text. A council or critic asked for a rating answers in its final message; the supervisor relays it in chat.

## 4. Swarm rules
- Default 2-3 workers at once (6 at most, for audits); disjoint scopes so two workers never edit the same file.
- Each worker writes only its own report file plus files its role may edit inside its scope.
- Workers report bugs; the coder fixes them (testers do not patch code they are testing).
- Same question to several workers only on purpose (independent rechecks); then compare answers.
- **Stuck worker = teach, don't just retry.** If a worker returns COULD NOT CHECK, goes off scope, or misreads the
  goal, the supervisor re-briefs it with what it lacked: the goal in one line, the exact files and the earlier run that
  did the same thing, and what a good answer looks like. Then it resumes or a fresh worker starts with that brief.
- Cost: every worker starts cold and re-reads context, so keep briefs precise and scopes small.
