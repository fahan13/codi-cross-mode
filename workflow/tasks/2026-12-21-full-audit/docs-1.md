# docs-1 report: 2026-12-21-full-audit

Scope: accuracy, relevance and staleness of every living document (not run code, not run 23 lines). Date: 2026-12-21
Paths are relative to `cross_mode_idea/` unless they start with `workflow/`, `tools/` or say "root".

## Verdict
PROBLEMS FOUND. Verdict words for runs 1-22b agree between the run index, run CLAUDE.md files and `report_*.txt` (section 1). The damage is
one level up: four different methods are called REVERT, and the documents a reader is sent to first (README, handover, project
record, paper outline) stop at runs 4-19 and describe a method run 20d does not use.

Severity: blocker = a report written from this line would state something false about the method or a result; major = misleads or
hides a limit; minor = stale or cosmetic.

## 1. Status agreement between index, run CLAUDE.md, report, handover, README, record
| runs | index = run CLAUDE.md = report verdict? | handover | README | record PDF |
|---|---|---|---|---|
| 1-17 | yes (runs 1-3 have no report file; verdict text not re-derived) | table row for each | no status | yes, sections 3-25 |
| 18, 19 | yes (NOT TESTABLE; PASS) | top line + log only, **no table row** | - | yes, sections 26-27 |
| 20, 20b, 20c, 21a, 21c | yes | top line only; **no table row, no log line** | - | **absent** |
| 20d main, 22 v2, 22b | yes (REPAIR WORKS; REACHES FORMATS; H1 UNCLEAR / H2 BEATS) | **results absent** (last entry = "20d PILOT frozen") | - | **absent** |

Commands: `grep -nE '^\| (18|19|20|21|22)' CLAUDE_HANDOVER.md` -> no rows; `pdftotext -layout record/00_project_record.pdf - | grep -c 'Run 20'` -> 0.

## 2. Is REVERT defined the same way everywhere? No: four versions
| version | where | find the fault | labels | filter | step 1 | final gate |
|---|---|---|---|---|---|---|
| V1 (runs 4-8, CODI) | root `README.md:4-6`, `CLAUDE_HANDOVER.md:20-24`, proposal v2 p.1, record section 1 | calculator on the written working | calculator finishes the working | the calculator | none | re-check |
| V2 (runs 11-13) | `CLAUDE.md:6-7`, `docs/paper_outline_pipeline.md:68-71`, `record/build/prior_work.html:15,19` | checker on the written trace | thinking mode | **yes, the claimed key step** | none | - |
| V3 (runs 15a-20c) | outline 4.4-4.7, `docs/audit_tool_scope_2026-12-19.md:7-13`, record section 25 | bare quiz of both modes | thinking mode after step 1 | yes | bare facts fix thinking | G17 |
| **V4 (20d, 22 v2) = current** | `run20d/`, `run22/DESIGN22_v2.md`, `docs/explainer_examples.md`, mostly `docs/reviewer_points_2026-12-21.md` | **applied quiz of the fast mode against the sheet** (run 20 rule) | **thinking mode with the sheet in its prompt** | **none** (flags only) | **none** | none |

V4 sources: `run20d/report_x20d.txt:3` ("labels tutor | vote False | checker filter False"); `run22/DESIGN22_v2.md` ("no step 1 exists").
No document says in one place "this is REVERT now, and these earlier parts were dropped, for these reasons". That is the largest gap.
Consequences to settle before anything is written:
- **The name no longer describes the method.** "Recognize Errors Via Explicit traces" (`CLAUDE.md:8`): in V4 the errors are recognised by quizzing
  the fast mode, not from explicit traces. The trace route was tested on natural faults (21a) and was WEAK: precision 0.625 against 0.611
  for flagging every fact (`run21a/report_x21a.txt:2,9`).
- **"No answer key" needs a precise wording.** The screen scores every answer against a gold computed from the sheet
  (`run20/source/analysis_x20.py:106`, `item["golds"]`). The pilot's choices of vote, filter and label source were made on label precision,
  i.e. with gold (`run20d/DESIGN20d.md:54-56`), although line 53 there says "gold used for reporting only". True and safe: "the training
  labels are written by the model reading a one-page sheet; no human-labelled answers; the sheet is the supervision".

