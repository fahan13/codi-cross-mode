# Verification of the workflow setup (2026-12-19)

What was tested, how, and what it showed. Anything not tested is listed at the end.

## 1. The checker's rules work (25 unit tests)
`python3 -m unittest tools/test_check_context.py -v` -> `Ran 25 tests ... OK` (locally, and in GitHub Actions).
Each rule has a test on a throw-away git repo that must FAIL when broken and PASS when fixed: R1 missing file,
R2 format / future date / bad Protect value, R3 size, R4 unlisted file and folder, R5 stale entry, R6 change without
context update (staged and PR range), whitespace-only update refused, skip trailer without a reason ignored, task
reports exempt, R7 edit / delete / rename in a protected run refused, new files allowed, deleting the Protect line
does not lift it, Context-Allow-Edit works, the pre-commit hook blocks then allows, the edit guard hook returns 2.

## 2. On the real repo
- `python3 tools/check_context.py` -> `check_context: OK (58 folders, static)`.
- Bad commit blocked by the pre-commit hook (a changed tools file + an unlisted new docs file):
  ```
  check_context: 3 problem(s) in 58 folders
    R4 cross_mode_idea/docs/CLAUDE.md: file `demo_unlisted.md` is not listed under '## Files'
    R6 cross_mode_idea/docs/CLAUDE.md: not updated, but these changed: cross_mode_idea/docs/demo_unlisted.md ...
    R6 tools/CLAUDE.md: not updated, but these changed: tools/context_scaffold.py ...
  pre-commit: commit blocked.
  ```
- Tampering with a done run blocked (after commit 1622dc6 added the Protect lines):
  ```
  R7 cross_mode_idea/run17/source/revert.py: changed, but cross_mode_idea/run17/CLAUDE.md says 'Protect: read-only' (new files only) ...
  pre-commit: commit blocked.   (commit exit=1)
  ```
- Edit guard (Claude Code PreToolUse hook), fed the hook's JSON by hand:
  Edit of run19/DESIGN19.md -> exit 2, "Blocked by tools/guard_protected.py: ... 'Protect: frozen'";
  Write of a NEW file in run19 -> exit 0; edit in docs/ -> exit 0.
- Lesson found while testing: protection is read from the commit before the change, so it starts with the commit
  that adds the Protect line (an earlier tamper test, before 1622dc6, went through and was undone).

## 3. GitHub Actions (PR #1, https://github.com/fahan13/codi-cross-mode/pull/1)
| commit | event | result | log lines |
|---|---|---|---|
| 8ce5980 | push | success | Ran 15 tests OK; OK (58 folders, static) |
| 8ce5980 | pull_request | success | + OK (58 folders, changes since origin/main) |
| 1622dc6 | push | success | Ran 25 tests OK; static OK; OK (changes since 8ce5980) |
| 1622dc6 | pull_request | success | Ran 25 tests OK; static OK; OK (changes since origin/main) |
Runs: actions/runs/50450299808, 50450314326, 50451079485, 50451082888.

## 4. Live dry run of the workers (task folder tasks/2026-12-19-workflow-setup/)
- tester (prompt = .claude/agents/tester.md) checked the run 17-19 context files against the real files: all 39
  "same as" copy claims hold (sha256), all verdicts/numbers for runs 1-19 match the reports, run 19's freeze hash
  recomputed with its own code = FREEZE.txt. It found 2 major problems: run 18's source/ is the re-freeze (47007a11),
  not the first freeze (729081d9) that produced the results, and DESIGN18.md says the reverse. The supervisor re-ran
  the evidence (`unzip -p run18/xmode18_results.zip '*draw.json'` -> freeze 729081d9..., t_draw 2026-12-17T06:00Z)
  and fixed the context files (commit 1622dc6). Report: tester-1.md.
- critic = agentic-council Skeptic (a real installed panel agent) attacked the workflow: 13 findings (6 major).
  Fixed: staged check read the working tree (F1), whitespace-only updates (F2), done/frozen runs unprotected (F3),
  task reports blocked (F4), CI R6 only on PRs (F5), no light path (F6), placeholder VERIFICATION (F7), "Done" by
  word (F8), skip without reason (F11), researcher rights (F12), tasks index growth (F13). Not fixed: F10 (names
  without a dot are not stale-checked; minor). Report: critic-1.md.

## Not verified here (say so, do not assume)
- Loading the agents BY NAME (`Agent: tester`) in a session that starts inside the repo. This session started outside
  the repo, so `.claude/agents/` was not loaded (error "Agent type 'tester' not found"), and the headless `claude` CLI
  is not signed in inside the cloud container. The dry run therefore fed each agent file's prompt to a general-purpose
  worker. The files follow the documented frontmatter (name, description, tools, model, color). First check in the next
  session started in the repo: ask it to list its agents.
- Claude Code running the SessionStart / PreToolUse hooks: the scripts were tested directly; Claude Code runs project
  hooks only in a trusted folder (the CLI printed "This folder is not trusted, so these settings ... are ignored").
  The git hook and CI do not depend on this.
- Folder CLAUDE.md files loading on demand: documented Claude Code behaviour (code.claude.com/docs/en/memory), not observed.
- CI being REQUIRED on main: a GitHub branch-protection setting only Fahan can switch on.
