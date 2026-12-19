# tester-1 report: workflow-setup

Scope: are the new CLAUDE.md files in cross_mode_idea/run17, run17/source, run18, run18/source, run19, run19/source and the
run index table in cross_mode_idea/CLAUDE.md true when checked against the real files? Also run tools/check_context.py.
Date: 2026-12-19

## Verdict
PROBLEMS FOUND. Two major (run 18's folder is the re-freeze, which never ran, and its CLAUDE.md does not say so) and three
minor. Every verdict word and number checked for runs 17/18/19 matches the source files. All 39 "same as" copies are byte-identical.

## Findings
| # | severity | finding | evidence |
|---|---|---|---|
| 1 | major | run18/CLAUDE.md and run18/source/CLAUDE.md present `source/`, `xmode18_runner.ipynb`, `DESIGN18.md` and `FREEZE.txt` as the files of the run that made the results. They are the **re-freeze (47007a11)**, which never ran on Kaggle. The results (report_x18.txt, xmode18_results.zip) came from the **first freeze (729081d9, beacon 2026-12-17T06:00Z)**. The CLAUDE.md does not mention this. A reader who reruns or audits run 18 from `source/` would be using different code from what produced the numbers. | Own hash script /tmp/t1/fh.py (reimplements xmode18.freeze_hash, no import): `repo files hash : 47007a11de94…`, `nb FREEZE_EXPECTED: 47007a11…`, `FREEZE.txt: 47007a11…`. Zip `data18/draw.json`: `'freeze': '729081d96c8ddb22…', 'beacon_time': '2026-12-17T06:00:00.000Z'`. report_x18.txt:2 `freeze hash 729081d96c8ddb22...`. offline_posthoc_planting_and_repair.txt:1 "It ran the FIRST freeze (729081d9…) … the re-freeze 47007a11 … was not used". Zip vs repo: `DIFF revert.py, DIFF xmode18.py, DIFF analysis_x18.py, SAME templates18.py` (spec/candidates differ in bytes only; canonical JSON diff is empty). `diff zip/revert.py run18/source/revert.py` shows the audit fixes (sig → `SF.needs`, `n_empty`). |
| 2 | major | DESIGN18.md (which the run18 CLAUDE.md lists as "fixed before the run") says the opposite of what happened. Its line 149 says "The first freeze (729081d9…) was never run", but that is the freeze that ran. The CLAUDE.md should flag this. I did not edit DESIGN18 (out of scope: it is a run file). | run18/DESIGN18.md:44 and :149 vs offline_posthoc_planting_and_repair.txt:1 and draw.json above |
| 3 | minor | cross_mode_idea/CLAUDE.md:40 says the handover is "35 KB". It is 81,659 bytes. The handover is also stale: its top line still says "RUN 18 … BUILT, waiting for Fahan", and its results table has no rows for 18 or 19. So index rows 18–19 have no handover source, though they do match report_x18.txt and DESIGN19.md. | `ls -l CLAUDE_HANDOVER.md` → 81659; CLAUDE_HANDOVER.md:3 "Last updated: 2026-12-17 (RUN 18 (G3 BLIND TEST) BUILT, waiting"; `sed -n 25,50p` table ends at rows 17/16/15 |
| 4 | minor | run19/CLAUDE.md:6 says "same frozen tool/spec" as run 18. It is the same as the run-18 *re-freeze* (sha256 identical). It is not the same as the revert.py that actually ran in run 18, which predates the audit fixes. DESIGN19.md:14 states this correctly ("byte-identical to the run-18 re-freeze"). | sha256 table: `SAME run19/source/revert.py 88d59196… vs run18/source/revert.py`; finding 1's zip diff |
| 5 | minor | Several file descriptions are cut mid-sentence, so they read oddly but are not false: run17/source `build_nb17.py`, `drive17.py`, `recheck17.py` ("it does"), `xmode17.py` ("on the"); run18/source `build_nb18.py`, `drive18.py`, `make_spec18.py`, `templates18.py`, `xmode18.py` ("NOBODY"); run19/source `build_nb19.py` ("…"), `xmode19.py` ("with"). run18/run19 "nothing listed in FREEZE.txt may change": FREEZE.txt lists no files, only one hash (the list is `FROZEN`+`ENGINE_FROZEN` in xmode18/19.py). | run17/source/CLAUDE.md:14,15,23,31; run18/source/CLAUDE.md:14,16,21,28,34; run19/source/CLAUDE.md:14,32; `cat run18/FREEZE.txt` = one 64-hex line |
| ok | — | 39/39 "same as … (byte-identical copy)" claims hold. | loop over `grep 'same as'` + `sha256sum`: all 39 lines `SAME` (e.g. `SAME run19/source/revert.py 88d5919681400712 vs run18/source/revert.py 88d5919681400712`) |
| ok | — | run17 Status (24/24; G1 PASS P 0.98, B hour 0.99, B dozen 0.94, F hour 1.00; router 9/9; recovery 0.83–0.91; no damage; F dozen UNCLEAR s80; keep lr 1e-4) matches. | report_x17.txt H1/H2/H3/H4/H5 lines + final VERDICT line; recheck_from_raw_files.txt:1 "24/24 jobs"; H3 tool arms TB 0.91, TF 0.83, TP 0.87 |
| ok | — | run18 Status (NOT TESTABLE, 6/12 planted; tool fault 0.00 in all 12 cells; absolute 0.20 rule miscalibrated) and Purpose (29 facts NIST/ISO/US Mint; 4 facts drawn on Kaggle from a NIST beacon seed) match. | report_x18.txt "planted cells: 6 of 12", "G3 VERDICT: NOT TESTABLE"; offline_posthoc…txt "fault .00" row, "threshold was calibrated on runs 12-17's easier probe"; spec_official18.json 29 entries; candidates18.json rule text = CLAUDE description |
| ok | — | run19 claims (freeze 6294b650, beacon 2026-12-18T03:00Z, seeds 93–95, run 18's facts excluded, share-based rule, only input = run 17 output, no G3c) match. | fh.py run19: repo hash = notebook FREEZE_EXPECTED = FREEZE.txt = `6294b6502f89…`; xmode19.py:44 T_DRAW; DESIGN19.md:8,26,28,35,71,84; drive19.py:1 still says "runner 18" as claimed |
| ok | — | Index rows 1–17 match the handover table and its top line (57→1.8%, 64→3.2%, 0.96/0.99, 0.56, no effect, 10 not assessable / 10b leak+check hold & SC partial, 0.96, up to 4B, 0.63, 0.93, 0.97, G1 PASS). | CLAUDE_HANDOVER.md:3 and :29–46 |
| ok | — | Checker passes. | `python3 tools/check_context.py` → `Check_context: OK (58 folders, static)`, exit=0 |

## Not checked
- record/00_project_record.pdf (the index table cites it for full numbers); I did not open the PDFs.
- summary_x17.json / summary_x18.json contents (only the text reports).
- Whether run17's notebook matches run17/source (no freeze mechanism in run 17).

## Files I changed
- workflow/tasks/2026-12-19-workflow-setup/tester-1.md: this report. Scratch files only in /tmp/t1/ (hash script, unzipped run 18 sources).