## 3. Findings, ranked by harm to someone writing the report
### 3a. Blockers
| # | file:line | current text | what is true + source | proposed replacement |
|---|---|---|---|---|
| B1 | `CLAUDE.md:6-7` | "a fault planted in a model's hidden ... mode shows up in its written mode, where a cheap checker catches it, and the written mode then makes labels that repair the hidden mode with no answer key" | V2. Headline result 20d: natural faults, found by quizzing the fast mode, sheet-read labels, no checker | "A hybrid model's fast mode gets some facts wrong. We find them by quizzing it with questions built from a fact sheet; the model's thinking mode, reading that sheet, writes labels; the fast mode is retrained on them. (Runs 1-19 developed this on planted faults with a checker filter and a step 1; both were dropped in run 20d.)" |
| B2 | root `README.md:4-6` | "shows up in the written working, where a calculator can catch it ... without an answer key" | False as a general statement: calculator recall 10% on the unit fault (`run12/report_x12.txt:25`); not how 20d works | same text as B1 |
| B3 | root `README.md:9`; `CLAUDE.md:14` | "Full numbers: `cross_mode_idea/record/00_project_record.pdf`" | Record stops at run 19. None of the natural-fault results (20-22b) are in it | "Runs 1-19: record PDF. Runs 20-22b: each run's `report_*.txt` and `offline_*.txt`", until sections 28+ exist |
| B4 | `docs/paper_outline_pipeline.md:62-77` (abstract) | "the written mode, filtered by the checker, makes training labels with no answer key ... (3) ... The same spec is the final compliance test" | V2/V3. 20b: filter adds nothing (TOOL 0.55 = unchecked 0.55, `run20b/report_x20b.txt:8`); 20d has no filter, step 1 or gate | mark the file "SUPERSEDED, written after run 14"; new outline built on runs 20-22b |
| B5 | `docs/paper_outline_pipeline.md:237-238` and `:180` | "Faults are planted; no repair of natural errors (run 9)" | Run 20d repairs natural faults on 6 fresh facts; run 9 stays null for general errors on CODI | "Runs 1-19 plant faults. Runs 20-20d use the untouched model's own faults: 20b and 20c FAIL, 20d WORKS (65.9% right; 27.5% wrong in another way)" |
| B6 | `CLAUDE_HANDOVER.md:3` | "last attempt, no 20d ... RUN 20d PILOT frozen", dated 2026-12-20 | README calls this file "current state". 20d main, 22 v2 and 22b are filed and missing here | new 5-line top: 20d REPAIR WORKS + limits, 22 v2, 22b, run 23 state; move the old paragraph to the log |
| B7 | `CLAUDE_HANDOVER.md:254`, `:265`, `:267` | "one model family, nothing shown on a fault nobody planted"; "One model family (CODI)"; "has not been shown on a fault nobody planted" | Two families since 10b; natural faults repaired in 20d | head section 5 "Assessment of 2026-11-14 (runs 1-8), history"; write a new one |
| B8 | root `CLAUDE.md:11`; `CLAUDE.md:11`, `:40` | "held-out notes: REVERT BEATS FAST + SHEET" (no limit given) | 45 of 96 fast + sheet answers were cut at 16 tokens before a number (`run20d/offline_sheet_prompt_cut.txt`) | add "under a 16-token cap that cut 45/96 of the baseline's answers; not evidence that the sheet in the prompt cannot help" |

