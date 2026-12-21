# tester-2 report: 2026-12-21-full-audit

Scope: runs 20, 20b, 20c, 20d, 21a, 21c, 22, 22b: freezes, pre-registration order, deviations, answer-key use, train/eval overlap,
analysis bugs   Date: 2026-12-21

## Verdict
PROBLEMS FOUND. All frozen code is intact and no filed verdict flips. The "no answer key" wording is false for the audit and the settings, four
"before any data" statements are wrong as written, and the run 22 margin over the script is not shown where the answer was not in training.

All counts below use my own scorer (first number after "The answer is", 1.5%). It gives 20d REVERT 712/1080 = 65.9%, script 78.4%, as filed.
Scratch scripts (not in the repo): `/tmp/t2/{hashes,overlap,facts,more,more2,last}.py`, run as `python3 -I <script>`. Paths are under `cross_mode_idea/`.

## Findings
Severity: blocker = blocks a claim as worded; major = weakens a claim; minor = cosmetic or wording.

| # | severity | finding | evidence | proposed correction |
|---|---|---|---|---|
| 1 | blocker (wording) | "audit = screen (finds faults, **no labels needed**)" is false. The screen scores every answer against the gold and 6+ confusion values computed per question (sheet value x the generator's formula). THINK-OK also needs golds. | `docs/reviewer_points_2026-12-21.md:42`; `run20b/source/analysis_x20.py:106-109` (`item["golds"]`, `item["targets"]`), `:195` | "needs a sheet and templated questions whose right answer we can compute; no human labels" |
| 2 | major | Run 20d's settings were picked with the answer key on the dev facts. DESIGN20d says gold is "for reporting only", yet that precision decides vote, checker and label source; S* comes from arms trained on gold labels and scored on gold. | `run20d/DESIGN20d.md:53` vs `run20d/source/analysis_x20dp.py:98,103,104,110` and `:47-50` | State it: "settings chosen with the answer key on dev facts; none used for the fresh facts' labels" |
| 3 | major | In 20d, 22 v2 and 22b the checker is off (flags only), and the written mode was wrong on all 6 fresh facts (0-1/20 right). So these runs do not test "a cheap checker catches the fault in the written mode". They test: gold-scored screen, then the thinking mode reads the sheet and teaches the fast mode. | verify log `'use_checker': False`; `run20d/source/run20d.py:313`; `run20d/report_screen20d.txt` THINKapp column; claim at `CLAUDE.md:6-7` | Describe 20d/22 as sheet-reading self-distillation on screened facts; keep the checker claim for the runs that used it |
| 4 | major | Run 22: 81 of 96 new-format eval questions have their gold number, for the same drug, in some seed's pool. Where it is NOT in that seed's pool, REVERT - script is +0.089 [-0.010, 0.186]; where it is, +0.310 [0.215, 0.409]. REVERT - placebo holds in both (+0.337, +0.620). | section "Overlap"; `last.py` | Post hoc limit in run22/CLAUDE.md. The split is confounded with difficulty (see "Overlap"); do not call it proof of memorisation |
| 5 | major | Every 20d interval ignores two sources of spread: all 3 seeds share one pool and one label set, and facts are not resampled. With facts resampled: REVERT % right 65.9 [47, 84] (seeds + questions only: [62, 70]); REVERT - script -12.5 [-24.7, +0.5]; REVERT - placebo [+47, +84]; F [0.82, 0.99]. | `analysis_x20b.py:146`, `analysis_x20d.py:76`; `more2.py` "pools identical across seeds: True"; `facts.py` | Say "intervals cover questions and training seeds, not facts or a new label set". The verdict still holds; 5 of 6 facts are one drug family |
| 6 | major | The rule "last attempt ... There is no 20d, whatever 20c shows" was broken. The design discloses it, but not every place that claims 20d does (table below). | `run20c/DESIGN20c.md:10`; `run20d/DESIGN20d.md:7-9` | One line wherever 20d is claimed: "after two pre-registered fails (20b, 20c) and a written no-20d rule, reversed 2026-12-20" |
| 7 | major | A pre-registered read was never reported: FAST answers on the bare fact questions. Fresh facts: REVERT 22/54 right, script labels 26/54, untouched 1/18, placebo 0/54. Betamethasone: 88% right on dose questions, 0/9 on the bare fact. | `run20b/DESIGN20b.md:34`, `run20d/DESIGN20d_main.md:40`; `analysis_x20b.py:53` keeps `applied` only; `more2.py` | Add an `offline_*.txt`; say the repair is on dose questions, only partly on the fact itself |
| 8 | major | The screen counts only answers on a confusion value, so facts that are simply wrong pass as "not faulty": 4 of run 20's 7 unflagged facts have 0-2/20 fast right, and all 5 of 20d's have 0-1/20. "11 of 18" and "6 of 11" undercount wrong facts. | `run20/summary_x20.json` (glucose 2, cholesterol 0, triglycerides 1, creatinine 0); `report_screen20d.txt` | "11 of 18 show the pre-registered fault pattern; 4 more are mostly wrong without it" |
| 9 | major | The GSM8K "no damage" bar has almost no room: untouched 0.038, bar -0.02, so an arm at 0.018 passes. The pool also trains 93-100 GSM8K items, which the design warned "could lift it and hide damage"; the run folders and docs do not repeat that. | `report_x20d.txt` GSM8K line; `DESIGN20b.md` section 7; grep for "lift it" in run20b, run20d and docs: no hit | "GSM8K not hurt" -> "no drop seen, but the test could hardly show one" |
| 10 | major | Run 22b's thinking + sheet score (0.55) is also a capped read: 43 of 96 traces did not close in 1,024 tokens. Closed 40/53 right, unclosed 13/43. The recheck lists it; the claims do not. | `run22b/recheck_from_raw_files.txt:28-29`; `more.py` | Add the cap next to 0.55 and 119x; the teacher's real ceiling on the notes is unknown |
| 11 | minor | Four timing statements are wrong as written (next section). I found no sign that the data was read early. | "Order" table | Dated note per run; do not edit frozen files |
| 12 | minor | DESIGN files are outside every frozen hash except 21a's; only git dates protect them. Copies in the zips equal the repo, except 20b's, which lacks section 9c (the crash-fix note). | `cmp` of each DESIGN file; 16,886 vs 18,208 bytes | Put the DESIGN file in the frozen list from run 23 on |
| 13 | minor | GSM8K replay traces for step 1 are chosen with the dataset answer (20b, 20c). Disclosed in the design; the 2026-12-17 audit raised the same for older runs. The 20d route has no step 1. | `run20b/source/run20b.py:280-281`; `DESIGN20b.md` section 3 | Carry it into any "no answer key" sentence about 20b/20c |

## 1. Freeze integrity: OK
My own hash code gives the frozen value from the repo and from the code in each zip: 20 `70758cc7`, 20b `ebb7393c`, 20c `042f1092`, 20d pilot
`40f6dcf2`, 20d main `6b6b8a35`, 21c `1722524e`, 22 v2 `be6f3bca`, 22b `18123282`. Repo only: 22 v1 `3a2f9563`, 21a `30da5324`, notes
`3b19e58f`. 20b's first freeze `0444ba15` is reproduced from commit 8f90129. The verify lines of 20b, 20c, 20d pilot, 20d main, 21c, 22 v2
and 22b match. Run 20: config.json holds the hash, but its verify_w0.log in the zip is empty.

## 2. Order (UTC; git committer date vs file times inside the zips)
| run | frozen | first model output | filed | note |
|---|---|---|---|---|
| 20 | 12-19 19:41 (re-freeze) | 19:49 | 12-20 10:06 | re-freeze before any output, disclosed |
| 20b | 12-19 23:44; fix 12-20 12:10 | by 12-20 12:00 | 15:19 | design says the screen was "still running"; its zip ends 12-19 20:36, 3 h before the freeze |
| 21a | 12-20 12:16 | (reads 20b) | 15:19 | "before any complete run-20b label file existed": LAB_s202 had finished by 12:00, and 20b's own correction (12:10) says so |
| 21c / 22 v1 | 12:46 / 13:18 | 16:14 / not run | 17:48 | "before any run-20b result existed": U.json and LAB_s202 existed at 12:00. No trained arm did (first 14:26) |
| 20c | 15:37 | after 18:09 | 22:47 | fixes come from 20b's data, disclosed |
| 20d pilot | 23:12 | 23:20 | 12-21 01:38 | OK |
| 20d main | 12-21 00:53:47 | 01:51 | 20:04 | the pilot's report is stamped 00:53, the same minute; "before the pilot's results were read" cannot be checked from files |
| 22 v2 | 12-21 00:53:47 | 01:42 | 10:04 | "before run 22 or the pilot made any data" is false for the pilot: all 8 KEY/PLAC results were written 23:22-00:05 |
| 22b | 12-21 11:05 | after 11:22 | 12:45 | OK |

Corrections: 20 (MedCalc category, off-sheet flag; before output), 20b (checker crash fix; after U and LAB_s202, before any trained arm;
2 files changed), 22 v2 (steps and label source; after pilot data existed, before run 22 data), 22b (H2 order, batch size; before data). All are
disclosed; only 22 v2's timing is wrong. No bar or arm changed after a run's own data. 20d main reads its settings from the pilot by code.

## 3. Is the 20b FAIL -> 20c FAIL ("no 20d") -> 20d history stated?
| place | 20b/20c fails | "no 20d" rule broken |
|---|---|---|
| `run20d/DESIGN20d.md:7-9` | yes | yes |
| `run20d/CLAUDE.md:7` | yes | no |
| `cross_mode_idea/CLAUDE.md:34-35` | yes | half ("last attempt" in row 20c, "new attempt" in row 20d) |
| root `CLAUDE.md:11` | **no** ("Runs 1-20c ... done") | no |
| `docs/explainer_examples.md` Example 5 | **no** (only line 89, in Example 2) | no |
| `docs/reviewer_points_2026-12-21.md:49` | yes | no |
| `report_x20d.txt`, `recheck_main_from_raw_files.txt` | **no**, though DESIGN20d says "in every report" | no |
| `README.md`, `record/` | 20d not mentioned | - |
| `CLAUDE_HANDOVER.md:3` | yes | still says "last attempt, no 20d"; 20d main result missing |

## 4. Answer-key use, step by step
| step | gold or formula used? |
|---|---|
| (i) screen | yes: golds and confusion values per question (finding 1) |
| (ii) pool | yes, lightly: 60 questions per flagged fact vs 12; `bank20.separated(golds, targets)` drops questions (`bank20b.py:161`, `bank22.py:98`, `ext20d.py:200`) |
| (iii) REVERT labels | no: the thinking mode's own answer. 20b/20c step 1 trains on the sheet value (`run20b.py:285-286`); 20d/22 put the sheet in the prompt |
| (iv) checker | no gold; reads the question, the trace and the sheet (`check20b.py`) |
| (v) GSM8K replay | yes in 20b/20c (`run20b.py:281`); not used in 20d/22 |
| settings (pilot) | yes, on dev facts (finding 2) |

The only audit here that needs no per-question answer is 21a, and its verdict is WEAK (precision 0.625 vs 0.61 for flagging everything).

## 5. Overlap
Exact text, same number tuple, same template + numbers: 0 in 20d, 22 v2 and 22b. "Same amount" = same fact, direction and total dose, so the
same gold, in a pool question. The two right-hand columns are REVERT's % right when the gold is / is not among its training labels.

| eval set | same amount | gold in labels | not in labels | difference |
|---|---|---|---|---|
| 20d fresh (360) | 60 | 75.3 (n 219) | 63.5 (n 861) | +11.8 [2.3, 20.7]; within fact and shape +5.8 |
| 20d dev (660) | 204 | 84.6 (n 693) | 69.1 (n 1287) | +15.5 [8.1, 22.9]; within +11.7 |
| 22 v2 new formats (96) | 81 | 67.9 (n 187) | 37.6 (n 101) | +30.3 [15.9, 44.5] |
| 22b notes (96) | 90 | 21.0 (n 186) | 15.7 (n 102) | +5.3 [-3.6, 13.9] |

Fairer test in run 22, whose pools differ by seed: the same question, gold in this seed's labels vs not. REVERT +5.4 points [-12.2, 23.0] (37
questions), so memorisation is not shown for REVERT. Parser arm, all four formats: +19.6 [6.9, 33.3], so some look-up is likely there.
20d wrong answers that equal a training label of the same fact: 127/368 fresh (61 by chance), 242/505 dev (113 by chance). Chance =
hits on sibling facts' labels, counted as 0 for facts with no sibling (e.g. cortisol), so it is a little low.
The 20d repair does not rest on overlap: 63.5% right without it, placebo 0.1%. Correction: "no question or number combination is shared; the
answer number is, for 17% of 20d's fresh questions and most of run 22's".

