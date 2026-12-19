# Task brief: workflow-setup

Date: 2026-12-19   Requested by: Fahan   Playbook: (setup of the workflow itself)

## Goal (Fahan's words)
> build a proper workflow structure, with like a supervisor a researcher a coder a tester and a proper folder hierarchy
> that each folder having a md file with context for efficient usage of tokens and up to date context per folder. With
> rules for updating the folder md per change. The workers will be bots that swarm for research and finding bugs. [...]
> give me evidence this all works [...] make this all setup on my git repo.
> (later) It doesn't need to be only supervisor coder tester etc. U can use any combo [...] maybe even from 16minds or llm council

## Done means
- every folder has a short CLAUDE.md; a checker enforces presence, size, file lists and update-per-change
- the checker runs in a git pre-commit hook and in GitHub Actions
- agent definitions for supervisor + workers; council / 16-minds panels mapped to gates
- evidence: checker tests, a blocked bad commit, a CI run, a live dry run of the agents (workflow/VERIFICATION.md)

## Scope
- New: root CLAUDE.md, workflow/, tools/, .claude/, .github/, one CLAUDE.md per existing folder
- Out of scope: moving or editing any run's files (run 19 is frozen and running on Kaggle)

## Workers
| # | role | scope | output file |
|---|---|---|---|
| 1 | tester | dry run: check run19 context files against the real files | tester-1.md |
| 2 | critic | dry run: review the workflow for gaps | critic-1.md |