### 3b. Major
| # | file:line | current text | what is true + source | proposed replacement |
|---|---|---|---|---|
| M1 | `CLAUDE.md:33` | "unchecked labels 0.55 > sheet in prompt 0.28" | 548 of 660 sheet-in-prompt answers cut in 20b, 546 in 20c (same offline file) | add "(sheet-in-prompt mostly cut at 16 tokens: not a fair baseline)" |
| M2 | `CLAUDE.md:35` | "REPAIR WORKS ... (F 0.92; % right ... REVERT 65.9, script labels 78.4)" | Numbers right. Missing: 27.5% wrong otherwise; cortisol F 1.00 with 27% right (`run20d/offline_right_share20d.txt`); sheet-assisted; script labels better by 12.5 pts [-18.0, -7.3] | add those three limits |
| M3 | `docs/novelty_mix_and_match_2026-12-19.md:26-31`, `:35` | own contribution = "two-step repair (spec -> thinking -> fast), equals answer key" | V4 has no step 1. On natural faults step 1 left F at 0.00 (`run20b/report_x20b.txt:8`), and the answer-key arm beats REVERT in 21c and 20d | note on top: "written for V3; the current method is context distillation aimed at audited faults; redo the novelty question" (slice 4) |
| M4 | `docs/key_papers.md:35` (SkipStop), `:17` | "answer = spec audit + spec filter + two-step route" | Filter and two-step route are gone, so 2 of 3 stated differences no longer hold | "difference = which facts are trained (screen) + the sheet in the teacher's prompt; no filter, no step 1" |
| M5 | `docs/key_papers.md` (whole) | no entry for GATES 2602.20574 | `docs/reviewer_points_2026-12-21.md:29` calls it "Closest prior art" and says its content was not read | add to Tier 1; read before writing |
| M6 | `docs/reviewer_points_2026-12-21.md:42` | "audit = screen (finds faults, no labels needed)" | The screen needs gold answers computed from the sheet (`run20/source/analysis_x20.py:106`) | "needs no human labels: golds are computed from the sheet by templates" |
| M7 | `docs/explainer_examples.md:95` | "The repair on the fresh 20d facts is still running" | Filed; Example 5 of the same file reports it | "Repair on the fresh facts: Example 5" |
| M8 | `docs/explainer_examples.md:99`, `:104-110` | "run 22b will measure every arm"; "about 60x longer" | Done: 8.3 s vs 0.07 s per note, 119x, one batch size (`run22b/report_x22b.txt`). Two ratios in one file | replace 60x by 119x, or cut Example 3 into Example 4 |
| M9 | `docs/explainer_examples.md:86` | "No expert labels" | Same-day rule in `docs/reviewer_points_2026-12-21.md:96`: say "far less expert labelling", not "no" | "No labelled answers; an expert-made sheet is needed" |
| M10 | `proposal/CLAUDE.md:9`, `CLAUDE.md:48` ("v2 current") + v2 PDF finding 3 | "Qwen3: -22 pts vs placebo (share 0.69, 2 of 3 seeds so far)" | Third seed made it PARTIAL 0.48 (`run10b/report_x10b.txt`; handover:39); then run 11 0.96 with a filter | label v2 "historical, 2026-12-05"; do not quote its Qwen3 row |
| M11 | `proposal/build/proposal_v2.html:74` + PDF p.2 | "Every run was pre-registered" | The 12-17 audit asked to remove this: weak evidence for runs 1-10b (imported in one commit after they ran) | "designs were written before each run; timestamped evidence from run 11 on" |
| M12 | `docs/paper_outline_pipeline.md:23`, `:74-75` | "a repair job under an hour", "one free GPU" | 12-17 audit: 75-85 min on 2 GPUs. 20d main took ~7.5 h (`run20d/CLAUDE.md`) | give measured times per run |
| M13 | `docs/paper_outline_pipeline.md:229`; `CLAUDE_HANDOVER.md:293` | "nobody plants a fault in the fast mode and audits it through the thinking mode" | Thought Crime 2506.13206 does; `docs/key_papers.md:13` says "pre-empts the leak". Flagged 12-17, still there | delete; cite Thought Crime |
| M14 | `docs/paper_outline_pipeline.md:195` | "run 15b (built, not run)" | Filed Dec 13, negative (same row, last column). Flagged 12-17, still there | "run 15b (done)" |
| M15 | `docs/paper_outline_pipeline.md:210` | gate G17 "WORKS, 10/11 fixed pass" | 7/8 on repaired models (12-17 audit sec 3); run 19: 1/5 fixed models pass (`run19/report_x19.txt:66`) | "gate: 1/5 fixed models passed in run 19; no gate claim". Same 10/11 in record section 25 (`record/build/project_record.html:666`) |
| M16 | `docs/audit_tool_scope_2026-12-19.md:19`, `:47-48` | "Repair without an answer key: tool 1.00 vs spec in prompt 0.32"; "natural faults (planted only; run 9 failed)"; "no timing measured" | Planted faults only; natural faults tested in 20-20d; timing measured in 22b | header "written before run 20; see runs 20-22b" |
| M17 | `practicality/uses_and_ideas.md:10`, `:39` | "Tested so far: ONE pack type ..., planted faults (runs 17-19)"; "no timing measured" | Dose pack tested in 20-22b | update both lines and point to the runs |
| M18 | `practicality/natural_dose_fault_plan.md:1` | "PLAN ONLY, no runs" | Became runs 20, 20b, 20c, 20d. The folder's own rule asks for a pointer | add "DONE as runs 20-20d; results there" |
| M19 | `docs/roadmap_after_course.md` (all) | last entry = run 19; #1, #5, #7 open; line 58 "DESIGN20b must fix" | #7 done (20-20d); #5 done in part (22b); #1 thinking + spec done, a vote tested only for labels (4 samples, pilot). Breaks the rule in `docs/CLAUDE.md` ("When a run ... finishes, done/dropped/new steps go into roadmap") | add a Done block for 20-22b |
| M20 | `docs/CLAUDE.md:9` | "Latest plan: next_steps_2026-12-16.md" | That plan ended with run 19; no document holds the current plan | name the roadmap once updated |
| M21 | `record/build/prior_work.html:21` + PDF | "The domain spec supplies them (run 15, pending)" | Run 15 filed Dec 15. The 8 must-cite papers of the 12-17 audit are absent from this review and from the outline (grep count 0 each; all 8 are in key_papers.md) | update section 0 |
| M22 | `record/build/project_record.html:2` + record section 12 | "Project record, runs 1 to 17"; limits: "One model family. CODI only" | Sections go to run 19; Qwen3 since run 10 | fix header; date section 12 "as of run 9" or rewrite |
| M23 | `run13/CLAUDE.md:10`; `docs/next_steps_2026-12-13.md:17` | "dozen fault stuck ~25%" | Dozen is 48-57% left; 25% is the by-12 average (12-17 audit sec 3) | "by-12 average ~25%, all of it dozen (48-57% left)" |
| M24 | `record/build/project_record.html:680` + PDF; `docs/novelty_mix_and_match_2026-12-19.md:16`; `CLAUDE_HANDOVER.md:3` | untouched fast 0.413 vs clean 0.158 = "the training recipe's cost" | `docs/review_after_run19_2026-12-19.md:16`: mostly a change of read mode (the untouched model writes its working, trained arms answer number-only); not a measured cost | "different read modes, not comparable; untouched number-only was not read in run 19" |