## 6. Analysis code
- Tolerance and parser: no scoring bug found that moves a trained arm. The 1-2 point gap in the 20d recheck is tolerance, as it says.
- Sheet in the prompt, 20b: 41 of its 58 "fault hits" are a number inside an unfinished explanation ("1 mmol/L = 4 mg/dL ..."); 20d: 4 of 32. So its F
  (0.28 in 20b) is unreliable too. The pre-registered reading "REVERT beats the pasted sheet" (`report_x20d.txt`) uses this F and needs the 16-token limit
  beside it; 20b's own reading was "neither holds" (`report_x20b.txt:29`).
- Run 22/22b with drugs and seeds resampled: REVERT - script +0.233 [0.118, 0.344], REVERT - placebo +0.521 [0.413, 0.625], notes vs placebo +0.160
  [0.083, 0.236], notes vs fast + sheet +0.181 [0.111, 0.250]. No verdict changes.

## Not checked
- Git dates come from the committer's clock; GitHub push times and Kaggle version times were not checked. Whether anyone saw live logs: unknown.
- No model was run. New label sets for 20d cannot be simulated from the files. 20b and 20c overlap was not measured.
- Run 23, and the MedCalc side probes, were left out.

## Files I changed
- `workflow/tasks/2026-12-21-full-audit/tester-2.md` (this report); no other repo file, no commit.
