# Task brief: rating-after-run19

Date: 2026-12-19   Requested by: Fahan   Playbook: A step 10 (rating / next), full council (a rating = full panel)

## Goal (Fahan's words)
> could u do a project rating thing we do till run 20 is done

Coordinator's note: the usual strict rating while the run 20 dose screen runs on Kaggle. Fresh council score out of 100 on
the same anchor as before; rate the state after run 19's blind PASS, the practicality / dose-audit framing and
docs/shortlist_novelty_2026-12-19.md; scenario scores for run 20 (screen STOP, GO only, full run where REVERT beats the
placebo); top remaining weaknesses and fixes ranked by score per GPU-hour before the 28 Dec report.

## Done means
- One report per panel member in this folder, each with: score now, run-20 scenario scores, top weaknesses, fixes with
  GPU-h and score gain, evidence as file:line or command + output.
- summary.md: combined score, scenario table, ranked fix list (score per GPU-h), what was re-checked by the supervisor.
- Result doc in cross_mode_idea/docs/rating_2026-12-19.md; docs/CLAUDE.md, roadmap and memory updated; PR merged on green CI.

## Anchor (unchanged since 2026-12-13; docs/audit_2026-12-17/Strategist_paper.md:130)
55-64 borderline workshop | 65-74 solid workshop / weak TMLR | 75-84 Findings / TMLR | ~85+ main track (ICML 2027 main,
deadline 22 Jan 2027). History: 57 (12-13 council), 61 (12-16 and 12-17 councils), ~70-72 after run 19 (Claude's estimate
from the audit table, NOT a council; shortlist_novelty_2026-12-19.md section 0). This task is the first council after run 19.

## Scope
- Read (exact paths, no tree walk needed): CLAUDE.md; cross_mode_idea/CLAUDE.md (run index);
  cross_mode_idea/docs/audit_2026-12-17/00_AUDIT_REPORT.md (sec 1) and Strategist_paper.md (sec 6);
  cross_mode_idea/docs/shortlist_novelty_2026-12-19.md; cross_mode_idea/run19/report_x19.txt, recheck_from_raw_files.txt,
  DESIGN19.md; cross_mode_idea/run20/DESIGN20.md (screen rules sec 5, phase-2 sketch sec 8);
  cross_mode_idea/practicality/*.md; cross_mode_idea/docs/audit_tool_scope_2026-12-19.md, roadmap_after_course.md, key_papers.md.
  Each panel member's own earlier report: cross_mode_idea/docs/audit_2026-12-17/<Role>*.md.
- Out of scope: editing any file except the worker's own report; running anything on GPU; drafting report or slide prose
  (the course report is Fahan's own writing).

## Gates that apply
- none (no run built); supervisor re-runs at least one evidence item per worker.

## Workers (parallel, disjoint outputs)
| # | role | scope | output file |
|---|---|---|---|
| 1 | council Skeptic | what a strict reviewer kills now; run-20 scenario risks | Skeptic.md |
| 2 | council Scout | novelty after run 19 + the dose framing; papers since 17 Dec (opened links only) | Scout.md |
| 3 | council Alchemist | numbers and ML recipe: run 19 headline vs raw, no-damage baseline, phase-2 power, GPU-h | Alchemist.md |
| 4 | council Strategist | score, scenario table, fixes ranked by score per GPU-h, venue | Strategist.md |
| 5 | 16-minds INTJ | one structural insight + plan to 28 Dec per scenario | INTJ.md |
| 6 | 16-minds ISTJ | evidence discipline: is everything filed, consistent, reproducible | ISTJ.md |

## Constraints
Kaggle T4 x2 ~30 h/week (run 19 used ~25 h this week; run 20 screen ~1 h); report due Mon 28 Dec 23:55; course
report is Fahan's own writing; no evidence, no claim; plain words; honest ratings, no overselling; one story only.