### 3c. Minor (stale, no claim at risk)
| file:line | problem | fix |
|---|---|---|
| `run20/CLAUDE.md:15` | "Phase 2 = ../run20b/ (frozen; Fahan decides to launch)" | "done: REPAIR FAILS" |
| `run20c/CLAUDE.md:9`, `:15`; `CLAUDE.md:34` | "Last attempt: no 20d" | add "(reversed 2026-12-20, see run20d/DESIGN20d.md:8)" |
| `run22/CLAUDE.md:8-9`, `:13` | Purpose says training starts "From run 20b's step-1 state"; Status opens "Not run" | v2 starts from the untouched model (`DESIGN22_v2.md`); put the result first |
| `run20/`, `run20b/`, `run20d/`, `run21c/` CLAUDE.md | done runs with no `Protect:` line (`grep -L '^Protect:' run*/CLAUDE.md`), so the edit guard does not cover them; root CLAUDE.md says done runs are read-only | add `Protect: read-only` |
| `CLAUDE_HANDOVER.md:51-245` | "What is pending right now" holds only finished runs (9-17); three blocks marked "(latest)" are from Dec 13-16 | replace by the real pending list |
| `CLAUDE_HANDOVER.md:330-333` | file list stops at run 13; "run12b: built, not yet run" (filed Dec 13) | point to `CLAUDE.md` |
| `CLAUDE_HANDOVER.md` log | ends 2026-12-20; no lines for runs 20-22b, though `CLAUDE.md` Rules ask for one per run | add |
| `record/README.txt:9`, `:31`, `:39` | "runs 1 to 14", "sections 20-22 are the latest runs" | runs 1-19, sections 26-27 |
| `CLAUDE.md:12` | "Latest review (2026-12-19, after run 19)" | update when this audit is filed |
| `docs/reviewer_points_2026-12-21.md:20`, `:55`, `:61`, `:65`, `:81`, `:99` | "22b fills / adds", "Run 20d tests": future or present tense for finished runs | past tense + result |
| `workflow/CONTEXT_RULES.md:4` | "35 KB handover" (it is 86 KB; root CLAUDE.md says 80) | "86 KB" |
| `workflow/tasks/CLAUDE.md:10` | Status "First task: the workflow setup itself"; this audit's folder not listed yet | update at commit (the checker will ask) |

