# Task brief: review-after-run19

Date: 2026-12-19   Requested by: Fahan   Playbook: A step 10 (review / next), full council

## Goal
A council review of the state after run 19's blind PASS and the dose-audit framing while the run 20 screen runs:
findings checked against raw files, top remaining weaknesses, and fixes with GPU-h.

## Done means
- One report per panel member in this folder: top weaknesses, fixes with GPU-h, evidence as file:line or command + output.
- summary.md: what was re-checked by the supervisor; merged doc in cross_mode_idea/docs/review_after_run19_2026-12-19.md.

## Scope
- Read (exact paths, no tree walk needed): CLAUDE.md; cross_mode_idea/CLAUDE.md (run index);
  cross_mode_idea/docs/audit_2026-12-17/00_AUDIT_REPORT.md (sec 1);
  cross_mode_idea/docs/novelty_mix_and_match_2026-12-19.md; cross_mode_idea/run19/report_x19.txt, recheck_from_raw_files.txt,
  DESIGN19.md; cross_mode_idea/run20/DESIGN20.md (screen rules sec 5, phase-2 sketch sec 8);
  cross_mode_idea/practicality/*.md; cross_mode_idea/docs/audit_tool_scope_2026-12-19.md, roadmap_after_course.md, key_papers.md.
  Each panel member's own earlier report: cross_mode_idea/docs/audit_2026-12-17/<Role>*.md.
- Out of scope: editing any file except the worker's own report; running anything on GPU; drafting report or slide prose.

## Gates that apply
- none (no run built); supervisor re-runs at least one evidence item per worker.

## Workers (parallel, disjoint outputs)
| # | role | scope | output file |
|---|---|---|---|
| 1 | council Skeptic | what a strict reviewer kills now; run-20 scenario risks | Skeptic.md |
| 2 | council Scout | novelty after run 19 + the dose framing; papers since 17 Dec (opened links only) | Scout.md |
| 3 | council Alchemist | numbers and ML recipe: run 19 headline vs raw, no-damage baseline, phase-2 power, GPU-h | Alchemist.md |
| 4 | council Strategist | paper story, fixes ranked by GPU-h | Strategist.md |
| 5 | 16-minds INTJ | one structural insight + plan per run-20 outcome | INTJ.md |
| 6 | 16-minds ISTJ | evidence discipline: is everything filed, consistent, reproducible | ISTJ.md |

## Constraints
Kaggle T4 x2 ~30 h/week; no evidence, no claim; plain words; no overselling; one story only.
