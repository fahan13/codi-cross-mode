# ISTJ (16-minds): evidence discipline after run 19

## 1. Score now: 66/100
The blind PASS is real and can be checked. By the audit's own table it is a templated-only PASS (64-66), plus about 2 for the prompt baseline. The repaired model sits 25 points below the untouched one on normal fast questions.

## 2. Run 20 scenarios
| Scenario | Score |
|---|---|
| (a) STOP (at most 2 fast-faulty facts) | 65 |
| (b) GO only, no phase 2 before 28 Dec | 67 |
| (b2) GO, AUDIT CHANGE NEEDED | 66 |
| (c) phase 2: REVERT beats placebo and spec-in-prompt on fresh items | 72 |
| (c2) phase 2: REVERT does not beat placebo (the second natural-fault negative after run 9) | 62 |

## 3. Checks done (scratch /tmp/istj, python -I -B)
| Check | Output | Verdict |
|---|---|---|
| Run 20 freeze: own code, `screen20.freeze_hash`, notebook `%%writefile` copies | all `061ecf5b...8ff8` = FREEZE.txt | OK |
| Run 20 bank: `bank20.make(seed 20)` and bank20.json | 450 items, `b43c5191...c7c40e` = FREEZE.txt | OK |
| Run 20 frozen files after the freeze (`git log`) | last change is the freeze commit 8e840f4; PR #5 merged 2026-12-19T18:59:44Z (`gh api`) | OK |
| Run 19 freeze from the Kaggle zip (27 files) | `6294b650...a3a5` = FREEZE.txt; draw seed `64261df7b3f991d3` = report | OK |
| Run 19 freeze pushed before the beacon (`gh api .../events`) | a725956 on main at 2026-12-17T20:57:39Z; pulse at 03:00Z | OK |
| Pilot "29/29" (run 19 SCREEN.json vs the spec) | think 29/29, fast 29/29 | OK |
| Beacon online (`curl`) | 403 at the proxy | NOT CHECKED |
| Run 18 zip draw.json vs FREEZE.txt | `729081d9` vs `47007a11` | MISMATCH, disclosed |
| `python3 tools/check_context.py` | `OK (61 folders, static)` | OK |
| Run 19 headline numbers across the report, recheck, both CLAUDE.md, handover top line, record sec 27, shortlist, roadmap | all equal | OK |
| Shortlist score | sec 0 says 70-72, sec 3 says 68-70; the audit's templated-only row says 64-66 | MISMATCH |
| record/README.txt:9,31,39; roadmap; root CLAUDE.md | "runs 1 to 14", "sections 20-22 are the latest"; no "run 20" | STALE |

## 4. Top weaknesses
1. **The natural criterion was never tested.** The report says "none of the drawn facts has >= 40 natural questions". By Strategist_paper.md sec 6, that makes it a templated-only PASS.
2. **"No damage" is measured against a damaged control.** Clean control 0.158, tool 0.157 / 0.154, untouched model 0.413. DESIGN20.md sec 8 does not say which model the "drop <= 2 pts" is measured from.
3. **The blind sample is thin.** 3/4 facts testable, 9/12 cells, 3 seeds, gate 1/5. The G3b rules were written after run 18 (DESIGN19.md:75).
4. **G1 and G3b used different tools.** run17 vs run19 revert.py differ by 63 diff lines. Run 17's tool read `sig` (00_AUDIT_REPORT.md:49). Record sec 25 and run17/CLAUDE.md do not say so.
5. **Provenance gaps.** The beacon is unverified. Runs 1-10b first entered git in commit 2168dde, after they ran. There is no engine/ folder (`find -name codi_v2.py`: none) and no requirements file. These were my 17 Dec fixes 1, 3 and 5; none is done.

## 5. Fixes, ranked by score per GPU-h
| # | Fix | GPU-h | Gain |
|---|---|---|---|
| 1 | `record/preregistration_evidence.txt` from the GitHub push times (runs 11-20); the events API keeps about 90 days | 0 | +1 |
| 2 | Fahan checks the beacon URL; file the value as run19/offline_beacon_check.txt | 0 | +0.5 |
| 3 | Word run 19 as "templated-only PASS, natural not assessed" | 0 | avoids about -2 |
| 4 | Name the tool versions (G1 = v1 with the `sig` read, G3b = v2) in run17/CLAUDE.md and record sec 25 | 0 | +0.5 |
| 5 | DESIGN20b: measure damage against the UNTOUCHED model as well as the placebo | 0 | protects (c) |
| 6 | Engine modules into files with sha256 values; requirements file | 0 | +0.5 |
| 7 | Bring the stale README, roadmap and root status up to date | 0 | hygiene |
| 8 | Run 20 phase 2, only if GO and DESIGN20b is frozen first | not estimated | +6 (c) / -4 (c2) |

## 6. Not checked
- The beacon value.
- Bootstrap intervals.
- Whether the events API list is complete.
- Phase-2 GPU cost.
- Record PDFs.
- The handover below its top line.
- Novelty.
- Project memory.