## 4. Earlier recommendations: done or not
| Source | Recommendation | Done? | Evidence |
|---|---|---|---|
| audit 12-17 | spec-in-prompt baseline | run 19 yes (0.32); natural faults yes but cut at 16 tokens | `run19/report_x19.txt:53`; `run20d/offline_sheet_prompt_cut.txt` |
| audit 12-17 | "just use thinking" cost | yes, 22b | `run22b/report_x22b.txt` |
| audit 12-17 | wrong-spec arm | **no** (21b frozen, not run, removed) | `CLAUDE.md:37` |
| audit 12-17 | tool on a clean / healthy model | **no** | no such arm in any run 18-22b design |
| audit 12-17 | neighbour over-correction probe | **no**; only undrawn-fact counts in run 19 | `run19/report_x19.txt:58-62` |
| audit 12-17 | second hybrid model | **no** | all runs since 10 use Qwen3-1.7B |
| audit 12-17 | natural faults, untouched model | yes | runs 20-20d |
| audit 12-17 | 8 must-cite papers | in key_papers.md only | M21 |
| audit 12-17 | fix outline:229, "15b not run", "under an hour", "two model families", proposal "every run" | **no, none** | M11-M14; `docs/paper_outline_pipeline.md:134` |
| audit 12-17 | record README and handover file list | **no** | section 3c |
| audit 12-17 | G17 tally; dozen 25% | **no** | M15, M23 |
| audit 12-17 | "no damage" next to the untouched model in earlier docs | **no** for runs 11-17; yes in the run 19 section (but see M24) | `grep -n untouched record/build/project_record.html`: no untouched accuracy between run 12 and run 19 |
| audit 12-17 | report that fast-only training re-plants the fault in thinking (0.94 -> 0.53, run 16) | **no**; the record says the opposite ("thinking mode is unchanged by the fast-only training", `record/build/project_record.html:657`, true for TSB, not for placebo NFB) | `docs/audit_2026-12-17/Alchemist_numbers.md:58,115`; raw row in `run16/report_x16.txt:22` |
| audit 12-17 | answer-key-free wording instead of "label-free" | partly | "label-free" still in outline title 1, prior_work.html |
| audit 12-17 | `revert` package, threshold sweep, shared engine | **no** | no such folder or file |
| audit 12-17 / review | save GitHub push times (~90-day window) | **no** | `record/preregistration_evidence.txt` does not exist. **Time-limited** |
| review 12-19 #1 | word run 19 as templated-only PASS, audit recall 5/9 | in the index line and review only; not in the index row, run19/CLAUDE.md or record section 27 heading | `CLAUDE.md:31` |
| review #2, #11 | 20b floor, decimal checker, damage vs untouched prefilled fast | yes | `run20b/report_x20b.txt:8,12` |
| review #15 | unfiltered-label arm | yes; it equals REVERT, so the filter claim falls | `run20b/report_x20b.txt:8` |
| review #5 | cost table from run 19 logs | **no** table; the 807 min figure only | `docs/review_after_run19_2026-12-19.md:19` |
| review #7 | step-1-only row from run 19 | **no** `offline_*` file in run19/ | `ls run19` |
| review #9 | name the two tool versions (run 17 vs 19); check the beacon by hand | **no** / not recorded | `run17/CLAUDE.md` silent; `run19/CLAUDE.md` "not checked online" |
| review #13, #16, #17 | neighbour probe, wrong-spec arm, 4-row ablation | **no** | as above |

## 5. Not relevant any more or duplicated (proposals only, nothing done)
- `docs/next_steps_2026-12-13.md`, `docs/next_steps_2026-12-16.md`, `docs/g3_design_council_2026-12-17.md`: finished plans -> `docs/archive/`.
- `docs/paper_outline_pipeline.md`: superseded -> archive once a new outline exists. Keep until then, marked superseded.
- `practicality/natural_dose_fault_plan.md`: carried out -> archive. `why_needed_numbers.md` is still useful.
- `CLAUDE_HANDOVER.md`: 86 KB, duplicates the run index, the record and the run CLAUDE.md files, and is the most stale file. Proposal: freeze it as
  `docs/archive/handover_until_2026-12-20.md`, and let `CLAUDE.md` be the single state file; README then links to that.
- `run7/xmode7_results_session1.zip`, `run10b/xmode10b_results_session1.zip` (9 MB): the final zips hold all jobs. Kept on purpose for the record; optional.
- `check_v0/`, `reports/`: small, labelled historical; leave.

## 6. Broken links and paths
No broken path that a reader would need in the living documents (own script over .md/.txt/.html; the hits left are files inside results zips, `runN` patterns, or removed files explained in place; `python3 tools/check_context.py` -> "OK (77 folders, static)").
Names that no longer exist but are explained in place: `docs/rating_2026-12-19.md` (cited by frozen `run20b/DESIGN20b.md:5`), `CODI_runner4.txt`,
`earlier_idea_answer_selection/`. `updates/*.ipynb` in the handover point to claude.ai project files, not the repo. The 12-17 audit
reports cite scripts under `/tmp` that were never saved, so their recomputations cannot be re-run from the repo.

## 7. Against the repo rule (research only)
Lines that hold ratings, course talk or venue planning and should be cut or reworded (list only; contents not repeated here):
- `docs/audit_2026-12-17/`: 00_AUDIT_REPORT.md:37-42, 160, 183-190, 209; INTJ_mind.md:30-37, 52, 77; Oracle_ideas.md:174; Strategist_paper.md:33, 95-107
- `CLAUDE_HANDOVER.md:426-427`; `docs/explainer_examples.md:4, 101, 118`; `record/build/project_record.html:36, 197` (+ PDF)
- `workflow/tasks/2026-12-19-use-check-medcalc/`: draft_recommendations.md:6, 26; panel-strategist.md:3; panel-intj.md:11; summary.md:17
- `workflow/tasks/2026-12-19-natural-dose-audit/`: brief.md:18; critic-design.md:19; idea_locked.md:43-44; panel-strategist.md:12-13
- Frozen files, only with Fahan's approval: `run21c/DESIGN21c.md:6`, `run22/DESIGN22.md:6`
- `proposal/build/proposal_v2.html:65, 67` (+ PDFs): historical documents; keep or remove is Fahan's call

## Not checked
- Numbers inside docs/checker_survey, filtered_self_training, audit_2026-12-13 and the 12 agent reports of 12-17: skimmed or grepped, not read in full.
- Handover: top line, headings, table, section starts and log read with long lines cut; not every sentence.
- Per-run record PDFs (`runN_design_and_report.pdf`): existence only. Results v3 PDF: first part only.
- Whether run 19's spec-in-prompt answers (0.32) were also cut by a token cap: not checked (slice 1).
- Citations were not opened (slice 4). Run 23 lines ignored as asked.

## Files I changed
- none except this report
